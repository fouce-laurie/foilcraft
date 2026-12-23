#!/usr/bin/env python3
"""TEST ONLY: recorded plant seed, real ROS sensing/control and S5 handshake.

Authority is bootstrapped to issue the real S5 request. This diagnostic cannot
validate natural takeoff or full mission acceptance. An optional AUV task checks
closed-loop navigation after returning to S2.
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import tarfile
import time
import urllib.request

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('case',type=Path,nargs='?')
ap.add_argument('--time',type=float)
ap.add_argument('--session',type=Path,help='Complete recorded plant session, including actual pod position')
ap.add_argument('--backend-port',type=int,default=8170)
ap.add_argument('--web-port',type=int,default=8795)
ap.add_argument('--ros-domain',type=int,default=227)
ap.add_argument('--controller-profile',type=Path)
ap.add_argument('--nominal',type=Path,help='Controller mathematical model profile')
ap.add_argument('--auv-after-reentry-distance',type=float,default=0.,help='Require a real AUV waypoint task after returning to S2')
ap.add_argument('--duration',type=float,default=300.)
ap.add_argument('--max-depth',type=float,default=2.)
ap.add_argument('--output',type=Path,required=True)
a=ap.parse_args();root=Path(__file__).resolve().parents[2];out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
model_version=int(os.environ.get('FOIL_MODEL_VERSION','15'))
if a.controller_profile is None:
 a.controller_profile=root/'sim_ws/src/v14_native_bridge/config'/('native_v15.yaml' if model_version==15 else 'native_ros.yaml')
a.controller_profile=a.controller_profile.resolve()
if a.nominal is None:
 a.nominal=root/('ros_ws/src/auv14_model/data/v15_nominal.json' if model_version==15 else
                 'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml')
a.nominal=a.nominal.resolve()
if a.session is None and (a.case is None or a.time is None):ap.error('Supply --session or a case directory and --time')
if not math.isfinite(a.auv_after_reentry_distance) or a.auv_after_reentry_distance<0.:ap.error('AUV continuation distance must be finite and nonnegative')
paths=[*sorted((root/'ros_ws/src').rglob('*.py')),*sorted((root/'sim_ws/tools').glob('*.py')),root/'sim_ws/src/v14_native_bridge/config/native_ros.yaml']
paths += [*sorted((root/'ros_ws/src/vehicle_interfaces/msg').glob('*.msg')),
          *sorted((root/'sim_ws/src/v14_native_bridge').rglob('*.py')),a.controller_profile,
          root/'sim_ws/native/auv_model_v14/stonefish_v14/server.py',
          root/'sim_ws/native/auv_model_v14/stonefish_v14/matlab/v14_worker.m']
if model_version==15:
 paths += [*sorted((root/'sim_ws/src/v14_native_bridge/plant_v15').glob('*.*')),
           *sorted((root/'ros_ws/src/auv14_model/native').glob('v15_*')),
           *sorted((root/'ros_ws/src/auv14_model/data').glob('v15_*'))]
(out/'source_manifest.json').write_text(json.dumps({str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},indent=2))
with tarfile.open(out/'source_snapshot.tar.gz','w:gz') as archive:
 for p in paths:archive.add(p,arcname=str(p.relative_to(root)))
(out/'arguments.json').write_text(json.dumps(vars(a),default=str,indent=2))
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def request(path,payload=None,web=False):
 req=urllib.request.Request(f'http://127.0.0.1:{a.web_port if web else a.backend_port}'+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
 with opener.open(req,timeout=8) as response:return json.load(response)
def action(name,**kw):return request('/api/action',dict(action=name,**kw))
env=dict(os.environ,ROS_DOMAIN_ID=str(a.ros_domain),ROS_LOCALHOST_ONLY='1',FOILCRAFT_ROOT=str(root),PYTHONNOUSERSITE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',FOILCRAFT_ALLOCATION_TRACE=str(out/'allocation_trace.jsonl'))
log=(out/'stack.log').open('w');backend_log=(out/'backend.log').open('w');process=None
backend_env=dict(env,V14_ROS_BRIDGE='1',V14_WEB_PORT=str(a.web_port))
backend=subprocess.Popen(['bash',str(root/'sim_ws/tools/run_native.sh'),'--no-viewer','--no-browser','--port',str(a.backend_port)],env=backend_env,cwd=root,stdout=backend_log,stderr=subprocess.STDOUT,start_new_session=True)
rows=[];outcome='not_evaluated';error=None
try:
 deadline=time.monotonic()+60
 while True:
  try:
   packet=request('/api/state')
   if 'state' in packet:break
  except (ValueError,OSError):pass
  if time.monotonic()>deadline:raise RuntimeError('S5 fixture backend startup timeout')
  time.sleep(.2)
 if request('/api/identity').get('model_version',14)!=model_version:
  raise RuntimeError('Plant model revision did not match the requested test revision')
 if a.session is not None:
  loader=gzip.open if a.session.suffix=='.gz' else open
  with loader(a.session,'rt') as stream:session=json.load(stream)
  seed=dict(state=session['state'],command=session['command'])
 else:
  records=[json.loads(line) for line in (a.case/'telemetry.jsonl').read_text().splitlines()]
  seed=min(records,key=lambda r:abs(r['time']-a.time))
  session=json.loads((a.case/'initial_session.json').read_text())
 session.pop('schema',None);session.pop('history',None)
 session.update(state=seed['state'],initial=seed['state'],command=seed['command'],time=0.,dt=.02)
 session['parameters']['transition'].update(fold_trajectory_enable=False,fold_rate_f=0.,fold_rate_r=0.,fold_accel_f=0.,fold_accel_r=0.)
 session['initial_transition']=copy.deepcopy(session['parameters']['transition'])
 action('owner',owner='manual')
 revision=request('/api/state')['revision'];action('restore',**session)
 deadline=time.monotonic()+20
 while request('/api/state')['revision']<=revision:
  if time.monotonic()>deadline:raise RuntimeError('Fixture restore timeout')
  time.sleep(.05)
 (out/'initial_session.json').write_text(json.dumps(request('/api/session')))
 # Start navigation and authority only after the seed is installed. No default
 # backend pose may initialize the navigation filter or recovery memory.
 process=subprocess.Popen(['ros2','launch',str(root/'sim_ws/tools/controller_check.launch.py'),'external_backend:=true','backend_port:='+str(a.backend_port),'web_port:='+str(a.web_port),'reentry_fixture:=true','controller_profile:='+str(a.controller_profile),'model_overrides_file:='+str(a.nominal)],env=env,cwd=root,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 deadline=time.monotonic()+30
 while True:
  try:request('/api/state',web=True);break
  except (OSError,ValueError):
   if time.monotonic()>deadline:raise RuntimeError('ROS fixture web startup timeout')
   time.sleep(.1)
 def startup_step():
  previous=request('/api/state');action('step',count=1)
  ready_until=time.monotonic()+10
  while request('/api/state')['revision']<=previous['revision']:
   if time.monotonic()>ready_until:raise RuntimeError('Sensor startup step timeout')
   time.sleep(.02)
  time.sleep(.25)
  return request('/api/state',web=True),request('/api/state')
 for _ in range(8):
  ros,plant=startup_step();position=ros.get('position') or {}
  if ((ros.get('quality') or {}).get('valid') and
      abs(position.get('down_m',float('inf'))-plant['state'][2])<.02 and
      abs(position.get('north_m',float('inf'))-plant['state'][0])<.5):break
 else:raise RuntimeError('Restored navigation did not initialize from the S4 seed')
 pub=subprocess.run(['ros2','topic','pub','--times','3','--keep-alive','2',
                     '/test/start_recorded_reentry','std_msgs/msg/Empty','{}'],
                    env=env,capture_output=True,text=True,timeout=15)
 (out/'intent_publication.json').write_text(json.dumps(dict(returncode=pub.returncode,stdout=pub.stdout,stderr=pub.stderr),indent=2))
 if pub.returncode:raise RuntimeError('Could not publish reentry intent')
 # An asymmetric turning seed is not an open-loop trim. Advance only one
 # physical sample at a time while DDS initializes, then take over before
 # starting continuous integration. Wall-clock discovery must not evolve an
 # uncontrolled plant for seconds under its last turning command.
 startup_deadline=time.monotonic()+30.
 checks=[]
 while time.monotonic()<startup_deadline:
  ros,plant=startup_step()
  checks.append(dict(time=plant['time'],mode=ros.get('mode'),status=ros.get('control_status'),
                     bridge=plant.get('bridge')))
  if ((ros.get('control_status') or '').startswith('S5 recovery ')
      and plant.get('bridge',{}).get('command_fresh')):break
 else:
  (out/'startup_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
  raise RuntimeError('ROS S5 controller did not become ready before takeover')
 (out/'takeover.json').write_text(json.dumps(dict(plant=plant,ros=ros),ensure_ascii=False,indent=2))
 action('owner',owner='ros');action('run');start=request('/api/state')['time'];deadline=time.monotonic()+a.duration*10+30;last_print=-10;s2_since=None;auv_registered=False;auv_completed_since=None
 with (out/'telemetry.jsonl').open('w') as stream:
  while time.monotonic()<deadline:
   packet=request('/api/state');ros=request('/api/state',web=True)
   row={k:packet.get(k) for k in ('time','state','command','error','bridge','running','prop_pair_mount')}
   row['ros']={k:ros.get(k) for k in ('quality','position','mode','mission','feedback','guidance','control_status','controller_telemetry','ballast_control_status')}
   rows.append(row);stream.write(json.dumps(row)+'\n');stream.flush()
   mode=(ros.get('mode') or {}).get('state')
   if packet['time']-last_print>=5:
    print(json.dumps(dict(time_s=packet['time'],mode=mode,z=packet['state'][2],u=packet['state'][6],status=ros.get('control_status'))),flush=True);last_print=packet['time']
   if packet.get('error'):outcome='model_error';error=packet['error'];break
   if mode=='S6':outcome='ros_emergency';break
   if packet['state'][2]>a.max_depth:outcome='reentry_depth_guard';break
   if max(abs(v) for v in packet['state'][3:5])>.3490658504:outcome='attitude_guard';break
   if mode=='S2':
    if s2_since is None:s2_since=packet['time']
    if a.auv_after_reentry_distance>0.:
     if not auv_registered:
      x=packet['state'];distance=a.auv_after_reentry_distance
      mission={'mission_id':'after_reentry_tracking','waypoints':[{'north_m':x[0]+distance*math.cos(x[5]),'east_m':x[1]+distance*math.sin(x[5]),'down_m':1.,'acceptance_radius_m':2.,'required_mode':'AUV'}]}
      response=request('/api/mission',mission,web=True)
      (out/'auv_after_reentry_mission.json').write_text(json.dumps({'mission':mission,'registration':response},indent=2));auv_registered=True
     if (ros.get('mission') or {}).get('phase')=='T6':
      if auv_completed_since is None:auv_completed_since=packet['time']
      if packet['time']-auv_completed_since>=5.:outcome='reentered_auv_waypoint_finished';break
    elif packet['time']-s2_since>=10.:outcome='s2_held_10s';break
   else:s2_since=None
   if packet['time']-start>=a.duration:outcome='duration_reached';break
   time.sleep(.15)
  else:outcome='wall_timeout'
 action('pause');time.sleep(.15);packet=request('/api/state')
 history=[];cursor=0
 while cursor<packet['history_count']:
  part=request(f'/api/ui/history?from={cursor}&epoch={packet["history_epoch"]}')['rows']
  if not part:break
  history+=part;cursor+=len(part)
 with gzip.open(out/'history.json.gz','wt') as stream:json.dump(history,stream)
 (out/'final_session.json').write_text(json.dumps(request('/api/session')))
except Exception as exc:outcome='harness_error';error=str(exc)
finally:
 for running in (process,backend):
  if running is not None and running.poll() is None:
   os.killpg(running.pid,signal.SIGINT)
   try:running.wait(timeout=15)
   except subprocess.TimeoutExpired:os.killpg(running.pid,signal.SIGTERM);running.wait(timeout=10)
 log.close();backend_log.close()
 result=dict(scope=__doc__,outcome=outcome,error=error,source_case=str(a.case),source_time_s=a.time,samples=len(rows),last=rows[-1] if rows else None,max_depth_m=max((r['state'][2] for r in rows),default=None))
 (out/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(outcome,error,flush=True)
