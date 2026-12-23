"""融合与LOS的纯数学行为测试，不启动DDS、不连接硬件。"""
import math
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'src' / 'navigation'))
from navigation.fusion_core import FusionState, fresh, geodetic_to_ned
from navigation.los_guidance import calculate_los, terminal_loiter_course, foil_tracking_speed


class FoilSpeedTest(unittest.TestCase):
    def test_arrival_keeps_lift_speed_and_cruise_is_bounded(self):
        self.assertEqual(foil_tracking_speed(0.,3.5,15.,10.),10.)
        self.assertEqual(foil_tracking_speed(3.5,3.5,15.,10.),15.)
        self.assertEqual(foil_tracking_speed(100.,3.5,15.,10.),15.)

    def test_invalid_configuration_rejected(self):
        for args in ((0.,0.,15.,10.),(0.,3.5,10.,15.),(float('nan'),3.5,15.,10.)):
            with self.assertRaises(ValueError):
                foil_tracking_speed(*args)


def orientation(yaw=0.0):
    return {'quaternion': [0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0)]}


def velocity(north=1.0):
    return {'linear': [north, 0.0, 0.0], 'variance': [0.04, 0.04, 0.04]}


def fix(stamp, north=0.0, east=0.0):
    return {'stamp': stamp, 'position': [north, east], 'variance': [1.0, 1.0], 'source': 'gps'}


def depth(stamp, down=2.0):
    return {'stamp': stamp, 'down': down, 'variance': 0.1}


class FusionTest(unittest.TestCase):
    def make_state(self):
        return FusionState(1.0, 0.25, 50.0, 5.0)

    def test_ned_geographic_origin_and_axis_signs(self):
        self.assertEqual(geodetic_to_ned(30, 120, 30, 120, 0), [0.0, 0.0])
        north = geodetic_to_ned(30.0001, 120, 30, 120, 0)
        east = geodetic_to_ned(30, 120.0001, 30, 120, 0)
        self.assertAlmostEqual(north[0], 11.085, places=2)
        self.assertAlmostEqual(east[1], 9.649, places=2)
        self.assertAlmostEqual(north[1], 0.0, places=5)

    def test_dateline_does_not_create_full_earth_jump(self):
        value = geodetic_to_ned(0, -179.9999, 0, 179.9999, 0)
        self.assertAlmostEqual(value[1], 22.264, places=2)

    def test_initialization_requires_both_horizontal_and_depth(self):
        state = self.make_state()
        self.assertFalse(state.update(10.0, orientation(), velocity(), None, None))
        self.assertFalse(state.update(10.1, orientation(), velocity(), fix(10.1), None))
        self.assertTrue(state.update(10.2, orientation(), velocity(), None, depth(10.2)))

    def test_body_velocity_rotates_into_world_and_gnss_sample_used_once(self):
        state = self.make_state()
        gps = fix(10.0)
        dep = depth(10.0)
        state.update(10.0, orientation(math.pi / 2), velocity(), gps, dep)
        state.update(11.0, orientation(math.pi / 2), velocity(), gps, dep)
        self.assertAlmostEqual(state.position[0], 0.0, places=8)
        self.assertAlmostEqual(state.position[1], 1.0, places=8)
        self.assertGreater(state.variance[0], 1.0)
        old_variance = state.variance[0]
        state.update(11.0, orientation(), velocity(), fix(11.0, 0.0, 1.0), None)
        self.assertLess(state.variance[0], old_variance)

    def test_measurements_reduce_error_and_outliers_do_not_reset_position(self):
        state = self.make_state()
        state.update(10.0, orientation(), velocity(0.0), fix(10.0), depth(10.0))
        state.update(10.5, orientation(), velocity(0.0), fix(10.5, 2.0), depth(10.5, 3.0))
        self.assertGreater(state.position[0], 0.0)
        self.assertLess(state.position[0], 2.0)
        before = list(state.position)
        state.update(11.0, orientation(), velocity(0.0), fix(11.0, 1000.0), depth(11.0, 1000.0))
        self.assertEqual(state.position, before)
        self.assertEqual(state.last_fix_stamp, 10.5)
        self.assertEqual(state.last_depth_stamp, 10.5)

    def test_gap_requires_new_absolute_measurements(self):
        state = self.make_state()
        state.update(10.0, orientation(), velocity(), fix(10.0), depth(10.0))
        self.assertFalse(state.update(20.0, orientation(), velocity(), fix(10.0), depth(10.0)))
        self.assertFalse(state.update(20.1, orientation(), velocity(), fix(10.0), depth(10.0)))
        self.assertTrue(state.update(20.2, orientation(), velocity(), fix(20.2), depth(20.2)))
        self.assertAlmostEqual(state.position[0], 0.0)

    def test_clock_rollback_can_reinitialize_in_new_epoch(self):
        state = self.make_state()
        state.update(100.0, orientation(), velocity(), fix(100.0), depth(100.0))
        self.assertFalse(state.update(10.0, orientation(), velocity(), None, None))
        self.assertTrue(state.update(10.1, orientation(), velocity(), fix(10.1), depth(10.1)))

    def test_timestamp_freshness(self):
        self.assertFalse(fresh(0.0, 1.0, 2.0))
        self.assertFalse(fresh(2.0, 1.0, 2.0))
        self.assertFalse(fresh(1.0, 4.0, 2.0))
        self.assertTrue(fresh(1.0, 2.0, 2.0))


class LosTest(unittest.TestCase):
    def los(self, position, start=None, end=None):
        if start is None:
            start = [0.0, 0.0, 0.0]
        if end is None:
            end = [100.0, 0.0, 10.0]
        return calculate_los(start, end, position, 5.0, 2.0, 10.0, 0.5, 0.7)

    def test_route_preview_turns_before_corner_without_changing_acceptance(self):
        args=([0.,0.,1.],[150.,0.,1.],[130.,0.,1.],40.,10.,1.,8.,0.)
        straight=calculate_los(*args,fly_through=True)
        preview=calculate_los(*args,fly_through=True,next_end=[300.,40.,1.])
        self.assertEqual(straight['course'],0.)
        self.assertGreater(preview['course'],0.)
        self.assertLess(preview['course'],math.atan2(40.,150.))
        self.assertEqual(preview['cross_track'],straight['cross_track'])
        self.assertEqual(preview['distance'],straight['distance'])
        self.assertFalse(preview['arrived'])
        # An AUV may preview a turn too, while retaining its endpoint fallback
        # if it passes outside the acceptance sphere.
        auv=calculate_los(*args,next_end=[300.,40.,1.])
        self.assertGreater(auv['course'],0.)
        missed=([0.,0.,1.],[150.,0.,1.],[160.,10.,1.],40.,1.5,1.,2.,0.)
        self.assertEqual(calculate_los(*missed,next_end=[300.,40.,1.])['course'],
                         calculate_los(*missed)['course'])

    def test_on_line_and_cross_track_correction(self):
        self.assertAlmostEqual(self.los([10.0, 0.0, 1.0])['course'], 0.0)
        right = self.los([10.0, 3.0, 1.0])
        left = self.los([10.0, -3.0, 1.0])
        self.assertEqual(right['cross_track'], 3.0)
        self.assertAlmostEqual(right['course'], -math.atan2(3.0, 5.0))
        self.assertGreater(left['course'], 0.0)
        self.assertAlmostEqual(right['down'], 1.5)

    def test_east_leg_and_overshoot(self):
        east = self.los([0.0, 5.0, 0.0], end=[0.0, 100.0, 0.0])
        self.assertAlmostEqual(east['course'], math.pi / 2)
        overshoot = self.los([101.0, 0.0, 10.0])
        self.assertAlmostEqual(abs(overshoot['course']), math.pi)
        self.assertEqual(overshoot['down'], 10.0)

    def test_slowdown_and_arrival(self):
        far = self.los([10.0, 0.0, 1.0])
        near = self.los([99.0, 0.0, 10.0])
        arrived = self.los([100.0, 0.0, 10.0])
        self.assertLess(near['speed'], far['speed'])
        self.assertEqual(arrived['speed'], 0.0)
        self.assertTrue(arrived['arrived'])

    def test_vertical_or_zero_length_segment_has_no_division_by_zero(self):
        result = self.los([0.0, 0.0, 2.0], end=[0.0, 0.0, 10.0])
        self.assertEqual(result['course'], 0.7)
        self.assertEqual(result['speed'], 0.0)
        self.assertEqual(result['down'], 10.0)
        self.assertFalse(result['arrived'])

    def test_reject_nonfinite_inputs_and_bad_radius(self):
        with self.assertRaises(ValueError):
            self.los([float('nan'), 0.0, 0.0])
        with self.assertRaises(ValueError):
            calculate_los([0, 0, 0], [1, 0, 0], [0, 0, 0], 5, 1, 5, 0, 0)

    def test_terminal_loiter_tangent_and_radial_recovery(self):
        radius, speed = 15.0, 1.5
        tangent = terminal_loiter_course([radius, 0.0], [0.0, 0.0], radius, speed, 0.0)
        self.assertAlmostEqual(tangent, math.pi / 2.0)
        inside = terminal_loiter_course([radius - 5.0, 0.0], [0.0, 0.0], radius, speed, 0.0)
        outside = terminal_loiter_course([radius + 5.0, 0.0], [0.0, 0.0], radius, speed, 0.0)
        self.assertLess(inside, tangent)   # add outward/north component
        self.assertGreater(outside, tangent)  # add inward/south component

    def test_terminal_loiter_center_uses_current_course(self):
        course = terminal_loiter_course([0.0, 0.0], [0.0, 0.0], 15.0, 1.5, -0.2)
        self.assertAlmostEqual(course, -0.2)


if __name__ == '__main__':
    unittest.main()


def test_flying_los_does_not_reverse_or_collapse_lookahead_at_endpoint():
    result=calculate_los([0.,0.,1.],[150.,0.,1.],[149.,3.,1.],40.,1.5,1.,8.,0.,fly_through=True)
    assert abs(result['course']) < math.radians(5.)
    assert result['course'] < 0.
    passed=calculate_los([0.,0.,1.],[150.,0.,1.],[160.,3.,1.],40.,1.5,1.,8.,0.,fly_through=True)
    assert math.cos(passed['course']) > .99
    assert passed['cross_track'] == 3.
    assert passed['down'] == 1.


def test_long_foil_preview_is_bounded_by_waypoint_radius():
    # The flying LOS can look farther ahead without cutting a narrow point.
    for angle in (30., 60., 90., 135., 180.):
        yaw = math.radians(angle)
        result = calculate_los([0.,0.,1.], [200.,0.,1.], [190.,0.,1.],
            60., 10., 1., 3., 0., fly_through=True,
            next_end=[200.+200.*math.cos(yaw),200.*math.sin(yaw),1.])
        assert abs(result['course']) <= math.atan2(2.4, 10.) + 1e-9
        assert not result['arrived']
        assert result['distance'] == 10.
