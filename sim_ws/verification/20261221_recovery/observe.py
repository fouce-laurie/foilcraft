"""Passive ROS evidence for a single simulation domain. Never publishes commands."""
import json,sys,time,rclpy
from pathlib import Path
from nav_msgs.msg import Path as Track,Odometry
from vehicle_interfaces.msg import ActuatorCommand,ActuatorFeedback,BallastState,BallastCommand,ModeTransitionRequest,ModeTransitionResult,LosGuidance,ModeState
from std_msgs.msg import String
from rosidl_runtime_py.convert import message_to_ordereddict
rclpy.init()
node=rclpy.create_node('recovery_observer')
folder=Path(sys.argv[1])
last=time.monotonic();start=last
with (folder/'observed.jsonl').open('x',buffering=1) as stream:
 def log(topic,msg):
  global last
  last=time.monotonic()
  if topic=='/planning/path' and len(msg.poses)!=49:return
  stream.write(json.dumps([last-start,topic,message_to_ordereddict(msg)],ensure_ascii=False)+'\n')
 for topic,kind in [('/control/status',String),('/mode/current',ModeState),('/planning/path',Track),('/planning/los_guidance',LosGuidance),('/navigation/odometry',Odometry),('/actuators/mcu_a/command',ActuatorCommand),('/actuators/feedback',ActuatorFeedback),('/ballast/state',BallastState),('/ballast/command',BallastCommand),('/mode/transition_request',ModeTransitionRequest),('/mode/transition_result',ModeTransitionResult),('/safety/event',String)]:
  node.create_subscription(kind,topic,lambda msg,k=topic:log(k,msg),30)
 while time.monotonic()-last<60 and time.monotonic()-start<850 and not (folder/'01_baseline_takeoff/result.json').exists():rclpy.spin_once(node,timeout_sec=.2)
node.destroy_node();rclpy.shutdown()
