#!/usr/bin/env python3
"""TEST ONLY: seed S4 authority, then use the real mode manager and S5 handshake.

This fixture cannot validate natural takeoff. It never emits transition results.
"""
import rclpy
from mission.mode_manager import ModeManager
from std_msgs.msg import Empty

rclpy.init()
node = ModeManager()
node.machine.state = 'S4'
node.machine.desired_mode = 'FOIL'
node.machine.detail = 'TEST ONLY measured S4 seed; real S5 requests and completion gates'
node.publish_state()


def start_recorded_reentry(_):
    # Only this explicit diagnostic trigger may replace the initial authority.
    # Give the restored sensor frame a fresh ID; no controller memory from the
    # backend's default startup pose may survive into the recorded S4 case.
    if node.machine.state != 'S4':
        return
    request=node.machine.begin_exit('TEST ONLY fresh recovery from restored S4 sensor state')
    node.publish_state()
    node.publish_request(request)


node.create_subscription(Empty, '/test/start_recorded_reentry', start_recorded_reentry, 10)
try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
