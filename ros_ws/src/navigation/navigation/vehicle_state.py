"""汇总各数据源的最新消息，并分别标记其是否有效。"""

import json
import math

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from sensor_msgs.msg import BatteryState, JointState
from std_msgs.msg import String
from vehicle_interfaces.msg import ActuatorFeedback, BallastState, NavigationStatus, VehicleState as VehicleStateMsg


class VehicleState(Node):
    def __init__(self):
        super().__init__('vehicle_state')
        self.declare_parameter('publish_rate_hz', 2.0)
        self.declare_parameter('source_timeout_sec', 1.0)
        rate = float(self.get_parameter('publish_rate_hz').value)
        self.timeout = float(self.get_parameter('source_timeout_sec').value)
        if not all(math.isfinite(v) and v > 0 for v in (rate, self.timeout)):
            raise ValueError('vehicle state rate and timeout must be positive and finite')
        self.samples = {}
        self.publisher = self.create_publisher(VehicleStateMsg, 'state/vehicle', 10)
        for kind, topic, key in (
            (Odometry, 'navigation/odometry', 'navigation'),
            (NavigationStatus, 'navigation/quality', 'navigation_quality'),
            (ActuatorFeedback, 'actuators/feedback', 'actuator'),
            (BallastState, 'ballast/state', 'ballast'),
            (JointState, 'io/mcu_a/mechanism', 'mechanism'),
            (BatteryState, 'io/mcu_a/battery', 'battery'),
            (String, 'io/mcu_b/power', 'power'),
            (String, 'io/mcu_b/safety_io', 'safety_io'),
        ):
            self.create_subscription(kind, topic, lambda msg, k=key: self.remember(k, msg), 10)
        self.create_timer(1.0 / rate, self.publish_snapshot)

    def remember(self, key, message):
        self.samples[key] = message

    def fresh(self, stamp, now):
        return math.isfinite(stamp) and stamp > 0 and 0 <= now - stamp <= self.timeout

    def publish_snapshot(self):
        now = self.get_clock().now()
        seconds = now.nanoseconds * 1e-9
        snapshot = VehicleStateMsg()
        snapshot.header.stamp = now.to_msg()
        snapshot.header.frame_id = 'base_link'
        for key in ('navigation', 'navigation_quality', 'actuator', 'ballast', 'mechanism', 'battery'):
            message = self.samples.get(key)
            if message is not None:
                setattr(snapshot, key, message)

        # 各来源独立检查时间戳和坐标系，避免一个过期来源影响其他来源。
        def stamped(key, frame=None):
            message = self.samples.get(key)
            if message is None or (frame is not None and message.header.frame_id != frame):
                return False
            stamp = message.header.stamp
            return self.fresh(stamp.sec + stamp.nanosec * 1e-9, seconds)

        nav = self.samples.get('navigation')
        quality = self.samples.get('navigation_quality')
        snapshot.navigation_valid = bool(stamped('navigation', 'map_ned') and
            nav.child_frame_id == 'base_link' and stamped('navigation_quality', 'map_ned') and quality.valid)
        for key in ('actuator', 'ballast'):
            message = self.samples.get(key)
            setattr(snapshot, key + '_valid', bool(stamped(key, 'base_link') and message.valid))
        joint = self.samples.get('mechanism')
        snapshot.mechanism_valid = bool(stamped('mechanism', 'base_link') and joint.name and
            len(joint.name) == len(joint.position) and all(math.isfinite(v) for v in joint.position))
        battery = self.samples.get('battery')
        snapshot.battery_valid = bool(stamped('battery') and battery.present and
            all(math.isfinite(v) for v in (battery.voltage, battery.current, battery.percentage, battery.temperature)))
        for key in ('power', 'safety_io'):
            message = self.samples.get(key)
            if message is None:
                continue
            setattr(snapshot, key + '_json', message.data)
            try:
                # JSON 数据还需确认协议已核实，并以接收时间检查时效。
                envelope = json.loads(message.data)
                valid = (envelope.get('protocol_confirmed') is True and isinstance(envelope.get('body'), dict)
                         and self.fresh(float(envelope['receipt_stamp_sec']), seconds))
            except (ValueError, TypeError, KeyError, AttributeError):
                valid = False
            setattr(snapshot, key + '_valid', bool(valid))
        self.publisher.publish(snapshot)


def main():
    rclpy.init()
    node = VehicleState()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # launch may forward SIGINT again while resources are being closed.
        import signal
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
