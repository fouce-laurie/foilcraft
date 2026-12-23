"""Deploy the controller stack with the device_io host or external device drivers."""
import os
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription,
                            SetEnvironmentVariable)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('onboard_bringup')
    return LaunchDescription([
        # ROS Humble's SciPy binary is paired with Ubuntu's NumPy package;
        # prevent user-site wheels from silently shadowing that runtime pair.
        SetEnvironmentVariable('PYTHONPATH', os.pathsep.join(filter(None, [
            '/usr/lib/python3/dist-packages', os.environ.get('PYTHONPATH', '')]))),
        DeclareLaunchArgument('params_file', default_value=PathJoinSubstitution([
            share, 'config', 'hardware.yaml'])),
        DeclareLaunchArgument('model_overrides_file', default_value=PathJoinSubstitution([
            share, 'config', 'model_calibration.yaml'])),
        DeclareLaunchArgument('device_backend', default_value='hardware',
                              choices=['external', 'hardware']),
        DeclareLaunchArgument('io_config_file', default_value=PathJoinSubstitution([
            FindPackageShare('device_io'), 'config', 'io.yaml'])),
        DeclareLaunchArgument('ins_enabled', default_value='false'),
        DeclareLaunchArgument('camera_enabled', default_value='false'),
        DeclareLaunchArgument('web_ui', default_value='true'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(PathJoinSubstitution([
            share, 'launch', 'onboard.launch.py'])), launch_arguments={
                'device_backend': LaunchConfiguration('device_backend'),
                'io_config_file': LaunchConfiguration('io_config_file'),
                'ins_enabled': LaunchConfiguration('ins_enabled'),
                'camera_enabled': LaunchConfiguration('camera_enabled'),
                'navigation_los_params': LaunchConfiguration('params_file'),
                'model_overrides_file': LaunchConfiguration('model_overrides_file'),
            }.items()),
        Node(package='ground_station_web', executable='ground_station_web',
             condition=IfCondition(LaunchConfiguration('web_ui')), output='screen'),
    ])
