import math
import numpy as np
from control.auv_control import lateral_reference


def state(speed=1.5):
    x=np.zeros(12);x[2]=1.;x[6]=speed
    return x


def test_course_sign_wraparound_and_rate_saturation():
    x=state()
    rudder,diag=lateral_reference(x,math.pi/2,[0.,0.,0.])
    assert rudder<0.  # Original V14 aft rudder: negative deflection turns east.
    assert diag['turn_rate_reference_rad_s']==math.radians(2.5)
    x[5]=math.radians(179.)
    _,diag=lateral_reference(x,math.radians(-179.),[0.,0.,0.])
    assert 0.<diag['heading_error_rad']<math.radians(3.)


def test_turns_wait_for_wet_stable_entry_but_rate_feedback_remains_active():
    x=state();x[2]=.2;x[11]=.01
    rudder,diag=lateral_reference(x,math.pi/2,[0.,0.,0.],.1)
    assert not diag['turn_reference_enabled']
    assert diag['turn_rate_reference_rad_s']==0.
    assert rudder>0.
    x=state(.9)
    _,diag=lateral_reference(x,math.pi/2,[0.,0.,0.])
    assert math.isclose(diag['turn_rate_reference_rad_s'],math.radians(1.5))


def test_underwater_current_is_rotated_before_sway_damping():
    x=state();x[5]=math.pi/2
    # An NED north current is negative body sway when facing east.
    rudder,diag=lateral_reference(x,x[5],[.05,0.,0.])
    assert math.isclose(diag['relative_sway_mps'],.05)
    assert rudder<0.
    x[7]=10.;x[11]=-10.
    rudder,_=lateral_reference(x,0.,[0.,0.,0.])
    assert abs(rudder)<=20.


def test_partial_rudder_immersion_reduces_turn_request_and_preserves_rate_damping():
    x=state();x[11]=.01
    full,_=lateral_reference(x,0.,[0.,0.,0.])
    partial,diag=lateral_reference(x,0.,[0.,0.,0.],.5)
    assert math.isclose(partial,2.*full)
    assert math.isclose(diag['turn_rate_limit_rad_s'],math.radians(1.25))


def test_ground_speed_cannot_enable_turning_with_insufficient_water_flow():
    x=state(1.5)
    _,diag=lateral_reference(x,math.pi/2,[1.,0.,0.])
    assert not diag['turn_reference_enabled']
    assert diag['relative_forward_mps']==.5
    assert '相对水速' in diag['turn_status']


def test_partial_immersion_and_dive_must_settle_before_sustained_turn():
    x=state();x[2]=.4;x[4]=math.radians(-8.);x[8]=-.12
    _,diag=lateral_reference(x,math.pi/2,[0.,0.,0.],.5)
    assert not diag['turn_reference_enabled']
    assert '浸深' in diag['turn_status'] and '俯仰' in diag['turn_status']
    x[2]=.8;x[4]=0.;x[8]=0.
    _,diag=lateral_reference(x,math.pi/2,[0.,0.,0.],.5)
    assert diag['turn_reference_enabled']
