"""安全监督：规划根据安全 IO、艇体状态和导航质量提出保护请求。"""

import time
import math

import rclpy
from rclpy.node import Node
from std_msgs.msg import Empty, String
from nav_msgs.msg import Odometry
from vehicle_interfaces.msg import NavigationStatus


class SafetySupervisor(Node):
    """根据导航状态执行已配置的深度和严重姿态超限保护。"""

    def __init__(self):
        super().__init__('safety_supervisor')
        self.declare_parameter('maximum_depth_m', 0.0)
        self.maximum_depth_m = float(self.get_parameter('maximum_depth_m').value)
        if not math.isfinite(self.maximum_depth_m) or self.maximum_depth_m < 0.0:
            raise ValueError('maximum_depth_m must be finite and nonnegative; 0 disables the guard')
        self.depth_fault_latched = False
        self.declare_parameter('maximum_attitude_deg', 0.0)
        self.maximum_attitude_deg = float(self.get_parameter('maximum_attitude_deg').value)
        if not math.isfinite(self.maximum_attitude_deg) or not 0 <= self.maximum_attitude_deg < 90:
            raise ValueError('maximum_attitude_deg must be in [0, 90); 0 disables the guard')
        self.attitude_fault_latched = False
        self.create_subscription(String, 'safety/reset', self.on_reset, 10)
        self.safety_status_pub = self.create_publisher(Empty, 'safety/status', 10)
        # 只有未来真实故障判据成立时才发布非空事件，空状态不能触发 S6。
        self.safety_event_pub = self.create_publisher(String, 'safety/event', 10)
        self._last_publish = 0.0
        self.create_subscription(Empty, 'sensors/safety_io', self.on_input, 10)
        self.create_subscription(NavigationStatus, 'navigation/quality', self.on_input, 10)
        self.create_subscription(Odometry, 'navigation/odometry', self.on_odometry, 10)

    def on_input(self, _message):
        now = time.monotonic()
        if now - self._last_publish < 0.5:
            return
        self._last_publish = now
        self.safety_status_pub.publish(Empty())

    def on_odometry(self, message):
        """检查姿态和 NED 深度限值；配置为零时关闭对应保护。"""
        if self.maximum_attitude_deg > 0.0 and not self.attitude_fault_latched:
            q = message.pose.pose.orientation
            norm = math.sqrt(q.x*q.x+q.y*q.y+q.z*q.z+q.w*q.w)
            if math.isfinite(norm) and norm > 1e-9:
                x,y,z,w = (v/norm for v in (q.x,q.y,q.z,q.w))
                roll = math.degrees(math.atan2(2*(w*x+y*z),1-2*(x*x+y*y)))
                pitch = math.degrees(math.asin(max(-1.,min(1.,2*(w*y-z*x)))))
                if max(abs(roll),abs(pitch)) > self.maximum_attitude_deg:
                    self.attitude_fault_latched = True
                    detail = (f'attitude limit exceeded: roll={roll:.2f} deg, '
                              f'pitch={pitch:.2f} deg > {self.maximum_attitude_deg:.2f} deg')
                    self.get_logger().error(detail)
                    self.safety_event_pub.publish(String(data=detail))
        if self.maximum_depth_m <= 0.0 or self.depth_fault_latched:
            return
        # map_ned 的 z 轴向下，因此 z 值可直接与最大深度比较。
        depth = float(message.pose.pose.position.z)
        if not math.isfinite(depth) or depth <= self.maximum_depth_m:
            return
        self.depth_fault_latched = True
        detail = (f'maximum depth exceeded: {depth:.2f} m > '
                  f'{self.maximum_depth_m:.2f} m')
        self.get_logger().error(detail)
        self.safety_event_pub.publish(String(data=detail))

    def on_reset(self, message):
        # 清除本节点的故障锁存；主状态机仍需单独满足复位条件。
        if message.data.strip():
            self.depth_fault_latched = False
            self.attitude_fault_latched = False


def main():
    rclpy.init()
    node = SafetySupervisor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        import signal
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
