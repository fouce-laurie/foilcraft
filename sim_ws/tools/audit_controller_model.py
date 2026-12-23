#!/usr/bin/env python3
"""Frozen-state model and control-effectiveness audit, not an alternative plant."""
from pathlib import Path
import copy,json,os,subprocess,tempfile,math,sys
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition
PROFILE=Path(sys.argv[sys.argv.index('--nominal')+1]) if '--nominal' in sys.argv else None
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'sim_ws/native/auv_model_v14/stonefish_v14';OUT=ROOT/'sim_ws/verification/20261115_controller_checks'
if '--output' in sys.argv:
 OUT=Path(sys.argv[sys.argv.index('--output')+1]).resolve().parent
OUT.mkdir(parents=True,exist_ok=True)
ipc=Path(tempfile.mkdtemp(prefix='controller-audit-',dir=D/'results'))
proc=subprocess.Popen([str(D/'octave.sh'),'--eval',f"addpath('{D}/matlab');v14_worker()"],cwd=D.parent,env=dict(os.environ,V14_IPC_DIR=str(ipc),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=(OUT/'model_audit_worker.log').open('w'),text=True)
def receive():
 for line in proc.stdout:
  if line.startswith('@V14@'):
   p=json.loads(line[5:])
   if p.get('error'):raise RuntimeError(p['error'])
   return p
 raise RuntimeError('worker exited')
def rpc(action,**kw):
 p=ipc/'request.tmp';p.write_text(json.dumps(dict(action=action,id=1,**kw)));p.replace(ipc/'request.json');return receive()
def nominal(x,c,vol,pump):
 p=load_model_parameters('auv14','' if '--defaults' in sys.argv else str(PROFILE or ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'));p['ballast']['use_tank_wrench']=True;p['buoy']['full_submerged_neutral_enable']=False;p['rudder']['enable']=True;configure(p,True);apply_feedback(p,[vol/2]*2,pump)
 if p.get('native_v14',{}).get('enable',False) and len(x)>13:
  # Frozen-state mathematics verification only. The live controller does not
  # subscribe to plant air state or simulator truth.
  p['native_v14']['air_content_m3']=float(x[13])
 p['prop']['direct_thrust_enable']=False;p['fixed_prop']['direct_thrust_enable']=False;p['fixed_prop']['rpm']=c['fixed_prop_rpm']
 total=np.array(c['main_flap_deg'])+4.;p['takeoff']['main_foil_total_incidence_deg']=total.tolist()
 u=[c['fold_front_deg'],c['fold_rear_deg'],c['folding_prop_rpm'],c['rudder_deg'],np.mean(total[:2]),np.mean(total[2:]),0.,0.,c.get('glide_deploy',0.),c['glide_rudder_deg'],c['piston_front_m'],c['piston_rear_m']]
 return state_transition(np.array(x[:12]),u,.02,p,(0.,0.),False)[6:]
try:
 receive();foil='--foil' in sys.argv;case_dir=Path(sys.argv[sys.argv.index('--case-dir')+1]) if '--case-dir' in sys.argv else OUT/('04_disturbed_foil_straight' if foil else '02_baseline_auv_waypoints');template=json.loads((case_dir/'initial_session.json').read_text());records=[]
 traces=[json.loads(l) for l in (case_dir/'telemetry.jsonl').read_text().splitlines()]
 for t in (list(map(float,sys.argv[sys.argv.index('--times')+1].split(','))) if '--times' in sys.argv else (6.,12.,18.)):
  row=copy.deepcopy(min(traces,key=lambda r:abs(r['time']-t)));row['command']['glide_deploy']=1. if foil else 0.;s=copy.deepcopy(template);s.pop('schema',None);s.pop('history',None);s.update(state=row['state'],command=row['command'],time=row['time']);packet=rpc('restore',**s)
  original=np.array(packet['diagnostics']['body_acceleration']);approx=nominal(row['state'],row['command'],row['state'][12],packet['diagnostics']['flood']['pump_flows_m3_s'])
  jac_actual=[];jac_nominal=[]
  for i in range(6):
   c=copy.deepcopy(row['command']);step=.5
   if i<4:c['main_flap_deg'][i]+=step
   elif i==4:c['rudder_deg']+=step
   else:c['glide_rudder_deg']+=step
   probe=rpc('command',command=c);jac_actual.append(((np.array(probe['diagnostics']['body_acceleration'])-original)/step).tolist());jac_nominal.append(((nominal(row['state'],c,row['state'][12],packet['diagnostics']['flood']['pump_flows_m3_s'])-approx)/step).tolist())
  records.append({'time':row['time'],'state':row['state'],'command':row['command'],'original_body_acceleration':original.tolist(),'controller_model_body_acceleration':approx.tolist(),'difference':(approx-original).tolist(),'original_surface_jacobian_per_degree':np.array(jac_actual).T.tolist(),'controller_model_surface_jacobian_per_degree':np.array(jac_nominal).T.tolist()})
 report={'description':'Same frozen state and physical actuator input, original V14 versus controller nominal model; no numerical integration','nominal':'unoverridden auv14 defaults' if '--defaults' in sys.argv else str(PROFILE or ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'),'columns':['front_port_flap','front_starboard_flap','rear_port_flap','rear_starboard_flap','main_rudder','glide_rudder'],'records':records}
 output=Path(sys.argv[sys.argv.index('--output')+1]) if '--output' in sys.argv else OUT/(('foil_' if foil else '')+('defaults_model_audit.json' if '--defaults' in sys.argv else 'structured_model_audit.json' if PROFILE else 'model_audit.json'))
 output.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
finally:
 proc.terminate();proc.wait(timeout=10)
