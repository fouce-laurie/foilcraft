# 实艇接手、配置与联调指南

这份指南供接手人员在艇载计算机上安装软件、配置参数，以及连接传感器和地面站时使用。

目前程序已有导航、任务、控制、设备 IO 和网页地面站。MCU、惯导、电调和测控链路已有软件接口，实际艇体的地址、安装方向、参数和协议还需要现场核对。控制器输出转速（RPM），电调使用 PWM 或推力命令，两者之间目前还没有接通；机构和压载反馈、安全链也需要接入和实测。因此，现阶段可以先安装软件、读取设备数据并进行台架联调，自主推进需要先完成这些工作。

## 先读哪些资料

1. [真机部署](DEPLOYMENT.md)：目标机依赖、构建、启动参数及交付边界。
2. [设备 IO](../src/device_io/README.md)：真实连接拓扑、MCU、独立传感器、惯导、地面链路和电调；第 5、6、7 节有回环命令及已知缺口。
3. [接口契约](INTERFACES.md)：Topic、消息、坐标、单位和反馈要求；消息定义以 `src/vehicle_interfaces/msg/` 为准。
4. [传感器映射](../src/device_io/docs/SENSOR_MAPPING.md)、[双仓说明](TWO_CHAMBER_BALLAST.md)、[共享模型](../src/auv14_model/README.md)：分别核对传感器协议、压载和模型标定。
5. [VehicleState](VEHICLE_STATE.md)：状态汇总及有效性。它提供诊断快照，不代替安全判断。

## 部署及只读检查

艇载计算机使用 Ubuntu 22.04 和 ROS 2 Humble。先将 `ros_ws/` 与 `docs/auv_model_v15/` 按仓库层级交付，或导出 `V15_SOURCE` 指向后者。在目标机打开终端，进入 `ros_ws` 目录，安装依赖、构建程序并复制一份现场配置：

```bash
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
bash tools/build_hardware.sh
mkdir -p "$HOME/foilcraft_config"
cp -n src/onboard_bringup/config/hardware.yaml "$HOME/foilcraft_config/hardware.yaml"
cp -n src/onboard_bringup/config/model_calibration.yaml "$HOME/foilcraft_config/model_calibration.yaml"
cp -n src/device_io/config/io.yaml "$HOME/foilcraft_config/io.yaml"
```

首次连接时物理隔离推进和机构动力，确认急停可用。保留旧现场文件时尤其要复查开关。新模板默认关闭普通控制、水翼、排水、设备写入和地面链路。检查脚本只读取指定文件，退出码 0 表示所查开关关闭，1 表示存在风险项，2 表示读取或结构错误。它不验证传感器质量、标定或运行时覆盖。电调和独立传感器仍可能发送读请求。

```bash
python3 tools/check_bench.py --hardware "$HOME/foilcraft_config/hardware.yaml" \
  --io "$HOME/foilcraft_config/io.yaml" && \
bash tools/run_hardware.sh \
  params_file:=$HOME/foilcraft_config/hardware.yaml \
  model_overrides_file:=$HOME/foilcraft_config/model_calibration.yaml \
  io_config_file:=$HOME/foilcraft_config/io.yaml
```

惯导完成下述配置后可追加 `ins_enabled:=true`。另一终端 source 同一 ROS 环境和 `ros_ws/install/setup.bash`，用 `ros2 node list`、`ros2 topic list` 及 `ros2 param get /motion_controller enable_control` 核查实际启动状态。随后查看各设备的数据和有效标志。保存现场配置、设备固件版本和联调日志，方便之后复现。

## 需要配置或标定什么

| 位置 | 内容和处理方式 |
|---|---|
| `hardware.yaml` 的 `navigation_fusion` | 配置实际 NED 原点；根据传感器实测频率、延迟、失联表现和定位质量核对超时、偏差及跳变门限。确认单位、坐标与数据来源后再设置 `origin_configured`。 |
| `hardware.yaml` 的 `path_planner` | `cruise_speed_mps`、`lookahead_m`、`slowdown_distance_m` 是航速、前视和减速距离。先根据试验水域、艇体速度及转弯能力确定，再在受控测试中逐项调整。其他参数及运行时允许范围以源码和节点参数为准。 |
| `hardware.yaml` 的 `motion_controller` | `depth_kp`/`depth_kd`、`yaw_kp`/`yaw_kd` 是深度和航向反馈增益；`speed_acceleration_gain`/`speed_acceleration_limit` 控制速度误差到加速度目标的响应及限幅。模板值是参考值，尚未按实艇整定。台架和实艇调试时记录响应，每次调整一组参数；目前没有实艇整定数值和完整步骤。 |
| `model_calibration.yaml` | 当前为空映射，使用未标定参考模型。依据实测质量、重心、浮力、几何、翼舵零位和推进特性填写覆盖；字段层级见 `auv14/default_parameters.json` 和模型说明，原 V14 数学核参数覆盖另见 `native/README.md`。没有可直接使用的实艇标定表。 |
| `io.yaml` | 逐项填写真实网络地址、端口、协议、安装方向、有效期及各设备限值。`protocol_confirmed` 等确认项只能在与实物及固件核对后设置。电调 PWM 范围、安全脉宽和推力曲线必须实测；空曲线会拒绝推力命令。 |
| 安全与执行器 | 按实际艇体、设备和试验水域确定深度/姿态保护、机械行程与硬件看门狗；`safety_supervisor` 的 `maximum_depth_m`、`maximum_attitude_deg` 默认 0 为禁用。ROS 保护不能替代断电和通信中断时的硬件停机。 |

控制器增益在启动时加载。修改配置后重启节点并核对加载值；运行时修改 ROS 参数目前不能保证控制器内部增益同步变化。地面协议目前只支持指定的航速、LOS 参数页写入，默认写入关闭；详见设备 IO 第 6 节。各安全阈值和试验顺序需要项目负责人依据实艇确定，现有文档没有可靠数值可直接提供。

## 本机回环：先确认软件链路

以下在仓库根目录运行；按设备 IO 文档先构建并 source ROS 和 `ros_ws/install/setup.bash`：

```bash
PYTHONPATH="ros_ws/src/device_io:$PYTHONPATH" /usr/bin/python3 -m unittest discover -s ros_ws/src/device_io/test -v
/usr/bin/python3 ros_ws/src/device_io/tools/loopback_check.py --report /tmp/foilcraft_io_loopback.json
/usr/bin/python3 ros_ws/src/device_io/tools/ground_esc_check.py --report /tmp/ground_esc_check.json
```

检查命令的退出状态和报告。第一个回环工具检查 MCU 与独立传感器的软件收发，第二个检查地面链路、电调、参数事务和失联处理；这两个工具均使用本机模拟设备。

## 传感器与 MCU 实物联调

保持控制和执行写入关闭，逐个设备接入并记录地址、端口、串口格式、固件、采样率及时钟来源。先核对网络和原始报文，再核对 ROS 数据和失联行为：

- MCU A/B：对照设备 IO 第 4、5 节及 `packet_examples.json`，观察 `io/mcu_a/status`、`io/mcu_b/status` 和各自 `telemetry`；检查有效帧、CRC、计数、新鲜度及断连恢复。与固件逐字段核对，不能把指令回显当作实际反馈。
- HiPNUC：按设备 IO 第 7 节填写 `ins_gateway`，确认型号、安装轴、COORD、航向参考及可保证的上游延迟，完成确认后启用。观察 `io/ins/status`、`io/ins/telemetry` 和 `navigation/input/ins`；惯导输入使用 SensorData QoS，例如 `ros2 topic echo --qos-reliability best_effort /navigation/input/ins`。核对静止及受控转动的轴向、单位、时间和失联后失效。UDP socket 打开不代表收到有效数据。
- 深度及其他传感器：对照传感器映射和厂家手册核对单位、零点、方向、采样与有效位；比较已知参考值。逐个断连，检查旧值是否变为无效、导航是否停止使用过期数据。DVL/GNSS 的实艇端点及位置/速度来源需另行确认。
- 融合结果：检查 `navigation/odometry`、`navigation/quality` 和 `state/vehicle` 的帧、时间戳、有效性及更新率；`VehicleState` 的无效字段可能保留上次值，必须同时看对应有效标志。

## 地面站联调

先区分两条入口：机载网页默认监听 `127.0.0.1:8765`，远端可按部署说明通过 SSH 转发；LoRa/卫通测控则由 `io.yaml` 的 `ground_link` 和 `ground_business` 配置。分别检查网页访问和测控设备链路。

地面链路先确认双方传输地址、端口、帧格式、CRC 和 `foilcraft_v09_candidate_1` 的缩放约定；这是项目候选约定，尚非实物兼容验收。保持 `parameter_write_enabled: false`，先收发只读数据，观察 `ground/link_status`、`ground/command_report` 和 `io/ground/status`，在两端对照报文、计数、接收时间和遥测值。断链、重连及坏帧测试应确认状态过期、旧响应不被误认作新响应。`received`、`pending` 不表示动作完成。

只读收发正常后，在台架上单独测试已实现的参数页写入、读回及超时处理。航点装订、任务起停、模式切换和部分保护阈值的地面协议语义仍不完整，不能假定原始测控帧能执行这些业务。真实地面设备的完整操作步骤、逐字段验收表和实物联调记录仍需补充。

## 还需要完成的工作

需要补齐并验证：实际设备清单及接线和协议确认；控制器 RPM 到电调输入的物理转换和反馈汇总；真实执行器及压载反馈和地面站就绪确认流程；安全链和失联停机；实艇模型与控制参数标定；目标机负载下周期；地面站协议及各模式的台架、水池和试航验收。应记录每项责任人、设备版本、操作、预期、实测结果及通过依据。完成每项后保存对应记录。
