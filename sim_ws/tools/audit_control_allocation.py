#!/usr/bin/env python3
"""Offline force/allocation audit on recorded original-V14 truth, never online control."""
from pathlib import Path
import argparse, json, math, gzip
import numpy as np
from scipy.optimize import lsq_linear
from auv14.providers import load_model_parameters
from auv14.drainage import configure, apply_feedback
from auv14.dynamics import state_transition
from auv14.rigid_body import rotation_321, euler_rate_matrix
from control.control_allocation import limits
from control.state_processing import foil_height_reference

root=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('case',type=Path)
parser.add_argument('--times',default='14,17,20,23,26,29')
args=parser.parse_args()
rows=[json.loads(line) for line in (args.case/'telemetry.jsonl').read_text().splitlines()]
history=json.load(gzip.open(args.case/'history.json.gz','rt'))
records=[]
for time in map(float,args.times.split(',')):
 row=min(rows,key=lambda r:abs(r['time']-time));x=np.asarray(row['state'][:12]);cmd=row['command']
 p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
 configure(p,True)
 old=min(history,key=lambda h:abs(h['time']-row['time']))
 apply_feedback(p,[row['state'][12]/2]*2,old['pump_flows_m3_s'])
 p['native_v14']['air_content_m3']=row['state'][13]
 p['fixed_prop']['rpm']=cmd['fixed_prop_rpm']
 u=np.zeros(12);u[:4]=[cmd['fold_front_deg'],cmd['fold_rear_deg'],cmd['folding_prop_rpm'],cmd['rudder_deg']]
 u[8:]=[cmd['glide_deploy'],cmd['glide_rudder_deg'],cmd['piston_front_m'],cmd['piston_rear_m']]
 a=np.r_[np.asarray(cmd['main_flap_deg'])+4,cmd['rudder_deg'],cmd['glide_rudder_deg']]
 R=rotation_321(*x[3:6]);E=euler_rate_matrix(*x[3:5]);erate=E@x[9:12]
 eps=1e-6;Edot=(euler_rate_matrix(x[3]+eps*erate[0],x[4]+eps*erate[1])-euler_rate_matrix(x[3]-eps*erate[0],x[4]-eps*erate[1]))/(2*eps)
 cache={}
 def outputs(angles):
  p['takeoff']['main_foil_total_incidence_deg']=angles[:4].tolist()
  c=u.copy();c[3],c[9]=angles[4:]
  nd=state_transition(x,c,.02,p,None,False,evaluation_cache=cache)[6:12]
  return np.r_[R[2]@(nd[:3]+np.cross(x[9:12],x[6:9])),E@nd[3:]+Edot@x[9:12]]
 lower,upper=limits();base=outputs(a);J=np.zeros((4,6))
 for i in range(6):
  delta=.25 if a[i]<upper[i]-.25 else -.25
  probe=a.copy();probe[i]+=delta;J[:,i]=(outputs(probe)-base)/delta
 target_down,target_pitch=foil_height_reference(u[0],u[1],p,.2)
 course=(row['ros'].get('guidance') or {}).get('course_rad',x[5])
 heading=course-math.atan2(x[7],max(abs(x[6]),.1));error=math.atan2(math.sin(x[5]-heading),math.cos(x[5]-heading))
 turn_rate=float(np.clip(-.6*error,-math.radians(6),math.radians(6)))
 bank=float(np.clip(math.atan2(max(x[6],0.)*turn_rate,9.81),-math.radians(6),math.radians(6)))
 desired=np.array([np.clip(.4*(target_down-x[2])-2.8*(R[2]@x[6:9]),-1.5,1.5),6*(bank-x[3])-4*erate[0],-(x[4]-target_pitch)-2.5*erate[1],np.clip(1.5*(turn_rate-erate[2]),-.3,.3)])
 alternatives={}
 for name,weights in [('coupled',[3,12,5,.1]),('without_yaw',[3,12,5,0])]:
  w=np.sqrt(weights);matrix=np.vstack([w[:,None]*J,.01*np.eye(6)])
  rhs=np.r_[w*(desired-base),np.zeros(6)]
  fit=lsq_linear(matrix,rhs,bounds=(lower-a-1e-10,upper-a+1e-10),tol=1e-8)
  alternative=np.clip(a+fit.x,lower,upper)
  alternatives[name]={'angles_deg':alternative.tolist(),'acceleration':outputs(alternative).tolist(),'linear_prediction':(base+J@(alternative-a)).tolist()}
 record={'time_s':row['time'],'body_state':x.tolist(),'course_rad':course,'heading_error_rad':error,'bank_reference_rad':bank,'angles_deg':a.tolist(),'actual_acceleration':base.tolist(),'desired_acceleration':desired.tolist(),'surface_jacobian':J.tolist(),'singular_values':np.linalg.svd(J,compute_uv=False).tolist(),'rudder_column_norms':np.linalg.norm(J[:,4:],axis=0).tolist(),'roll_yaw_column_cosine':float(J[1]@J[3]/max(np.linalg.norm(J[1])*np.linalg.norm(J[3]),1e-16)),'alternatives':alternatives}
 records.append(record)
 print(json.dumps({'t':round(row['time'],2),'angles':np.round(a[:4],1).tolist(),'actual':np.round(base,3).tolist(),'desired':np.round(desired,3).tolist(),'sv':np.round(record['singular_values'],6).tolist(),'rudders':record['rudder_column_norms'],'roll_yaw_cos':round(record['roll_yaw_column_cosine'],5)}))
(args.case/'allocation_audit.json').write_text(json.dumps({'scope':'offline recorded truth audit, not controller telemetry','records':records},indent=2))
