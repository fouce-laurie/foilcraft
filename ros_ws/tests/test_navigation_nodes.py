"""真实ROS消息 + 可控时钟，检查节点输入校验、来源选择和失效行为。"""
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch
from builtin_interfaces.msg import Time
from geometry_msgs.msg import PoseStamped, TwistStamped, TwistWithCovarianceStamped
from sensor_msgs.msg import Imu, NavSatFix
from vehicle_interfaces.msg import DepthMeasurement, ModeIntent, ModeState, NavigationStatus, WaypointTarget

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'src' / 'navigation'))
from navigation.navigation_fusion import NavigationFusion
from navigation.fusion_core import FusionState
from navigation.path_planner import PathPlanner


class Publisher:
    def __init__(self):
        self.messages = []

    def publish(self, message):
        self.messages.append(message)


class Clock:
    def __init__(self):
        self.nanoseconds = 10000000000

    def now(self):
        return self

    def to_msg(self):
        return Time(sec=self.nanoseconds // 1000000000, nanosec=self.nanoseconds % 1000000000)


class FusionHarness:
    read_stamp = NavigationFusion.read_stamp
    variance = NavigationFusion.variance
    on_ins = NavigationFusion.on_ins
    read_velocity = NavigationFusion.read_velocity
    on_dvl = NavigationFusion.on_dvl
    on_ins_velocity = NavigationFusion.on_ins_velocity
    read_fix = NavigationFusion.read_fix
    on_gps = NavigationFusion.on_gps
    on_rtk = NavigationFusion.on_rtk
    on_depth = NavigationFusion.on_depth
    recent_sample = NavigationFusion.recent_sample
    tick = NavigationFusion.tick
    publish_state = NavigationFusion.publish_state

    def __init__(self):
        self.clock = Clock()
        self.last_clock = None
        self.last_stamps = {}
        self.samples = {'ins': None, 'dvl': None, 'ins_velocity': None, 'gps': None, 'rtk': None, 'depth': None}
        self.config = {'sensor_timeout_sec': 1.0, 'fix_timeout_sec': 2.0,
                       'max_sensor_skew_sec': 0.25, 'max_angular_speed_rps': 10.0,
                       'max_speed_mps': 20.0, 'origin_configured': True,
                       'origin_latitude_deg': 30.0, 'origin_longitude_deg': 120.0,
                       'origin_altitude_m': 0.0, 'max_local_radius_m': 20000.0,
                       'default_velocity_variance': 0.04, 'default_angular_variance': 0.01,
                       'default_attitude_variance': 0.01, 'default_gps_variance': 9.0,
                       'default_rtk_variance': 0.25, 'max_dead_reckoning_sec': 120.0,
                       'max_depth_prediction_sec': 5.0, 'max_position_std_m': 30.0}
        self.state = FusionState(0.5, 0.25, 50.0, 5.0)
        self.odometry_pub = Publisher()
        self.pose_pub = Publisher()
        self.velocity_pub = Publisher()
        self.quality_pub = Publisher()

    def now_seconds(self):
        return self.clock.nanoseconds * 1e-9

    def get_clock(self):
        return self.clock

    def feed_valid(self):
        ins = Imu()
        ins.header.stamp = self.clock.to_msg()
        ins.header.frame_id = 'base_link'
        ins.orientation.z = math.sin(math.pi / 4)
        ins.orientation.w = math.cos(math.pi / 4)
        ins.angular_velocity.x = 0.1
        ins.angular_velocity.y = 0.2
        ins.angular_velocity.z = 0.3
        self.on_ins(ins)
        dvl = TwistWithCovarianceStamped()
        dvl.header = ins.header
        dvl.twist.twist.linear.x = 1.0
        dvl.twist.twist.linear.y = 0.2
        dvl.twist.twist.linear.z = 0.3
        self.on_dvl(dvl)
        gps = NavSatFix()
        gps.header.stamp = self.clock.to_msg()
        gps.latitude = 30.0
        gps.longitude = 120.0
        gps.status.status = 0
        self.on_gps(gps)
        depth = DepthMeasurement()
        depth.header.stamp = self.clock.to_msg()
        depth.header.frame_id = 'map_ned'
        depth.depth_m = 2.0
        depth.variance_m2 = 0.1
        depth.valid = True
        self.on_depth(depth)


class PlannerHarness:
    send_guidance = PathPlanner.send_guidance
    on_target = PathPlanner.on_target
    on_intent = PathPlanner.on_intent
    on_mode = PathPlanner.on_mode
    on_pose = PathPlanner.on_pose
    on_quality = PathPlanner.on_quality
    recent_header = PathPlanner.recent_header
    invalid_reason = PathPlanner.invalid_reason
    plan = PathPlanner.plan

    def __init__(self):
        self.clock = Clock()
        self.config = {'max_pose_age_sec': 1.0, 'max_command_age_sec': 3.0,
                       'lookahead_m': 5.0, 'foil_lookahead_m': 60.0, 'cruise_speed_mps': 1.0, 'slowdown_distance_m': 5.0,
                       'foil_cruise_speed_mps': 6.2, 'foil_min_speed_mps': 5.0,
                       'auv_turn_radius_m':100.,'auv_path_lookahead_m':10.,
                       'terminal_hold_speed_mps':1.5,'terminal_loiter_radius_m':15.,
                       'foil_terminal_loiter_radius_m':150.,'foil_turn_radius_m':200.}
        self.target = None
        self.target_key = None
        self.segment_start = None
        self.foil_path = None
        self.foil_cursor = 0
        self.last_target_update = 0.0
        self.last_mode_update = self.clock.nanoseconds*1e-9
        self.path_pub = Publisher()
        self.guidance_pub = Publisher()
        self.pending_guidance = None
        self.guidance_client = Mock()
        self.guidance_client.service_is_ready.return_value = False
        self.mode = ModeState(state='S2', navigation_enabled=True)
        self.pose = PoseStamped()
        self.pose.header.frame_id = 'map_ned'
        self.pose.header.stamp = self.clock.to_msg()
        self.pose.pose.orientation.w = 1.0
        self.quality = NavigationStatus(valid=True)
        self.quality.header = self.pose.header

    def get_clock(self):
        return self.clock

    def target_message(self, index=0, north=100.0):
        message = WaypointTarget()
        message.mission_id = 'test'
        message.index = index
        message.waypoint.north_m = north
        message.waypoint.acceptance_radius_m = 1.0
        message.waypoint.required_mode = 'AUV'
        return message


class FusionNodeTest(unittest.TestCase):
    def test_six_velocity_components_and_world_rotation(self):
        node = FusionHarness()
        node.feed_valid()
        node.tick()
        self.assertTrue(node.quality_pub.messages[-1].valid)
        odometry = node.odometry_pub.messages[-1]
        self.assertEqual(odometry.header.frame_id, 'map_ned')
        self.assertEqual(odometry.child_frame_id, 'base_link')
        self.assertEqual(odometry.twist.twist.linear.x, 1.0)
        self.assertEqual(odometry.twist.twist.linear.y, 0.2)
        self.assertEqual(odometry.twist.twist.linear.z, 0.3)
        self.assertEqual(odometry.twist.twist.angular.x, 0.1)
        self.assertEqual(odometry.twist.twist.angular.y, 0.2)
        self.assertEqual(odometry.twist.twist.angular.z, 0.3)
        self.assertAlmostEqual(node.velocity_pub.messages[-1].twist.linear.x, -0.2)
        self.assertAlmostEqual(node.velocity_pub.messages[-1].twist.linear.y, 1.0)

    def test_invalid_new_dvl_does_not_reuse_previous_good_value(self):
        node = FusionHarness()
        node.feed_valid()
        node.clock.nanoseconds += 100000000
        dvl = TwistWithCovarianceStamped()
        dvl.header.stamp = node.clock.to_msg()
        dvl.header.frame_id = 'base_link'
        dvl.twist.twist.linear.x = float('nan')
        node.on_dvl(dvl)
        node.tick()
        self.assertFalse(node.quality_pub.messages[-1].valid)
        self.assertEqual(len(node.odometry_pub.messages), 0)

    def test_ins_velocity_is_fallback_not_double_fusion(self):
        node = FusionHarness()
        node.feed_valid()
        node.samples['ins_velocity'] = dict(node.samples['dvl'])
        node.samples['ins_velocity']['linear'] = [3.0, 0.0, 0.0]
        node.samples['ins_velocity']['source'] = 'ins_velocity'
        node.tick()
        self.assertEqual(node.quality_pub.messages[-1].velocity_source, 'dvl')
        node.samples['dvl'] = None
        node.tick()
        self.assertEqual(node.quality_pub.messages[-1].velocity_source, 'ins_velocity')
        self.assertEqual(node.odometry_pub.messages[-1].twist.twist.linear.x, 3.0)

    def test_rtk_preferred_and_gps_fallback_on_invalid_rtk(self):
        node = FusionHarness()
        node.feed_valid()
        rtk = NavSatFix()
        rtk.header.stamp = node.clock.to_msg()
        rtk.latitude = 30.00001
        rtk.longitude = 120.0
        rtk.status.status = 0
        node.on_rtk(rtk)
        node.tick()
        self.assertEqual(node.quality_pub.messages[-1].position_source, 'rtk')
        node.clock.nanoseconds += 100000000
        node.feed_valid()
        rtk.header.stamp = node.clock.to_msg()
        rtk.status.status = -1
        node.on_rtk(rtk)
        node.tick()
        self.assertEqual(node.quality_pub.messages[-1].position_source, 'gps')

    def test_unsynchronized_dvl_can_fall_back_to_synchronized_ins_velocity(self):
        node = FusionHarness()
        node.feed_valid()
        node.samples['ins_velocity'] = dict(node.samples['dvl'])
        node.samples['ins_velocity']['source'] = 'ins_velocity'
        node.samples['dvl']['stamp'] = 9.5
        node.tick()
        self.assertTrue(node.quality_pub.messages[-1].valid)
        self.assertEqual(node.quality_pub.messages[-1].velocity_source, 'ins_velocity')

    def test_sensor_expiry_and_unknown_origin_publish_no_position(self):
        node = FusionHarness()
        node.config['origin_configured'] = False
        node.feed_valid()
        node.tick()
        self.assertFalse(node.quality_pub.messages[-1].valid)
        self.assertEqual(len(node.pose_pub.messages), 0)
        node = FusionHarness()
        node.feed_valid()
        node.tick()
        node.clock.nanoseconds += 2000000000
        node.tick()
        self.assertFalse(node.quality_pub.messages[-1].valid)
        self.assertEqual(len(node.pose_pub.messages), 1)

    def test_old_future_and_wrong_frame_inputs(self):
        node = FusionHarness()
        node.feed_valid()
        original = node.samples['ins']
        ins = Imu()
        ins.header.frame_id = 'base_link'
        ins.orientation.w = 1.0
        ins.header.stamp.sec = 9
        node.on_ins(ins)
        self.assertIs(node.samples['ins'], original)
        ins.header.stamp.sec = 20
        node.on_ins(ins)
        self.assertIs(node.samples['ins'], original)
        node.clock.nanoseconds += 100000000
        ins.header.stamp = node.clock.to_msg()
        ins.header.frame_id = 'imu_enu'
        node.on_ins(ins)
        self.assertIsNone(node.samples['ins'])

    def test_position_and_depth_expiry_gates(self):
        node = FusionHarness()
        node.feed_valid()
        node.tick()
        node.config['max_dead_reckoning_sec'] = 0.1
        node.clock.nanoseconds += 200000000
        node.tick()
        self.assertFalse(node.quality_pub.messages[-1].valid)
        self.assertIn('水平', node.quality_pub.messages[-1].detail)
        node.config['max_dead_reckoning_sec'] = 120.0
        node.config['max_depth_prediction_sec'] = 0.1
        node.tick()
        self.assertFalse(node.quality_pub.messages[-1].valid)
        self.assertIn('深度', node.quality_pub.messages[-1].detail)


class PlannerNodeTest(unittest.TestCase):
    def test_foil_reference_keeps_planing_speed_through_arrival(self):
        node = PlannerHarness()
        node.mode = ModeState(state='S4', navigation_enabled=True)
        target = node.target_message(north=10.0)
        target.waypoint.required_mode = 'FOIL'
        with patch('navigation.path_planner.time.monotonic', return_value=1.0):
            node.on_mode(node.mode)
            node.on_target(target)
            self.assertAlmostEqual(node.guidance_pub.messages[-1].target_speed_mps, 6.2)
            node.pose.pose.position.x = 8.0
            node.plan()
            self.assertAlmostEqual(node.guidance_pub.messages[-1].target_speed_mps, 5.0)
            node.pose.pose.position.x = 10.0
            node.plan()
            self.assertAlmostEqual(node.guidance_pub.messages[-1].target_speed_mps, 5.0)

    def test_completed_foil_waypoint_requests_flying_loiter(self):
        node=PlannerHarness()
        node.mode=ModeState(state='S4',navigation_enabled=True)
        target=node.target_message(north=10.)
        target.waypoint.required_mode='FOIL';target.waypoint.hold_position=True
        node.pose.pose.position.x=160.
        with patch('navigation.path_planner.time.monotonic',return_value=1.):
            node.on_mode(node.mode);node.on_target(target)
        guidance=node.guidance_pub.messages[-1]
        self.assertTrue(guidance.valid)
        self.assertAlmostEqual(guidance.target_speed_mps,6.2)
        self.assertAlmostEqual(guidance.course_rad,math.pi/2.)
        self.assertEqual(len(node.path_pub.messages[-1].poses),49)

    def test_completed_auv_mission_enters_tangent_orbit_instead_of_endless_straight_run(self):
        node=PlannerHarness()
        target=node.target_message(north=10.)
        target.waypoint.hold_position=True
        node.pose.pose.position.x=10.
        node.on_mode(node.mode);node.on_target(target)
        first=node.guidance_pub.messages[-1]
        self.assertAlmostEqual(first.course_rad,0.)
        self.assertAlmostEqual(first.target_speed_mps,1.5)
        self.assertIn('盘旋',first.detail)
        self.assertEqual(len(node.path_pub.messages[-1].poses),49)
        # The same latched orbit turns at its northern point; its centre must
        # not follow the vessel on every navigation sample.
        node.pose.pose.position.x=110.;node.pose.pose.position.y=100.
        node.plan()
        self.assertAlmostEqual(node.guidance_pub.messages[-1].course_rad,math.pi/2.)

    def test_shallow_forward_side_waypoint_acquires_wet_turning_approach(self):
        node=PlannerHarness()
        target=node.target_message(north=80.)
        target.waypoint.east_m=25.
        target.waypoint.down_m=0.
        node.on_mode(node.mode);node.on_target(target)
        self.assertTrue(node.guidance_pub.messages[-1].valid)
        self.assertGreater(len(node.auv_path),2)
        self.assertGreaterEqual(node.guidance_pub.messages[-1].target_down_m,.8)
        self.assertEqual(node.auv_path[-1][2],0.)

    def test_repeated_waypoint_keeps_start_and_nonzero_cross_track(self):
        node = PlannerHarness()
        with patch('navigation.path_planner.time.monotonic', return_value=1.0):
            node.on_mode(node.mode)
            node.on_target(node.target_message())
            node.pose.pose.position.y = 3.0
            node.on_target(node.target_message())
            node.plan()  # Normal updates are published by the planning timer.
        self.assertEqual(node.segment_start, [0.0, 0.0, 0.0])
        self.assertEqual(node.guidance_pub.messages[-1].cross_track_error_m, 3.0)
        self.assertLess(node.guidance_pub.messages[-1].course_rad, 0.0)

    def test_repeated_navigation_callbacks_wait_for_timer_but_invalidity_is_immediate(self):
        node=PlannerHarness()
        target=node.target_message()
        node.on_target(target)
        count=len(node.guidance_pub.messages)
        for _ in range(20):
            node.on_pose(node.pose);node.on_quality(node.quality)
            node.on_mode(node.mode);node.on_target(target)
        self.assertEqual(len(node.guidance_pub.messages),count)
        invalid=NavigationStatus(valid=False);invalid.header=node.quality.header
        node.on_quality(invalid)
        self.assertEqual(len(node.guidance_pub.messages),count+1)
        self.assertFalse(node.guidance_pub.messages[-1].valid)

    def test_missed_foil_waypoint_gets_visible_forward_recovery_arc(self):
        node = PlannerHarness()
        node.mode.state = 'S4'
        node.pose.pose.position.z = -.726
        target = node.target_message()
        target.waypoint.required_mode = 'FOIL'
        target.waypoint.down_m = 1.
        target.waypoint.acceptance_radius_m = 3.
        node.on_target(target)
        node.pose.pose.position.x = 110.
        node.pose.pose.position.y = 20.
        node.plan()
        self.assertIsNotNone(node.foil_path)
        self.assertGreater(len(node.path_pub.messages[-1].poses),40)
        self.assertEqual(node.foil_path[-1][:2],(100.,0.))
        self.assertTrue(node.guidance_pub.messages[-1].valid)
        self.assertGreater(math.cos(node.guidance_pub.messages[-1].course_rad),.9)
        old_path = node.foil_path
        next_target = node.target_message(index=1,north=200.)
        next_target.waypoint.required_mode = 'FOIL'
        next_target.waypoint.down_m = 1.
        node.on_target(next_target)
        self.assertIsNot(node.foil_path,old_path)
        self.assertEqual(node.foil_path[-1][:2],(200.,0.))

    def test_foil_terminal_damping_uses_only_fresh_world_velocity(self):
        from navigation.foil_guidance import foil_approach_path
        node=PlannerHarness();node.mode.state='S4'
        target=node.target_message(north=300.)
        target.waypoint.required_mode='FOIL';target.waypoint.down_m=1.
        node.on_target(target)
        node.foil_path=foil_approach_path([0.,0.,1.],0.,[300.,0.,1.],straight=100.)
        node.foil_cursor=next(i for i,p in enumerate(node.foil_path) if p[0]>=280.)
        node.pose.pose.position.x=280.;node.pose.pose.position.y=-3.;node.pose.pose.position.z=1.
        node.velocity=TwistStamped();node.velocity.header.frame_id='map_ned'
        node.velocity.header.stamp=node.clock.to_msg()
        node.velocity.twist.linear.x=10.;node.velocity.twist.linear.y=2.
        node.plan()
        self.assertLess(node.guidance_pub.messages[-1].course_rad,0.)
        node.velocity.header.frame_id='base_link';node.plan()
        self.assertGreater(node.guidance_pub.messages[-1].course_rad,0.)
        node.velocity.header.frame_id='map_ned'
        node.velocity.header.stamp.sec-=1;node.plan()
        self.assertGreater(node.guidance_pub.messages[-1].course_rad,0.)

    def test_foil_approach_begins_tangent_to_ground_motion_with_sideslip(self):
        node=PlannerHarness();node.mode.state='S4'
        node.pose.pose.orientation.z=math.sin(math.radians(10.)/2.)
        node.pose.pose.orientation.w=math.cos(math.radians(10.)/2.)
        node.velocity=TwistStamped();node.velocity.header.frame_id='map_ned'
        node.velocity.header.stamp=node.clock.to_msg();node.velocity.twist.linear.x=10.
        target=node.target_message(north=200.)
        target.waypoint.east_m=80.;target.waypoint.down_m=1.
        target.waypoint.required_mode='FOIL'
        node.on_target(target)
        self.assertIsNotNone(node.foil_path)
        self.assertAlmostEqual(node.foil_path[0][3],0.)

    def test_next_leg_uses_previous_endpoint(self):
        node = PlannerHarness()
        with patch('navigation.path_planner.time.monotonic', return_value=1.0):
            node.on_target(node.target_message())
            node.on_target(node.target_message(index=1, north=200.0))
        self.assertEqual(node.segment_start, [100.0, 0.0, 0.0])

    def test_navigation_invalid_mode_transition_cancel_and_timeout_clear_reference(self):
        node = PlannerHarness()
        with patch('navigation.path_planner.time.monotonic', return_value=1.0):
            node.on_target(node.target_message())
            self.assertTrue(node.guidance_pub.messages[-1].valid)
            node.quality.valid = False
            node.plan()
            self.assertFalse(node.guidance_pub.messages[-1].valid)
            self.assertEqual(len(node.path_pub.messages[-1].poses), 0)
            node.quality.valid = True
            node.mode.state = 'S3'
            node.plan()
            self.assertFalse(node.guidance_pub.messages[-1].valid)
            node.mode.state = 'S2'
        node.clock.nanoseconds += 4000000000
        with patch('navigation.path_planner.time.monotonic', return_value=10.0):
            node.plan()
            self.assertFalse(node.guidance_pub.messages[-1].valid)
        node.on_intent(ModeIntent(mission_id='test', target_mode=''))
        self.assertIsNone(node.target)
        self.assertFalse(node.guidance_pub.messages[-1].valid)


if __name__ == '__main__':
    unittest.main()


def test_synchronized_fusion_waits_for_current_packet_and_publishes_once():
    node=FusionHarness();node.config['synchronize_sensor_samples']=True
    node.feed_valid()
    assert len(node.odometry_pub.messages)==1
    old=node.odometry_pub.messages[-1].header.stamp
    node.clock.nanoseconds+=20000000
    node.tick()  # Clock arrives before this packet's sensors.
    assert len(node.odometry_pub.messages)==1
    node.feed_valid()
    assert len(node.odometry_pub.messages)==2
    assert node.odometry_pub.messages[-1].header.stamp.nanosec==20000000
    node.tick()
    assert len(node.odometry_pub.messages)==2


def test_synchronized_fusion_does_not_wait_for_an_old_wet_dvl_in_air():
    node=FusionHarness();node.config['synchronize_sensor_samples']=True
    node.feed_valid();node.clock.nanoseconds+=20000000
    for source in ('ins','depth'):
        node.samples[source]['stamp']=node.now_seconds()
    node.samples['ins_velocity']=dict(node.samples['dvl'],stamp=node.now_seconds(),source='ins_velocity')
    node.tick()
    assert node.quality_pub.messages[-1].valid
    assert node.quality_pub.messages[-1].velocity_source=='ins_velocity'
    assert len(node.odometry_pub.messages)==2
