#!/usr/bin/env python3
"""Original Octave versus onboard native RHS with moving fold mechanisms."""
import copy,json,os,subprocess,tempfile
from pathlib import Path
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition
ROOT=Path(__file__).resolve().parents[2];DEPLOY=ROOT/'sim_ws/native/auv_model_v14/stonefish_v14'
OUT=ROOT/'sim_ws/verification/20261117_fold_motion';OUT.mkdir(parents=True,exist_ok=True)
ipc=Path(tempfile.mkdtemp(prefix='fold-motion-audit-',dir='/tmp'))
log=(OUT/'worker.log').open('w')
proc=subprocess.Popen([str(DEPLOY/'octave.sh'),'--eval',f"addpath('{DEPLOY}/matlab');v14_worker()"],cwd=DEPLOY.parent,env=dict(os.environ,V14_IPC_DIR=str(ipc),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=log,text=True)
def receive():
 for line in proc.stdout:
  if line.startswith('@V14@'):
   packet=json.loads(line[5:])
   if packet.get('error'):raise RuntimeError(packet['error'])
   return packet
 raise RuntimeError('Original worker exited')
def rpc(action,**values):
 tmp=ipc/'request.tmp';tmp.write_text(json.dumps(dict(action=action,id=1,**values)));tmp.replace(ipc/'request.json');return receive()
def model(s,with_acceleration):
 p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
 configure(p,True);apply_feedback(p,[s['state'][12]/2]*2,[0.,0.]);c=s['command'];tr=s['parameters']['transition'];cfg=p['native_v14']
 cfg['air_content_m3']=s['state'][13];cfg['measured_fold_deg']=[c['fold_front_deg'],c['fold_rear_deg']]
 cfg['measured_fold_rates_rad_s']=[tr['fold_rate_f'],tr['fold_rate_r']]
 if with_acceleration:cfg['measured_fold_accelerations_rad_s2']=[tr['fold_accel_f'],tr['fold_accel_r']]
 p['fixed_prop']['rpm']=c['fixed_prop_rpm'];p['takeoff']['main_foil_total_incidence_deg']=(np.asarray(c['main_flap_deg'])+4).tolist()
 u=[c['fold_front_deg'],c['fold_rear_deg'],c['folding_prop_rpm'],c['rudder_deg'],0,0,0,0,1,c['glide_rudder_deg'],c['piston_front_m'],c['piston_rear_m']]
 return state_transition(s['state'][:12],u,.02,p,None,False)[6:]
try:
 receive();template=json.loads((ROOT/'sim_ws/verification/20261117_course_feedforward/01_baseline_takeoff/initial_session.json').read_text());template.pop('schema',None);template.pop('history',None);capacity=template['parameters']['flood']['capacity_m3'];records=[]
 for fold,rate,accel in [(20.,.05,4.),(20.,.05,-4.),(35.,.05,4.),(35.,.05,-4.),(50.,0.,0.)]:
  s=copy.deepcopy(template);s.update(state=[0.,0.,-.08,.005,.015,.1,4.,.05,0.,.01,.02,.03,0.,capacity],time=50.,dt=.02)
  s['command'].update(fold_front_deg=fold,fold_rear_deg=fold,folding_prop_rpm=2200.,fixed_prop_rpm=2200.,main_flap_deg=[-8.,-7.,-4.,-3.])
  tr=s['parameters']['transition'];tr.update(fold_trajectory_enable=False,fold_rate_f=rate,fold_rate_r=rate,fold_accel_f=accel,fold_accel_r=accel);s['initial_transition']=copy.deepcopy(tr)
  original=np.asarray(rpc('restore',**s)['diagnostics']['body_acceleration']);before=model(s,False);after=model(s,True)
  record={'fold_deg':fold,'fold_rates_rad_s':[rate,rate],'fold_accelerations_rad_s2':[accel,accel],'state':s['state'],'command':s['command'],'original_body_acceleration':original.tolist(),'without_acceleration_difference':(before-original).tolist(),'with_acceleration_difference':(after-original).tolist()};records.append(record)
  print(json.dumps({'fold':fold,'rate':rate,'accel':accel,'before_max_error':max(abs(before-original)),'after_max_error':max(abs(after-original))}),flush=True)
 (OUT/'fold_motion_audit.json').write_text(json.dumps({'scope':'Frozen dynamic mechanism inputs, independent original Octave RHS versus onboard native RHS; not a closed-loop test','records':records},indent=2))
 (ROOT/'ros_ws/tests/fixtures/v14_fold_motion_rhs.json').write_text(json.dumps(records,indent=2))
finally:
 proc.terminate()
 try:proc.wait(timeout=10)
 except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
 log.close()
