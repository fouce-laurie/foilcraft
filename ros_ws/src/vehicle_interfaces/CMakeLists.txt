cmake_minimum_required(VERSION 3.8)
project(vehicle_interfaces)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/ActuatorCommand.msg"
  "msg/ActuatorFeedback.msg"
  "msg/BallastCommand.msg"
  "msg/BallastState.msg"
  "msg/SafetyCommand.msg"
  "msg/DepthMeasurement.msg"
  "msg/NavigationStatus.msg"
  "msg/VehicleState.msg"
  "msg/LosGuidance.msg"
  "srv/SetLosGuidance.srv"
  "msg/Waypoint.msg"
  "msg/WaypointMission.msg"
  "msg/WaypointTarget.msg"
  "msg/MissionStatus.msg"
  "msg/MissionRegistrationAck.msg"
  "msg/ModeState.msg"
  "msg/ModeIntent.msg"
  "msg/ModeReadiness.msg"
  "msg/ModeTransitionRequest.msg"
  "msg/ModeTransitionResult.msg"
  DEPENDENCIES std_msgs nav_msgs sensor_msgs
)
ament_export_dependencies(rosidl_default_runtime)
ament_package()
