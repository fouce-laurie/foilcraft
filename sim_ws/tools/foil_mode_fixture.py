#!/usr/bin/env python3
"""TEST ONLY: explicit S4 authorization for initial-condition controller checks.
Never emits a transition success. Safety events latch S6 as usual.
"""
import rclpy
from rclpy.node import Node
from rclpy.clock import Clock,ClockType
from rclpy.qos import QoSProfile,DurabilityPolicy
from std_msgs.msg import String
from vehicle_interfaces.msg import ModeState,SafetyCommand,MissionStatus
class Fixture(Node):
 def __init__(self):
  super().__init__('test_only_foil_mode_fixture');self.emergency=False;self.mode='S2'
  self.pub=self.create_publisher(ModeState,'mode/current',QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL))
  self.safety=self.create_publisher(SafetyCommand,'actuators/mcu_b/command',10)
  self.create_subscription(String,'safety/event',self.on_safety,10)
  self.create_subscription(MissionStatus,'mission/status',self.on_mission,10)
  self.create_timer(.1,self.tick,clock=Clock(clock_type=ClockType.STEADY_TIME))
 def on_mission(self,msg):
  if msg.phase in ('T3','T4'):self.mode='S4'
 def on_safety(self,msg):
  if msg.data:self.emergency=True
 def tick(self):
  self.pub.publish(ModeState(state='S6' if self.emergency else self.mode,desired_mode='FOIL',navigation_enabled=not self.emergency,detail='TEST ONLY explicit S4 initial-condition fixture; no takeoff success asserted'))
  if self.emergency:
   m=SafetyCommand();m.header.stamp=self.get_clock().now().to_msg();m.header.frame_id='base_link';m.emergency_stop=True;self.safety.publish(m)
rclpy.init();node=Fixture()
try:rclpy.spin(node)
except KeyboardInterrupt:pass
finally:
 node.destroy_node()
 if rclpy.ok():rclpy.shutdown()
