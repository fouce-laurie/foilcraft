#!/usr/bin/env python3
"""Offline original-V14 equilibrium/local feedback audit; not a flight test."""
import argparse,importlib.util,json,math
from itertools import product
import control.control_allocation as allocation
from pathlib import Path
from types import SimpleNamespace
from copy import deepcopy
import numpy as np
from scipy.optimize import least_squares
from scipy.linalg import expm
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition
from control.auv_control import FeedbackControl
from control.state_processing import foil_height_reference

root=Path(__file__).resolve().parents[2]
p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
configure(p,True);apply_feedback(p,[0.,0.],[0.,0.])
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--folds',default='10,20,30,40,50')
parser.add_argument('--glide',action='store_true')
parser.add_argument('--speed',type=float,default=4.)
parser.add_argument('--immersion',type=float,default=.45)
parser.add_argument('--regularizations',default='.0001')
parser.add_argument('--controller-source',type=Path)
parser.add_argument('--output',type=Path,default=root/'sim_ws/verification/20261117_online_allocation_audit/deployment_stability.json')
args=parser.parse_args()
if args.controller_source:
 spec=importlib.util.spec_from_file_location('audited_feedback',args.controller_source)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 FeedbackControl=module.FeedbackControl
original_allocate=allocation.allocate
indices=[2,3,4,5,6,7,8,9,10,11];records=[]
for fold,regularization in product(map(float,args.folds.split(',')),map(float,args.regularizations.split(','))):
 def regularized_allocate(*a,**kw):
  kw['regularization']=regularization
  return original_allocate(*a,**kw)
 allocation.allocate=regularized_allocate
 down,pitch=foil_height_reference(fold,fold,p,args.immersion)
 x=np.zeros(12);x[2]=down;x[4]=pitch if args.glide else 0.;x[6]=args.speed;x[8]=args.speed*math.tan(x[4])
 def plant(x,a):
  q=deepcopy(p);q['fixed_prop']['rpm']=0. if args.glide else a[6];q['takeoff']['main_foil_total_incidence_deg']=a[:4].tolist()
  u=np.zeros(12);u[:4]=[fold,fold,a[6],a[4]];u[8:]=[1.,a[5],.04,.04]
  return state_transition(x,u,.02,q,None,False)[indices]
 def residual(v):return plant(x,np.r_[v[1],v[1],v[2],v[2],0,0,v[0]])[[4,6,8]]
 fit=least_squares(residual,[2200.,0.,0.],bounds=([0.,-16.,-16.],[6800.,24.,24.]),diff_step=1e-4,xtol=1e-10,ftol=1e-10,gtol=1e-10)
 a=np.r_[fit.x[1],fit.x[1],fit.x[2],fit.x[2],0.,0.,fit.x[0]]
 record={'regularization':regularization,'fold_deg':fold,'down_m':down,'speed_mps':args.speed,'glide':args.glide,'trim_rpm_front_rear':fit.x.tolist(),'body_derivative':plant(x,a).tolist()}
 if max(abs(residual(fit.x)))>.01:
  record['trim_failed']=True;records.append(record);print(record,flush=True);continue
 def control(x,a):
  f=SimpleNamespace(front_fold_deg=fold,rear_fold_deg=fold,front_tank_m=.04,rear_tank_m=.04,foil_deg=a[:4].tolist(),rudder_deg=float(a[4]),glide_rudder_deg=float(a[5]),propeller_rpm=float(a[6]),fixed_propeller_rpm=0. if args.glide else float(a[6]),glide_deploy=1.)
  c=FeedbackControl(p,{'yaw_kp':.8,'yaw_kd':3.});c.limited_heading_reference=0.;c.previous_heading_reference=0.
  rpm,foils,_,d=c.compute(x,f,args.speed,down,0.,.02,args.glide,pitch if args.glide else 0.)
  return np.r_[foils,d['main_rudder_deg'],d['glide_rudder_deg'],rpm]
 Fx=np.zeros((10,10));Fa=np.zeros((10,7));Kx=np.zeros((7,10));Ka=np.zeros((7,7));base=plant(x,a);baseline=control(x,a)
 for i,j in enumerate(indices):
  v=x.copy();v[j]+=1e-5;Fx[:,i]=(plant(v,a)-base)/1e-5;Kx[:,i]=(control(v,a)-baseline)/1e-5
 for i in range(7):
  v=a.copy();v[i]+=.001;Fa[:,i]=(plant(x,v)-base)/.001;Ka[:,i]=(control(x,v)-baseline)/.001
 ext=expm(np.block([[Fx,Fa],[np.zeros((7,17))]])*.02);Ad=ext[:10,:10];Bd=ext[:10,10:]
 matrix=np.block([[Ad,Bd],[Kx,Ka]])
 eig,vec=np.linalg.eig(matrix);order=np.argsort(abs(eig))[::-1];index=order[0];v=vec[:,index]/max(abs(vec[:,index]))
 record.update(max_eigenvalue_magnitude=float(abs(eig[index])),largest_eigenvalues=[[float(z.real),float(z.imag)] for z in eig[order[:5]]],dominant_mode={k:[float(z.real),float(z.imag)] for k,z in zip(['z','phi','theta','psi','u','v','w','p','q','r','afl','afr','arl','arr','rudder','tail','rpm'],v)})
 records.append(record);print({k:record[k] for k in ['regularization','fold_deg','down_m','trim_rpm_front_rear','max_eigenvalue_magnitude','largest_eigenvalues']},flush=True)
args.output.write_text(json.dumps({'scope':'Frozen deployment trim, 20 ms sampled feedback and one command delay; excludes changing geometry and heading-memory dynamics','records':records},indent=2))
