"""本机 DDS 联调：合成传感器 -> 融合位置 -> LOS -> 传感器超时撤销。

只创建ROS节点，不启动IO节点，不连接设备。建议使用独立ROS_DOMAIN_ID。
运行前 source /opt/ros/humble/setup.bash 和 ros_ws/install/setup.bash。
"""

import time
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from geometry_msgs.msg import TwistWithCovarianceStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu, NavSatFix
from vehicle_interfaces.msg import DepthMeasurement, LosGuidance, ModeState, NavigationStatus, WaypointTarget
from navigation.navigation_fusion import NavigationFusion
from navigation.path_planner import PathPlanner
from control.motion_controller import MotionController


class TestSource(Node):
    def __init__(self):
        super().__init__('navigation_los_test_source')
        self.ins_pub = self.create_publisher(Imu, 'navigation/input/ins', 10)
        self.dvl_pub = self.create_publisher(TwistWithCovarianceStamped, 'navigation/input/dvl', 10)
        self.gps_pub = self.create_publisher(NavSatFix, 'navigation/input/gps', 10)
        self.depth_pub = self.create_publisher(DepthMeasurement, 'navigation/input/depth', 10)
        mode_qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.mode_pub = self.create_publisher(ModeState, 'mode/current', mode_qos)
        self.target_pub = self.create_publisher(WaypointTarget, 'task/waypoint_target', 10)
        self.create_subscription(Odometry, 'navigation/odometry', self.on_odometry, 10)
        self.create_subscription(LosGuidance, 'planning/los_guidance', self.on_guidance, 10)
        self.create_subscription(NavigationStatus, 'navigation/quality', self.on_quality, 10)
        self.odometry = None
        self.guidance = None
        self.quality = None

    def on_odometry(self, message):
        self.odometry = message

    def on_guidance(self, message):
        self.guidance = message

    def on_quality(self, message):
        self.quality = message

    def publish_inputs(self, sensors_enabled):
        self.mode_pub.publish(ModeState(state='S2', navigation_enabled=True))
        target = WaypointTarget()
        target.mission_id = 'dds_test'
        target.waypoint.north_m = 20.0
        target.waypoint.down_m = 2.0
        target.waypoint.acceptance_radius_m = 1.0
        target.waypoint.required_mode = 'AUV'
        self.target_pub.publish(target)
        if not sensors_enabled:
            return
        stamp = self.get_clock().now().to_msg()
        ins = Imu()
        ins.header.stamp = stamp
        ins.header.frame_id = 'base_link'
        ins.orientation.w = 1.0
        ins.angular_velocity.z = 0.2
        self.ins_pub.publish(ins)
        dvl = TwistWithCovarianceStamped()
        dvl.header = ins.header
        self.dvl_pub.publish(dvl)
        gps = NavSatFix()
        gps.header.stamp = stamp
        gps.latitude = 30.0
        gps.longitude = 120.0
        gps.status.status = 0
        self.gps_pub.publish(gps)
        depth = DepthMeasurement()
        depth.header.stamp = stamp
        depth.header.frame_id = 'map_ned'
        depth.depth_m = 2.0
        depth.variance_m2 = 0.1
        depth.valid = True
        self.depth_pub.publish(depth)


def run_phase(executor, source, duration, sensors_enabled):
    end_time = time.monotonic() + duration
    next_publish = 0.0
    while time.monotonic() < end_time:
        now = time.monotonic()
        if now >= next_publish:
            source.publish_inputs(sensors_enabled)
            next_publish = now + 0.05
        executor.spin_once(timeout_sec=0.01)


def main():
    rclpy.init(args=['--ros-args', '-p', 'origin_configured:=true',
                    '-p', 'origin_latitude_deg:=30.0', '-p', 'origin_longitude_deg:=120.0'])
    executor = SingleThreadedExecutor()
    nodes = []
    try:
        fusion = NavigationFusion()
        nodes.append(fusion)
        planner = PathPlanner()
        nodes.append(planner)
        controller = MotionController()
        nodes.append(controller)
        source = TestSource()
        nodes.append(source)
        for node in nodes:
            executor.add_node(node)
        run_phase(executor, source, 3.0, True)
        assert source.odometry is not None, '未收到融合里程计'
        assert source.quality is not None and source.quality.valid, '导航未有效'
        assert source.guidance is not None and source.guidance.valid, 'LOS未有效'
        assert abs(source.odometry.pose.pose.position.z - 2.0) < 0.01
        assert abs(source.odometry.twist.twist.angular.z - 0.2) < 0.01
        assert abs(source.guidance.course_rad) < 0.01
        assert source.guidance.target_speed_mps > 0.0
        assert controller.guidance is not None and controller.guidance.valid, '控制器未通过服务收到有效参考'
        assert controller.guidance.mission_id == source.guidance.mission_id
        assert controller.guidance.course_rad == source.guidance.course_rad
        assert controller.guidance.target_speed_mps == source.guidance.target_speed_mps
        run_phase(executor, source, 1.8, False)
        assert not source.quality.valid, '传感器超时未撤销导航有效性'
        assert not source.guidance.valid, '传感器超时未撤销LOS'
        assert not controller.guidance.valid, '控制器未通过服务收到撤销参考'
        print('PASS: DDS输入 -> 导航融合 -> LOS服务与观测话题 -> 超时撤销')
    finally:
        executor.shutdown()
        for node in nodes:
            node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
