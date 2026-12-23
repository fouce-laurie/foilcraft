"""A normal cancellation must stop through measured gates before S1."""
from types import SimpleNamespace
import math
import numpy as np
import pytest
from mission.main_mode import MainMode
from mission.mission_manager import MissionManager
from control.recovery_control import NativeStandby
from control.motion_controller import MotionController
from ground_station_web.server import GroundStation
from vehicle_interfaces.msg import ActuatorCommand


class Publisher:
    def __init__(self):self.messages=[]
    def publish(self,message):self.messages.append(message)


def test_auv_standby_waits_for_matching_feedback_and_cannot_restart_old_intent():
    clock=[1.]
    m=MainMode(clock=lambda:clock[0]);m.set_readiness(True);m.set_intent('m','AUV')
    request=m.set_intent('m','STANDBY')
    assert request[1:3]==('S2','S1') and not m.navigation_enabled
    assert m.state=='S2' and m.pending_to=='S1'
    assert not m.finish('old',True,'stale')
    assert m.set_intent('new','FOIL') is None
    assert m.pending_id==request[0]
    assert m.finish(request[0],True,'stopped feedback')
    assert m.state=='S1' and m.desired_mode=='' and not m.navigation_enabled
    m.set_intent('m','STANDBY');m.set_readiness(True)
    assert m.state=='S1'
    m.set_intent('new','AUV')
    assert m.state=='S2'


@pytest.mark.parametrize('from_flight',[False,True])
def test_takeoff_or_flight_cancel_has_new_standby_authority_without_failure_latch(from_flight):
    m=MainMode();m.set_readiness(True);m.set_intent('m','AUV')
    takeoff=m.set_intent('m','FOIL')
    if from_flight:m.finish(takeoff[0],True,'flight feedback')
    stop=m.set_intent('m','STANDBY')
    assert stop[1:3]==('S5','S1') and not m.controlled_exit
    assert not m.finish(takeoff[0],True,'delayed takeoff report')
    assert m.finish(stop[0],True,'stopped feedback') and m.state=='S1'


def test_standby_timeout_uses_exit_budget_and_emergency_revokes_result():
    clock=[1.];m=MainMode(clock=lambda:clock[0]);m.set_readiness(True);m.set_intent('m','AUV')
    stop=m.set_intent('m','STANDBY')
    clock[0]=62.;assert not m.expire(60.,300.)
    clock[0]=302.;assert m.expire(60.,300.) and m.state=='S6'
    assert not m.finish(stop[0],True,'late stop')


def test_standby_decelerates_before_landing_without_retracting_control_surfaces():
    c=NativeStandby();x=np.zeros(12);x[2]=-.7;x[6]=10.
    p=c.update('stop',x,[50.,50.],0.)
    for i in range(1,50):
        following=c.update('stop',x,[50.,50.],i*.1)
        assert 0.<=p['speed_mps']-following['speed_mps']<=.01+1e-10
        assert following['fold_deg']==50. and following['glide']
        p=following
    assert p['speed_mps']<9.6 and p['down_m']==x[2] and p['pitch_rad']==0.


def test_standby_folding_waits_for_actual_landing_and_quiet_attitude():
    c=NativeStandby();x=np.zeros(12);x[2]=-.7;x[6]=1.5
    assert c.update('s',x,[50.,50.],0.)['phase']=='landing'
    x[2]=0.;x[3]=math.radians(9.)
    assert c.update('s',x,[50.,50.],.1)['fold_deg']==50.
    x[3]=0.;p=c.update('s',x,[50.,50.],.2)
    assert p['phase']=='folding' and 49.<p['fold_deg']<50.
    previous=p['fold_deg'];x[8]=.2
    assert c.update('s',x,[previous,previous],.3)['fold_deg']==previous


def test_early_takeoff_abort_stops_without_unfolding_or_reaccelerating():
    c=NativeStandby();x=np.zeros(12);x[2]=1.;x[6]=1.
    for i in range(120):p=c.update('s',x,[0.,0.],i*.1)
    assert p['phase']=='stopping' and p['speed_mps']==0.
    assert p['force_zero_thrust'] and p['fold_deg']==0.


def test_cancel_completed_loiter_publishes_standby_and_no_hold_target():
    intent=Publisher();target=Publisher()
    node=SimpleNamespace(task=SimpleNamespace(mission_id='m'),mode=SimpleNamespace(state='S2',navigation_enabled=True),
        phase='T6',standby_requested=True,finish_reason='任务已取消',hold_pose=object(),
        intent_pub=intent,target_pub=target,publish_status=lambda:None)
    MissionManager.tick(node)
    assert intent.messages[-1].target_mode=='STANDBY' and not target.messages
    web=SimpleNamespace(state=lambda:{'mission':{'mission_id':'m','phase':'T6'}},cancel_pub=Publisher())
    assert GroundStation.cancel_mission(web,'m')['ok']
    assert web.cancel_pub.messages[-1].data=='m'


def stop_fixture():
    plan=dict(phase='stopping',speed_mps=0.,down_m=0.,glide=False,fold_deg=0.,force_zero_thrust=True,settled=True)
    f=SimpleNamespace(front_fold_deg=0.,rear_fold_deg=0.,propeller_rpm=0.,fixed_propeller_rpm=0.,
        foil_deg=[0.]*4,rudder_deg=0.,glide_rudder_deg=0.,prop_pair_lowered=False)
    controller=SimpleNamespace(reset=lambda:None,last_diagnostics={},
        compute=lambda *a,**k:(100.,[3.]*4,0.,dict(main_rudder_deg=3.,glide_rudder_deg=3.)))
    node=SimpleNamespace(stop_ballast=lambda:None,transition_yaw_reference=0.,feedback=f,
        native_standby=SimpleNamespace(update=lambda *a:plan),controller=controller,
        request=SimpleNamespace(transition_id='stop'),reentry_prediction_lead=.08,
        transition_gate_since=None,transition_result_pub=Publisher(),completed=set(),
        mcu_a_command_pub=Publisher(),status_pub=Publisher())
    x=np.zeros(12);x[6]=.2
    return node,x


@pytest.mark.parametrize('fault',['rpm','fold','surface','pod','velocity'])
def test_standby_never_confirms_time_only_when_any_stop_feedback_is_missing(fault):
    node,x=stop_fixture()
    if fault=='rpm':node.feedback.fixed_propeller_rpm=100.
    if fault=='fold':node.feedback.front_fold_deg=5.
    if fault=='surface':node.feedback.foil_deg=[3.]*4
    if fault=='pod':node.feedback.prop_pair_lowered=True
    if fault=='velocity':x[6]=.5
    for t in [1.,2.,4.]:MotionController.control_standby(node,x,t,.02,ActuatorCommand())
    assert not node.transition_result_pub.messages


def test_standby_requires_two_seconds_of_confirmed_neutral_feedback():
    node,x=stop_fixture()
    MotionController.control_standby(node,x,1.,.02,ActuatorCommand())
    MotionController.control_standby(node,x,2.9,.02,ActuatorCommand())
    assert not node.transition_result_pub.messages
    MotionController.control_standby(node,x,3.,.02,ActuatorCommand())
    result=node.transition_result_pub.messages[-1]
    assert result.succeeded and result.transition_id=='stop'
    cmd=node.mcu_a_command_pub.messages[-1]
    assert cmd.propeller_rpm==cmd.fixed_propeller_rpm==0.
    assert list(cmd.foil_deg)==[0.]*4 and not cmd.prop_pair_lowered


@pytest.mark.parametrize('phase,complete,expected', [
    ('T4',True,'STANDBY'), ('T2',True,'AUV'), ('T4',False,'AUV')])
def test_only_finishing_in_foil_requests_standby(phase,complete,expected):
    header=SimpleNamespace(frame_id='map_ned',stamp=SimpleNamespace(sec=1,nanosec=0))
    pose=SimpleNamespace(header=header,pose=SimpleNamespace(position=SimpleNamespace(x=0.,y=0.,z=0.)))
    task=SimpleNamespace(route_start=(0.,0.,0.),reached=lambda *_:True,complete=complete,
                         current=SimpleNamespace(required_mode='AUV'),mission_id='m')
    node=SimpleNamespace(task=task,phase=phase,standby_requested=False,
        quality=SimpleNamespace(header=header,valid=True),
        get_clock=lambda:SimpleNamespace(now=lambda:SimpleNamespace(nanoseconds=10**9)),
        get_parameter=lambda _:SimpleNamespace(value=.5),active_mode=lambda:'FOIL' if phase=='T4' else 'AUV',
        tick=lambda:None)
    MissionManager.on_pose(node,pose)
    assert node.phase==('T6' if complete else 'T5')
    assert MissionManager.desired_mode(node)==expected
    if expected=='STANDBY':
        node.mode=SimpleNamespace(state='S4')
        node.intent_pub=Publisher()
        node.target_pub=Publisher()
        node.publish_status=lambda:None
        MissionManager.tick(node)
        assert node.intent_pub.messages[-1].target_mode=='STANDBY'
        assert not node.target_pub.messages


@pytest.mark.parametrize('fault',['rpm','surface','water','cg','speed','pod'])
def test_foil_completion_requires_recovery_and_stop_feedback_together(fault):
    node,x=stop_fixture()
    node.request.to_state='S1'
    node.mode=SimpleNamespace(state='S5')
    node.auv_handoff_depth=1.
    node.drainage_enabled=True
    node.controller.parameters={'native_v14':{'enable':True}}
    node.ballast_valid=lambda:True
    node.native_reentry=SimpleNamespace(minimum_water=.99)
    node.ballast=SimpleNamespace(water_volume_m3=[1.],capacity_m3=[1.])
    x[2]=.23
    def check(t,cg=.2):
        MotionController.check_transition(node,x,t,cg_depth=cg)
    check(0.)
    if fault=='rpm':node.feedback.fixed_propeller_rpm=100.
    if fault=='surface':node.feedback.rudder_deg=2.
    if fault=='water':node.ballast.water_volume_m3=[.8]
    if fault=='speed':x[7]=.3
    if fault=='pod':node.feedback.prop_pair_lowered=True
    check(2.,0. if fault=='cg' else .2)
    assert not node.transition_result_pub.messages
    node.feedback=stop_fixture()[0].feedback
    node.ballast.water_volume_m3=[1.]
    x[7]=0.
    check(3.)
    check(4.9)
    assert not node.transition_result_pub.messages
    check(5.)
    assert node.transition_result_pub.messages[-1].succeeded
