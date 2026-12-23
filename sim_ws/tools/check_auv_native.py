#!/usr/bin/env python3
"""OFFLINE AUV diagnostic: original generated 14-state V14 RHS + RK4.

No ROS, navigation, mode authority or fold transition is validated. Forces are
computed by the original C++ library, never a substitute hydrodynamic model.
"""
import argparse,copy,json,math,hashlib
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition
from control.feedback_control import FeedbackControl
from control.foil_height import foil_height_reference,foil_depths
from navigation.los_guidance import calculate_los

P=argparse.ArgumentParser(description=__doc__);P.add_argument('--current',type=float,nargs=3,default=[0.,.2,0.]);P.add_argument('--duration',type=float,default=35.);P.add_argument('--impulse',action='store_true');P.add_argument('--output',type=Path,required=True);P.add_argument('--delay',type=int,default=1);args=P.parse_args()
R=Path(__file__).resolve().parents[2];out=args.output;out.mkdir(parents=True,exist_ok=False)
p=load_model_parameters('auv14',str(R/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'));configure(p,True);apply_feedback(p,[0.,0.],[0.,0.]);p['rudder']['enable']=True;p['native_v14'].update(surface_rate_deg_s=90.,measured_fold_deg=[50.,50.],measured_fold_rates_rad_s=[0.,0.],measured_fold_accelerations_rad_s2=[0.,0.])
plant=copy.deepcopy(p);plant['env']['current_n']=args.current;plant['fixed_prop']['rpm']=0.
seed=json.loads((R/'sim_ws/verification/20261119_current_robustness/zero_control/06_disturbed_foil_waypoints/initial_session.json').read_text())
x=np.zeros(14);x[2]=1.;x[12]=.21825664889621121;cmd=copy.deepcopy(seed['command']);cmd.update(fold_front_deg=0.,fold_rear_deg=0.,folding_prop_rpm=0.,fixed_prop_rpm=0.,main_flap_deg=[0.]*4);p['native_v14']['measured_fold_deg']=[0.,0.];plant['native_v14']['measured_fold_deg']=[0.,0.];dt=.02;substep=min(.005,float(seed['parameters']['model']['maximum_rk4_step']))
control=FeedbackControl(p);control.parameters['native_v14'].update(dvl_current_valid=True,foil_feedback_mode='model_inverse');control.parameters['env']['current_n']=args.current;control.parameters['native_v14']['surface_rate_deg_s']=90.
down,pitch=1.,0.;queue=[copy.deepcopy(cmd) for _ in range(args.delay)];idx=0;points=[[25.,0.,1.],[45.,10.,1.]];start=[0.,0.,1.];history=[];outcome='duration_reached';impulsed=False
sources=[R/'ros_ws/src/control/control/feedback_control.py', R/'ros_ws/src/navigation/navigation/los_guidance.py']+[Path(__file__).resolve()];(out/'source_manifest.json').write_text(json.dumps({str(f.relative_to(R)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sources},indent=2))
(out/'arguments.json').write_text(json.dumps(vars(args),default=str,indent=2))
for f in sources:(out/f.name).write_bytes(f.read_bytes())
def rhs(y):
 apply_feedback(plant,[max(0.,y[12])/2]*2,[0.,0.]);plant['native_v14']['air_content_m3']=max(0.,y[13]);plant['takeoff']['main_foil_total_incidence_deg']=(np.array(cmd['main_flap_deg'])+4).tolist()
 plant['fixed_prop']['rpm']=cmd['fixed_prop_rpm']
 u=np.array([0.,0.,cmd['folding_prop_rpm'],cmd['rudder_deg'],0.,0.,0.,0.,1.,cmd['glide_rudder_deg'],.04,.04])
 d,a=state_transition(y[:12],u,dt,plant,None,True)
 return np.r_[d,a['water_air_derivative']]
with (out/'telemetry.jsonl').open('w') as stream:
 for i in range(round(args.duration/dt)):
  t=i*dt
  if args.impulse and not impulsed and t>=12.:
   x[6:12]+=np.r_[0.,.25,.15,np.deg2rad([2.,2.,3.])];impulsed=True
  apply_feedback(control.parameters,[x[12]/2]*2,[0.,0.])
  guidance=calculate_los(start,points[idx],x[:3],28.,1.5,1.,8.,x[5],True,points[idx+1] if idx+1<len(points) else None)
  if guidance['arrived']:
   if idx==1:outcome='waypoints_finished';break
   start=points[idx];idx+=1
   guidance=calculate_los(start,points[idx],x[:3],28.,1.5,1.,8.,x[5],True,None)
  f=SimpleNamespace(front_fold_deg=0.,rear_fold_deg=0.,fixed_propeller_rpm=cmd['fixed_prop_rpm'],rudder_deg=cmd['rudder_deg'],glide_deploy=0.,glide_rudder_deg=0.,foil_deg=(np.array(cmd['main_flap_deg'])+4).tolist(),propeller_rpm=cmd['folding_prop_rpm'],front_tank_m=.04,rear_tank_m=.04)
  rpm,a,rudder,diag=control.compute(x[:12],f,1.5,down,guidance['course'],dt,glide=False,pitch_reference_rad=pitch)
  target=copy.deepcopy(cmd);target.update(folding_prop_rpm=rpm,fixed_prop_rpm=rpm,main_flap_deg=(np.array(a)-4).tolist(),rudder_deg=rudder,glide_rudder_deg=0.)
  queue.append(target);requested=queue.pop(0)
  for key in ('main_flap_deg','rudder_deg','glide_rudder_deg'):
   v=np.asarray(cmd[key]);nextval=v+np.clip(np.asarray(requested[key])-v,-90.*dt,90.*dt);requested[key]=nextval.tolist() if nextval.ndim else float(nextval)
  cmd=requested
  for _ in range(round(dt/substep)):
   h=substep;k1=rhs(x);k2=rhs(x+h*k1/2);k3=rhs(x+h*k2/2);k4=rhs(x+h*k3);x+=h*(k1+2*k2+2*k3+k4)/6;x[12:14]=np.maximum(x[12:14],0.)
  row={'time':t+dt,'state':x.tolist(),'command':cmd,'cross_track_m':guidance['cross_track'],'controller':'model_inverse'};stream.write(json.dumps(row)+'\n');history.append(row)
  if max(abs(x[3:5]))>np.deg2rad(25.) or not -2.5<x[2]<8.:outcome='diagnostic_guard';break
  if i%250==0:print(json.dumps({'time':round(t+dt,2),'depth':round(x[2],3),'roll_deg':round(math.degrees(x[3]),2),'pitch_deg':round(math.degrees(x[4]),2),'speed':round(x[6],2)}),flush=True)
r={'scope':'offline AUV original C++ RHS/RK4, no ROS or natural transitions','outcome':outcome,'time_s':history[-1]['time'],'max_cross_track_m':max(abs(v['cross_track_m']) for v in history),'max_roll_deg':max(abs(math.degrees(v['state'][3])) for v in history),'max_pitch_deg':max(abs(math.degrees(v['state'][4])) for v in history),'depth_range_m':[min(v['state'][2] for v in history),max(v['state'][2] for v in history)],'speed_range_mps':[min(v['state'][6] for v in history),max(v['state'][6] for v in history)],'terminal_foil_depths_m':list(foil_depths(x,50.,50.,p)),'last_state':x.tolist()};(out/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
