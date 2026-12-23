"""Gas estimate checked against independent integration of the original RHS."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition
from auv14.vent_air import VentAirEstimate


def setup():
    root=Path(__file__).resolve().parents[2]
    p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True)
    f=SimpleNamespace(front_fold_deg=0.,rear_fold_deg=0.,propeller_rpm=0.,
        fixed_propeller_rpm=0.,rudder_deg=0.,glide_deploy=0.,glide_rudder_deg=0.,
        front_tank_m=.04,rear_tank_m=.04,foil_deg=[4.]*4)
    return p,f


def test_vented_air_tracks_measured_water_changes_and_clock_reset():
    p,f=setup();c=VentAirEstimate();x=np.zeros(12);x[2]=-1.
    apply_feedback(p,[.05,.05],[0.,0.])
    first=c.update(p,x,f,1.)
    apply_feedback(p,[.04,.04],[0.,0.])
    assert abs(c.update(p,x,f,1.04)-first-.02)<1e-12
    assert c.update(p,x,f,.5)==c.air
    assert abs(c.air-c.void)<1e-12


def test_submerged_air_prediction_matches_original_frozen_pose_gas_dynamics():
    p,f=setup();c=VentAirEstimate();x=np.zeros(12);x[2]=1.;x[6]=1.5
    apply_feedback(p,[.025,.025],[0.,0.])
    air=c.update(p,x,f,0.)
    assert air>c.void  # Compressed gas cannot be reset to atmospheric volume.
    plant=deepcopy(p);y=np.array([.05,air]);u=np.zeros(12);u[10:]=.04
    def rhs(value):
        apply_feedback(plant,[value[0]/2]*2,[0.,0.])
        plant['native_v14']['air_content_m3']=value[1]
        _,diag=state_transition(x,u,.005,plant,None,True)
        return np.asarray(diag['water_air_derivative'])
    for tick in range(1,51):
        for _ in range(8):
            h=.005;k1=rhs(y);k2=rhs(y+h*k1/2);k3=rhs(y+h*k2/2);k4=rhs(y+h*k3)
            y+=h*(k1+2*k2+2*k3+k4)/6
        apply_feedback(p,[y[0]/2]*2,[0.,0.])
        estimated=c.update(p,x,f,tick*.04)
    assert abs(estimated-y[1])<5e-4
    assert abs(estimated-y[1])<abs(c.void-y[1])*.1
