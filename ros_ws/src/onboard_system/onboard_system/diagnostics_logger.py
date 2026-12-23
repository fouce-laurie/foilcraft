"""诊断记录：规划汇集导航、安全、任务、电源和链路诊断信息。"""

import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import Empty
from vehicle_interfaces.msg import MissionStatus, NavigationStatus


class DiagnosticsLogger(Node):
    """当前仅收发空消息，尚未接入实际设备或业务算法。"""

    def __init__(self):
        super().__init__('diagnostics_logger')
        self.diagnostics_status_pub = self.create_publisher(Empty, 'diagnostics/status', 10)
        self._last_publish = 0.0
        self.create_subscription(NavigationStatus, 'navigation/quality', self.on_input, 10)
        self.create_subscription(Empty, 'safety/status', self.on_input, 10)
        self.create_subscription(MissionStatus, 'mission/status', self.on_input, 10)
        self.create_subscription(Empty, 'sensors/power', self.on_input, 10)
        self.create_subscription(Empty, 'sensors/propulsion', self.on_input, 10)
        self.create_subscription(Empty, 'link/status', self.on_input, 10)

    def on_input(self, _message):
        now = time.monotonic()
        if now - self._last_publish < 0.5:
            return
        self._last_publish = now
        self.diagnostics_status_pub.publish(Empty())


def main():
    rclpy.init()
    node = DiagnosticsLogger()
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
