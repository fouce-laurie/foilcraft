"""Original V14 + device adapter + existing onboard stack and web console."""
import os
from pathlib import Path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument,ExecuteProcess,IncludeLaunchDescription,OpaqueFunction,RegisterEventHandler,EmitEvent
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node,SetParameter
from ament_index_python.packages import get_package_share_directory


def start(context):
    root=Path(LaunchConfiguration('repository_root').perform(context)).resolve()
    headless=LaunchConfiguration('headless').perform(context)=='true'
    port=int(LaunchConfiguration('backend_port').perform(context));web=int(LaunchConfiguration('web_port').perform(context))
    if not 1024<=port<=65535 or not 1024<=web<=65535 or port==web:raise ValueError('Choose distinct backend and web ports in 1024..65535')
    share=Path(get_package_share_directory('v14_native_bridge'));onboard=Path(get_package_share_directory('onboard_bringup'))
    backend=ExecuteProcess(cmd=['bash',str(root/'sim_ws/tools/run_native.sh'),'--no-browser','--port',str(port),*(['--no-viewer'] if headless else [])],additional_env={'V14_ROS_BRIDGE':'1','V14_WEB_PORT':str(web)},output='screen')
    return [SetParameter('use_sim_time',True),
        RegisterEventHandler(OnProcessExit(target_action=backend,on_exit=[EmitEvent(event=Shutdown(reason='V14 backend exited'))])),backend,
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(onboard/'launch/onboard.launch.py')),launch_arguments={
            'device_backend':'external','io_config_file':LaunchConfiguration('io_config_file').perform(context),'camera_enabled':'false','navigation_los_params':LaunchConfiguration('controller_profile').perform(context),
            'mode_transition_timeout_sec':LaunchConfiguration('transition_timeout_sec').perform(context),
            'mode_exit_timeout_sec':LaunchConfiguration('exit_timeout_sec').perform(context),
            'model_base_profile':'',
            'model_overrides_file':LaunchConfiguration('model_overrides_file').perform(context)}.items()),
        Node(package='ground_station_web',executable='ground_station_web',parameters=[{'simulation_url':f'http://127.0.0.1:{port}','port':web,'use_sim_time':True}],output='screen')]


def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument('repository_root',default_value=os.environ.get('FOILCRAFT_ROOT','')),
        DeclareLaunchArgument('io_config_file',default_value=str(Path(get_package_share_directory('device_io'))/'config/io.yaml')),
        DeclareLaunchArgument('backend_port',default_value='8140'),DeclareLaunchArgument('web_port',default_value='8765'),
        DeclareLaunchArgument('transition_timeout_sec',default_value='150.0'),
        DeclareLaunchArgument('exit_timeout_sec',default_value='300.0'),
        DeclareLaunchArgument('model_overrides_file',default_value=str(
            Path(get_package_share_directory('auv14_model'))/'data/v15_nominal.json'
            if os.environ.get('FOIL_MODEL_VERSION','15')=='15' else
            Path(get_package_share_directory('v14_native_bridge'))/'config/v14_nominal.yaml')),
        DeclareLaunchArgument('controller_profile',default_value=str(
            Path(get_package_share_directory('v14_native_bridge'))/'config'/
            ('native_v15.yaml' if os.environ.get('FOIL_MODEL_VERSION','15')=='15' else 'native_ros.yaml'))),
        DeclareLaunchArgument('headless',default_value='false'),OpaqueFunction(function=start)])
