#!/usr/bin/env python3
"""Offline original-V14 force probes at recorded S5 states; no trajectory claim."""
import argparse,json,math
from pathlib import Path
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition
from auv14.rigid_body import rotation_321

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('case',type=Path)
parser.add_argument('--time',type=float,default=125.)
args=parser.parse_args();root=Path(__file__).resolve().parents[2]
rows=[json.loads(s) for s in (args.case/'allocation_trace.jsonl').read_text().splitlines()]
r=min((r for r in rows if r['mode']=='S5'),key=lambda r:abs(r['ros_time_s']-args.time))
p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
configure(p,True);apply_feedback(p,r['water_m3'],[0.,0.])
p['native_v14'].update(air_content_m3=(r['air_estimate_m3'] if r['air_estimate_m3'] is not None else max(sum(p['drainage']['capacity_m3'])-sum(r['water_m3']),0.)),measured_fold_deg=r['fold_deg'],
    measured_fold_rates_rad_s=r['fold_rates_rad_s'],measured_fold_accelerations_rad_s2=r['fold_accelerations_rad_s2'])
p['fixed_prop']['rpm']=r['feedback_fixed_propeller_rpm']
x0=np.array(r['measured_state']);u=np.zeros(12)
u[:4]=[*r['fold_deg'],r['feedback_propeller_rpm'],r['actual_surfaces'][4]]
u[8:]=[1.,r['actual_surfaces'][5],.04,.04]
records=[]
for speed in (8.,6.,4.,2.):
 x=x0.copy();x[6]=speed;x[8]=speed*math.tan(x[4]);x[9:12]=0.
 u[2]=r['feedback_propeller_rpm']*speed/max(x0[6],.1)
 R=rotation_321(*x[3:6]);samples=[];cache={}
 for front in np.linspace(-16.,24.,21):
  for rear in np.linspace(-16.,24.,21):
   p['takeoff']['main_foil_total_incidence_deg']=[front,front,rear,rear]
   c=u.copy();c[4:6]=[front,rear]
   nd=state_transition(x,c,.02,p,None,False,evaluation_cache=cache)[6:12]
   samples.append({'front_total_deg':front,'rear_total_deg':rear,'down_acceleration_mps2':float(R[2]@nd[:3]),'pitch_acceleration_rad_s2':float(nd[4])})
 candidates=[s for s in samples if abs(s['pitch_acceleration_rad_s2'])<.05]
 record={'speed_mps':speed,'pitch_balance_tolerance_rad_s2':.05,'balanced_grid_points':len(candidates),
         'maximum_down_balanced':max(candidates,key=lambda s:s['down_acceleration_mps2']) if candidates else None,
         'maximum_down_unrestricted':max(samples,key=lambda s:s['down_acceleration_mps2'])}
 records.append(record);print(json.dumps(record))
report={'scope':'Frozen-state original RHS grid at recorded pitch/height/water; RPM scaled with speed, no simulated reentry or closed-loop proof',
        'source_time_s':r['ros_time_s'],'source_state':x0.tolist(),'source_actual_surfaces_deg':r['actual_surfaces'],'records':records}
(args.case/'reentry_authority_audit.json').write_text(json.dumps(report,indent=2))
