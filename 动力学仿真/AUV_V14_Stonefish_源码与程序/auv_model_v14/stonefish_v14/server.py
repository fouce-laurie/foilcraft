#!/usr/bin/env python3
"""Local GUI and process coordinator for the unmodified V14 MATLAB model."""
from pathlib import Path
from copy import deepcopy
import argparse, atexit, csv, io, json, os, queue, signal, subprocess, threading, time, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from scipy.spatial.transform import Rotation
import geometry
from prop_pair import mount_state, set_lowered
from pacing import ContinuousPacer
ROOT=Path(__file__).resolve().parent
DEFAULT_STONEFISH=Path('/home/nvidia/Documents/Codex/2026-10-27/bang/outputs/stonefish')

def restore_parameters(p):
    # Callback names are source-owned. Do not accept alternate callbacks from JSON.
    p=json.loads(json.dumps(p));p.pop('execution',None);p.pop('evaluation',None)
    return p

def display_geometry_parameters(parameters):
    """Local pod meshes stay identical when only their mounting points move."""
    result={k:deepcopy(parameters[k]) for k in ('geom','midwing','fixed_prop','piston','rudder','glide_tail')}
    result['geom']['prop'].pop('offset_rear_tip_b',None)
    for key in ('position_b','mount_b'):result['fixed_prop'].pop(key,None)
    return result

class Model:
    def __init__(self,viewer=True):
        self.lock=threading.RLock();self.requests=queue.Queue();self.running=False;self.closed=False
        self.latest={'status':'正在加载 V14 原始模型…','running':False};self.history=[];self.history_epoch=time.monotonic_ns();self.sequence=0
        self.viewer_enabled=viewer;self.viewer=None;self.process=None;self.parameters=None;self.meta=None
        self.status='正在加载 V14 原始模型…';self.error='';self.step_wall=0.;self.revision=0
        self.focus_revision=0;self.prop_pair_mount=None
        self.pacer=ContinuousPacer();self.pace_wake=threading.Event()
        self.log=(ROOT/'results/worker.log').open('a',buffering=1)
        self.ipc=Path(tempfile.mkdtemp(prefix='worker-',dir=ROOT/'results'))
        self.thread=threading.Thread(target=self.loop,daemon=True);self.thread.start()
    def rpc(self,action,**values):
        self.sequence+=1
        self.log.write('RPC '+action+' '+str(self.sequence)+'\n')
        temporary=self.ipc/'request.tmp'
        temporary.write_text(json.dumps(dict(id=self.sequence,action=action,**values),allow_nan=False))
        temporary.replace(self.ipc/'request.json')
        return self.receive()
    def receive(self):
        for line in self.process.stdout:
            if line.startswith('@V14@'):return json.loads(line[5:])
            self.log.write(line)
        raise RuntimeError('模型进程退出；详见 results/worker.log')
    def loop(self):
        try:
            env=dict(os.environ,V14_IPC_DIR=str(self.ipc))
            self.process=subprocess.Popen([str(ROOT/'octave.sh'),'--eval',f"addpath('{ROOT}/matlab');v14_worker()"],cwd=ROOT.parent,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1)
            self.accept(self.receive())
            self.log.write('Ready accepted\n')
            while not self.closed:
                try:request=self.requests.get_nowait() if self.running else self.requests.get(timeout=.1)
                except queue.Empty:
                    if not self.running:continue
                    with self.lock:
                        delay=self.pacer.remaining(time.monotonic());wait_generation=self.pacer.generation
                    if delay>0:
                        self.pace_wake.clear()
                        with self.lock:
                            idle=not self.closed and self.running and self.requests.empty() and wait_generation==self.pacer.generation
                        if idle:self.pace_wake.wait(delay)
                        continue
                    dt=self.latest.get('dt',.02)
                    count=min(8,max(1,int(.16/dt)))
                    request={'action':'step','continuous':True,'count':count}
                continuous=request.pop('continuous',False);action=request.pop('action')
                restored_history=request.pop('history',None)
                if action=='quit':break
                if action in ('initial','reset','restore','parameters'):
                    with self.lock:self.running=False;self.reset_pacing()
                if action in ('restore','parameters'):request['parameters']=restore_parameters(request['parameters'])
                try:
                    mount_update=None;rpc_action=action
                    if action in ('prop_pair_lower_on','prop_pair_lower_off'):
                        with self.lock:
                            saved=self.session()
                            parameters,mount_update=set_lowered(self.parameters,self.prop_pair_mount,action=='prop_pair_lower_on')
                        request={k:saved[k] for k in ('state','initial','command','time','dt','initial_transition')}
                        request['parameters']=parameters
                        if 'disturbance' in saved:request['disturbance']=saved['disturbance']
                        rpc_action='restore'
                    elif action=='restore':
                        mount_update=mount_state(request['parameters'],request.pop('prop_pair_mount',None))
                    elif action=='parameters':
                        mount_update=mount_state(request['parameters'])
                        if self.prop_pair_mount and self.prop_pair_mount['enabled']:
                            shift=self.prop_pair_mount['shift_b'];mount_update=dict(enabled=True,shift_b=shift,original_offset_b=(np.asarray(request['parameters']['geom']['prop']['offset_rear_tip_b'])-shift).tolist())
                except (ValueError, KeyError, TypeError) as err:
                    with self.lock:
                        self.running=False;self.reset_pacing();self.error=str(err);self.status='输入或计算错误'
                    continue
                started=time.monotonic();pace_generation=None
                if continuous:
                    with self.lock:pace_generation=self.pacer.begin(started)
                packet=self.rpc(rpc_action,**request);batch_wall=time.monotonic()-started
                if action in ('prop_pair_lower_on','prop_pair_lower_off'):packet['action']='prop_pair_mount'
                sample_count=max(1,len(packet.get('samples',[])))
                with self.lock:
                    if not packet.get('error') and mount_update is not None:self.prop_pair_mount=mount_update
                    self.accept(packet)
                    if action=='restore' and not packet.get('error') and restored_history is not None:self.history=restored_history
                    elapsed=time.monotonic()-started
                    if action=='step' and not packet.get('error'):
                        self.step_wall=(max(elapsed,packet['dt']*sample_count) if continuous else elapsed)/sample_count
                    if continuous and not packet.get('error') and self.running:
                        self.pacer.advance(packet['dt']*sample_count,time.monotonic(),pace_generation)
        except Exception as e:
            with self.lock:self.running=False;self.reset_pacing();self.error=str(e);self.status='模型错误'
            self.log.write(str(e)+'\n')
    def accept(self,packet):
        with self.lock:
            if packet.get('error'):
                self.running=False;self.reset_pacing();self.error=packet['error'];self.status='输入或计算错误';return
            self.error='';action=packet['action']
            if 'parameters' in packet:
                updated=packet.pop('parameters')
                geometry_changed=self.parameters is not None and display_geometry_parameters(self.parameters)!=display_geometry_parameters(updated)
                # Pod meshes are stored around their own centres; moving their
                # installation points only requires new model-derived poses.
                if geometry_changed and self.meta is not None:
                    if self.viewer is not None:
                        self.viewer.terminate()
                        try:self.viewer.wait(timeout=3)
                        except subprocess.TimeoutExpired:self.viewer.kill()
                    self.viewer=None;self.meta=None
                self.parameters=updated;self.initial_transition=packet.pop('initial_transition')
                if self.prop_pair_mount is None:self.prop_pair_mount=mount_state(updated)
                (ROOT/'results/parameters.json').write_text(json.dumps(self.parameters,indent=2))
            if self.meta is None:
                geometry.export_assets(self.parameters)
                import appearance
                appearance.main()
                self.meta=json.loads((ROOT/'assets/geometry.json').read_text())
                (ROOT/'assets/parts.txt').write_text('\n'.join(self.meta['parts'])+'\n')
            if action in ('slosh_on','slosh_off'):
                size=len(packet['state'])
                for row in self.history:
                    row['state']=(row['state']+[0.]*max(0,size-len(row['state'])))[:size]
                if self.history:self.history[-1]['state']=list(packet['state'])
                self.history_epoch+=1
            if action=='slosh_kick':
                if self.history:self.history[-1]['state']=list(packet['state'])
                self.history_epoch+=1
            if action in ('ready','initial','reset','restore','parameters','slosh_preview'):self.history=[];self.history_epoch+=1
            if action=='step' and packet.get('samples'):
                samples=packet.pop('samples')
                self.history.extend(samples)
                with (ROOT/'results/trajectory.jsonl').open('a') as f:
                    for row in samples:f.write(json.dumps(row)+'\n')
            elif action in ('ready','step','initial','reset','restore','parameters','slosh_preview'):
                d=packet['diagnostics']
                self.history.append({'time':packet['time'],'state':packet['state'],'wrench':d['total_wrench_b'],
                    'model_wrench':(np.array(d['total_wrench_b'])+d['inertial_wrench_b']).tolist(),
                    'acceleration':d['body_acceleration'],'fold_front_deg':packet['command']['fold_front_deg'],
                    'water_mass_kg':d['flood']['water']['mass_kg'],'pump_flows_m3_s':d['flood']['pump_flows_m3_s']})
                with (ROOT/'results/trajectory.jsonl').open('a') as f:f.write(json.dumps(self.history[-1])+'\n')
            if action in ('slosh_on','slosh_kick','slosh_preview','ready','initial','reset','restore') and self.history and packet.get('slosh',{}).get('enabled'):
                self.history[-1]['slosh']=packet['slosh']['record']
            if packet.get('disturbance',{}).get('enabled') and self.history and action in ('ready','initial','reset','restore','parameters','slosh_preview'):
                self.history[-1]['vertical_disturbance_N']=packet['disturbance']['instant_N']
            packet['prop_pair_mount']=self.prop_pair_mount
            self.latest=packet;self.revision+=1;self.status='运行中' if self.running else '已暂停 / 可操纵'
            self.write_poses(packet)
            if self.viewer_enabled and self.viewer is None:self.start_viewer()
    def write_poses(self,packet):
        diag=dict(packet['diagnostics'],visual=packet['visual'])
        poses=geometry.part_poses(packet['state'],diag,self.parameters,self.meta)
        lines=[f"{packet['time']:.17g} {len(self.meta['parts'])}"]
        for name in self.meta['parts']:
            rot,pos=poses[name];quat=Rotation.from_matrix(rot).as_quat()
            visible=name!='glide_tail' or packet['visual']['glide_mount']['exposed_fraction']>0
            lines.append(' '.join(f'{float(v):.17g}' for v in [*pos,*quat,int(visible)]))
        tmp=ROOT/'results/poses.tmp';tmp.write_text('\n'.join(lines)+'\n');tmp.replace(ROOT/'results/poses.txt')
    def start_viewer(self):
        if self.parameters is None:raise ValueError('模型仍在加载')
        env=os.environ.copy();stonefish=Path(env.get('V14_STONEFISH_ROOT',DEFAULT_STONEFISH))
        env['LD_LIBRARY_PATH']=str(stonefish/'lib')+':'+str(stonefish/'deps/usr/lib/aarch64-linux-gnu')+':'+env.get('LD_LIBRARY_PATH','')
        log=(ROOT/'results/stonefish.log').open('a')
        self.viewer=subprocess.Popen([str(ROOT/'build/v14_stonefish'),str(ROOT/'assets/auv_v14.scn'),str(ROOT/'results/poses.txt')],env=env,stdout=log,stderr=log)
    def submit(self,body):
        action=body.get('action')
        with self.lock:
            if action=='focus':self.focus_revision+=1;return
            if action=='save_session':
                if self.parameters is None:raise ValueError('模型仍在加载')
                folder=ROOT/'results/sessions';folder.mkdir(exist_ok=True)
                from datetime import datetime
                path=folder/('session_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json')
                path.write_text(json.dumps(self.session(),ensure_ascii=False,indent=2))
                (folder/'latest.txt').write_text(path.name)
                return {'notice':'会话已保存：'+path.name}
            if action=='load_session':
                folder=ROOT/'results/sessions';pointer=folder/'latest.txt'
                if not pointer.exists():raise ValueError('尚无已保存的会话，请先保存会话')
                session=json.loads((folder/Path(pointer.read_text().strip()).name).read_text());session.pop('schema',None)
                self.submit(dict(action='restore',**session));return {'notice':'正在恢复最近保存的会话'}
            if action=='export_csv':
                from datetime import datetime
                path=ROOT/'results'/('trajectory_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.csv')
                with path.open('w') as file:
                    wave_columns=['vertical_disturbance_N'] if self.latest.get('disturbance',{}).get('enabled') or any('vertical_disturbance_N' in r for r in self.history) else []
                    extra=['slosh_x_m','slosh_vx_m_s'] if len(self.latest['state'])==16 else [];writer=csv.writer(file);writer.writerow(['t_s','x_m','y_m','z_m','phi_rad','theta_rad','psi_rad','u_m_s','v_m_s','w_m_s','p_rad_s','q_rad_s','r_rad_s','water_m3','air_equiv_m3',*extra,'X_N','Y_N','Z_N','K_Nm','M_Nm','N_Nm','water_mass_kg','front_pump_m3_s','rear_pump_m3_s','fold_front_deg',*wave_columns])
                    for row in self.history:writer.writerow([row['time'],*row['state'],*row.get('model_wrench',row['wrench']),row.get('water_mass_kg',''),*row.get('pump_flows_m3_s',['','']),row.get('fold_front_deg',''),*([row.get('vertical_disturbance_N',0.)] if wave_columns else [])])
                return {'notice':'完整曲线已导出：'+path.name}
            if action=='run':
                if self.parameters is None:raise ValueError('模型仍在加载')
                if self.error:raise ValueError(self.error)
                if not self.running:self.reset_pacing()
                self.running=True;self.pace_wake.set();self.status='运行中';return
            if action=='pause':self.running=False;self.reset_pacing();self.status='已暂停（当前完整采样完成后生效）';return
            if action=='viewer':
                self.viewer_enabled=True
                if self.viewer is not None and self.viewer.poll() is None:return
                self.start_viewer();return
            if action in ('disturbance_on','disturbance_off'):
                if self.parameters is None:raise ValueError('模型仍在加载')
                self.requests.put(dict(action=action));self.pace_wake.set();self.status='正在更新垂向正弦扰动…';return
            if action in ('prop_pair_lower_on','prop_pair_lower_off'):
                if self.parameters is None:raise ValueError('模型仍在加载')
                self.running=False;self.reset_pacing()
                self.requests.put(dict(action=action));self.pace_wake.set();self.status='正在切换双推进器安装位置…';return
            if action in ('slosh_on','slosh_off','slosh_kick','slosh_preview'):
                if self.parameters is None:raise ValueError('模型仍在加载')
                if action in ('slosh_on','slosh_preview'):
                    path=ROOT/'results/slosh_return_session.json'
                    if not path.exists() or not self.latest.get('slosh',{}).get('enabled'):path.write_text(json.dumps(self.session(),ensure_ascii=False))
                self.running=False
                self.reset_pacing()
                self.requests.put(dict(action=action));self.status='正在更新晃荡演示…';return
            if action=='slosh_return':
                path=ROOT/'results/slosh_return_session.json'
                if not path.exists():raise ValueError('暂无演示前会话')
                restored=json.loads(path.read_text());restored.pop('schema',None)
                self.submit(dict(action='restore',**restored));return {'notice':'正在恢复演示前会话'}
            if action=='camera':
                operation=body.get('operation')
                if operation not in ('rotate','zoom'):raise ValueError('未知相机操作')
                a=float(body['a']);b=float(body['b'])
                if not np.isfinite(a+b):raise ValueError('无效相机参数')
                tmp=ROOT/'results/camera.tmp';tmp.write_text(f'{time.monotonic_ns()} {operation} {a} {b}\n');tmp.replace(ROOT/'results/poses.txt.camera');return
            if action not in ('step','command','initial','reset','restore','parameters'):raise ValueError('未知操作')
            if self.parameters is None:raise ValueError('模型仍在加载')
            if action=='step' and self.running:raise ValueError('请先暂停再单步')
            if action in ('initial','reset','restore','parameters'):self.running=False;self.reset_pacing()
            if action=='restore' and 'history' in body:
                history=body['history']
                if not isinstance(history,list):raise ValueError('会话曲线格式无效')
                previous=-float('inf')
                for row in history:
                    if len(row['state'])!=len(body['state']) or len(row['wrench'])!=6 or row['time']<previous or not np.isfinite([row['time'],*row['state'],*row['wrench'],row.get('vertical_disturbance_N',0.)]).all():raise ValueError('会话曲线格式无效')
                    previous=row['time']
                if history and (history[-1]['time']!=body['time'] or history[-1]['state']!=body['state']):raise ValueError('会话曲线与当前状态不一致')
            if action=='restore':mount_state(body['parameters'],body.get('prop_pair_mount'))
            self.requests.put(dict(body));self.pace_wake.set();self.status='计算中…'
    def reset_pacing(self):
        self.pacer.reset();self.pace_wake.set()
    def snapshot(self,ui=False):
        with self.lock:
            latest=self.latest
            if ui:latest={k:v for k,v in latest.items() if k in ('action','time','dt','state','initial','command','dashboard','native_rhs','native_step','native_batch','slosh','disturbance','prop_pair_mount','planar_water','compute_optimization','diagnostics_optimization','redundancy_optimization','diagnostic_reduction','surface_quadrature')}
            result=dict(latest,status=self.status,error=self.error,running=self.running,revision=self.revision,step_wall=self.step_wall,history_count=len(self.history),history_epoch=self.history_epoch,viewer_active=self.viewer is not None and self.viewer.poll() is None,focus_revision=self.focus_revision)
            if self.parameters:result['capacity']=self.parameters['flood']['capacity_m3'];result['rho']=self.parameters['env']['rho']
            return result
    def session(self):
        with self.lock:
            session=dict(schema='auv-v14-stonefish-1',parameters=self.parameters,initial_transition=self.initial_transition,history=list(self.history),**{k:self.latest[k] for k in ('state','initial','command','time','dt')})
            session['prop_pair_mount']=self.prop_pair_mount
            wave=self.latest.get('disturbance',{})
            if wave.get('enabled'):session['disturbance']={k:wave[k] for k in ('enabled','amplitude_N','period_s','origin_s')}
            return session
    def close(self):
        self.closed=True;self.running=False
        self.reset_pacing()
        for p in (self.viewer,self.process):
            if p is not None and p.poll() is None:
                p.terminate()
                try:p.wait(timeout=5)
                except subprocess.TimeoutExpired:p.kill()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,data,content_type='application/json',code=200):
        raw=data if isinstance(data,bytes) else json.dumps(data,allow_nan=False).encode()
        self.send_response(code);self.send_header('Content-Type',content_type);self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        if self.path.startswith('/api/frame'):
            try:
                from PIL import Image
                image=Image.open(ROOT/'results/poses.txt.ppm');out=io.BytesIO();image.save(out,format='JPEG',quality=83)
                return self.send(out.getvalue(),'image/jpeg')
            except (OSError,ValueError):return self.send({'error':'渲染画面准备中'},code=503)
        if self.path=='/api/state':return self.send(self.server.model.snapshot())
        if self.path=='/api/ui/state':return self.send(self.server.model.snapshot(ui=True))
        if self.path.startswith('/api/ui/history'):
            from urllib.parse import parse_qs,urlparse
            query=parse_qs(urlparse(self.path).query);start=max(0,int(query.get('from',['0'])[0]));epoch=int(query.get('epoch',['-1'])[0])
            with self.server.model.lock:
                current=self.server.model.history_epoch
                rows=self.server.model.history[start:start+2000] if epoch==current else []
            return self.send(dict(epoch=current,rows=rows))
        if self.path.startswith('/api/history'):
            from urllib.parse import parse_qs,urlparse
            start=int(parse_qs(urlparse(self.path).query).get('from',['0'])[0])
            with self.server.model.lock:rows=self.server.model.history[start:start+2000]
            return self.send(rows)
        if self.path=='/api/session':return self.send(self.server.model.session())
        if self.path=='/api/csv':
            wave_columns=['vertical_disturbance_N'] if self.server.model.latest.get('disturbance',{}).get('enabled') or any('vertical_disturbance_N' in r for r in self.server.model.history) else []
            stream=io.StringIO();extra=['slosh_x_m','slosh_vx_m_s'] if len(self.server.model.latest['state'])==16 else [];w=csv.writer(stream);w.writerow(['t_s','x_m','y_m','z_m','phi_rad','theta_rad','psi_rad','u_m_s','v_m_s','w_m_s','p_rad_s','q_rad_s','r_rad_s','water_m3','air_equiv_m3',*extra,'X_N','Y_N','Z_N','K_Nm','M_Nm','N_Nm',*wave_columns])
            with self.server.model.lock:
                for row in self.server.model.history:w.writerow([row['time'],*row['state'],*row['wrench'],*([row.get('vertical_disturbance_N',0.)] if wave_columns else [])])
            return self.send(stream.getvalue().encode(),'text/csv; charset=utf-8')
        if self.path in ('/','/index.html'):return self.send((ROOT/'web/index.html').read_bytes(),'text/html; charset=utf-8')
        self.send({'error':'Not found'},code=404)
    def do_POST(self):
        try:
            if self.headers.get('Origin') and self.headers['Origin']!='http://'+self.headers.get('Host',''):raise ValueError('仅允许本机界面请求')
            size=int(self.headers.get('Content-Length','0'))
            if size>32000000:raise ValueError('请求过大')
            body=json.loads(self.rfile.read(size));result=self.server.model.submit(body);self.send(dict(ok=True,**(result or {})))
        except (ValueError,KeyError,TypeError) as e:self.send({'error':str(e)},code=400)

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8140);p.add_argument('--no-viewer',action='store_true');p.add_argument('--no-browser',action='store_true');args=p.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    model=Model(viewer=not args.no_viewer);server.model=model;atexit.register(model.close)
    def stop(*_):raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,stop)
    url=f'http://127.0.0.1:{args.port}';print('AUV V14 GUI:',url,flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close();model.close()
if __name__=='__main__':main()
