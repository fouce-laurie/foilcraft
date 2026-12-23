"""Local root search retains original global-bound solution on real V14 states."""
from copy import deepcopy
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition
from control.control_allocation import speed_rpm


def test_local_bracket_matches_original_global_root_and_keeps_parameters():
    root=Path(__file__).resolve().parents[2]
    p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True);apply_feedback(p,[.109,.109],[0.,0.])
    p['native_v14'].update(measured_fold_deg=[0.,0.],air_content_m3=0.)
    for speed in (.1,1.,1.5,3.):
        x=np.zeros(12);x[2]=1.;x[6]=speed
        command=np.zeros(12);command[2]=700.;command[10:]=.04
        for acceleration in (-.6,0.,.6):
            q=deepcopy(p);cache={}
            def residual(rpm):
                u=command.copy();u[2]=rpm;q['fixed_prop']['rpm']=rpm
                return state_transition(x,u,.02,q,None,False,evaluation_cache=cache)[6]-acceleration
            flo,fhi=residual(0),residual(6800)
            expected=0. if flo>=0 else 6800. if fhi<=0 else brentq(residual,0,6800,xtol=.1)
            before=deepcopy(p)
            actual=speed_rpm(x,command,p,.02,acceleration,paired=True)
            assert abs(actual-expected)<.12
            assert p['fixed_prop']['rpm']==before['fixed_prop']['rpm']
            assert p['takeoff']==before['takeoff']


def test_original_v14_reverse_thrust_can_track_a_braking_request():
    root=Path(__file__).resolve().parents[2]
    p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True);apply_feedback(p,[.109128324]*2,[0.,0.])
    p['native_v14'].update(measured_fold_deg=[0.,0.],air_content_m3=0.)
    p['takeoff']['main_foil_total_incidence_deg']=[-14.]*4
    x=np.zeros(12);x[2]=1.;x[6]=1.5
    command=np.zeros(12);command[2]=700.;command[10:]=.04
    rpm=speed_rpm(x,command,p,.04,-.6,minimum=p['prop']['rpm_min'],paired=True)
    assert p['prop']['rpm_min']<=rpm<0.
    command[2]=rpm;p['fixed_prop']['rpm']=rpm
    assert abs(state_transition(x,command,.04,p,None,False)[6]+.6)<1e-4
