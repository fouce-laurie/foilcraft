"""TEST ONLY: S4 initial-condition check; replaces mode authority, not control.

This cannot establish S3->S4 takeoff success. Original navigation, mission,
LOS, motion controller, safety and original V14 plant remain active.
"""
import os
from pathlib import Path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument,ExecuteProcess,OpaqueFunction,RegisterEventHandler,EmitEvent
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node,SetParameter
from ament_index_python.packages import get_package_share_directory

def start(context):
 root=Path(os.environ['FOILCRAFT_ROOT']);share=Path(get_package_share_directory('v14_native_bridge'))
 port=LaunchConfiguration('backend_port').perform(context);web=int(LaunchConfiguration('web_port').perform(context))
 backend=ExecuteProcess(cmd=['bash',str(root/'sim_ws/tools/run_native.sh'),'--no-viewer','--no-browser','--port',port],additional_env={'V14_ROS_BRIDGE':'1','V14_WEB_PORT':str(web)},output='screen')
 nodes=[]
 for package,executables in {'navigation':['navigation_fusion','vehicle_state', 'path_planner'],'mission':['mission_manager'],'control':['motion_controller'],'onboard_system':['safety_supervisor','diagnostics_logger']}.items():
  for name in executables:
   params=[LaunchConfiguration('controller_profile').perform(context)] if name in ('navigation_fusion','path_planner','motion_controller','safety_supervisor') else []
   if name=='motion_controller':params.append({'model_overrides_file':LaunchConfiguration('model_overrides_file').perform(context)})
   nodes.append(Node(package=package,executable=name,parameters=params,output='screen'))
 return [SetParameter('use_sim_time',True),*([backend,RegisterEventHandler(OnProcessExit(target_action=backend,on_exit=[EmitEvent(event=Shutdown(reason='test backend exited'))]))] if LaunchConfiguration('external_backend').perform(context)!='true' else []),*nodes,
  ExecuteProcess(cmd=['/usr/bin/python3',str(root/'sim_ws/tools'/('reentry_mode_fixture.py' if LaunchConfiguration('reentry_fixture').perform(context)=='true' else 'foil_mode_fixture.py')),'--ros-args','-p','use_sim_time:=true',*(['-p','exit_timeout_sec:=300.0'] if LaunchConfiguration('reentry_fixture').perform(context)=='true' else [])],output='screen'),
  Node(package='ground_station_web',executable='ground_station_web',parameters=[{'port':web,'simulation_url':f'http://127.0.0.1:{port}'}],output='screen')]
def generate_launch_description():return LaunchDescription([DeclareLaunchArgument('controller_profile',default_value=str(Path(get_package_share_directory('v14_native_bridge'))/'config/native_ros.yaml')),DeclareLaunchArgument('external_backend',default_value='false'),DeclareLaunchArgument('reentry_fixture',default_value='false'),DeclareLaunchArgument('model_overrides_file',default_value=str(Path(get_package_share_directory('v14_native_bridge'))/'config/v14_nominal.yaml')),DeclareLaunchArgument('backend_port',default_value='8150'),DeclareLaunchArgument('web_port',default_value='8775'),OpaqueFunction(function=start)])
