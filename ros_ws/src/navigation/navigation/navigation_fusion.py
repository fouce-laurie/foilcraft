"""把 INS、DVL、RTK/GPS、深度计整理成一个 NED 导航状态。

输入必须已完成单位、安装角和杆臂补偿。所有时间戳使用同一个 ROS 时钟。
六自由度速度 = 艇体系 u/v/w 线速度 + p/q/r 角速度，不是六个线速度。
详细约定见 docs/导航融合与LOS实现说明.md。
"""

import math
import rclpy
from geometry_msgs.msg import PoseStamped, TwistStamped, TwistWithCovarianceStamped
from nav_msgs.msg import Odometry
from rcl_interfaces.msg import ParameterDescriptor
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Imu, NavSatFix
from vehicle_interfaces.msg import DepthMeasurement, NavigationStatus

from .coordinate import body_to_world_vector
from .fusion_core import FusionState, finite_numbers, fresh, geodetic_to_ned


class NavigationFusion(Node):
    def __init__(self):
        super().__init__('navigation_fusion')
        defaults = {
            'origin_configured': False,
            'synchronize_sensor_samples': False,
            'origin_latitude_deg': 0.0,
            'origin_longitude_deg': 0.0,
            'origin_altitude_m': 0.0,
            'publish_rate_hz': 20.0,
            'sensor_timeout_sec': 1.0,
            'fix_timeout_sec': 2.0,
            'max_sensor_skew_sec': 0.25,
            'max_prediction_step_sec': 0.5,
            'max_dead_reckoning_sec': 120.0,
            'max_depth_prediction_sec': 5.0,
            'max_position_std_m': 30.0,
            'max_fix_jump_m': 50.0,
            'max_depth_jump_m': 5.0,
            'max_local_radius_m': 20000.0,
            'max_speed_mps': 20.0,
            'max_angular_speed_rps': 10.0,
            'position_drift_variance_per_sec': 0.25,
            'default_velocity_variance': 0.04,
            'default_attitude_variance': 0.01,
            'default_angular_variance': 0.01,
            'default_gps_variance': 9.0,
            'default_rtk_variance': 0.25,
        }
        self.config = {}
        for name in defaults:
            self.declare_parameter(name, defaults[name], ParameterDescriptor(read_only=True))
            self.config[name] = self.get_parameter(name).value
        for name in defaults:
            value = self.config[name]
            if name in ('origin_configured','synchronize_sensor_samples'):
                continue
            if not math.isfinite(value):
                raise ValueError(name + ' 必须为有限数值')
            if not name.startswith('origin_') and value <= 0.0:
                raise ValueError(name + ' 必须大于0')
        if abs(self.config['origin_latitude_deg']) > 90.0:
            raise ValueError('原点纬度必须在-90到90度之间')
        if abs(self.config['origin_longitude_deg']) > 180.0:
            raise ValueError('原点经度必须在-180到180度之间')
        self.state = FusionState(
            self.config['max_prediction_step_sec'],
            self.config['position_drift_variance_per_sec'],
            self.config['max_fix_jump_m'], self.config['max_depth_jump_m'])
        self.samples = {'ins': None, 'dvl': None, 'ins_velocity': None,
                        'gps': None, 'rtk': None, 'depth': None}
        self.last_stamps = {}
        self.last_clock = None
        self.odometry_pub = self.create_publisher(Odometry, 'navigation/odometry', 10)
        self.pose_pub = self.create_publisher(PoseStamped, 'navigation/pose_world', 10)
        self.velocity_pub = self.create_publisher(TwistStamped, 'navigation/velocity_world', 10)
        self.quality_pub = self.create_publisher(NavigationStatus, 'navigation/quality', 10)
        self.create_subscription(Imu, 'navigation/input/ins', self.on_ins, qos_profile_sensor_data)
        self.create_subscription(TwistWithCovarianceStamped, 'navigation/input/dvl', self.on_dvl,
                                 qos_profile_sensor_data)
        self.create_subscription(TwistWithCovarianceStamped, 'navigation/input/ins_velocity',
                                 self.on_ins_velocity, qos_profile_sensor_data)
        self.create_subscription(NavSatFix, 'navigation/input/gps', self.on_gps, qos_profile_sensor_data)
        self.create_subscription(NavSatFix, 'navigation/input/rtk', self.on_rtk, qos_profile_sensor_data)
        self.create_subscription(DepthMeasurement, 'navigation/input/depth', self.on_depth,
                                 qos_profile_sensor_data)
        self.create_timer(1.0 / self.config['publish_rate_hz'], self.tick)
        if not self.config['origin_configured']:
            self.get_logger().warn('尚未配置NED地理原点：发布无效导航状态，不输出假位置')

    def now_seconds(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def read_stamp(self, message, source):
        stamp = message.header.stamp.sec + message.header.stamp.nanosec * 1e-9
        timeout = self.config['sensor_timeout_sec']
        if source == 'gps' or source == 'rtk':
            timeout = self.config['fix_timeout_sec']
        if not fresh(stamp, self.now_seconds(), timeout):
            return None
        if source in self.last_stamps and stamp <= self.last_stamps[source]:
            return None
        self.last_stamps[source] = stamp
        # 新报文无效时清掉该来源，不能继续冒用其上一条健康数据。
        self.samples[source] = None
        return stamp

    def variance(self, value, default_name):
        # 标准消息中的全零协方差常表示未知，用明确参数替代“绝对精确”。
        if not math.isfinite(value) or value < 0.0:
            raise ValueError('协方差无效')
        if value == 0.0:
            return self.config[default_name]
        return value

    def on_ins(self, message):
        stamp = self.read_stamp(message, 'ins')
        if stamp is None or message.header.frame_id != 'base_link':
            return
        q = message.orientation
        quaternion = [q.x, q.y, q.z, q.w]
        angular = [message.angular_velocity.x, message.angular_velocity.y, message.angular_velocity.z]
        if not finite_numbers(quaternion) or not finite_numbers(angular):
            return
        length = math.sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w)
        if not math.isfinite(length) or length < 1e-9:
            return
        if max(abs(angular[0]), abs(angular[1]), abs(angular[2])) > self.config['max_angular_speed_rps']:
            return
        attitude_variance = []
        angular_variance = []
        try:
            for index in (0, 4, 8):
                attitude_variance.append(self.variance(message.orientation_covariance[index], 'default_attitude_variance'))
                angular_variance.append(self.variance(message.angular_velocity_covariance[index], 'default_angular_variance'))
        except ValueError:
            return
        for index in range(4):
            quaternion[index] = quaternion[index] / length
        self.samples['ins'] = {'stamp': stamp, 'quaternion': quaternion, 'angular': angular,
                               'attitude_variance': attitude_variance, 'angular_variance': angular_variance}
        if self.config.get('synchronize_sensor_samples',False):self.tick()

    def read_velocity(self, message, source):
        stamp = self.read_stamp(message, source)
        if stamp is None or message.header.frame_id != 'base_link':
            return
        linear = message.twist.twist.linear
        values = [linear.x, linear.y, linear.z]
        if not finite_numbers(values):
            return
        if math.sqrt(linear.x * linear.x + linear.y * linear.y + linear.z * linear.z) > self.config['max_speed_mps']:
            return
        variances = []
        try:
            for index in (0, 7, 14):
                variances.append(self.variance(message.twist.covariance[index], 'default_velocity_variance'))
        except ValueError:
            return
        self.samples[source] = {'stamp': stamp, 'linear': values, 'variance': variances, 'source': source}
        if self.config.get('synchronize_sensor_samples',False):self.tick()

    def on_dvl(self, message):
        # 必须是bottom-track对地速度，不能把water-track相对水速度当作地速。
        self.read_velocity(message, 'dvl')

    def on_ins_velocity(self, message):
        # INS可能已经融合DVL，所以只作为失去DVL时的后备，不重复加权。
        self.read_velocity(message, 'ins_velocity')

    def read_fix(self, message, source):
        stamp = self.read_stamp(message, source)
        if stamp is None or message.status.status < 0 or not self.config['origin_configured']:
            return
        if not finite_numbers([message.latitude, message.longitude]):
            return
        if abs(message.latitude) > 90.0 or abs(message.longitude) > 180.0:
            return
        position = geodetic_to_ned(message.latitude, message.longitude,
                                  self.config['origin_latitude_deg'], self.config['origin_longitude_deg'],
                                  self.config['origin_altitude_m'])
        if math.hypot(position[0], position[1]) > self.config['max_local_radius_m']:
            return
        default_name = 'default_gps_variance'
        if source == 'rtk':
            default_name = 'default_rtk_variance'
        variance = self.config[default_name]
        if message.position_covariance_type != NavSatFix.COVARIANCE_TYPE_UNKNOWN:
            try:
                east_variance = self.variance(message.position_covariance[0], default_name)
                north_variance = self.variance(message.position_covariance[4], default_name)
            except ValueError:
                return
            covariance = message.position_covariance[1]
            if not math.isfinite(covariance):
                return
            # NavSatFix协方差为ENU。取水平保守上界，避免误把E/N顺序直接套成N/E。
            variance = max(east_variance, north_variance) + abs(covariance)
        self.samples[source] = {'stamp': stamp, 'position': position,
                                'variance': [variance, variance], 'source': source}
        if self.config.get('synchronize_sensor_samples',False):self.tick()

    def on_gps(self, message):
        self.read_fix(message, 'gps')

    def on_rtk(self, message):
        # RTK固定解资格由设备适配器判断；NavSatStatus本身没有RTK-fixed枚举。
        self.read_fix(message, 'rtk')

    def on_depth(self, message):
        stamp = self.read_stamp(message, 'depth')
        if stamp is None or not message.valid or message.header.frame_id != 'map_ned':
            return
        if not finite_numbers([message.depth_m, message.variance_m2]) or message.variance_m2 <= 0.0:
            return
        self.samples['depth'] = {'stamp': stamp, 'down': message.depth_m, 'variance': message.variance_m2}
        if self.config.get('synchronize_sensor_samples',False):self.tick()

    def recent_sample(self, source, now, timeout):
        sample = self.samples[source]
        if sample is None or not fresh(sample['stamp'], now, timeout):
            return None
        return sample

    def tick(self):
        now = self.now_seconds()
        if self.last_clock is not None and now < self.last_clock:
            # 仿真重置或系统时钟倒退，清除所有旧会话数据。
            self.state.interrupt(now)
            self.state.minimum_fix_time = now
            self.state.last_fix_stamp = 0.0
            self.state.last_depth_stamp = 0.0
            self.last_stamps.clear()
            for source in self.samples:
                self.samples[source] = None
        self.last_clock = now
        synchronized=self.config.get('synchronize_sensor_samples',False)
        timeout = self.config['sensor_timeout_sec']
        ins = self.recent_sample('ins', now, timeout)
        velocity = None
        if ins is not None:
            for source in ('dvl', 'ins_velocity'):
                candidate = self.recent_sample(source, now, timeout)
                if candidate is None:
                    continue
                if synchronized and abs(ins['stamp']-candidate['stamp'])>1e-8:
                    continue
                if abs(ins['stamp'] - candidate['stamp']) <= self.config['max_sensor_skew_sec']:
                    velocity = candidate
                    break
        depth = self.recent_sample('depth', now, timeout)
        if synchronized:
            # The clock can wake the timer before this packet's sensors.
            # Never relabel the preceding sensor frame with the new time.
            if ins is None or velocity is None or depth is None:return
            stamps=[ins['stamp'],velocity['stamp'],depth['stamp']]
            if max(stamps)-min(stamps)>1e-8 or abs(now-max(stamps))>1e-8:return
            previous=getattr(self,'last_synchronized_stamp',None)
            if previous is not None and abs(previous-max(stamps))<1e-8:return
        fix = self.recent_sample('rtk', now, self.config['fix_timeout_sec'])
        if fix is None:
            fix = self.recent_sample('gps', now, self.config['fix_timeout_sec'])
        valid = False
        if ins is None or velocity is None:
            self.state.interrupt(now)
            self.state.detail = 'INS姿态/角速度或对地线速度缺失、过期、时间不匹配'
        else:
            valid = self.state.update(now, ins, velocity, fix, depth)
        if valid:
            if now - self.state.last_fix_stamp > self.config['max_dead_reckoning_sec']:
                valid = False
                self.state.detail = '水平无绝对定位推算时间超限'
            if now - self.state.last_depth_stamp > self.config['max_depth_prediction_sec']:
                valid = False
                self.state.detail = '深度推算时间超限'
            if math.sqrt(max(self.state.variance)) > self.config['max_position_std_m']:
                valid = False
                self.state.detail = '位置估计不确定性超限'
        quality = NavigationStatus()
        quality.header.stamp = self.get_clock().now().to_msg()
        quality.header.frame_id = 'map_ned'
        quality.valid = valid
        quality.ins_fresh = ins is not None
        quality.velocity_fresh = velocity is not None
        quality.depth_fresh = depth is not None
        quality.horizontal_fix_fresh = fix is not None
        if velocity is not None:
            quality.velocity_source = velocity['source']
        quality.position_source = self.state.position_source
        quality.detail = self.state.detail
        self.quality_pub.publish(quality)
        if valid:
            if synchronized:self.last_synchronized_stamp=now
            self.publish_state(ins, velocity, quality.header)

    def publish_state(self, ins, velocity, header):
        message = Odometry()
        message.header = header
        message.child_frame_id = 'base_link'
        message.pose.pose.position.x = self.state.position[0]
        message.pose.pose.position.y = self.state.position[1]
        message.pose.pose.position.z = self.state.position[2]
        q = ins['quaternion']
        message.pose.pose.orientation.x = q[0]
        message.pose.pose.orientation.y = q[1]
        message.pose.pose.orientation.z = q[2]
        message.pose.pose.orientation.w = q[3]
        linear = velocity['linear']
        angular = ins['angular']
        message.twist.twist.linear.x = linear[0]
        message.twist.twist.linear.y = linear[1]
        message.twist.twist.linear.z = linear[2]
        message.twist.twist.angular.x = angular[0]
        message.twist.twist.angular.y = angular[1]
        message.twist.twist.angular.z = angular[2]
        for index in range(3):
            message.pose.covariance[index * 7] = self.state.variance[index]
            message.pose.covariance[(index + 3) * 7] = ins['attitude_variance'][index]
            message.twist.covariance[index * 7] = velocity['variance'][index]
            message.twist.covariance[(index + 3) * 7] = ins['angular_variance'][index]
        self.odometry_pub.publish(message)
        pose = PoseStamped()
        pose.header = header
        pose.pose = message.pose.pose
        self.pose_pub.publish(pose)
        world_linear = body_to_world_vector(linear, q)
        world_angular = body_to_world_vector(angular, q)
        world = TwistStamped()
        world.header = header
        world.twist.linear.x = world_linear[0]
        world.twist.linear.y = world_linear[1]
        world.twist.linear.z = world_linear[2]
        world.twist.angular.x = world_angular[0]
        world.twist.angular.y = world_angular[1]
        world.twist.angular.z = world_angular[2]
        self.velocity_pub.publish(world)


def main():
    rclpy.init()
    node = None
    try:
        node = NavigationFusion()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        import signal
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
