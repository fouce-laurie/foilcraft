from types import SimpleNamespace
import numpy as np
import pytest
from control.native_reentry import coast_damping


@pytest.mark.parametrize("sign", [-1., 1.])
def test_damping_slews_from_measured_surfaces_and_centers_stowing_tail(sign):
    measured = SimpleNamespace(foil_deg=[16., -8., 4., 4.], rudder_deg=0.,
                               glide_rudder_deg=sign*6.)
    x = np.zeros(12)
    x[7] = sign*.04
    original = x.copy()
    wings, main, small = coast_damping(x, measured, [6., 2., 3., 5.], .02, 60., False)
    assert wings == pytest.approx([14.8, -6.8, 4., 4.])
    assert main == pytest.approx(-sign*1.2)
    assert small == pytest.approx(sign*4.8)
    assert np.array_equal(x, original)
    assert measured.foil_deg == [16., -8., 4., 4.]


def test_damping_retains_fore_aft_collectives_and_limits_rudder():
    measured = SimpleNamespace(foil_deg=[3., 4., 7., 8.], rudder_deg=19.,
                               glide_rudder_deg=19.)
    x = np.zeros(12)
    x[6], x[11] = .5, .02
    wings, main, small = coast_damping(x, measured, [2., 6., 7., 9.], .02, 90., True)
    assert wings == [4., 4., 8., 8.]
    assert (main, small) == (20., 20.)


def test_reentry_slew_only_limits_increases():
    from control.feedback_control import limit_start_rpm
    measured = SimpleNamespace(propeller_rpm=400., fixed_propeller_rpm=380.)
    assert limit_start_rpm(2500., measured, .04) == 420.
    assert limit_start_rpm(2500., measured, .2) == 480.
    assert limit_start_rpm(0., measured, .04) == 0.
    assert limit_start_rpm(300., measured, .04) == 300.


def test_depth_trim_bounded_quiet_and_released():
    from control.feedback_control import update_depth_trim
    trim = 0.
    for _ in range(1000):
        trim = update_depth_trim(trim, .1, 0., .7, 1.5, 0., .04, False)
    assert trim == pytest.approx(-np.deg2rad(2.))
    assert update_depth_trim(trim, -.1, 0., .8, 1.5, 0., .04, False) > trim
    assert update_depth_trim(trim, -.1, .1, .8, 1.5, 0., .04, False) == trim
    assert update_depth_trim(trim, .4, 0., .8, 1.5, 0., .04, False) == 0.
    assert update_depth_trim(trim, .1, 0., .8, 1.5, 0., .04, True) == 0.
    assert update_depth_trim(trim, .1, 0., .5, 1.5, 0., .04, False) == 0.
