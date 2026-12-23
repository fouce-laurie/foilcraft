#!/usr/bin/env python3
"""Reproducible black-box checks of original V14 and the current ROS controller."""
from pathlib import Path
import argparse,json,os,subprocess,signal,time,urllib.request,gzip,math,hashlib,tarfile
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'sim_ws/verification/20261115_controller_checks'
OUT.mkdir(exist_ok=True)
P=argparse.ArgumentParser();P.add_argument('--after-s4-current',nargs=3,type=float,metavar=('N','E','D'));P.add_argument('--s4-settle-before-step',type=float,default=8.);P.add_argument('--s4-observation',type=float,default=40.);P.add_argument('--trace-allocation',action='store_true');P.add_argument('--takeoff-duration',type=float);P.add_argument('--cases',default='1,2,3,4,5,6');P.add_argument('--duration',type=float);P.add_argument('--transition-timeout',type=float);P.add_argument('--probe-revoked-success',action='store_true');P.add_argument('--foil-waypoints',type=Path,help='Explicit supplemental FOIL route JSON; default six-case routes are unchanged');P.add_argument('--output',default=str(OUT));P.add_argument('--nominal',default=str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'));P.add_argument('--plant-current',nargs=3,type=float,metavar=('N','E','D'),help='Test-only constant NED current in m/s in the independent plant; controller nominal remains unchanged');P.add_argument('--controller-profile',type=Path,default=ROOT/'sim_ws/src/v14_native_bridge/config/native_ros.yaml');P.add_argument('--backend-port',type=int,default=8150);P.add_argument('--web-port',type=int,default=8775);P.add_argument('--ros-domain',type=int,default=226);args=P.parse_args();OUT=Path(args.output).resolve();OUT.mkdir(exist_ok=True,parents=True)
if args.plant_current is not None and not all(math.isfinite(x) for x in args.plant_current):
 raise ValueError('Plant current must contain three finite NED velocities')
selected_cases=list(map(int,args.cases.split(',')))
if len(selected_cases)!=len(set(selected_cases)) or any(case not in range(1,7) for case in selected_cases):
 raise ValueError('Choose distinct cases 1..6; use separate output directories for repetitions')
sources=[*sorted((ROOT/'ros_ws/src').rglob('*.py')),
         *sorted((ROOT/'sim_ws/tools').glob('*.py')),
         *sorted((ROOT/'sim_ws/src/v14_native_bridge').rglob('*.py')),
         ROOT/'sim_ws/native/auv_model_v14/stonefish_v14/matlab/v14_ros_command.m',
         ROOT/'sim_ws/tools/v14_ros_command.m',
         *[ROOT/'sim_ws/native/auv_model_v14/stonefish_v14/runtime'/n for n in ('partial_sources.json','native_sources.json','performance_sources.json')],
         Path(args.controller_profile).resolve(),
         ROOT/'sim_ws/src/v14_native_bridge/config/native_ros.yaml',
         Path(args.nominal).resolve(), Path(__file__).resolve(),
         ROOT/'sim_ws/src/v14_native_bridge/launch/connected.launch.py']
manifest={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest()
          for path in sources if path.is_relative_to(ROOT)}
manifest_path=OUT/'source_manifest.json'
if manifest_path.exists() and json.loads(manifest_path.read_text())!=manifest:
 raise RuntimeError('Refusing to mix different controller sources in an existing verification directory')
manifest_path.write_text(json.dumps(manifest,indent=2))
with tarfile.open(OUT/'source_snapshot.tar.gz','w:gz') as archive:
 for path in sources:
  if path.is_relative_to(ROOT):archive.add(path,arcname=str(path.relative_to(ROOT)))
(OUT/'arguments.json').write_text(json.dumps(vars(args),default=str,indent=2))
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def request(path,payload=None,backend=False):
 url=f'http://127.0.0.1:{args.backend_port if backend else args.web_port}'+path
 req=urllib.request.Request(url,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
 with opener.open(req,timeout=8) as r:return json.load(r)
def action(name,**kw):return request('/api/action',dict(action=name,**kw),True)
def wait_ready():
 deadline=time.monotonic()+60
 while time.monotonic()<deadline:
  try:
   d=request('/api/state',backend=True)
   if 'state' in d:return d
  except (OSError,ValueError):pass
  time.sleep(.2)
 raise RuntimeError('backend startup timeout')
def wait_revision(revision):
 deadline=time.monotonic()+20
 while time.monotonic()<deadline:
  d=request('/api/state',backend=True)
  if d['revision']>revision and not d['running']:return d
  time.sleep(.03)
 raise RuntimeError('model update timeout')
def perturb(case_dir):
 # Use original session restore at the same simulation time. No force law,
 # hydrodynamic coefficients, ROS clock or controller memory is replaced.
 action('pause');time.sleep(.1)
 s=request('/api/session',backend=True);before=s['state'][:]
 with gzip.open(case_dir/'before_impulse_session.json.gz','wt') as f:json.dump(s,f)
 delta=[0.,.25,.15,math.radians(2),math.radians(2),math.radians(3)]
 revision=request('/api/state',backend=True)['revision'];action('velocity_impulse',delta=delta);d=wait_revision(revision)
 action('run')
 return {'time':s['time'],'kind':'instantaneous_body_velocity_impulse','delta_uvwpqr':delta,'before':before,'after':d['state'],'clock_preserved':d['time']==s['time']}
def main(case):
 name={1:'baseline_takeoff',2:'baseline_auv_waypoints',3:'disturbed_takeoff',4:'disturbed_foil_straight',5:'foil_los_waypoints',6:'disturbed_foil_waypoints'}[case]
 case_dir=OUT/f'{case:02}_{name}'
 if (case_dir/'result.json').exists():raise RuntimeError('Refusing to overwrite a saved case; choose a fresh output directory')
 case_dir.mkdir(exist_ok=True)
 warm=case>=4
 command=['bash',str(ROOT/'sim_ws/tools/run_connected.sh'),'headless:=true','backend_port:='+str(args.backend_port),'web_port:='+str(args.web_port)]
 if warm:command=['ros2','launch',str(ROOT/'sim_ws/tools/controller_check.launch.py'),'backend_port:='+str(args.backend_port),'web_port:='+str(args.web_port)]
 if args.transition_timeout is not None and not warm:command.append('transition_timeout_sec:='+str(args.transition_timeout))
 command.append('model_overrides_file:='+str(Path(args.nominal).resolve()))
 command.append('controller_profile:='+str(Path(args.controller_profile).resolve()))
 env=dict(os.environ,ROS_DOMAIN_ID=str(args.ros_domain),ROS_LOCALHOST_ONLY='1',FOILCRAFT_ROOT=str(ROOT),PYTHONNOUSERSITE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONPATH='/usr/lib/python3/dist-packages:'+os.environ.get('PYTHONPATH',''))
 if args.trace_allocation:env['FOILCRAFT_ALLOCATION_TRACE']=str(case_dir/'allocation_trace.jsonl')
 log=(case_dir/'stack.log').open('w');process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 rows=[];events=[];started=time.monotonic();outcome='not_evaluated';fault=None
 try:
  d=wait_ready()
  deadline=time.monotonic()+20
  while True:
   try:
    parameter=subprocess.run(['ros2','param','get','/motion_controller','model_overrides_file','--no-daemon'],env=env,capture_output=True,text=True,timeout=5)
   except subprocess.TimeoutExpired:
    if time.monotonic()>=deadline:raise RuntimeError('Controller parameter discovery timeout')
    continue
   loaded=parameter.stdout.strip().removeprefix('String value is:').strip()
   if parameter.returncode==0 or time.monotonic()>=deadline:break
   time.sleep(.2)
  (case_dir/'runtime_model_parameter.json').write_text(json.dumps({'expected':str(Path(args.nominal).resolve()),'actual':loaded,'returncode':parameter.returncode,'stderr':parameter.stderr},indent=2))
  if loaded!=str(Path(args.nominal).resolve()):raise RuntimeError('Controller nominal parameter did not load: '+repr(loaded))
  s=request('/api/session',backend=True);capacity=s['parameters']['flood']['capacity_m3']
  if args.plant_current is not None:
   # The disturbance belongs only to the independent original V14 plant.
   # No controller parameter injection; a wet simulated DVL may measure it.
   s['parameters']['env']['current_n']=list(args.plant_current)
   action('owner',owner='manual');revision=d['revision']
   action('parameters',parameters=s['parameters']);d=wait_revision(revision)
   s=request('/api/session',backend=True)
   if any(abs(float(a)-b)>1e-12 for a,b in zip(s['parameters']['env']['current_n'],args.plant_current)):
    raise RuntimeError('Requested plant current did not become active')
   (case_dir/'environment.json').write_text(json.dumps({'frame':'NED','plant_current_mps':s['parameters']['env']['current_n'],'controller_nominal_file':str(Path(args.nominal).resolve()),'current_injected_into_controller_nominal':False,'simulated_dvl_current_available_only_underwater':True},indent=2))
  if warm:
   from auv14.providers import load_model_parameters
   from control.state_processing import foil_height_reference
   from scipy.optimize import least_squares
   import numpy as np
   nominal=load_model_parameters('auv14',str(Path(args.nominal).resolve()))
   down,pitch=foil_height_reference(50,50,nominal,.2)
   initial=[0.,0.,down,0.,pitch,0.,10.,0.,10.*math.tan(pitch),0.,0.,0.,0.,capacity]
   s.pop('schema',None);s.pop('history',None);s.update(state=initial,initial=initial,time=0.,dt=.02)
   for key in ('fold_rate_f','fold_rate_r','fold_accel_f','fold_accel_r'):s['parameters']['transition'][key]=0.
   s['parameters']['transition']['fold_trajectory_enable']=False
   s['command'].update(fold_front_deg=50.,fold_rear_deg=50.,folding_prop_rpm=3500.,fixed_prop_rpm=0.,main_flap_deg=[-4.]*4,piston_front_m=.04,piston_rear_m=.04)
   action('owner',owner='manual');revision=d['revision'];action('restore',**s);d=wait_revision(revision)
   def evaluate(values):
    command=dict(s['command'],folding_prop_rpm=float(values[0]),main_flap_deg=[float(values[1])]*2+[float(values[2])]*2)
    revision=request('/api/state',backend=True)['revision'];action('command',command=command);packet=wait_revision(revision)
    acceleration=packet['diagnostics']['body_acceleration']
    return np.array([acceleration[0],acceleration[2],acceleration[4]*5.])
   solution=least_squares(evaluate,[3500.,-4.,-4.],bounds=([0.,-20.,-20.],[6800.,20.,20.]),diff_step=.001,xtol=1e-7,ftol=1e-7,gtol=1e-6,max_nfev=45)
   residual=evaluate(solution.x)
   trim={'description':'Original V14 force-balanced S4 seed; not reached by takeoff','down_m':down,'pitch_rad':pitch,'solution_rpm_frontflap_rearflap':solution.x.tolist(),'scaled_acceleration_residual':residual.tolist(),'optimizer_success':bool(solution.success),'balanced':bool(max(abs(residual))<.02)}
   (case_dir/'trim.json').write_text(json.dumps(trim,indent=2));print('TRIM',case,trim,flush=True)
  else:
   initial=[0.,0.,1.,0.,0.,0.,0.,0.,0.,0.,0.,0.,capacity]
   revision=d['revision'];action('initial',state=initial);d=wait_revision(revision)
  if args.plant_current is not None and not warm:action('owner',owner='ros')
  (case_dir/'initial_session.json').write_text(json.dumps(request('/api/session',backend=True)))
  action('run');time.sleep(1.2)
  waypoints=[{'north_m':600.,'east_m':0.,'down_m':1.,'acceptance_radius_m':3.,'required_mode':'FOIL'}] if case!=2 else [{'north_m':25.,'east_m':0.,'down_m':1.,'acceptance_radius_m':2.,'required_mode':'AUV'},{'north_m':45.,'east_m':10.,'down_m':1.,'acceptance_radius_m':2.,'required_mode':'AUV'}]
  if case in (5,6):waypoints=[{'north_m':150.,'east_m':0.,'down_m':1.,'acceptance_radius_m':8.,'required_mode':'FOIL'},{'north_m':300.,'east_m':40.,'down_m':1.,'acceptance_radius_m':8.,'required_mode':'FOIL'}]
  if case!=2 and args.foil_waypoints is not None:
   waypoints=json.loads(args.foil_waypoints.read_text())
   if not isinstance(waypoints,list) or not waypoints or any(w.get('required_mode')!='FOIL' for w in waypoints):
    raise ValueError('Supplemental route must be a nonempty list of explicit FOIL waypoints')
  discovery_deadline=time.monotonic()+20
  while case!=2 and request('/api/state').get('foil_available') is not True:
   if time.monotonic()>discovery_deadline:raise RuntimeError('FOIL capability discovery timeout')
   time.sleep(.1)
  registration=request('/api/mission',{'mission_id':name,'waypoints':waypoints});(case_dir/'mission.json').write_text(json.dumps({'registration':registration,'waypoints':waypoints},indent=2))
  ack_deadline=time.monotonic()+20
  while True:
   ack=request('/api/state').get('ack') or {}
   if ack.get('mission_id')==name:
    (case_dir/'registration_ack.json').write_text(json.dumps(ack,ensure_ascii=False,indent=2))
    if not ack.get('accepted'):raise RuntimeError('Mission registration rejected: '+str(ack))
    break
   if time.monotonic()>ack_deadline:raise RuntimeError('Mission registration acknowledgement timeout')
   time.sleep(.1)
  duration=args.duration or (85 if case==2 else 45 if warm else args.takeoff_duration or 120)
  if warm:
   # Keep the exact native trim during DDS/navigation/mission startup.
   # Switch only after real LOS and the unchanged S4 controller are active.
   ready_deadline=time.monotonic()+8
   while time.monotonic()<ready_deadline:
    ready=request('/api/state')
    if ready.get('control_status')=='FOIL feedback control active':break
    time.sleep(.1)
   else:
    (case_dir/'startup_failure_state.json').write_text(json.dumps(request('/api/state'),ensure_ascii=False,indent=2))
    raise RuntimeError('S4 test fixture did not establish valid LOS/control')
   before_takeover=request('/api/state',backend=True)
   (case_dir/'warmup.json').write_text(json.dumps({'plant':before_takeover,'ros':ready},ensure_ascii=False))
   action('owner',owner='ros');d=before_takeover
  run_start=time.monotonic();t0=d['time'];perturbed=False;last_print=-10
  s4_entered=None;flow_applied=None
  revoked_id=None;exit_id=None;late_probe=None
  log_offset=0;log_tail=''
  with (case_dir/'telemetry.jsonl').open('w') as stream:
   while time.monotonic()-run_start<max(duration+20,duration*8):
    d=request('/api/state',backend=True);r=request('/api/state');t=d['time']
    row={k:d.get(k) for k in ('time','state','command','error','running','bridge','step_wall')};row['ros']={k:r.get(k) for k in ('quality','position','mode','mission','feedback','readiness','guidance','foil_depth','control_status','safety_event','controller_telemetry','current_measurement','ballast_control_status')};rows.append(row);stream.write(json.dumps(row)+'\n');stream.flush()
    current_mode=(r.get('mode') or {}).get('state')
    if current_mode=='S4' and s4_entered is None:
     s4_entered=t
     events.append({'kind':'natural_s4_entry','time':t})
    if args.after_s4_current is not None and s4_entered is not None and flow_applied is None and current_mode=='S4' and t>=s4_entered+args.s4_settle_before_step:
     action('pause');time.sleep(.1)
     before=request('/api/session',backend=True)
     initial_current=before['parameters']['env']['current_n'][:]
     state_before=before['state'][:]
     action('owner',owner='manual')
     before['parameters']['env']['current_n']=list(args.after_s4_current)
     rev=request('/api/state',backend=True)['revision']
     action('parameters',parameters=before['parameters']);paused=wait_revision(rev)
     actual=request('/api/session',backend=True)
     if actual['parameters']['env']['current_n']!=list(args.after_s4_current):raise RuntimeError('post-S4 current setting failed')
     if actual['time']!=before['time'] or max(abs(a-b) for a,b in zip(actual['state'],state_before))>1e-9:raise RuntimeError('current switch changed model time or state')
     action('owner',owner='ros');action('run')
     flow_applied=actual['time']
     events.append({'kind':'post_s4_current_step','time':flow_applied,'from_ned_mps':initial_current,'to_ned_mps':actual['parameters']['env']['current_n'],'clock_and_state_preserved':True})
     print('CURRENT_STEP',json.dumps(events[-1]),flush=True)
    if s4_entered is not None and t>=((flow_applied if args.after_s4_current is not None and flow_applied is not None else s4_entered)+args.s4_observation) and (args.after_s4_current is None or flow_applied is not None):
     outcome='s4_observation_complete';break
    if args.probe_revoked_success:
     mode=r.get('mode') or {}
     if mode.get('state')=='S3':revoked_id=mode.get('transition_id')
     if mode.get('state')=='S5':exit_id=mode.get('transition_id')
     if mode.get('state')=='S2' and revoked_id and exit_id and late_probe is None:
      payload=json.dumps(dict(transition_id=revoked_id,succeeded=True,detail='delayed revoked success verification'))
      probe=subprocess.run(['ros2','topic','pub','--once','/mode/transition_result',
          'vehicle_interfaces/msg/ModeTransitionResult',payload],env=env,capture_output=True,text=True,timeout=15)
      late_probe=dict(time_s=t,revoked_id=revoked_id,exit_id=exit_id,returncode=probe.returncode,stdout=probe.stdout,stderr=probe.stderr)
      (case_dir/'late_revoked_success_probe.json').write_text(json.dumps(late_probe,indent=2))
    if t-last_print>=5:print(json.dumps({'case':case,'time':round(t,2),'mode':(r.get('mode') or {}).get('state'),'z':round(d['state'][2],3),'u':round(d['state'][6],2),'control':r.get('control_status')}),flush=True);last_print=t
    if case in (3,4,6) and not perturbed and t>=((t0+12) if warm else 12):
     events.append(perturb(case_dir));perturbed=True
    with (case_dir/'stack.log').open() as current_log:
     current_log.seek(log_offset);new_log=log_tail+current_log.read();log_offset=current_log.tell()
    log_tail=new_log[-512:]
    if '[ERROR] [motion_controller-' in new_log and 'process has died' in new_log:
     outcome='controller_crash';fault='motion_controller exited; inspect stack.log';break
    if d['error']:outcome='model_error';fault=d['error'];break
    if abs(d['state'][3])>math.radians(25) or abs(d['state'][4])>math.radians(25) or not -2.5<d['state'][2]<8.:
     outcome='test_guard';break
    if (r.get('mode') or {}).get('state')=='S6':outcome='ros_emergency';break
    if (r.get('mode') or {}).get('state')=='S5' and d['state'][2]>2.:
     outcome='reentry_depth_guard';break
    if (r.get('mission') or {}).get('phase')=='T6':
     if warm:outcome='waypoints_finished_fixture';break
     if (r.get('mode') or {}).get('state')=='S2':outcome='mission_finished';break
    if t>=t0+duration:outcome='duration_reached';break
    time.sleep(.2)
   else:outcome='wall_timeout'
  action('pause');time.sleep(.2);d=request('/api/state',backend=True)
  history=[];cursor=0
  while cursor<d['history_count']:
   part=request(f'/api/ui/history?from={cursor}&epoch={d["history_epoch"]}',backend=True)['rows']
   if not part:break
   history+=part;cursor+=len(part)
  with gzip.open(case_dir/'history.json.gz','wt') as f:json.dump(history,f)
  (case_dir/'final_session.json').write_text(json.dumps(request('/api/session',backend=True)))
 except Exception as e:
  fault=str(e);outcome='harness_error'
 finally:
  if process.poll() is None:
   os.killpg(process.pid,signal.SIGINT)
   try:process.wait(timeout=15)
   except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGTERM);process.wait(timeout=10)
  log.close()
  report={'case':case,'name':name,'warm_start_fixture':warm,'outcome':outcome,'error':fault,'events':events,'wall_s':time.monotonic()-started,'samples':len(rows),'max_abs_roll_deg':max([abs(math.degrees(r['state'][3])) for r in rows],default=0),'max_abs_pitch_deg':max([abs(math.degrees(r['state'][4])) for r in rows],default=0),'last':rows[-1] if rows else None,'nominal_sha256':hashlib.sha256(Path(args.nominal).read_bytes()).hexdigest(),'nominal_file':str(Path(args.nominal).resolve()),'controller_config_sha256':hashlib.sha256(Path(args.controller_profile).read_bytes()).hexdigest()}
  (case_dir/'result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('RESULT',case,outcome,fault,flush=True)
for case in selected_cases:
 changed=[str(path.relative_to(ROOT)) for path in sources if path.is_relative_to(ROOT)
          and hashlib.sha256(path.read_bytes()).hexdigest()!=manifest.get(str(path.relative_to(ROOT)))]
 if changed:raise RuntimeError('Refusing to start a new case after source changes: '+repr(changed))
 main(case)
