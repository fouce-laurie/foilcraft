# 机载 ROS 2 Topic 端点清单

本表由 [generate_info_flow.py](../ros_ws/tools/generate_info_flow.py) 扫描统一启动文件和节点源码生成。共 **13 个候选节点、71 个静态命名 Topic**。

**“发布者”只说明源码声明了端点，不代表该节点已产生有效业务消息。**“外部输入／待接入”表示扫描范围内未发现发布者；“开放输出”表示当前无内部订阅者。包含可选网页、惯导、相机及 io_gateway 内部组件。动态拼接的 MCU、ESC 等端点、仿真桥和服务未计入。实际 DDS 连接、QoS 和消息内容仍需在运行环境检查。

LOS 控制参考通过服务 `/control/set_los_guidance` 从 path_planner 发往 motion_controller。话题 `/planning/los_guidance` 用于观测。

## 地面与任务

| Topic | 发布者 | 订阅者 |
|---|---|---|
| `/ground/command_report` | `ground_link_gateway` | 开放输出 |
| `/ground/decoded_control` | `ground_link_gateway` | 开放输出 |
| `/ground/link_status` | `ground_link_gateway` | 开放输出 |
| `/ground/rx_bytes` | 外部输入／待接入 | `io_gateway` |
| `/ground/task_registration` | 外部输入／待接入 | `ground_link_gateway` |
| `/ground/task_registration_ack` | `ground_link_gateway` | 开放输出 |
| `/ground/tx_bytes` | `io_gateway` | 开放输出 |
| `/mission/cancel` | `ground_station_web` | `mission_manager` |
| `/mission/mode_intent` | `mission_manager` | `mode_manager`, `path_planner` |
| `/mission/register` | `ground_link_gateway`, `ground_station_web` | `mission_manager` |
| `/mission/registration_ack` | `mission_manager` | `ground_link_gateway`, `ground_station_web` |
| `/mission/status` | `mission_manager` | `diagnostics_logger`, `ground_station_web` |
| `/task/waypoint_target` | `mission_manager` | `path_planner` |

## 模态、规划与控制

| Topic | 发布者 | 订阅者 |
|---|---|---|
| `/actuators/feedback` | 外部输入／待接入 | `ground_station_web`, `motion_controller` |
| `/actuators/mcu_a/command` | `motion_controller` | `ground_link_gateway`, `io_gateway` |
| `/actuators/mcu_b/command` | `mode_manager`, `motion_controller` | `io_gateway` |
| `/mode/current` | `mode_manager` | `ground_station_web`, `mission_manager`, `motion_controller`, `path_planner` |
| `/mode/readiness` | `ground_station_web` | `ground_station_web`, `mode_manager` |
| `/mode/transition_request` | `mode_manager` | `motion_controller` |
| `/mode/transition_result` | `motion_controller` | `mode_manager` |
| `/planning/los_guidance` | `path_planner` | `ground_link_gateway`, `ground_station_web` |
| `/planning/path` | `path_planner` | `ground_station_web` |

## 设备与导航

| Topic | 发布者 | 订阅者 |
|---|---|---|
| `/navigation/input/depth` | `io_gateway` | `navigation_fusion` |
| `/navigation/input/dvl` | 外部输入／待接入 | `navigation_fusion` |
| `/navigation/input/dvl_current` | 外部输入／待接入 | `ground_station_web`, `motion_controller` |
| `/navigation/input/gps` | 外部输入／待接入 | `navigation_fusion` |
| `/navigation/input/ins` | `ins_gateway` | `navigation_fusion` |
| `/navigation/input/ins_velocity` | 外部输入／待接入 | `navigation_fusion` |
| `/navigation/input/rtk` | 外部输入／待接入 | `navigation_fusion` |
| `/navigation/odometry` | `navigation_fusion` | `ground_link_gateway`, `ground_station_web`, `motion_controller`, `safety_supervisor` |
| `/navigation/pose_world` | `navigation_fusion` | `ground_station_web`, `mission_manager`, `path_planner` |
| `/navigation/quality` | `navigation_fusion` | `diagnostics_logger`, `ground_link_gateway`, `ground_station_web`, `mission_manager`, `motion_controller`, `path_planner`, `safety_supervisor` |
| `/navigation/velocity_world` | `navigation_fusion` | `path_planner` |
| `/sensors/depth` | `io_gateway` | 开放输出 |
| `/sensors/ins` | `ins_gateway` | 开放输出 |
| `/sensors/power` | 外部输入／待接入 | `diagnostics_logger` |
| `/sensors/propulsion` | 外部输入／待接入 | `diagnostics_logger` |
| `/sensors/safety_io` | 外部输入／待接入 | `safety_supervisor` |
| `/sensors/water_temperature` | `io_gateway` | 开放输出 |
| `/state/vehicle` | `vehicle_state` | 开放输出 |

## 相机

| Topic | 发布者 | 订阅者 |
|---|---|---|
| `/sensors/camera/camera_info` | `camera_gateway` | 开放输出 |
| `/sensors/camera/camera_info_rect` | `camera_gateway` | 开放输出 |
| `/sensors/camera/image_raw` | `camera_gateway` | 开放输出 |
| `/sensors/camera/image_rect` | `camera_gateway` | 开放输出 |

## 安全与诊断

| Topic | 发布者 | 订阅者 |
|---|---|---|
| `//stonefish/odometry` | 外部输入／待接入 | `ground_station_web` |
| `/ballast/command` | `motion_controller` | 开放输出 |
| `/ballast/control_status` | `motion_controller` | `ground_station_web` |
| `/ballast/state` | 外部输入／待接入 | `ground_station_web`, `motion_controller` |
| `/control/foil_available` | `motion_controller` | `ground_station_web`, `mission_manager` |
| `/control/foil_depth` | `motion_controller` | `ground_station_web` |
| `/control/parameters` | `path_planner` | `ground_station_web` |
| `/control/status` | `motion_controller` | `ground_station_web` |
| `/control/telemetry` | `motion_controller` | `ground_station_web` |
| `/diagnostics/status` | `diagnostics_logger` | 开放输出 |
| `/io/ground/request` | `io_gateway` | `ground_link_gateway` |
| `/io/ground/response` | `ground_link_gateway` | `io_gateway` |
| `/io/ground/status` | `io_gateway` | `ground_link_gateway` |
| `/io/ground/telemetry` | `ground_link_gateway` | `io_gateway` |
| `/io/ins/rx` | `ins_gateway` | 开放输出 |
| `/io/ins/status` | `ins_gateway` | 开放输出 |
| `/io/ins/telemetry` | `ins_gateway` | 开放输出 |
| `/io/mcu_a/battery` | `io_gateway` | 开放输出 |
| `/io/mcu_a/mechanism` | `io_gateway` | 开放输出 |
| `/io/mcu_b/power` | `io_gateway` | 开放输出 |
| `/io/mcu_b/safety_io` | `io_gateway` | 开放输出 |
| `/io/sensor_readings` | `io_gateway` | 开放输出 |
| `/link/status` | `ground_link_gateway` | `diagnostics_logger` |
| `/safety/event` | `ground_link_gateway`, `safety_supervisor` | `ground_station_web`, `mode_manager`, `motion_controller` |
| `/safety/reset` | `ground_station_web` | `mode_manager`, `motion_controller`, `safety_supervisor` |
| `/safety/status` | `safety_supervisor` | `diagnostics_logger` |
| `/simulation/native_status` | 外部输入／待接入 | `ground_station_web` |
