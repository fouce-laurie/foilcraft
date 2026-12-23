"""Navigation/timer ordering must not create commands from an old sample."""
from types import SimpleNamespace

from control.motion_controller import MotionController


class DispatchFixture:
    on_odometry=MotionController.on_odometry
    watchdog_tick=MotionController.watchdog_tick
    def __init__(self):
        self.enabled=True;self.emergency=False;self.mode=SimpleNamespace(state='S3')
        self.mode_received=10.;self.command_timeout=3.;self.time=10.
        self.odom=SimpleNamespace(header=SimpleNamespace(frame_id='map_ned'),child_frame_id='base_link',sample=0)
        self.quality=SimpleNamespace(valid=True)
        self.feedback=SimpleNamespace(valid=True)
        self.fresh_inputs=True;self.calls=[]
    def get_clock(self):
        return SimpleNamespace(now=lambda:SimpleNamespace(nanoseconds=int(self.time*1e9)))
    def fresh(self,message,frame):return message is not None and self.fresh_inputs
    def tick(self):self.calls.append((self.time,self.odom.sample,self.emergency,self.fresh_inputs))


def test_timer_before_navigation_does_not_dispatch_old_state():
    f=DispatchFixture()
    for sample in range(1,4):
        f.time+=.02
        f.watchdog_tick()
        assert len(f.calls)==sample-1
        f.on_odometry(SimpleNamespace(header=SimpleNamespace(frame_id='map_ned'),child_frame_id='base_link',sample=sample))
        f.watchdog_tick()
    assert [c[1] for c in f.calls]==[1,2,3]


def test_watchdog_still_dispatches_input_loss_and_emergency_without_navigation():
    f=DispatchFixture();f.fresh_inputs=False;f.watchdog_tick()
    assert f.calls[-1][3] is False
    f.fresh_inputs=True;f.emergency=True;f.watchdog_tick()
    assert f.calls[-1][2] is True
    f.emergency=False;f.feedback.valid=False;f.watchdog_tick()
    assert len(f.calls)==3


def test_native_glide_handoff_does_not_chatter_at_speed_threshold():
    import numpy as np
    f=SimpleNamespace(native_glide_transition_id=None,request=SimpleNamespace(transition_id='a'),
                      takeoff_options={'post_takeoff_speed_target':10.},
                      feedback=SimpleNamespace(front_fold_deg=50.,rear_fold_deg=50.))
    state=np.zeros(12);state[6]=8.51
    select=lambda stage:MotionController.native_takeoff_glide(f,stage,state)
    assert not select(2)
    assert select(3)
    # The open-loop scheduler reconstructs its memory every period. The latch
    # must survive that and retain deployed allocation through a speed dip.
    f.takeoff_memory={};state[6]=8.49
    assert select(4)
    state[6]=8.52
    assert select(4)
    f.request=SimpleNamespace(transition_id='b');state[6]=8.49
    assert not select(3)
    state[6]=8.51
    assert select(3)


def test_pod_move_occurs_once_during_deployment_and_waits_for_control_authority():
    import numpy as np
    f=SimpleNamespace(lower_prop_pair=True,mode=SimpleNamespace(state='S3'),
        feedback=SimpleNamespace(prop_pair_lowered=False,front_fold_deg=0.,rear_fold_deg=0.))
    x=np.zeros(12)
    target=lambda:MotionController.prop_pair_target(f,x)
    assert not target()
    x[6]=3.5;f.feedback.front_fold_deg=f.feedback.rear_fold_deg=10.
    assert target()
    f.feedback.prop_pair_lowered=True;x[6]=1.
    assert target()
    f.mode.state='S5';assert target()
    f.mode.state='S2';assert not target()
    f.mode.state='S5';f.feedback.prop_pair_lowered=False;assert not target()


def test_tick_preserves_previous_allocation_for_reentry_reference_governor():
    old={'allocation_residual':[-.08,0.,0.,0.]}
    new={'allocation_residual':[0.,0.,0.,0.]}
    f=SimpleNamespace(controller=SimpleNamespace(last_diagnostics=old),
        mode=SimpleNamespace(state='S5'),rate=50.,auv_control_rate=25.,
        telemetry_pub=object(),last_telemetry=1.,timing_cycles=0,
        timing_overruns=0,timing_samples=[],last_timing_warning=float('inf'))
    f.get_clock=lambda:SimpleNamespace(now=lambda:SimpleNamespace(nanoseconds=1000000000))
    def compute():
        assert f.previous_controller_diagnostics is old
        assert f.controller.last_diagnostics is None
        f.controller.last_diagnostics=new
    f.control_tick=compute
    MotionController.tick(f)
    assert f.controller.last_diagnostics is new


def test_native_glide_handoff_requires_both_actual_wings():
    import numpy as np
    f=SimpleNamespace(native_glide_transition_id=None,request=SimpleNamespace(transition_id='a'),
                      takeoff_options={'post_takeoff_speed_target':5.5},
                      feedback=SimpleNamespace(front_fold_deg=50.,rear_fold_deg=45.))
    state=np.zeros(12);state[6]=10.
    assert not MotionController.native_takeoff_glide(f,3,state)


def test_auv_budget_uses_latest_navigation_and_emergency_bypasses_cadence():
    f=DispatchFixture();f.mode.state='S2';f.rate=50.;f.auv_control_rate=25.
    for i in range(5):
        f.time=10.+i*.02
        f.on_odometry(SimpleNamespace(sample=i))
    assert [c[1] for c in f.calls]==[0,2,4]
    f.time+=.001;f.emergency=True
    f.on_odometry(SimpleNamespace(sample=5))
    assert f.calls[-1][1]==5


def test_foil_control_waits_for_matching_feedback_in_either_delivery_order():
    from types import SimpleNamespace as N
    def message(stamp):return N(header=N(stamp=N(sec=stamp,nanosec=0)),valid=True)
    class Coherent:
        on_odometry=MotionController.on_odometry
        on_feedback=MotionController.on_feedback
        dispatch_coherent_sample=MotionController.dispatch_coherent_sample
        def __init__(self):
            self.synchronize_foil_feedback=True;self.mode=N(state='S4')
            self.controller=N(parameters={});self.odom=None;self.feedback=None;self.calls=[]
        def tick(self):self.calls.append((self.odom.header.stamp.sec,self.feedback.header.stamp.sec))
    c=Coherent();c.on_odometry(message(10));assert not c.calls
    c.on_feedback(message(9));assert not c.calls
    c.on_feedback(message(10));assert c.calls==[(10,10)]
    c.on_feedback(message(10));assert len(c.calls)==1
    c.on_feedback(message(11));assert len(c.calls)==1
    c.on_odometry(message(11));assert c.calls==[(10,10),(11,11)]
