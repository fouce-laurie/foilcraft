"""Static and steady-underwater trim solvers mirroring V8 entry points."""
from copy import deepcopy
import numpy as np
from scipy.optimize import least_squares, brentq, minimize
from .dynamics import state_transition
from .parameters import default_parameters

def _prepare(params,ballast):
    P=deepcopy(default_parameters() if params is None else params); b=np.asarray(ballast,float).reshape(2); P['ballast']['mass_front'],P['ballast']['mass_rear']=b; P['transition']['fold_rate_f']=0.; P['transition']['fold_rate_r']=0.; P['prop']['enable']=False; P['fixed_prop']['enable']=False; return P

def _static_at(q,fold_deg,P,ballast):
    x=np.zeros(12); x[2]=q[0]; x[3:5]=q[1:3]; u=np.zeros(12); u[:2]=fold_deg
    f,d=state_transition(x,u,.02,P,ballast); return x,u,d

def level_trim(fold_deg=0.,ballast=(0.,0.),params=None):
    if np.any(np.asarray(ballast,float)<0):raise ValueError('ballast masses must be nonnegative')
    P=_prepare(params,ballast); u=np.zeros(12);u[:2]=fold_deg
    def residual(z):
        x=np.zeros(12);x[2]=float(np.asarray(z).reshape(-1)[0]);return state_transition(x,u,.02,P,ballast)[1]['tau_model_total'][2]
    lo=P['surface']['waterline_depth']-.5; hi=P['surface']['waterline_depth']+1.5
    if residual(lo)*residual(hi)>=0:raise ValueError('No horizontal displacement equilibrium in the configured waterline bracket')
    z=brentq(residual,lo,hi,xtol=1e-12); x=np.zeros(12);x[2]=z; d=state_transition(x,u,.02,P,ballast)[1]; alignment=d['center_of_gravity_b'][:2]-d['center_of_buoyancy_model_b'][:2]
    return {'passed':abs(residual(z))<1e-4 and np.max(np.abs(alignment))<1e-8,'state':x,'input':u,'depth_m':z,'roll_deg':0.,'pitch_deg':0.,'mass_kg':d['mass_kg'],'center_of_gravity_b':d['center_of_gravity_b'],'center_of_buoyancy_b':d['center_of_buoyancy_model_b'],'alignment_error_xy_m':alignment,'residual_wrench_b':d['tau_model_total']}

def surface_trim(fold_deg=0.,ballast=(0.,0.),params=None):
    if np.any(np.asarray(ballast,float)<0):raise ValueError('ballast masses must be nonnegative')
    P=_prepare(params,ballast); P['prop']['enable']=False; P['fixed_prop']['enable']=False; P['buoy']['full_submerged_neutral_enable']=False
    base=level_trim(fold_deg,ballast,P); weight=max(base['mass_kg']*P['env']['g'],1.)
    def fun(q):
        x,u,d=_static_at(q,fold_deg,P,ballast); R=np.asarray(__import__('auv14.rigid_body',fromlist=['rotation_321']).rotation_321(*x[3:6])); wrench=d['tau_model_total']; fn=R@wrench[:3]; mg=wrench[3:]-np.cross(d['center_of_gravity_b'],wrench[:3]); return np.r_[fn[2],mg[:2]]/weight
    opt=least_squares(fun,[base['depth_m'],0.,0.],bounds=([-1.,-np.deg2rad(45),-np.deg2rad(45)],[2.,np.deg2rad(45),np.deg2rad(45)]),xtol=1e-12,ftol=1e-12,gtol=1e-12,max_nfev=300)
    x,u,d=_static_at(opt.x,fold_deg,P,ballast); R=__import__('auv14.rigid_body',fromlist=['rotation_321']).rotation_321(*x[3:6]); delta=R@(d['center_of_gravity_b']-d['center_of_buoyancy_model_b']); mg=d['tau_model_total'][3:]-np.cross(d['center_of_gravity_b'],d['tau_model_total'][:3])
    return {'passed':np.linalg.norm(d['tau_model_total'],np.inf)<1e-3 and np.linalg.norm(delta[:2],np.inf)<1e-7 and 0<d['immersion']<.98,'state':x,'input':u,'depth_m':x[2],'roll_deg':np.rad2deg(x[3]),'pitch_deg':np.rad2deg(x[4]),'mass_kg':d['mass_kg'],'center_of_gravity_b':d['center_of_gravity_b'],'center_of_buoyancy_b':d['center_of_buoyancy_model_b'],'alignment_error_horizontal_n_m':delta[:2],'residual_wrench_b':d['tau_model_total'],'residual_moment_about_G_b':mg,'solver_success':bool(opt.success),'solver_message':opt.message}

def static_trim(fold_deg=0.,ballast=(0.,0.),params=None,guess=(.15,0.,0.)):
    """Zero-speed, zero-propeller static pose equilibrium (depth, roll, pitch)."""
    if np.any(np.asarray(ballast,float)<0):raise ValueError('ballast masses must be nonnegative')
    P=_prepare(params,ballast); P['test']['external_wrench_b']=[0.]*6
    u=np.zeros(12);u[:2]=fold_deg; seed=np.asarray(guess,float).reshape(3)
    baseline=np.zeros(12);baseline[2:5]=seed; weight=max(np.linalg.norm(state_transition(baseline,u,.02,P,ballast)[1]['gravity_force_b']),1.)
    scale=np.array([weight,weight*3.5,weight*3.5])
    def objective(q):
        if abs(q[0])>3 or np.any(np.abs(q[1:])>np.deg2rad(45)):return 1e3+float(q@q)
        x=np.zeros(12);x[2:5]=q; d=state_transition(x,u,.02,P,ballast)[1]
        return float(np.sum((d['tau_model_total'][[2,3,4]]/scale)**2))
    opt=minimize(objective,seed,method='Nelder-Mead',options={'xatol':1e-10,'fatol':1e-16,'maxiter':600,'maxfev':1500})
    x=np.zeros(12);x[2:5]=opt.x; d=state_transition(x,u,.02,P,ballast)[1]
    return {'passed':bool(np.linalg.norm(d['tau_model_total'],np.inf)<1e-4),'fold_deg':fold_deg,'ballast':np.asarray(ballast,float),'state':x,'input':u,'depth_m':float(x[2]),'roll_deg':float(np.rad2deg(x[3])),'pitch_deg':float(np.rad2deg(x[4])),'mass_kg':d['mass_kg'],'center_of_gravity_b':d['center_of_gravity_b'],'center_of_buoyancy_b':d['center_of_buoyancy_model_b'],'residual_wrench_b':d['tau_model_total'],'solver_success':bool(opt.success),'objective':float(opt.fun)}

def underwater_trim(depth=9.,speed=6.,ballast=(0.,0.),params=None,max_nfev=350):
    if depth<.5 or speed<=0:raise ValueError('depth>=0.5 m and speed>0 are required')
    P=_prepare(params,ballast); P['prop']['direct_thrust_enable']=True; P['prop']['enable']=True
    x=np.zeros(12);x[2]=depth;x[6]=speed;u=np.zeros(12);u[10:12]=[.04,.04]
    lower=np.array([-12.,-12.,-12.,-12.,0.,-20.]);upper=np.array([12.,12.,12.,12.,2200.,20.]); z0=np.array([-5.5,-5.5,-8.,-8.,400.,0.]);sc=np.array([1000.,100.,1000.,100.,1000.,100.])
    def residual(z,ret=False):
        Q=deepcopy(P);Q['prop']['direct_thrust_N']=z[4];Q['takeoff']['main_foil_total_incidence_deg']=z[:4].tolist();cmd=u.copy();cmd[4:6]=[np.mean(z[:2]),np.mean(z[2:4])];cmd[3]=z[5];d=state_transition(x,cmd,.02,Q,ballast)[1];return d if ret else d['tau_model_total']/sc
    opt=least_squares(residual,z0,bounds=(lower,upper),x_scale=[1,1,1,1,100,1],xtol=1e-12,ftol=1e-12,gtol=1e-12,max_nfev=max_nfev);d=residual(opt.x,True);P['takeoff']['main_foil_total_incidence_deg']=opt.x[:4].tolist();P['prop']['direct_thrust_N']=opt.x[4]
    cmd=u.copy();cmd[4:6]=[np.mean(opt.x[:2]),np.mean(opt.x[2:4])];cmd[3]=opt.x[5]
    tol=np.array([.02,.02,.02,.01,.01,.01]) if P['buoy']['full_submerged_neutral_enable'] else np.full(6,1e-4);passed=bool(np.all(abs(d['tau_model_total'])<tol));rpm=np.nan
    if passed:
        Prpm=deepcopy(P);Prpm['prop']['direct_thrust_enable']=False
        def prop_res(n):
            uc=cmd.copy();uc[2]=n;return state_transition(x,uc,.02,Prpm,ballast)[1]['propeller_thrust_N']-opt.x[4]
        if prop_res(6800)>=0:
            rpm=brentq(prop_res,0,6800,xtol=1e-8);cmd[2]=rpm;P=Prpm
        else: passed=False
    return {'passed':passed,'depth_m':depth,'speed_mps':speed,'state':x,'input':cmd,'parameters':P,'foil_deg':opt.x[:4],'thrust_N':opt.x[4],'rpm':rpm,'rudder_deg':opt.x[5],'residual_wrench_b':d['tau_model_total'],'residual_tolerance_b':tol,'acceleration':d['nu_dot'],'iterations':opt.nfev,'mass_kg':d['mass_kg'],'buoyancy_N':np.linalg.norm(d['buoyancy_force_model_b']),'weight_N':np.linalg.norm(d['gravity_force_b']),'solver_success':bool(opt.success)}
