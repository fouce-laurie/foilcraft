"""Frozen original-V14 references: trim, turn, sideslip, near-water boundary."""
from pathlib import Path
import json
import math
import numpy as np
import pytest
from auv14.providers import load_model_parameters
from auv14.drainage import configure,apply_feedback
from auv14.dynamics import state_transition

ROOT=Path(__file__).resolve().parents[2]
RECORDS=json.loads((Path(__file__).parent/'fixtures/v14_original_rhs.json').read_text())

@pytest.mark.parametrize('record',RECORDS,ids=lambda r:r['source']+'-'+str(round(r['state'][0],2)))
def test_original_v14_frozen_acceleration_and_surface_angle_mapping(record):
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    p['native_v14']['air_content_m3']=record['state'][13]
    configure(p,True);apply_feedback(p,[record['state'][12]/2]*2,[0.,0.])
    c=record['command'];p['fixed_prop']['rpm']=c['fixed_prop_rpm']
    p['takeoff']['main_foil_total_incidence_deg']=(np.asarray(c['main_flap_deg'])+4.).tolist()
    u=[c['fold_front_deg'],c['fold_rear_deg'],c['folding_prop_rpm'],c['rudder_deg'],0.,0.,0.,0.,1.,c['glide_rudder_deg'],c['piston_front_m'],c['piston_rear_m']]
    observed=state_transition(record['state'][:12],u,.02,p,None,False)
    np.testing.assert_allclose(observed[6:],record['body_acceleration'],atol=1e-9,rtol=1e-9)

@pytest.mark.parametrize('acceleration,expected',[(1.,0.),(-1.,6800.)])
def test_rpm_saturation_returns_ros_compatible_float(monkeypatch,acceleration,expected):
    from control import control_allocation as v14_allocation
    def constant_acceleration(*args,**kwargs):
        derivative=np.zeros(12);derivative[6]=acceleration
        return derivative
    monkeypatch.setattr(v14_allocation,'state_transition',constant_acceleration)
    rpm=v14_allocation.speed_rpm(np.zeros(12),np.zeros(12),{},.02,0.,minimum=0,maximum=6800)
    assert type(rpm) is float
    assert rpm==expected


def test_stalled_flaps_recover_toward_attached_branch_without_breaking_slew_limit():
    from control.control_allocation import allocate, attached_flow_limits
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True);apply_feedback(p,[.001]*2,[0.,0.])
    state=np.zeros(12);state[6]=4.;state[8]=4.*np.tan(np.deg2rad(12.))
    command=np.zeros(12);command[:2]=30.;command[10:]=.04
    p['native_v14']['attached_flow_limits_enable']=True
    actual=np.r_[np.full(4,15.),0.,0.]
    lower,upper,diagnostic=attached_flow_limits(state,command,p)
    assert all(diagnostic['attached_target_available'])
    assert np.all(upper[:4]<0.)
    p['takeoff']['main_foil_total_incidence_deg']=actual[:4].tolist()
    target,_=allocate(state,command,p,actual,np.zeros(4),.02)
    np.testing.assert_allclose(target[:4],actual[:4]-90.*.02,atol=1e-8)
    assert np.all(target>=np.r_[[-16.]*4,-20.,-20.])


def test_saturated_main_rudder_recovers_its_original_model_derivative():
    from control.control_allocation import allocate
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True)
    p['native_v14']['attached_flow_limits_enable']=True
    state=np.zeros(12);state[2]=1.;state[6]=1.5
    command=np.zeros(12);command[10:]=.04
    actual=np.r_[np.full(4,4.),-20.,0.]
    derivatives=[]
    for _ in range(7):
        target,diagnostic=allocate(state,command,p,actual,[0.,0.,0.,.1],.02,
            weights=(.05,12.,5.,100.),rate=15.,rudder_rate=60.)
        assert abs(target[4]-actual[4])<=60.*.02+1e-8
        assert -20.<=target[4]<=20.
        derivatives.append(abs(diagnostic['surface_jacobian'][3,4]))
        actual=target
    assert derivatives[0]<1e-10  # Original CY plateau, not a mocked force law.
    assert derivatives[-1]>1e-3
    assert actual[4]>-13.


@pytest.mark.parametrize('fold,speed,down',[(0.,1.5,1.),(20.,4.,-.05),(50.,10.,-.726)])
def test_measured_sideslip_does_not_create_commanded_turn_rate(fold,speed,down):
    from types import SimpleNamespace
    from control.auv_control import FeedbackControl
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True)
    if fold:apply_feedback(p,[0.,0.],[0.,0.])
    f=SimpleNamespace(front_fold_deg=fold,rear_fold_deg=fold,front_tank_m=.04,rear_tank_m=.04,
        foil_deg=[0.]*4,rudder_deg=0.,glide_rudder_deg=0.,propeller_rpm=2000.,
        fixed_propeller_rpm=0.,glide_deploy=1.)
    c=FeedbackControl(p)
    state=np.zeros(12);state[2]=down;state[6]=speed
    c.compute(state,f,speed,down,0.,.02,glide=fold==50.)
    state[7]=.25
    _,_,_,diagnostic=c.compute(state,f,speed,down,0.,.02,glide=fold==50.)
    assert diagnostic['heading_reference_rate_rad_s']==0.
    assert c.limited_heading_reference<0.  # Sideslip remains a feedback error.


@pytest.mark.parametrize('record',json.loads((Path(__file__).parent/'fixtures/v14_fold_motion_rhs.json').read_text()))
def test_original_v14_moving_fold_acceleration_matches_independent_rhs(record):
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True);apply_feedback(p,[record['state'][12]/2]*2,[0.,0.])
    c=record['command'];cfg=p['native_v14']
    cfg['air_content_m3']=record['state'][13]
    cfg['measured_fold_deg']=[c['fold_front_deg'],c['fold_rear_deg']]
    cfg['measured_fold_rates_rad_s']=record['fold_rates_rad_s']
    cfg['measured_fold_accelerations_rad_s2']=record['fold_accelerations_rad_s2']
    p['fixed_prop']['rpm']=c['fixed_prop_rpm']
    p['takeoff']['main_foil_total_incidence_deg']=(np.asarray(c['main_flap_deg'])+4.).tolist()
    u=[c['fold_front_deg'],c['fold_rear_deg'],c['folding_prop_rpm'],c['rudder_deg'],0.,0.,0.,0.,1.,c['glide_rudder_deg'],c['piston_front_m'],c['piston_rear_m']]
    observed=state_transition(record['state'][:12],u,.02,p,None,False)[6:]
    np.testing.assert_allclose(observed,record['original_body_acceleration'],atol=1e-9,rtol=1e-9)


def test_native_rudder_switch_removes_command_authority():
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True)
    x=np.zeros(12);x[2]=2.;x[6]=1.5
    command=np.zeros(12)
    p['rudder']['enable']=False
    neutral=state_transition(x,command,.02,p,None,False)
    command[3]=10.
    np.testing.assert_allclose(state_transition(x,command,.02,p,None,False),neutral,atol=1e-12)
    p['rudder']['enable']=True
    assert abs(state_transition(x,command,.02,p,None,False)[11]-neutral[11])>.001


def test_paired_mount_move_is_reversible_and_reaches_native_thrust_moment():
    from auv14.propulsion_mount import update_mount
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True)
    x=np.zeros(12);x[2]=2.;x[6]=1.5
    command=np.zeros(12);command[2]=1500.;p['fixed_prop']['rpm']=1500.
    base=list(p['geom']['prop']['offset_rear_tip_b'])
    neutral=state_transition(x,command,.02,p,None,False)
    update_mount(p,True);update_mount(p,True)
    assert abs(p['geom']['prop']['offset_rear_tip_b'][2]-base[2]-.18)<1e-12
    lowered=state_transition(x,command,.02,p,None,False)
    assert abs(lowered[10]-neutral[10])>.001
    update_mount(p,False)
    np.testing.assert_allclose(state_transition(x,command,.02,p,None,False),neutral,atol=1e-12)


def test_lateral_envelope_recovery_restores_flow_then_returns_to_mission_speed():
    from types import SimpleNamespace
    from control.auv_control import FeedbackControl
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True)
    f=SimpleNamespace(front_fold_deg=0.,rear_fold_deg=0.,front_tank_m=.04,rear_tank_m=.04,
        foil_deg=[4.]*4,rudder_deg=0.,glide_rudder_deg=0.,propeller_rpm=700.,
        fixed_propeller_rpm=700.,glide_deploy=0.)
    c=FeedbackControl(p)
    x=np.zeros(12);x[2]=1.;x[6:8]=[1.5,.25];x[11]=math.radians(3.)
    rpm,foils,rudder,d=c.compute(x,f,1.5,1.,1.,.04,prediction_lead_s=0.)
    assert d['flow_recovery_active']
    assert c.last_diagnostics['target_speed_mps']==3.5
    assert abs(d['turn_rate_reference_rad_s'])<1e-10
    assert rpm<=p['prop']['rpm_max'] and abs(rudder)<=20.
    x[6:8]=[3.5,0.];x[11]=0.
    for _ in range(26):
        _,_,_,d=c.compute(x,f,1.5,1.,0.,.04,prediction_lead_s=0.)
    assert not d['flow_recovery_active']
    assert c.last_diagnostics['target_speed_mps']==1.5


def test_low_cruise_turn_acquires_water_flow_but_zero_speed_request_is_preserved():
    from types import SimpleNamespace
    from control.auv_control import FeedbackControl
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True)
    f=SimpleNamespace(front_fold_deg=0.,rear_fold_deg=0.,front_tank_m=.04,rear_tank_m=.04,
        foil_deg=[4.]*4,rudder_deg=0.,glide_rudder_deg=0.,propeller_rpm=300.,
        fixed_propeller_rpm=300.,glide_deploy=0.)
    c=FeedbackControl(p);x=np.zeros(12);x[2]=1.;x[6]=.5
    c.compute(x,f,.5,1.,math.pi/2,.04,prediction_lead_s=0.)
    assert c.last_diagnostics['target_speed_mps']==1.2
    x[7]=.25
    c.compute(x,f,0.,1.,math.pi/2,.04,prediction_lead_s=0.)
    assert c.last_diagnostics['target_speed_mps']==0.


def test_paired_thrust_and_planes_are_allocated_with_the_same_pitch_moment():
    from auv14.propulsion_mount import update_mount
    from control.control_allocation import allocate,speed_rpm
    from control.foil_control import CascadePD
    p=load_model_parameters('auv14',str(ROOT/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True);apply_feedback(p,[0.,0.],[0.,0.]);update_mount(p,True)
    x=np.zeros(12);x[2]=-.7262354958783346;x[4]=.04005612517843345
    x[6]=9.;x[8]=10.*math.tan(.01005612517843345)
    rpm=4032.587245300692
    u=np.array([50.,50.,rpm,0.,0.,0.,0.,0.,1.,0.,.04,.04])
    actual=np.array([-3.050904035237085]*2+[.062195842366972]*2+[0.,0.])
    p['fixed_prop']['rpm']=rpm
    sequential,_=allocate(x,u,p,actual,np.zeros(4),.1,weights=(3.,12.,5.,.1))
    p['takeoff']['main_foil_total_incidence_deg']=sequential[:4].tolist()
    u[3],u[9]=sequential[4:]
    old_rpm=speed_rpm(x,u,p,.1,.5,paired=True)
    u[2]=old_rpm;p['fixed_prop']['rpm']=old_rpm
    old_acceleration=CascadePD.outputs(x,state_transition(x,u,.1,p,None,False))
    assert abs(old_acceleration[2])>.1  # RPM changed after pitch was balanced.
    u[2]=rpm;u[3]=u[9]=0.;p['fixed_prop']['rpm']=rpm
    angles,diag=allocate(x,u,p,actual,np.zeros(4),.1,weights=(3.,12.,5.,.1),
                        surge_acceleration=.5,paired_thrust=True)
    p['takeoff']['main_foil_total_incidence_deg']=angles[:4].tolist()
    u[3],u[9]=angles[4:];u[2]=diag['propeller_rpm'];p['fixed_prop']['rpm']=u[2]
    derivative=state_transition(x,u,.1,p,None,False)
    observed=CascadePD.outputs(x,derivative)
    np.testing.assert_allclose(observed,diag['achieved_acceleration'],atol=1e-9)
    assert max(abs(observed[:3]))<.001
    assert abs(derivative[6]-.5)<.001
    assert 0.<u[2]<6800.
