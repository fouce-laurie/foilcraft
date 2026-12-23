"""Start the onboard nodes as separate functional packages."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    executables = {
        'device_io': [
            'io_gateway', 'ins_gateway', 'camera_gateway',
        ],
        'navigation': [
            'navigation_fusion', 'vehicle_state', 'path_planner',
        ],
        'mission': [
            'mode_manager', 'mission_manager',
        ],
        'control': [
            'motion_controller',
        ],
        'onboard_system': [
            'ground_link_gateway', 'safety_supervisor',
            'diagnostics_logger',
        ],
    }
    nodes = []
    for package, names in executables.items():
        for executable in names:
            parameters = []
            if executable in ('navigation_fusion', 'path_planner', 'motion_controller'):
                parameters = [LaunchConfiguration('navigation_los_params')]
            if executable == 'safety_supervisor':
                parameters = [LaunchConfiguration('navigation_los_params')]
            if executable in ('io_gateway', 'ground_link_gateway'):
                parameters = [{
                    'io_config_file': LaunchConfiguration('io_config_file'),
                }]
            if executable == 'ground_link_gateway':
                parameters[0]['navigation_config_file'] = LaunchConfiguration('navigation_los_params')
            if executable in ('io_gateway', 'ground_link_gateway'):
                parameters[0]['hardware_io_enabled'] = ParameterValue(PythonExpression([
                    "'", LaunchConfiguration('device_backend'), "' == 'hardware'"]), value_type=bool)
            if executable == 'motion_controller':
                parameters.append({'model_base_profile': LaunchConfiguration('model_base_profile'),
                                   'model_overrides_file': LaunchConfiguration('model_overrides_file')})
            if executable == 'mode_manager':
                parameters = [{'transition_timeout_sec': LaunchConfiguration('mode_transition_timeout_sec'),
                               'exit_timeout_sec': LaunchConfiguration('mode_exit_timeout_sec')}]
            if executable == 'camera_gateway':
                parameters = [{
                    'calibration_file': LaunchConfiguration('camera_calibration_file'),
                    'device_index': LaunchConfiguration('camera_device_index'),
                    'record_enabled': LaunchConfiguration('camera_record_enabled'),
                    'record_dir': LaunchConfiguration('camera_record_dir'),
                }]
            condition = None
            if executable == 'ins_gateway':
                parameters = [{'io_config_file': LaunchConfiguration('io_config_file')}]
                condition = IfCondition(PythonExpression([
                    "'", LaunchConfiguration('device_backend'), "' == 'hardware' and '",
                    LaunchConfiguration('ins_enabled'), "'.lower() == 'true'"]))
            if executable == 'camera_gateway':
                condition = IfCondition(LaunchConfiguration('camera_enabled'))
            nodes.append(Node(package=package, executable=executable, condition=condition,
                              parameters=parameters, output='screen'))
    return LaunchDescription([
        DeclareLaunchArgument('device_backend', default_value='hardware', choices=['hardware', 'external']),
        DeclareLaunchArgument('io_config_file', default_value=PathJoinSubstitution([
            FindPackageShare('device_io'), 'config', 'io.yaml'])),
        DeclareLaunchArgument('ins_enabled', default_value='false',
                              description='Start HiPNUC HI91/HI83 gateway; configure ins_gateway in io.yaml.'),
        DeclareLaunchArgument('mode_transition_timeout_sec', default_value='60.0'),
        DeclareLaunchArgument('mode_exit_timeout_sec', default_value='300.0'),
        DeclareLaunchArgument('model_overrides_file', default_value=''),
        DeclareLaunchArgument('model_base_profile', default_value=PathJoinSubstitution([
            FindPackageShare('auv14_model'), 'data', 'v15_nominal.json'])),
        DeclareLaunchArgument('camera_enabled', default_value='true'),
        DeclareLaunchArgument('navigation_los_params', default_value=PathJoinSubstitution([
            FindPackageShare('onboard_bringup'), 'config', 'navigation_los.yaml'])),
        DeclareLaunchArgument('camera_calibration_file', default_value=''),
        DeclareLaunchArgument('camera_device_index', default_value='0'),
        DeclareLaunchArgument('camera_record_enabled', default_value='false'),
        DeclareLaunchArgument('camera_record_dir', default_value='camera_recordings'),
        *nodes,
    ])
