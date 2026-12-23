"""The dynamic fold model consumes measured encoder motion, with explicit fallback."""
import math
from types import SimpleNamespace
import numpy as np
from vehicle_interfaces.msg import ActuatorFeedback
from control.motion_controller import MotionController


def sample(stamp,position=20.):
    m=ActuatorFeedback();m.valid=True;m.header.stamp.sec=int(stamp)
    m.header.stamp.nanosec=round((stamp-int(stamp))*1e9)
    m.front_fold_deg=m.rear_fold_deg=position
    return m


def context(previous=None):
    return SimpleNamespace(controller=SimpleNamespace(parameters={'native_v14':{'enable':True},
                           'geom':{'prop':{'offset_rear_tip_b':[0.,0.,0.]}}}),
                           feedback=previous)


def test_encoder_velocity_and_acceleration_override_position_differences():
    c=context(sample(1.))
    m=sample(1.02,20.01);m.fold_motion_valid=True
    m.fold_rates_rad_s=[.5,.4];m.fold_accelerations_rad_s2=[4.,-3.]
    MotionController.on_feedback(c,m)
    cfg=c.controller.parameters['native_v14']
    assert cfg['measured_fold_rates_rad_s']==[.5,.4]
    assert cfg['measured_fold_accelerations_rad_s2']==[4.,-3.]
    assert c.feedback.valid


def test_position_only_feedback_keeps_an_explicit_zero_acceleration_fallback():
    c=context(sample(1.));m=sample(1.02,20.1)
    MotionController.on_feedback(c,m)
    cfg=c.controller.parameters['native_v14']
    np.testing.assert_allclose(cfg['measured_fold_rates_rad_s'],[math.radians(5.)]*2)
    assert cfg['measured_fold_accelerations_rad_s2']==[0.,0.]


def test_invalid_motion_feedback_disables_control_input():
    c=context();m=sample(1.);m.fold_motion_valid=True
    m.fold_accelerations_rad_s2=[math.nan,0.]
    MotionController.on_feedback(c,m)
    assert not c.feedback.valid
