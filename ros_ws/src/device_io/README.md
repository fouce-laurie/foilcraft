# NX 硬件 IO：按硬件图组织（2026-11-26）

接线以 `docs/reference/硬件框架2.png` 和项目组修正为准。旧文字中“主推电调经 MCU_A”的说法与图不符，不能继续作为实现依据。图示拓扑优先；图未展开的传感器按MCU协议划分：协议内走MCU，协议外走独立网转串，MCU不扩展收发内容。

## 1. 硬件图中的真实连接关系

```mermaid
flowchart LR
    NX[Jetson / NX] <--> SW[交换机]
    INS[组合惯导] <-->|TTL| INSNET[独立网转串]
    INSNET <--> SW
    ESC[主推电调] <-->|RS485| ESCNET[独立网转串]
    ESCNET <--> SW
    subgraph GROUND[一体化 LoRa / 卫通地面通信设备]
        LORA[LoRa承载端]
        SAT[卫通承载端]
    end
    LORA <-->|RS485| LORANET[独立网转串]
    LORANET <--> SW
    SAT <-->|网口| SW
    USB[USB延长器] <--> SW
    A[MCU_A] <-->|TTL| ANET[MCU_A网转串]
    ANET <--> SW
    B[MCU_B] <-->|TTL| BNET[MCU_B网转串]
    BNET <--> SW
    DEPTH[深度计1] <-->|TTL| A
    CABIN[前后驱动舱 / 舵机驱动舱1和2] <-->|RS232| A
    BMS[48V电池] <-->|RS232| A
    KNOWN[协议内：前后液位 / 收放角 / 位移 / 四路波高] <--> A
    EXTRA[协议外的传感器或额外数据项] <--> EXTRANET[独立网转串]
    EXTRANET <--> SW
    POWER[继电器 / 漏水与电流监测 / 应急抛载] <--> B
```

此图表达数据/控制路径，不表示所有设备都已实现。电源由 MCU_B 控制，不等于该设备的数据必须经过 MCU_B。例如惯导的数据直达其网转串，惯导继电器控制可以另由 MCU_B 承担。

| 设备 | 图示数据路径 | 当前软件状态 |
|---|---|---|
| HiPNUC 惯导 | 惯导→独立网转串→交换机→NX | HI91/HI83 解析、FRD/NED 姿态输出；现场参数待确认 |
| 主推电调 | 电调→独立RS485网转串→交换机→NX | 已实现厂商查询、PWM输出和推力曲线占位；待实物标定 |
| 一体化 LoRa／卫通 | LoRa侧经网转串、卫通侧经网口→交换机→NX | 共用 ground_link_gateway 的一套测控业务；配置选择一个活动入口，未实现设备内部承载切换/状态查询 |
| USB延长器 | 延长器→交换机，见原图 | 驱动、逻辑USB落点及所接外设待确认，不能假定是普通UDP遥测 |
| 深度计1、前后驱动舱、舵机驱动舱、48V电池 | 设备→MCU_A→其网转串→NX | 已实现MCU报文适配，未与实物联调 |
| 继电器、K10、漏水/电源状态、抛载 | MCU_B侧IO/采集→其网转串→NX | 已实现现有B包适配，真实保护和完成确认仍需固件 |
| 前后液位 | `front_level_mm` / `rear_level_mm`及valid→MCU_A→网转串→NX | 协议已定义，按MCU通道处理 |
| 前后收放编码器角度 | `front_actr_angle_deg` / `rear_actr_angle_deg`→MCU_A | 只包含这两路收放实际角度，不代表任意编码器 |
| 前后浮力机构位移 | `front_buoy_pos_mm` / `rear_buoy_pos_mm`→MCU_A | 协议已定义 |
| 前后各两路波高 | `front_wave_height_m[2]` / `rear_wave_height_m[2]`及valid→MCU_A | 仅波高量；不能冒充任意超声波原始距离/配置报文 |
| 协议未定义的液位、编码器、超声波或其他数据项 | 设备→独立网转串→交换机→NX | 单独设备协议；不擅自增加MCU字段或假设MCU代采集 |

## 2. 为合作维护简化后的文件

MCU、电调、独立传感器和地面设备组件以普通对象装配到`device_io/io_gateway`节点中。惯导和相机保留各自在IO包内的独立节点。`io_common.py`提供网络连接、CRC和JSON数值转换；每种设备的报文字段、解析、收发和ROS发布放在同一个文件里。阅读一种设备时，从文件内的协议定义一直看到网关类即可。

```text
device_io/
├── device_io/
│   ├── io_gateway.py         简短IO宿主：读配置、装配、5ms轮询、关闭连接
│   ├── mcu_gateway.py        MCU四包协议、拼帧、收发、ROS发布及命令入口
│   ├── io_common.py          网络连接、CRC、JSON数值格式；不创建节点
│   ├── direct_sensor.py      独立传感器协议、单位换算、查询和ROS发布
│   ├── esc.py                独立电调协议、PWM输出、推力曲线占位
│   ├── ground_link.py        V0.9字节协议、设备收发与DDS请求/响应/遥测转发
│   ├── ins_gateway.py        HiPNUC协议、坐标换算、独立连接与Imu发布
│   └── camera_gateway.py     原有相机入口
├── config/io.yaml            唯一手工配置
├── test/                     回归测试，不参与部署运行
├── tools/                    离线样例、回环工具
├── firmware/                 MCU四包外帧C参考
└── docs/                     协议、传感器资料和验证证据
```

硬件连接都位于`device_io`。`onboard_system/ground_link_gateway`只处理地面业务；与IO交换请求、结果和遥测时只使用DDS话题。

`McuGateway(node, board, config)`为普通对象，不继承Node。`io_gateway`直接实例化A/B、电调、独立传感器和GroundIO；各对象独立持有连接与缓存。宿主只负责读配置、装配、5ms轮询和退出关闭。地面业务节点不创建这些对象、不轮询设备、不收发硬件字节。


```mermaid
flowchart TB
    NODE[device_io/io_gateway 节点 / 进程]
    NODE --> A[McuGateway A 对象]
    NODE --> B[McuGateway B 对象]
    NODE --> E[EscLink 对象列表]
    NODE --> S[DirectSensor 对象列表]
    NODE --> G[GroundIO]
    BIZ[onboard_system/ground_link_gateway] <--> DDS
    A <--> AN[MCU_A 网转串]
    B <--> BN[MCU_B 网转串]
    E <--> EN[电调独立网转串]
    S <--> SN[传感器各自网转串]
    A <--> DDS[原DDS话题]
    B <--> DDS
    E <--> DDS
    S <--> DDS
    G <--> DDS
```

共用代码只负责连接与报文搬运。**MCU外帧只适用于MCU_A/B；主推电调、LoRa、卫通需要各自设备协议。**

## 3. 当前已经实现的信息流

```mermaid
flowchart LR
    A[MCU_A / MCU_B] <--> C[各自网转串]
    C <--> COMMON[io_common.py：网络字节收发]
    COMMON --> RX[mcu_gateway.py：poll / receive]
    RX --> FRAME[mcu_gateway.py：固定外帧重组和CRC]
    FRAME --> BODY[mcu_gateway.py：字段解码]
    BODY --> DDS[ROS传感器 / 遥测 / 状态]
    CMD[ROS命令] --> CHECK[mcu_gateway.py：send_command 时效和安装限值]
    CHECK --> ENCODE[mcu_gateway.py：字段编码和固定外帧]
    ENCODE --> TX[io_common.py：网络发送]
    TX --> C
```

`poll()` 每5ms搬运网络字节，不代表设备以200Hz采样。完整合法帧到达后才发布测量；状态约5Hz发布。UDP连接标志只表示本地套接字打开，对端回报要看收包计数及新鲜度。

| 话题 | 内容 |
|---|---|
| `/io/mcu_a/telemetry`、B同理 | String JSON，完整字段、NX接收时刻和协议确认标志 |
| `/io/mcu_a/command`、B同理 | String JSON `{stamp_sec, body}`，body完整匹配对应字段表 |
| `/io/mcu_a_gateway/status`、B同理 | 链路状态、收包年龄、拒绝计数及原因 |
| `/io/mcu_a_gateway/rx`、B同理 | UInt8MultiArray原始字节块；一次网络读取不一定是一帧 |
| `/io/sensor_readings` | 逐项读数、单位、有效性和时间来源 |
| `/io/mcu_a/mechanism` | JointState，MCU实际上报的编码器角度，转为rad |
| `/io/mcu_a/battery` | BatteryState，SOC转0～1，电流符号按ROS约定转换 |
| `/sensors/depth`、`/sensors/water_temperature` | 深度原始读数、水温 |
| `/navigation/input/depth` | 协议、深度安装标定和上游年龄界限都配置后才发布 |
| `/io/mcu_b/power`、`/io/mcu_b/safety_io` | B包汇总，不自动等同于完整硬件安全验收 |

`ActuatorCommand` 的总禁用可转成MCU_A禁用；启用运动目标目前拒绝，因为控制器RPM输出与推力/PWM输入之间缺少转换依据，机构反馈路由也尚未接通。**A包没有推进器字段不必然是协议缺陷：图中的推进器本就有独立数据通道。** 不应为了沿用错误拓扑而往MCU包里添加全部执行器。

独立电调、传感器与A/B对象并列运行在IO宿主进程；网络连接和厂商报文与MCU完全分开。后续仍需将上层运动目标按真实物理量分别分发，并汇总实际反馈。

## 4. 配置与运行

统一配置为 `config/io.yaml`。现场地址未配置，默认端点和发送关闭。A/B链路配置各自网转串IP、端口和透明UDP/TCP模式；串口电气接口、波特率由设备和网转串配置。

MCU格式固定为`AA55 | version=0 | type | uint16 LE数据体长度 | body | CRC16-MODBUS LE`，CRC覆盖帧头到数据体末尾。四包type分别为`01/02/81/82`，数据体也固定小端；与`firmware/mcu_wire.c`一致。YAML不再包含`framing`、`body_order`或`command_enums`。旧配置移除这些键即可。

MCU命令只在`send_command(stamp, body)`入口处理发送使能、时效、A板目标安装限值及B板动作开关；DDS入口解析JSON后调用它，内部禁用/急停直接传数据。字段数量、数值类型和整数范围由`struct`编码处理，浮点`null`转为NaN“不更新”；额外键忽略，缺失字段或无法编码的值拒绝。编解码层不再验证上行状态枚举或推断物理有效性，传感器发布处按valid位与有限值标记测量。动作枚举按调用方提供的协议字节发送。

独立传感器的寄存器、读取数量和物理量固定在`direct_sensor.MODBUS_SENSORS`：液位`0x0000/1`，位移`0x0030/2`，超声实时值`0x0101/1`。`ultrasound_modbus_processed`选择滤波值`0x0100/1`。配置移除`register/count`；旧超声配置若选择256，改用`ultrasound_modbus_processed`。设备地址、液位单位、CR6061的`RY/DO`模式、通信地址和轮询周期仍可配置；查询字节在初始化时生成。

没有跨ROS主机通信需求，使用ROS2默认通信配置。设备地址仍由本文件管理；不生成自定义DDS XML，不配置网卡白名单或静态发现对端。网转串是设备TCP/UDP对端，不是DDS参与者。

整艇启动文件已移除A/B独立可执行入口；`device_backend:=hardware`由IO宿主装配硬件组件，`external`不装配MCU、电调和独立传感器，供仿真桥或外部驱动提供数据。地面链路由 `ground_link.enabled`（旧版）或 `hmi_v11.enabled`（[惊鲨 TCP 联调](docs/HMI_V11.md)）互斥启用。惯导由原有独立`ins_gateway`入口接入HiPNUC HI91/HI83，默认`ins_enabled:=false`，现场启用方法见第7节；相机保留原入口。

从项目根目录启动：

```bash
bash ros_ws/tools/run_hardware.sh io_config_file:=$PWD/ros_ws/src/device_io/config/io.yaml
```

`hardware.launch.py`默认`device_backend:=hardware`，统一配置路径会传入IO宿主和地面业务节点；前者读取设备段，后者读取地面业务配置及 V1.1 任务边界。默认生产配置不打开硬件端点、不发送执行命令。已有外部驱动时显式使用`device_backend:=external`，避免双重连接。

`direct_sensors`为顶层独立传感器配置，默认空数组；取代原MCU_A配置内的`bench_sensors`，现场旧配置需迁移该列表。其对象只依赖宿主的标准ROS接口，不依赖MCU对象、连接或数据新鲜度。MCU配置段名及原话题名保持不变，段名不代表仍存在同名节点。

## 5. 验证和仍需确认的内容

```bash
source /opt/ros/humble/setup.bash
source ros_ws/install/setup.bash
PYTHONPATH="ros_ws/src/device_io:$PYTHONPATH" /usr/bin/python3 -m unittest discover -s ros_ws/src/device_io/test -v
/usr/bin/python3 ros_ws/src/device_io/tools/loopback_check.py --report /tmp/foilcraft_io_loopback.json
python3 ros_ws/src/device_io/tools/packet_examples.py
```

上述工具只连接127.0.0.1，在不启动地面业务节点的情况下验证IO宿主内两块MCU的DDS收发、六种独立传感器协议，以及MCU超时后独立传感器继续工作。新增测控/电调回环见第6节；两类测试均不能代替实艇验收。历史验证记录见 `docs/VALIDATION_20261126.json`。

MCU数据体定义见 `device_io/mcu_gateway.py`，外帧和完整字节样例见 `docs/packet_examples.json`；厂商资料映射见 `docs/SENSOR_MAPPING.md`。保留外帧CRC、命令时效、安装限值和断联处理；静态配置与电调曲线在初始化时处理，移除了重复的类型、枚举和字段集合校验。

仍待完成：实物地址和串口设置；电调推力/PWM标定及硬件失联停机策略；RPM控制输出的物理量接线；测控未定义的参数/命令；一体化设备承载状态协议；协议外传感器的实艇端点；惯导安装、航向参考及实艇验证；USB延长器使用方式；完整反馈与安全闭环。地面业务节点只经DDS订阅导航、控制和设备遥测，用于地面站展示与回报；这些订阅不承担设备驱动或执行器收发。


## 6. 一体化地面链路与独立电调

```mermaid
flowchart LR
    GCS[地面站] <--> RADIO[一体化 LoRa / 卫通设备]
    RADIO <-->|独立网口或网转串| GLIO[device_io/ground_link.py<br/>连接、读写、校验、格式转换]
    GLIO -->|DDS io/ground/request| BIZ[独立 ground_link_gateway 节点<br/>GroundBusiness]
    BIZ -->|DDS io/ground/response| GLIO
    BIZ -->|DDS io/ground/telemetry| GLIO
    GLIO -->|DDS io/ground/status| BIZ
    BIZ <-->|参数服务 / 所属节点确认与读回| PLANNER[原 path_planner]
    BIZ -->|已知应急请求| SAFETY[原 safety/event]
    ROS[导航 / 控制 / 设备状态] -->|DDS源数据| BIZ
    ESC[esc.py 独立电调组件] <-->|独立RS485网转串| MOTOR[电调]
    ESC -->|实测RPM等反馈| ROS
```

新增`device_io/io_gateway`节点作为简短IO宿主。GroundIO在IO宿主中运行，GroundBusiness在独立地面业务节点中运行，双方只通过四个DDS话题交互。设备字节解析和编码均在IO层完成，业务节点不直接调用IO解析函数。

`ground_link.py`只负责连接、收发、拆包、校验、DDS字段验证、编码、带宽和缓存管理。它不创建参数服务客户端，不订阅导航/控制原始数据，不选择指令处理者，不生成业务成功结果，不推导系统健康。有效的重复指令也会逐条转发，交给业务层去重。

`ground_link.py`内先定义V0.9字段、拼帧和编解码，再定义GroundIO收发组件；不再拆分协议文件或保留旧导入壳。原`onboard_system/ground_protocol.py`中的能力说明已并入`ground_link_gateway.py`，地面业务仍在地面站节点中。`ground_link.py`不包含参数白名单或业务数值范围。

`ground_link_gateway.py`内的`GroundBusiness`负责指令分发、去重、参数事务、导航/控制数据选取、有效性判断及状态汇总。旧的节点内UDP直收与直接分发路径已移除，避免绕过新的DDS边界。原ROS任务注册与确认桥保留。

### DDS接口与配置归属

全部使用既有`std_msgs/String`承载JSON，不增加消息包；原字节适配接口仍为`UInt8MultiArray`。ROS2使用默认通信配置。

| 话题 | 发布者 → 订阅者 | 数据与职责 |
|---|---|---|
| `io/ground/request` | IO → 业务 | `request_id, receipt_stamp_sec, mode, cycle, joystick, switch_code, combination_code, injection_hex, raw_hex`；完整保留已验证指令及31B注入区，0x22请求另带解码后的`parameter_page:{function,page,operation,values}` |
| `io/ground/response` | 业务 → IO | `request_id, stamp_sec, cycle, kind, code, status, injection_hex`；参数查询/写入读回可附`parameter_values:[值5,值6]`；业务给出结果，IO只编码 |
| `io/ground/telemetry` | 业务 → IO | `{stamp_sec, values:{字段:值}}`；业务汇总后的上传数据，IO按协议缩放和打包，不重新判定健康状态 |
| `io/ground/status` | IO → 业务 | NX接收时间、设备连接/有效帧年龄、收发/坏帧计数、连接代次、丢弃回报数；只报告自身通信 |

`request_id`是不透明的关联标识，不是执行成功标志。IO为每个收到的有效帧分配新标识；业务根据指令内容决定是否重复，再使用当前请求标识响应。重连后的IO不接受旧连接的响应，不重放旧发送缓存。DDS响应和遥测有通信期限；过期响应丢弃，过期遥测编码为未知，不输出之前的健康值。

唯一手工配置仍为`config/io.yaml`，但职责分开：

| 配置段 | 谁读取 | 内容 |
|---|---|---|
| `ground_link` | IO组件 | 端点、输入方式、协议、校验、量化、发送周期、带宽、通信超时 |
| `ground_business` | 原地面节点的业务对象 | 指令去重、请求时效、参数页映射、写使能、参数服务期限、状态源、新鲜度策略、活动承载 |

旧的`crc_profile/udp_enabled`等节点参数不再启用旁路；设备连接统一在`ground_link`段配置。`ground_business.parameter_write_enabled`默认false；真实网络和电调PWM默认关闭。

### 6.1 资料、实现与缺口

| 内容 | 资料能确定什么 | 当前实现 / 边界 |
|---|---|---|
| 遥控接收 | EB90、类别11、64B、31B注入区、CRC覆盖字节2～42 | IO中的ControlStream解析；选定CRC变体后校验、半包/粘包重组；UDP报文不拼残包 |
| 遥测上传 | 51、54、56三类各64B及字段位置 | 三类定时上传，未知量FF、未知经纬度NaN；带宽限制、回报队列有界 |
| 缩放/经纬度/遥测校验 | 原文未定 | `foilcraft_v09_candidate_1` 明确约定，必须与地面站对齐；不是已有硬件兼容声明 |
| 22参数配置/查询 | 功能、页号、参数5/6各8B、注入29偏移为0写/1查 | IO解码两个float64 LE槽；业务负责原子写入→所属节点确认→读回→DDS响应；查询只读 |
| 目前可运行时下达的参数 | path_planner 已实现更新回调 | function=1，page=1：AUV/水翼巡航速度；page=2：LOS前视距离/减速距离 |
| 运动控制器增益 | ROS声明过参数，但主要在启动时复制到控制器对象 | 当前不开放写入，避免ROS参数读回变了而控制算法未变；需要后续业务层运行时接口 |
| 23、26等编号 | 各对应两种不同业务，41/42为空；7F开/停冲突 | IO原样转发；业务返回ambiguous，不执行；未定义业务回unsupported |
| 69应急上浮 | 已有安全事件入口 | 转交请求，回received；不宣称已经上浮或电源动作完成 |
| 航点装订/任务起停/模式切换/保护阈值 | 编码与业务语义、GLIDE模式等仍不完整 | 本轮不将这些原始帧转成执行命令；原可信ROS任务注册桥仍可用 |
| 电调读状态 | AA55响应，长度26，body和校验，低字节先传 | 实测RPM、Iq/母线电流、电压、PWM、温度、错误位、设备计数；错误与时效状态单独上传 |
| 电调数字PWM | AA A5、82、使能位、0.1µs PPM | 支持独立输出；不会自动编址、进入Bootloader或改功率 |
| 推力与PWM | 将由项目提供曲线 | `thrust_pwm_curve: []`占位；分段线性插值，拒绝外推；没有曲线就拒绝推力指令 |
| 控制器RPM与电调输入 | 当前控制器给RPM，电调实际接PWM | 不擅自把RPM当推力或PWM；保留明确接口缺口，未接通自主推进闭环 |

### 6.2 V0.9 工程补全的具体约定

以下是本项目候选协议，必须与地面站一起采用。原文没有给出这些最终值：

| 项目 | candidate_1约定 |
|---|---|
| 遥控CRC | io.yaml显式选MODBUS或CCITT-FALSE，覆盖原文指定范围，结果小端；默认候选MODBUS |
| 无指令 | 开关码或组合码00表示该类本帧无操作 |
| 经纬度 | 原文8字节槽采用float64 LE、十进制度；无效用NaN |
| 一字节物理量 | `physical=byte*scale+offset`，所有scale/offset集中在io.yaml；FF未知/超范围；不静默截断 |
| 状态字 | 未知不填健康；通信未知按异常位处理；模组在线不代表LoRa和卫星两承载同时在线 |
| 遥测末字节 | SUM(bytes0..62) & FF，覆盖同步字；不是MCU的CRC |
| 参数页 | function=1，page=1/2；两个double偏移6/14；查询/配置标志偏移29 |
| 56回报 | byte4(零起点3)沿用请求cycle；偏移4=指令类型，偏移5=代码，偏移6..35=前30B注入数据 |
| 回报长度限制 | 原文回报区31B装不下“代码+31B注入”；仅回前30B，最后注入备用字节不回传，完整内容仍留ROS审计 |
| 56备用byte45(零起点44) | 1收到，2等待所属节点，3写入并读回，4查询成功，5拒绝，6不支持，7定义冲突，8超时，9重复标记预留，10写入结果不确定 |
| 重复命令 | IO逐条转发；业务默认2秒窗口内按指令内容去重，返回缓存阶段/结果，不重新调用；8位cycle本身不能保证跨重启或长时间恰好一次 |
| 参数超时 | 不宣称回滚。已发写请求可能在远端稍后执行；锁止后续写入，仍可查询，核对后重启接入节点 |
| 成功语义 | applied仅表示参数所属节点确认且读回相符；received或pending均不表示机构执行完毕 |
| 周期/带宽 | 只发有定义的51/54/56，不生成52/53/55/57；有限队列，回报优先，周期遥测不累积旧帧；低带宽按预算降频 |

`active_bearer` 是现场明确配置的活动承载，不是自动探测结果；默认255未知。尚无一体化设备内部状态协议，因此不编造两份RSSI或自动切换行为。网络模式下`ground/tx_bytes`仅是成功发送报文的ROS观测副本，不能再接一个发送器；`ros_bytes`模式才把它交给外部适配器。两种入口不能并用；旧节点UDP旁路已移除，避免双重处理。

### 6.3 电调配置占位与输入输出

唯一手工配置仍是`config/io.yaml`：`esc_links`、`direct_sensors`与MCU配置并列；`ground_link`配置通信，`ground_business`配置业务。默认所有真实端点、PWM和参数写入关闭。

```yaml
pwm_enabled: false
pwm_limits_us: []          # 实艇允许范围，待提供
safe_pwm_us: null          # 实艇停止/中位脉宽，待提供
thrust_pwm_curve: []       # 待提供：[推力N, PWM微秒]，按推力严格递增
```

曲线支持有符号推力；曲线结构、递增顺序和PWM范围只在初始化时检查一次，运行时进行范围内插值，拒绝外推。PWM控制使能前必须确认范围和安全值，避开厂家编址脉冲。数字PWM指令也须确认电调固件已支持该功能。

| 话题 | 形式与含义 |
|---|---|
| `io/esc/main/command` | String JSON：`{"stamp_sec": 实时ROS秒, "thrust_n": 推力}`或`{"stamp_sec": 实时ROS秒, "pwm_us": 脉宽}`，二者只能选一 |
| `io/esc/main/telemetry` | String JSON：厂家状态及物理单位、设备计数、NX接收时间、有效标志；不包含假测量推力 |
| `io/esc/main/status` | 连接、协议确认、计数是否推进、数据新鲜度、PWM使能、拒绝原因和急停锁存 |
| `ground/rx_bytes` | 既有UInt8MultiArray字节入口，由IO订阅，仅ros_bytes方式使用 |
| `ground/tx_bytes` | 64B二进制遥测/回报，不发送JSON到无线设备 |
| `ground/command_report` | 业务层JSON审计：阶段、原因、cycle、原始注入量；读回值附parameter_values |
| `ground/link_status` | 业务层汇总：IO通信状态、业务去重计数和参数事务状态 |

失去新鲜指令、状态计数停止、收到禁用、急停或电调错误时，已使能PWM通道撤销旧目标并持续发配置的安全脉宽；重连不恢复旧目标。急停/电调错误锁存，现场排查后重启。网线断开、NX掉电时软件发不出安全脉宽，必须由电调自身看门狗/硬件电源保护完成停机；该能力尚未实物验证。软件插值输出不是测得推力，也不保证转速跟踪。

### 6.4 运行与复验

完整系统会分别启动IO宿主和地面业务节点。台架调试时在两个终端分别启动，使用相同配置文件：

```bash
ros2 run device_io io_gateway --ros-args -p io_config_file:=$PWD/ros_ws/src/device_io/config/io.yaml
# 另一个终端：
ros2 run onboard_system ground_link_gateway --ros-args -p io_config_file:=$PWD/ros_ws/src/device_io/config/io.yaml
```

完整系统默认从安装后的`share/device_io/config/io.yaml`读取统一配置；修改源配置后需重建，或用整艇launch参数`io_config_file:=绝对路径`指定同一个文件。IO宿主只装配设备组件；地面业务节点只读取`ground_business`并创建DDS订阅和服务客户端。`external`后端不装配MCU、电调和独立传感器，地面设备连接仍单独由`ground_link.enabled`控制。

```bash
/usr/bin/python3 ros_ws/src/device_io/tools/ground_esc_check.py --report /tmp/ground_esc_check.json
```

此工具在测试DDS域77使用原生默认中间件配置，分别启动IO宿主、地面业务和引导节点，由IO宿主承载独立电调和地面设备连接，用本机UDP模拟地面设备/电调，验证真实DDS请求/响应关联、业务层参数服务、二进制回报、实际电调反馈上传、PWM输出和失联时效。临时测试曲线仅在临时目录中，绝不写入生产YAML；测控报文与电调报文走不同端口。早期架构的验证记录见`docs/VALIDATION_20261126.json`。尚未接入实艇，不能以此作为硬件部署验收。


## 7. HiPNUC 惯性导航接入（2026-11-27）

依据项目根目录 `docs/传感器/惯性导航/imu_cum_cn.pdf`（2026.11版）第2、4章实现。沿用既有 `ins_gateway` 节点与可执行入口，不经MCU或地面协议转发。独立网转串透传串口字节，支持UDP和TCP客户端；串口默认115200、8N1，非RS-485产品默认100Hz HI91，实际以型号和配置读回为准。本驱动只接收，不自动修改设备、保存配置或复位。

### 7.1 报文与单位

- 帧头 `5A A5`，小端数据域长度1～512，随后为小端CRC，再接数据域。CRC-16/XMODEM初值0，覆盖帧头、长度及数据域，跳过CRC槽；与MCU外帧不同。
- HI91数据域76字节，整帧82字节。按手册将G乘9.8转m/s²、deg/s转rad/s，四元数WXYZ重排为ROS字段XYZW。
- HI83按每帧bitmap的bit0～11紧凑解析所有公开段，单位本身为m/s²、rad/s。未知位、缺段、长度不一致、CRC错误均拒绝；未知tag按帧长跳过。支持半帧、粘包、ASCII杂字节后的重新同步。
- MRU位移是波浪周期位移，不是全局位置；本资料没有DVL/GNSS对地速度和经纬度字段，因此不发布 `navigation/input/ins_velocity`、GPS或RTK。仅此惯导无法使完整导航位置有效。

### 7.2 坐标、时间与有效性

本项目 `base_link` 使用前/右/下FRD，姿态四元数将FRD旋转到NED。`coord` 必须匹配 `LOG USRCONFIG` 读回值：0为RFU/ENU，4为FLU/ROS。设备URFR先补偿真实安装方向，再由本驱动做坐标变换；不重复叠加安装角。COORD0向量变换为 `(Y, X, -Z)`，COORD4为 `(X, -Y, -Z)`；姿态同时转换世界系和载体系，不直接改欧拉角符号。

6轴航向参考开机方向；9轴COORD0参考磁北，需处理当地磁偏角。`yaw_offset_ned_deg` 是将完成上述坐标转换后的参考转到真北的附加角，绕NED向下轴顺时针为正。必须用已知朝向核对后设置 `heading_reference_confirmed: true`，不能仅因接收到四元数就确认绝对航向。

ROS消息采用NX当前ROS接收时刻；设备开机微秒、当日毫秒及UTC原值保留在遥测里，不冒充ROS时间。`upstream_age_bound_sec` 要填现场可保证的设备采样到NX接收的最长延迟，必须大于0、小于 `rx_timeout_sec`；默认0会阻止有效导航输出。此配置不是驱动测得的延迟，驱动不实现设备时钟同步。有效数据在 `rx_timeout_sec - upstream_age_bound_sec` 后停止使用。

设备时间重复、倒退或大跳变的当前帧被拒绝并重新对齐，下帧须继续推进；HI91处理24h回绕及UTC_UNSYNC变化。WB_CONV、ATT_CONV、加速度/陀螺饱和，或磁力计参与时MAG_DIST置位，均使姿态无效；STATIC、MAG_AIDING、UTC_UNSYNC、SOUT_PULSE本身不是故障。COORD不匹配、非法四元数或缺少姿态/角速度/设备时间也拒绝。未知加速度通过其协方差首项-1标识；有效姿态/角速度的全零协方差表示未知，由导航层显式默认方差接管。

无效帧、断联、超时、连接代次变化时发布协方差首项-1的无效Imu，使导航层清除上一条INS。CRC坏帧或未知tag不刷新有效年龄。重连清空拆包缓存及设备时间基准。

### 7.3 话题及启用

| 话题 | 类型 / 内容 |
|---|---|
| `sensors/ins` | `sensor_msgs/Imu`，已转换FRD/NED；替换旧Empty占位，供观测 |
| `navigation/input/ins` | 同一Imu，导航层实际订阅入口；SensorData QoS |
| `io/ins/rx` | `UInt8MultiArray`，网络原始字节块，不保证单块即单帧 |
| `io/ins/telemetry` | `String` JSON，CRC通过的已解码报文、NX接收时刻、设备时间和状态字；不代表姿态有效 |
| `io/ins/status` | `String` JSON，约5Hz，连接、有效数据年龄、有效/拒绝计数及原因；UDP连接只表示本地socket打开 |

在唯一配置 `config/io.yaml` 的 `ins_gateway` 段填写真实IP/端口；完成型号/协议、URFR安装、COORD和真北参考核对后设置三个 `*_confirmed: true`，填写可保证的上游延迟界限，再设置 `transport.enabled: true`。默认保留关闭的回环占位地址，无现场参数时只做诊断。

从项目根目录构建并启用既有入口：

```bash
bash ros_ws/tools/build_hardware.sh
bash ros_ws/tools/run_hardware.sh ins_enabled:=true io_config_file:=$PWD/ros_ws/src/device_io/config/io.yaml
```

仅台架运行惯导时（不要与整艇启动重复运行）：

```bash
source /opt/ros/humble/setup.bash
source ros_ws/install/setup.bash
ros2 run device_io ins_gateway --ros-args -p io_config_file:=$PWD/ros_ws/src/device_io/config/io.yaml
```

`device_backend:=external` 不启动该硬件惯导入口，供仿真或外部驱动使用。生产配置不填猜测的安装、航向或网络信息。

### 7.4 验证

`test/test_ins.py`覆盖手册第8页原始82字节向量及CRC 0x4A18、全部切帧位置、粘包/坏帧恢复、HI83可选段和全开138字节帧、坐标方向、航向偏置、非法四元数、设备状态和时间回绕，以及真实本机UDP→网关→DDS→导航输入校验、超时失效、TCP重连清空半帧与旧健康状态。复验命令沿用第5节的unittest discovery。该回环不连接实艇，不替代实物轴向、磁环境和缓冲延迟验证。

2026-11-27本机验证：IO测试46项（含新增惯导12项）、导航节点测试16项均通过；`device_io`和`onboard_bringup`构建通过，安装后惯导入口可读取默认关闭配置并正常启动/退出，launch参数检查和工作空间依赖审计通过。尚未接入实物。
