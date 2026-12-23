"""主模态管理：任务提意图，外部报告转换完成，安全事件抢占。"""

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from std_msgs.msg import String
from vehicle_interfaces.msg import (ModeIntent, ModeReadiness, ModeState,
                                    ModeTransitionRequest, ModeTransitionResult, SafetyCommand)

from .main_mode import MainMode


class ModeManager(Node):
    """只维护 S1~S6 主状态；不模拟次级动作或伪造设备反馈。"""

    def __init__(self):
        super().__init__('mode_manager')
        self.declare_parameter('transition_timeout_sec', 60.0)
        self.declare_parameter('exit_timeout_sec', 300.0)
        self.machine = MainMode(clock=lambda: self.get_clock().now().nanoseconds * 1e-9)
        self.current_request = None
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.mode_pub = self.create_publisher(ModeState, 'mode/current', latched)
        self.request_pub = self.create_publisher(ModeTransitionRequest, 'mode/transition_request', 10)
        self.safety_command_pub = self.create_publisher(SafetyCommand, 'actuators/mcu_b/command', 10)
        self.create_subscription(ModeIntent, 'mission/mode_intent', self.on_intent, 10)
        self.create_subscription(ModeReadiness, 'mode/readiness', self.on_readiness, 10)
        self.create_subscription(ModeTransitionResult, 'mode/transition_result', self.on_result, 10)
        self.create_subscription(String, 'safety/event', self.on_emergency, 10)
        self.create_subscription(String, 'safety/reset', self.on_reset, 10)
        self.timer = self.create_timer(1.0, self.heartbeat)
        self.publish_state()

    def on_intent(self, message):
        before = (self.machine.state, self.machine.desired_mode,
                  self.machine.mission_id, self.machine.pending_id, self.machine.detail)
        try:
            request = self.machine.set_intent(message.mission_id, message.target_mode)
        except ValueError as error:
            self.get_logger().warn(str(error))
            return
        after = (self.machine.state, self.machine.desired_mode,
                 self.machine.mission_id, self.machine.pending_id, self.machine.detail)
        # 任务管理器收到状态后会重发意图；状态不变时不立即重发，避免消息循环。
        # 定时心跳仍会每秒刷新一次状态。
        if after != before:
            self.publish_state()
        self.publish_request(request)

    def on_readiness(self, message):
        before = (self.machine.state, self.machine.pending_id, self.machine.detail)
        request = self.machine.set_readiness(message.auv_ready)
        if (self.machine.state, self.machine.pending_id, self.machine.detail) != before:
            self.publish_state()
        self.publish_request(request)

    def on_result(self, message):
        if self.machine.finish(message.transition_id, message.succeeded, message.detail):
            self.current_request = None
            self.publish_state()
            self.publish_pending()
        else:
            self.get_logger().warn('忽略无匹配转换 ID 的结果')

    def on_emergency(self, message):
        # 空字符串不代表故障；普通 safety/status 空消息不接入此入口。
        if message.data and self.machine.emergency(message.data):
            self.current_request = None
            # S6 立即下发停止，不等待下一个运动控制周期。
            command = SafetyCommand()
            command.header.stamp = self.get_clock().now().to_msg()
            command.emergency_stop = True
            self.safety_command_pub.publish(command)
            self.publish_state()

    def on_reset(self, message):
        if not message.data.strip():
            return
        if not self.machine.request_reset():
            self.get_logger().warn('忽略复位请求：当前不在 S6 应急状态')
            return
        # 复位请求本身不代表故障已消除；S6 仍等待后续的新鲜就绪反馈。
        command = SafetyCommand()
        command.header.stamp = self.get_clock().now().to_msg()
        command.header.frame_id = 'base_link'
        command.emergency_stop = False
        self.safety_command_pub.publish(command)
        self.publish_state()

    def publish_request(self, request):
        if request is None:
            return
        self.current_request = request
        message = ModeTransitionRequest()
        message.transition_id, message.from_state, message.to_state, message.mission_id = request
        self.request_pub.publish(message)

    def heartbeat(self):
        if self.machine.expire(float(self.get_parameter('transition_timeout_sec').value),
                               float(self.get_parameter('exit_timeout_sec').value)):
            self.current_request = None
        self.publish_state()
        self.publish_pending()

    def publish_pending(self):
        if self.machine.pending_id:
            self.publish_request((self.machine.pending_id, self.machine.state,
                self.machine.pending_to, self.machine.mission_id))

    def publish_state(self):
        message = ModeState()
        message.state = self.machine.state
        message.desired_mode = self.machine.desired_mode
        message.navigation_enabled = self.machine.navigation_enabled
        message.detail = self.machine.detail
        message.transition_id = self.machine.pending_id
        message.controlled_exit = self.machine.controlled_exit
        self.mode_pub.publish(message)


def main():
    rclpy.init()
    node = ModeManager()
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
