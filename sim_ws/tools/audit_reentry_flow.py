#!/usr/bin/env python3
"""Original V14 frozen-state reentry authority; does not prove recovery."""
import argparse,json,math
from pathlib import Path
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition
from auv14.rigid_body import rotation_321
from control.control_allocation import attached_flow_limits
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('telemetry',type=Path);ap.add_argument('--time',type=float,required=True);ap.add_argument('--output',type=Path,required=True)
a=ap.parse_args();rows=[json.loads(s) for s in a.telemetry.read_text().splitlines()];r=min(rows,key=lambda r:abs(r['elapsed_s']-a.time));root=Path(__file__).resolve().parents[2]
p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'));configure(p,True)
apply_feedback(p,[r['state'][12]/2]*2,[0.,0.]);c=r['command'];u=np.array([c['fold_front_deg'],c['fold_rear_deg'],c['folding_prop_rpm'],c['rudder_deg'],0.,0.,0.,0.,0.,c['glide_rudder_deg'],.04,.04])
p['native_v14'].update(measured_fold_deg=u[:2].tolist(),measured_fold_rates_rad_s=[0.,0.],measured_fold_accelerations_rad_s2=[0.,0.])
records=[]
for speed in [4.,6.,8.]:
 x=np.array(r['state'][:12]);x[6]=speed;x[7]=0.;x[8]=speed*math.tan(x[4]);x[9:12]=0.
 R=rotation_321(*x[3:6]);u[2]=c['folding_prop_rpm']*speed/max(r['state'][6],.1);p['fixed_prop']['rpm']=u[2];cache={};samples=[]
 for front in np.linspace(-16.,24.,21):
  for rear in np.linspace(-16.,24.,21):
   p['takeoff']['main_foil_total_incidence_deg']=[front]*2+[rear]*2
   nd=state_transition(x,u,.02,p,None,False,evaluation_cache=cache)[6:]
   samples.append({'front_total_deg':front,'rear_total_deg':rear,'down_mps2':float(R[2]@nd[:3]),'pitch_radps2':float(nd[4])})
 balanced=[s for s in samples if abs(s['pitch_radps2'])<.05]
 lo,hi,d=attached_flow_limits(x,u,p)
 records.append({'speed_mps':speed,'max_balanced_down':max(balanced,key=lambda v:v['down_mps2']) if balanced else None,'balanced_count':len(balanced),'actual_flow':d,'lower':lo.tolist(),'upper':hi.tolist()})
result={'scope':__doc__,'source':str(a.telemetry),'source_elapsed_s':r['elapsed_s'],'source_state':r['state'],'records':records};a.output.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
