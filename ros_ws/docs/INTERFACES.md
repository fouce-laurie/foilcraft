# 控制器、设备和仿真的交互契约

```mermaid
flowchart LR
    UI[网页或地面站] -->|WaypointMission| MM[任务/模式状态机]
    MM -->|WaypointTarget / ModeState| LOS[LOS 引导]
    LOS -->|SetLosGuidance 服务| CTRL[同一份运动控制器]
    HW[INS / MCU 真实驱动] -->|标准感知与执行反馈| NAV[导航与质量判断]
    SIM[独立 Stonefish 桥] -->|同一感知接口| NAV
    NAV -->|Odometry / NavigationStatus| CTRL
    HW -->|ActuatorFeedback| CTRL
    SIM -->|同一 ActuatorFeedback| CTRL
    CTRL -->|ActuatorCommand / SafetyCommand| HW
    CTRL -->|相同执行接口| SIM
    MODEL[共享数学模型与标定文件] -.-> CTRL
    MODEL -.-> SIM
```

真机和仿真二选一提供设备端点，同一 DDS 域不要同时运行两套设备发布者。控制器不选择仿真器；启动编排选择设备提供方。网页只下发任务/参数，通过实际遥测展示航迹，不直接操纵电调。数学模型是控制算法本身的依赖，Stonefish 是仿真桥的依赖，两者分开。

`navigation/path_planner` 每次生成或撤销参考时，通过 `control/set_los_guidance` 异步调用 `control/motion_controller`。服务类型为 `vehicle_interfaces/srv/SetLosGuidance`，请求携带完整的 `LosGuidance`，响应为空。控制器按生成时间和有效位检查参考。

| Topic | 消息 | 提供者 → 使用者 |
|---|---|---|
| `planning/los_guidance` | `vehicle_interfaces/LosGuidance` | LOS 制导 → 上位机、地面网关与诊断观测 |
| `navigation/input/ins` | `sensor_msgs/Imu` | INS 驱动或桥 → 导航；姿态/角速度在 `base_link` |
| `navigation/input/dvl` | `geometry_msgs/TwistWithCovarianceStamped` | 速度驱动或桥 → 导航；艇体系速度与角速度 |
| `navigation/input/depth` | `vehicle_interfaces/DepthMeasurement` | 深度驱动或桥 → 导航；`map_ned`、向下为正 m |
| `navigation/input/gps`、`navigation/input/rtk` | `sensor_msgs/NavSatFix` | 定位驱动或桥 → 导航；真实可用时发布 |
| `navigation/odometry` | `nav_msgs/Odometry` | 导航 → 控制；位置 `map_ned`，twist `base_link` |
| `navigation/quality` | `vehicle_interfaces/NavigationStatus` | 导航 → 任务/控制/设备就绪判断 |
| `actuators/mcu_a/command` | `vehicle_interfaces/ActuatorCommand` | 控制 → MCU_A 或桥 |
| `actuators/mcu_b/command` | `vehicle_interfaces/SafetyCommand` | 模式/控制 → MCU_B 或桥 |
| `ballast/command` | `vehicle_interfaces/BallastCommand` | 控制 → V15前后独立排水泵；旧`inlet_open`字段仅为兼容保留 |
| `ballast/state` | `vehicle_interfaces/BallastState` | 连通舱水量/泵流量/下部进水孔浸水状态 → 控制与上位机；带有效性、时戳、估计可排水量 |
| `actuators/feedback` | `vehicle_interfaces/ActuatorFeedback` | MCU 实测或仿真执行器 → 控制 |
| `mode/readiness` | `vehicle_interfaces/ModeReadiness` | 网页地面站操作员确认 → 模式管理；仿真与实艇共用 |
| `safety/event` | `std_msgs/String` | 实际故障判据/仿真故障 → 应急状态机 |
| `mode/transition_request`、`mode/transition_result` | 对应带字段消息 | 模式管理 ↔ 控制；通过实测门限才确认完成 |
| `control/foil_available` | `std_msgs/Bool`（TRANSIENT_LOCAL） | 控制器 → 任务管理/上位机；控制与 FOIL 均启用才为 true；未收到时不接受 FOIL 任务 |
| `mission/register`、`mission/status` | `WaypointMission`、`MissionStatus` | 上位机 ↔ 任务管理 |

消息与服务定义分别在 `src/vehicle_interfaces/msg/` 和 `src/vehicle_interfaces/srv/`。执行命令只包含物理目标：RPM、机构角度（deg）、四翼总安装攻角（顺序：前左、前右、后左、后右）、舵角、舱行程（m）及使能；已删除仿真专用推力截断字段。硬件必须以实测执行器位置/RPM填反馈，不能把命令直接回显当作执行完成。

地面站在 S1 由操作员核实准备情况后确认 AUV 就绪；仍需任务意图才进入 S2。应急后须先请求复位，再重新确认就绪；返回 S1 后确认清除。网页节点每秒发布确认状态，停止发布后就绪会过期。操作员确认不代表导航、执行器反馈或硬件命令链已接通；控制器仍独立检查反馈有效性。关闭网页时需由实际地面站接入该消息，且同一时刻只允许一个就绪发布者。

本次 `ActuatorCommand` 消息结构发生变化，两个工作空间以及外部使用该消息的驱动必须一起重新构建；不要与旧 install 中的生成消息混用。

所有时间戳使用同一 ROS 时钟；仿真 overlay 设置 `use_sim_time=true` 并由物理步发布 `/clock`，真实设备使用已同步的系统/设备时间；NED：X 北、Y 东、Z 下；艇体系 X 前、Y 右、Z 下。角速度 rad/s，姿态四元数，长度 m、速度 m/s。控制周期/数据有效期由 profile 配置。驱动需要完成设备时钟同步、坐标转换和协方差填写。失联/急停应在 MCU 本地停推进；ROS 应急消息不是硬件急停链的替代品。

设备IO已有MCU四包适配与HiPNUC HI91/HI83惯导驱动，配置和现场确认边界见 [设备 IO](../src/device_io/README.md)。惯导发布 `navigation/input/ins` 和观测副本 `sensors/ins`（均为FRD/NED的Imu，替换原Empty占位）；采用NX ROS接收时刻及经确认的上游年龄界限，未实现设备时钟同步。CRC通过的字段原值与设备时间在 `io/ins/telemetry`。惯导不提供本手册未定义的GNSS/DVL位置速度。MCU候选协议仍须与实物固件逐项确认。实现驱动时只修改设备端，不给控制器加入 Stonefish 或底层串口协议判断。

仿真内部的 `/stonefish/odometry`、`simulation/actuator_feedback`、`simulation/visual_parts`、`simulation/applied_wrench` 均不属于硬件契约。外载在仿真器物理步内同步计算，旧 `/stonefish/force/*` 异步外力链已移除。海流开关只影响仿真桥的来流；不会自动将海流真值注入控制器。控制器需要补偿海流时应使用真实估计或单独配置，而非读仿真真值。

数学模型由 `model_module` 配置，真机和当前原 V14 仿真配置均使用 `auv14`。原 V14 数学核按 `native_v14` 配置启用；基础逆分配器通过注入的 `state_transition` 计算，不导入设备或仿真器。模型来源和参数覆盖见 [共享模型](../src/auv14_model/README.md)。真机模板默认启用控制与 FOIL；仿真中的起滑成绩不能替代实艇标定验收。

当前配置能力在任务登记前检查；不支持的 FOIL 任务以注册拒绝返回，不进入 S3/T3。能力开关不是标定或转换成功的证明。已进入 T7 的旧任务不会自动恢复；演示可正常关闭后重启，再编辑并提交 AUV 航点。

水翼控制的起滑阶段和执行器目标变化量使用 ROS 时间（仿真时即物理时钟）；模式消息接收超时仍使用单调墙钟。模型反算使用加载的车辆参数，不把阶段内虚拟推力截断当作 MCU 可执行目标。普通舵 `rudder_deg` 与水翼舵 `glide_rudder_deg` 为独立通道，不得重复映射同一预测输出。

前后排水仓独立于旧的活塞行程字段；AUV 常规调深由四片主翼舵面完成，S3 排水后起滑、S5 逐步进水恢复 AUV 状态。暂定参数与真实驱动接入见 [双仓说明](TWO_CHAMBER_BALLAST.md)。


### 展开机构运动反馈（2026-11-17）

`ActuatorFeedback.fold_motion_valid` 为真时，`fold_rates_rad_s[2]` 与
`fold_accelerations_rad_s2[2]` 按前、后顺序给出编码器/执行器的实际展开速度和
加速度，分别使用 rad/s、rad/s²；`front_fold_deg/rear_fold_deg` 仍是度。
它们必须与同一条消息的位置反馈时间一致，不能用目标角或机体角速度替代。
控制器将实际机构运动传入原 V14 数学内核；非有限运动反馈会使输入失效并停止闭环。

只具备位置的设备将 `fold_motion_valid=false`，控制器沿用相邻位置差分速度，
角加速度显式按零回退；这不具备完整的展开动力学精度。MCU 驱动尚需实测实现。
修改消息后需重建并统一部署消息包与所有发布/订阅节点，不能混用旧生成接口。
仿真桥从原 V14 已完成采样的机构运动状态读取这些字段，不读取机体真值用于控制。
