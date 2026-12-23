"""Ballast-coupled RK4 simulation step matching `auv_transition_step`."""
from copy import deepcopy
import numpy as np
from .dynamics import state_transition
from .rigid_body import ballast_flow

def transition_step(state, ballast, command, dt, params=None, maximum_step=None):
    P=deepcopy(default_parameters() if params is None else params); b=np.asarray(ballast,float).reshape(2).copy(); x=np.asarray(state,float).reshape(12).copy(); u=np.asarray(command,float).reshape(12)
    for side in ('front','rear'):
        tank=P['vbs'][side]; cap=P['env']['rho']*np.pi*tank['radius']**2*tank['stroke_max']
        P['ballast']['capacity_'+side]=cap
    caps=np.array([P['ballast']['capacity_front'],P['ballast']['capacity_rear']]); b=np.clip(b,0,caps)
    rates=np.array([P['ballast']['drain_rate_front'],P['ballast']['drain_rate_rear'],P['ballast']['fill_rate_front'],P['ballast']['fill_rate_rear']])
    controls=np.array([P['ballast']['drain_command_front'],P['ballast']['drain_command_rear'],P['ballast']['fill_command_front'],P['ballast']['fill_command_rear']])
    hmax=maximum_step or P['model'].get('maximum_rk4_step',.005); count=max(1,int(np.ceil(dt/hmax-1e-12))); h=dt/count; flowmean=np.zeros(4)
    def rhs(xx,bb):
        d,diag=state_transition(xx,u,h,P,bb); db,bn,flow=ballast_flow(bb,controls,caps,rates); return d,db,flow,diag
    for _ in range(count):
        z,bb=x,b; k1,b1,f1,_=rhs(z,bb); k2,b2,f2,_=rhs(z+h*k1/2,bb+h*b1/2); k3,b3,f3,_=rhs(z+h*k2/2,bb+h*b2/2); k4,b4,f4,_=rhs(z+h*k3,bb+h*b3)
        x=z+h*(k1+2*k2+2*k3+k4)/6; b=np.clip(bb+h*(b1+2*b2+2*b3+b4)/6,0,caps); flowmean+=(f1+2*f2+2*f3+f4)/(6*count)
    deriv,diag=state_transition(x,u,h,P,b); diag.update(ballast_mass_next=b.copy(),ballast_mass_dot=(b-np.asarray(ballast,float).reshape(2))/dt,ballast_flow=flowmean)
    return x,b,(x-np.asarray(state,float).reshape(12))/dt,deriv,diag

from .parameters import default_parameters
