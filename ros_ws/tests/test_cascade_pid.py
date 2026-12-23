from types import SimpleNamespace
import numpy as np
import pytest
from control.state_processing import CurrentFeedback
from legacy_control.disturbance_pid import DisturbancePID
from auv14.rigid_body import rotation_321


def test_current_disappears_in_air_and_rejects_bad_or_old_measurements():
    c=CurrentFeedback()
    assert c.update(10.,'map_ned',[.2,-.1,0.],10.1)
    assert c.value(10.2,True,True)[1]
    assert not c.value(10.2,False,True)[1]
    assert np.array_equal(c.value(10.2,True,False)[0],np.zeros(3))
    assert not c.value(10.6,True,True)[1]
    assert not c.update(11.,'base_link',[.2,0.,0.],11.)
    assert not c.update(11.,'map_ned',[float('nan'),0.,0.],11.)
    assert not c.update(11.,'map_ned',[.2,0.,0.],10.)


@pytest.mark.parametrize('kind', ['observer', 'pd', 'pd_observer'])
def test_unknown_load_with_unstable_roll_and_command_delay(monkeypatch, kind):
    if kind == 'observer':
        import legacy_control.disturbance_pid as module
        controller_type = DisturbancePID
    else:
        import control.foil_control as module
        controller_type = module.CascadePD
    j=np.array([[.1,.1,.1,.1],[.5,-.5,.5,-.5],[.1,.1,-.1,-.1],[0.,0.,0.,0.]])
    def model(x,u,dt,p,*args,**kwargs):
        # Unstable roll mode identified in V14, with no external load supplied
        # to the controller. This is a loop test, not a hydrodynamic surrogate.
        d=np.zeros(12);d[:3]=rotation_321(*x[3:6])@x[6:9];d[3:6]=x[9:12]
        d[9]=53*x[3]-9.68*x[9]+j[1]@p['takeoff']['main_foil_total_incidence_deg']
        return d
    def allocator(x,u,p,a,desired,dt,**kwargs):
        base=DisturbancePID.outputs(x,model(x,u,dt,p))
        delta=np.linalg.pinv(j)@(desired-base)
        angles=np.clip(a[:4]+delta,np.maximum(-16.,a[:4]-90*dt),np.minimum(24.,a[:4]+90*dt))
        return np.r_[angles,0.,0.],{'achieved_acceleration':base+j@(angles-a[:4]),'solver_success':True,'propeller_rpm':4800.}
    monkeypatch.setattr(module,'state_transition',model)
    monkeypatch.setattr(module,'allocate',allocator)
    p={'native_v14':{'surface_rate_deg_s':90.},'env':{'current_n':[0.,0.,0.]},'fixed_prop':{},'takeoff':{}}
    p['native_v14']['pd_disturbance_observer'] = kind == 'pd_observer'
    c=controller_type(p);c.speed_command=lambda *args,**kwargs:4800.
    f=SimpleNamespace(foil_deg=[0.]*4,propeller_rpm=4800.,fixed_propeller_rpm=0.,rudder_deg=0.,glide_rudder_deg=0.,glide_deploy=1.,front_fold_deg=50.,rear_fold_deg=50.,front_tank_m=.04,rear_tank_m=.04)
    x=np.zeros(12);x[2]=-.72;x[6]=10.;queued=[0.]*4;peak=0.
    for i in range(1000):
        _,angles,_,diag=c.compute(x,f,10.,-.72,0.,.02,0.)
        assert max(abs(np.array(angles)-f.foil_deg))<=1.80000001
        plantp={**p,'takeoff':{'main_foil_total_incidence_deg':f.foil_deg}}
        d=model(x,None,.02,plantp);d[9]+=.4 if i>=100 else 0.
        x+=.02*d;peak=max(peak,abs(x[3]))
        f.foil_deg=queued;queued=angles
    assert peak<np.deg2rad(5.)
    if kind in ('observer', 'pd_observer'):
        assert abs(x[3])<np.deg2rad(.5)
        assert abs(c.load_estimate[1]-.4)<.05
    else:
        # PD accepts a bounded steady attitude offset under constant load.
        assert abs(x[3])<np.deg2rad(3.)
        assert diag['integral_enabled'] is False
        assert diag['disturbance_observer_enabled'] is False
    c.reset()
    if kind == 'observer':
        assert np.array_equal(c.integral,np.zeros(3))
    if kind in ('observer', 'pd_observer'):
        assert np.array_equal(c.load_estimate,np.zeros(4))
        assert c.previous_rates is None
    assert c.course_reference is None


@pytest.mark.parametrize('controller_name', ['legacy', 'pd', 'pd_observer'])
def test_surface_controller_ignores_stale_underwater_current(controller_name):
    from auv14.providers import load_model_parameters
    from pathlib import Path
    from copy import deepcopy
    root=Path(__file__).resolve().parents[2]
    p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    from auv14.drainage import configure,apply_feedback
    configure(p,True);apply_feedback(p,[0.,0.],[0.,0.])
    p['native_v14'].update(surface_rate_deg_s=90.,measured_fold_deg=[50.,50.])
    p['native_v14']['pd_disturbance_observer'] = controller_name == 'pd_observer'
    q=deepcopy(p);q['env']['current_n']=[.7,-.5,.1]
    f=SimpleNamespace(foil_deg=[-2.95,-2.95,-.05,-.05],propeller_rpm=4816.,fixed_propeller_rpm=0.,rudder_deg=0.,glide_rudder_deg=0.,glide_deploy=1.,front_fold_deg=50.,rear_fold_deg=50.,front_tank_m=.04,rear_tank_m=.04)
    x=np.zeros(12);x[2]=-.726;x[4]=.0100561;x[6]=10.;x[8]=.10056
    from control.foil_control import CascadePD
    controller_type = DisturbancePID if controller_name == 'legacy' else CascadePD
    a=controller_type(p).compute(x,f,10.,-.726,0.,.02,.0100561)
    b=controller_type(q).compute(x,f,10.,-.726,0.,.02,.0100561)
    assert np.allclose(np.r_[a[0],a[1]],np.r_[b[0],b[1]],atol=1e-10)
    assert a[3]['current_input_used'] is False



def test_flying_controller_recovers_stalled_flaps_before_resuming_turn():
    import math
    from pathlib import Path
    from auv14.providers import load_model_parameters
    from auv14.drainage import configure,apply_feedback
    from auv14.propulsion_mount import update_mount
    from control.foil_control import CascadePD
    root=Path(__file__).resolve().parents[2]
    p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True);apply_feedback(p,[0.,0.],[0.,0.]);update_mount(p,True)
    f=SimpleNamespace(foil_deg=[24.]*4,propeller_rpm=4032.,fixed_propeller_rpm=4032.,
        rudder_deg=0.,glide_rudder_deg=0.,glide_deploy=1.,front_fold_deg=50.,rear_fold_deg=50.,
        front_tank_m=.04,rear_tank_m=.04)
    x=np.zeros(12);x[2]=-.726;x[3]=math.radians(-6.);x[4]=math.radians(-4.)
    x[6]=10.;x[8]=1.5
    rpm,angles,_,diag=CascadePD(p).compute(x,f,10.,-.726,-.5,.02,.01,paired=True)
    assert all(angle<24. for angle in angles)
    assert max(abs(np.array(angles)-24.))<=1.80000001
    assert diag['turn_attitude_margin']==0.
    assert diag['coupled_speed_allocation']
    assert 0.<=rpm<=6800.


def test_original_flying_plant_with_one_sample_native_command_pipeline():
    import math
    from copy import deepcopy
    from pathlib import Path
    from auv14.providers import load_model_parameters
    from auv14.drainage import configure,apply_feedback
    from auv14.propulsion_mount import update_mount
    from auv14.dynamics import state_transition
    from control.foil_control import CascadePD
    root=Path(__file__).resolve().parents[2]
    p=load_model_parameters('auv14',str(root/'sim_ws/src/v14_native_bridge/config/v14_nominal.yaml'))
    configure(p,True);apply_feedback(p,[0.,0.],[0.,0.]);update_mount(p,True)
    p['native_v14'].update(surface_rate_deg_s=90.,synchronize_foil_feedback=True,
                           pd_prediction_lead_s=.02,pd_disturbance_observer=True)
    rpm=4032.587245300692
    f=SimpleNamespace(foil_deg=[-3.050904035237085]*2+[.062195842366972]*2,
        propeller_rpm=rpm,fixed_propeller_rpm=rpm,rudder_deg=0.,glide_rudder_deg=0.,
        glide_deploy=1.,front_fold_deg=50.,rear_fold_deg=50.,front_tank_m=.04,rear_tank_m=.04)
    x=np.zeros(12);x[2]=-.7262354958783346;x[3]=math.radians(1.)
    x[4]=.01005612517843345;x[6]=10.;x[8]=10.*math.tan(x[4])
    c=CascadePD(p);plant=deepcopy(p);queued=(rpm,np.r_[f.foil_deg,0.,0.]);peak=0.
    for i in range(250):
        target,surfaces,tail,diag=c.compute(x,f,10.,-.7262354958783346,0.,.02,.01005612517843345,paired=True)
        applied,angles=queued;queued=(target,np.r_[surfaces,diag['main_rudder_deg'],tail])
        f.foil_deg=(np.array(f.foil_deg)+np.clip(angles[:4]-f.foil_deg,-1.8,1.8)).tolist()
        f.rudder_deg=float(angles[4]);f.glide_rudder_deg=float(angles[5])
        f.propeller_rpm=f.fixed_propeller_rpm=float(applied)
        plant['takeoff']['main_foil_total_incidence_deg']=f.foil_deg
        plant['fixed_prop']['rpm']=applied
        u=np.array([50.,50.,applied,f.rudder_deg,0.,0.,0.,0.,1.,f.glide_rudder_deg,.04,.04])
        for _ in range(4):
            h=.005;k1=state_transition(x,u,.02,plant,None,False)
            k2=state_transition(x+h*k1/2,u,.02,plant,None,False)
            k3=state_transition(x+h*k2/2,u,.02,plant,None,False)
            k4=state_transition(x+h*k3,u,.02,plant,None,False)
            x+=h*(k1+2*k2+2*k3+k4)/6
        peak=max(peak,abs(x[3]))
    assert peak<math.radians(5.)
    assert abs(x[3])<math.radians(.5)
    assert abs(x[4]-.01005612517843345)<math.radians(1.)
    assert abs(x[6]-10.)<.1
