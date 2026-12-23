#!/usr/bin/env python3
"""Replay sampled feedback against original Octave plant without ROS transport.

Recorded truth is an offline fixture only. This cannot validate navigation,
mission acceptance, transition IDs, timeout handling, or full vehicle operation.
"""
import argparse,copy,json,os,subprocess,tempfile,hashlib
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from control.auv_control import FeedbackControl
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'ros_ws/tests'))
from legacy_control.reentry_schedule import ControlledReentry
from control.recovery_control import NativeReentry
from control.state_processing import foil_height_reference,foil_depths

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('case',type=Path)
parser.add_argument('--start-time',type=float,required=True)
parser.add_argument('--duration',type=float,default=25.)
parser.add_argument('--delay-steps',type=int,default=1)
parser.add_argument('--mode',choices=['foil','reentry'],default='foil')
parser.add_argument('--reentry-speed',type=float,default=6.)
parser.add_argument('--prediction-lead',type=float)
parser.add_argument('--reentry-pitch-deg',type=float,default=0.)
parser.add_argument('--attitude-first',action='store_true')
parser.add_argument('--attitude-priority',action='store_true')
parser.add_argument('--paired-thrust',action='store_true')
parser.add_argument('--scheduled-pitch',action='store_true')
parser.add_argument('--phased-reentry',action='store_true')
parser.add_argument('--native-reentry',action='store_true')
parser.add_argument('--wet-pitch-hold',action='store_true')
parser.add_argument('--wet-fold',action='store_true')
parser.add_argument('--wet-pitch-deg',type=float)
parser.add_argument('--attached-flow-limit',action='store_true')
parser.add_argument('--wet-speed',type=float,default=4.)
parser.add_argument('--minimum-water-fraction',type=float,default=0.)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
root=Path(__file__).resolve().parents[2];deploy=root/'sim_ws/native/auv_model_v14/stonefish_v14'
(args.output/'arguments.json').write_text(json.dumps(vars(args),default=str,indent=2))
sources=[root/'ros_ws/src/control/control'/name for name in ('auv_control.py','recovery_control.py')]+[root/'ros_ws/tests/legacy_control/reentry_schedule.py']+[Path(__file__).resolve()]
snapshot=args.output/'source';snapshot.mkdir(exist_ok=True)
for source in sources:(snapshot/source.name).write_bytes(source.read_bytes())
(args.output/'source_manifest.json').write_text(json.dumps({str(path.relative_to(root)):hashlib.sha256(path.read_bytes()).hexdigest() for path in sources},indent=2))
rows=[json.loads(s) for s in (args.case/'telemetry.jsonl').read_text().splitlines()]
r=min(rows,key=lambda r:abs(r['time']-args.start_time))
s=json.loads((args.case/'initial_session.json').read_text());s.pop('schema',None);s.pop('history',None)
s.update(state=r['state'],command=r['command'],time=r['time'],dt=.02)
s['parameters']['transition'].update(fold_trajectory_enable=False,fold_rate_f=0.,fold_rate_r=0.,fold_accel_f=0.,fold_accel_r=0.)
s['initial_transition']=copy.deepcopy(s['parameters']['transition'])
ipc=Path(tempfile.mkdtemp(prefix='feedback-replay-',dir='/tmp'));log=(args.output/'worker.log').open('w')
proc=subprocess.Popen([str(deploy/'octave.sh'),'--eval',f"addpath('{deploy}/matlab');v14_worker()"],cwd=deploy.parent,env=dict(os.environ,V14_IPC_DIR=str(ipc),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=log,text=True)
def receive():
 for line in proc.stdout:
  if line.startswith('@V14@'):
   packet=json.loads(line[5:])
   if packet.get('error'):raise RuntimeError(packet['error'])
   return packet
 raise RuntimeError('Original worker exited')
def rpc(action,**values):
 tmp=ipc/'request.tmp';tmp.write_text(json.dumps(dict(action=action,id=1,**values)));tmp.replace(ipc/'request.json');return receive()
p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'));configure(p,True)
if args.prediction_lead is not None:p['native_v14']['prediction_lead_s']=args.prediction_lead
p['native_v14']['attached_flow_limits_enable']=args.attached_flow_limit
control=FeedbackControl(p,{'yaw_kp':.8,'yaw_kd':3.})
reentry=ControlledReentry(args.reentry_speed,args.reentry_pitch_deg,wet_fold_enable=args.wet_fold,wet_speed_mps=args.wet_speed,minimum_water_fraction=args.minimum_water_fraction)
if args.native_reentry:reentry=NativeReentry(args.reentry_speed,args.minimum_water_fraction)
course=r['state'][5];queue=[copy.deepcopy(r['command']) for _ in range(max(args.delay_steps,0))];records=[];outcome='duration_reached';attitude_since=None;descent_allowed=not args.attitude_first
try:
 receive();packet=rpc('restore',**s);start=packet['time']
 with (args.output/'telemetry.jsonl').open('w') as stream:
  for i in range(round(args.duration/.02)):
   x=np.asarray(packet['state'][:12]);c=packet['command'];d=packet['diagnostics'];cfg=control.parameters['native_v14']
   apply_feedback(control.parameters,[packet['state'][12]/2]*2,d['flood']['pump_flows_m3_s'])
   motion=d.get('fold_motion_next',[*np.deg2rad([c['fold_front_deg'],c['fold_rear_deg']]),0.,0.,0.,0.]);cfg.update(measured_fold_deg=[c['fold_front_deg'],c['fold_rear_deg']],measured_fold_rates_rad_s=motion[2:4],measured_fold_accelerations_rad_s2=motion[4:6])
   f=SimpleNamespace(front_fold_deg=c['fold_front_deg'],rear_fold_deg=c['fold_rear_deg'],front_tank_m=c['piston_front_m'],rear_tank_m=c['piston_rear_m'],foil_deg=(np.array(c['main_flap_deg'])+4).tolist(),rudder_deg=c['rudder_deg'],glide_rudder_deg=c['glide_rudder_deg'],propeller_rpm=c['folding_prop_rpm'],fixed_propeller_rpm=c['fixed_prop_rpm'],glide_deploy=packet['visual']['glide_mount']['exposed_fraction'])
   glide=True;down,pitch=foil_height_reference(f.front_fold_deg,f.rear_fold_deg,control.parameters,.2);speed=10.
   if args.mode=='reentry':
    down,pitch=1.,0.;deployed=max(f.front_fold_deg,f.rear_fold_deg)>10.
    speed=(args.reentry_speed if x[2]<.2 else 4.) if deployed and x[2]<.85 else 1.5
    glide=min(f.front_fold_deg,f.rear_fold_deg)>45. and x[2]<.2
    if glide:
     pitch=float(np.deg2rad(args.reentry_pitch_deg))
     wet=bool(min(foil_depths(x,f.front_fold_deg,f.rear_fold_deg,control.parameters))>.15)
     settled=wet and abs(x[4]-pitch)<np.deg2rad(2.) and max(abs(x[9:12]))<.1
     if settled:
      if attitude_since is None:attitude_since=packet['time']
      if packet['time']-attitude_since>=1.:descent_allowed=True
     else:attitude_since=None
     if not descent_allowed:down=float(x[2])

   plan=None
   if args.mode=='reentry' and (args.phased_reentry or args.native_reentry):
    plan=reentry.update('offline-fixture',x,[f.front_fold_deg,f.rear_fold_deg],foil_depths(x,f.front_fold_deg,f.rear_fold_deg,control.parameters),packet['time'],1.,water_fraction=packet['state'][12]/s['parameters']['flood']['capacity_m3'])
    speed,down,pitch,glide=plan['speed_mps'],plan['down_m'],plan['pitch_rad'],plan['glide']
   if args.wet_pitch_deg is not None and plan is not None and plan['phase'].startswith('wet'):pitch=float(np.deg2rad(args.wet_pitch_deg))
   if args.scheduled_pitch and args.mode=='reentry' and glide:
    pitch=-np.deg2rad(np.clip(12.*(x[2]+.2),0.,6.))*(1.-2./3.*packet['state'][12]/s['parameters']['flood']['capacity_m3'])
    if plan is not None and plan['phase']!='flying_attitude':down=min(down,float(x[2])+.7)
   native_options={key:plan[key] for key in ('depth_via_pitch','attitude_priority','paired_thrust','pitch_reference_rate_rad_s')} if args.native_reentry else dict(depth_via_pitch=not (args.wet_pitch_hold and plan is not None and plan['phase'].startswith('wet')),attitude_priority=args.attitude_priority,paired_thrust=True if args.paired_thrust else None)
   rpm,foils,_,diag=control.compute(x,f,speed,down,course,.02,glide,pitch,**native_options)
   target=copy.deepcopy(c);target.update(folding_prop_rpm=rpm,fixed_prop_rpm=0. if glide else rpm,main_flap_deg=(np.array(foils)-4).tolist(),rudder_deg=diag['main_rudder_deg'],glide_rudder_deg=diag['glide_rudder_deg'],pump_front=0.,pump_rear=0.,pump_front_enable=0.,pump_rear_enable=0.)
   if args.paired_thrust or args.native_reentry:target['fixed_prop_rpm']=rpm
   if args.mode=='reentry':
    fold=max(f.front_fold_deg,f.rear_fold_deg) if x[6]>=2.2 or x[2]<.85 else 0.
    if plan is not None:fold=plan['fold_deg']
    target.update(fold_front_deg=fold,fold_rear_deg=fold)
   queue.append(target);applied=queue.pop(0)
   packet=rpc('advance',command=applied,count=1)
   record={'time':packet['time'],'elapsed_s':packet['time']-start,'state':packet['state'],'command':packet['command'],'glide':bool(glide),'descent_allowed':bool(descent_allowed),'phase':plan['phase'] if plan else None,'flood':packet['diagnostics']['flood'],'desired_acceleration':diag['desired_acceleration'].tolist(),'achieved_acceleration':diag['achieved_acceleration'].tolist()}
   records.append(record);stream.write(json.dumps(record)+'\n')
   if max(abs(np.rad2deg(packet['state'][3:5])))>25:outcome='attitude_guard';break
   if args.mode=='reentry' and packet['state'][2]>.85 and max(packet['command'][k] for k in ('fold_front_deg','fold_rear_deg'))<1 and abs(packet['state'][6])<2.2:outcome='reentry_fixture_reached';break
 result={'scope':__doc__,'mode':args.mode,'delay_steps':args.delay_steps,'prediction_lead_s':p['native_v14'].get('prediction_lead_s'),'attitude_first':args.attitude_first,'phased_reentry':args.phased_reentry,'wet_pitch_hold':args.wet_pitch_hold,'wet_fold':args.wet_fold,'wet_pitch_deg':args.wet_pitch_deg,'attached_flow_limit':args.attached_flow_limit,'wet_speed':args.wet_speed,'minimum_water_fraction':args.minimum_water_fraction,'reentry_pitch_deg':args.reentry_pitch_deg,'source_case':str(args.case),'source_time_s':r['time'],'outcome':outcome,'duration_s':records[-1]['elapsed_s'],'max_roll_pitch_deg':np.rad2deg(np.max(abs(np.array([r['state'][3:5] for r in records])),axis=0)).tolist(),'last':records[-1]}
 (args.output/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k not in ('scope','last')},indent=2));print('Last z,theta,u:',[result['last']['state'][k] for k in [2,4,6]])
finally:
 proc.terminate()
 try:proc.wait(timeout=10)
 except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
 log.close()
