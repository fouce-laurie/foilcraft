# 导航融合与 LOS 实现说明

本次范围是 **DDS 输入 → 导航融合 → 世界系位置与六自由度速度 → LOS 引导参考**。不读取串口、UDP或传感器二进制协议，不修改IO节点。沿用项目的NED世界系和FRD艇体系。

## 1. 从哪里开始读代码

| 文件 | 内容 |
|---|---|
| `ros_ws/src/navigation/navigation/fusion_core.py` | 经纬度转换、速度推算、位置修正；不依赖ROS |
| `ros_ws/src/navigation/navigation/navigation_fusion.py` | DDS订阅、消息检查、来源选择、超时处理与输出 |
| `ros_ws/src/navigation/navigation/los_guidance.py` | LOS前视点、横向误差、航迹角、深度插值与减速；不依赖ROS |
| `ros_ws/src/navigation/navigation/path_planner.py` | 维护固定航段、检查模态和导航有效性、发布LOS参考 |
| `ros_ws/src/vehicle_interfaces/msg/DepthMeasurement.msg` | 带时间、有效性和方差的深度观测 |
| `ros_ws/src/vehicle_interfaces/msg/NavigationStatus.msg` | 融合结果是否有效、来源和原因 |
| `ros_ws/src/vehicle_interfaces/msg/LosGuidance.msg` | 带有效性的航迹角、深度和速度参考 |
| `ros_ws/src/onboard_bringup/config/navigation_los.yaml` | 参数及起步调试值 |

代码主要使用普通函数、类、`if`、`for`、列表和字典。计算拆成多个有名字的步骤，用中文注释说明目的，没有引入矩阵库、装饰器、生成器或复杂继承框架来实现算法。

## 2. 坐标和单位

世界系 `map_ned`：x向北，y向东，z向下，位置单位米。

艇体系 `base_link`：x向前，y向右，z向下。这是本项目沿用的FRD约定，不能直接接入通常采用FLU/ENU约定的数据而不转换。

六自由度速度具体为：

| 分量 | 意义 | 单位 |
|---|---|---|
| u、v、w | 艇体前、右、下方向的线速度 | m/s |
| p、q、r | 绕艇体前、右、下轴的角速度 | rad/s |

p/q/r不是欧拉角roll/pitch/yaw的导数。INS四元数表示把FRD艇体系向量旋转到NED世界系；本节点不把原始加速度积分成惯导。

世界位置的水平原点必须与任务航点一致。配置 `origin_latitude_deg`、`origin_longitude_deg`、`origin_altitude_m` 后，明确设置 `origin_configured=true`。默认false时不会生成虚假的有效世界位置。原点高度用于WGS84地心转换；垂向坐标由深度计提供，必须已经换算到同一个NED参考面。

## 3. DDS输入接口

新输入统一使用 `navigation/input/*`，避免与现有IO占位节点发布的 `Empty` 同名冲突。以后可通过ROS重映射接到实际DDS主题，无须修改融合算法。

| Topic | 类型 | 使用的字段与约定 |
|---|---|---|
| `navigation/input/ins` | `sensor_msgs/Imu` | orientation、angular_velocity及对应协方差；frame_id必须为base_link；四元数是FRD→NED |
| `navigation/input/dvl` | `geometry_msgs/TwistWithCovarianceStamped` | twist.twist.linear.xyz为艇体系对地速度；frame_id必须为base_link；使用线速度协方差对角项 |
| `navigation/input/ins_velocity` | 同上，可选 | DVL失效、过期或时间不匹配时的后备艇体系对地线速度；不与DVL重复加权 |
| `navigation/input/rtk` | `sensor_msgs/NavSatFix` | WGS84经纬度、定位状态和水平协方差；上游仅将合格RTK解送到此主题 |
| `navigation/input/gps` | 同上 | RTK没有可用的新鲜数据时使用普通GNSS |
| `navigation/input/depth` | `vehicle_interfaces/DepthMeasurement` | depth_m、variance_m2、valid；frame_id必须为map_ned；向下为正 |

所有header.stamp必须是与融合节点相同时间基准的ROS测量时间。输入使用sensor-data QoS，可接收best-effort传感器发布者。

DDS数据提供方需要遵守这些约定，但本次不实现其设备协议：

- DVL必须是有效bottom-track对地速度。相对水速度不能直接当成对地速度；失去锁底后停止发布有效速度，或发送无效值/负方差使该来源失效。
- INS必须提供可用的姿态和角速度；相应协方差首项为-1时拒绝。全零协方差按配置中的默认不确定性处理，不解释为绝对精确。
- RTK固定解/浮点解资格由数据提供方判断；NavSatStatus本身没有RTK-fixed枚举。融合节点不会仅凭status数值猜测RTK解类型。RTK不可用时应停止其有效发布或置NO_FIX，以便回退GPS。
- 传感器安装角、天线/DVL杆臂、深度计零点和压力换算应在输入前完成。这里的位置和速度都表示艇体原点的状态。
- GNSS只修正水平位置，不用其高度替代深度。NavSatFix的协方差是ENU顺序；实现取水平保守上界后用于N/E两个方向。

## 4. 融合算法，用一步一步的方式说明

### 第一步：确认数据能使用

检查时间戳、坐标系、有限数值、非零四元数、协方差、速度上限、GNSS定位状态与地理范围。乱序和重复时间戳不覆盖较新的输入；一条时间更新但内容无效的测量会清掉该来源，避免继续冒用上一条健康值。

INS和所选线速度还要满足时间差上限。先尝试DVL，再尝试INS线速度。RTK新鲜时优先选择RTK，否则选择GPS，避免同一时刻重复融合两个可能相关的定位来源。

### 第二步：把艇体速度转到世界系

例如艇头正朝东，艇体向前速度为1m/s，则世界系北向速度约0，东向速度约1m/s。计算用INS四元数和项目已有的 `body_to_world_vector()` 完成。

### 第三步：用速度预测下一刻的位置

对北、东、下分别计算：

```text
新位置 = 旧位置 + 世界系速度 × 时间差
```

在没有新GPS的水下阶段，仍可由DVL+INS继续推算水平位置。推算同时增加位置不确定性，防止长期把漂移结果当作精确位置。

### 第四步：有新的位置测量时修正

水平位置来自RTK/GPS经WGS84地心坐标转换后的局部N/E坐标，垂向来自深度计。

```text
权重 = 当前估计方差 / (当前估计方差 + 测量方差)
修正后位置 = 预测位置 + 权重 × (测量位置 - 预测位置)
修正后方差 = (1 - 权重) × 当前估计方差
```

估计越不可靠，越多相信新的测量；测量越不可靠，修正越少。每个被接受的测量时间戳只修正一次，不能每个20Hz周期重复使用同一个1Hz GPS样本降低方差。超过跳点门限的观测不修正位置，也不刷新最后有效修正时间。

首次输出必须同时获得水平定位与深度初始化。时间中断过长、时钟倒退或必需速度/姿态失效后，需要重新获得位置观测，不能假设失去数据的那段时间艇静止。

### 第五步：判断是否仍可信

每次都发布NavigationStatus。INS/线速度缺失、水平无定位推算超时、深度推算超时或位置不确定性过大时，valid=false，停止发布新的有效pose/odometry。LOS收到无效状态立即撤销参考；状态本身停发后也会因超时撤销。

这里是**轻量级的速度推算与标量位置修正**。它没有估计IMU零偏、姿态误差或传感器间交叉协方差，不是完整的惯导误差状态EKF。输入姿态和角速度由INS解算提供，线速度优先采用DVL；六个速度分量并非都来自多个独立传感器的加权平均。

方差传播是工程近似：速度方差项与可配置的每秒漂移项一起增加位置方差。该方差用于权重与质量门限，尚未经实测标定。异步数据采用最新有效样本保持，不做历史回放、延迟补偿或四元数时间插值；实际输入延迟应远小于超时阈值。默认局部作业半径限制为20km，水平GNSS转换忽略高度变化的微小影响，不适用于全球导航。

## 5. DDS输出接口

| Topic | 类型 | 内容 |
|---|---|---|
| `navigation/odometry` | `nav_msgs/Odometry` | pose为map_ned位置/姿态，twist为base_link下u/v/w/p/q/r；附对角方差估计 |
| `navigation/pose_world` | `geometry_msgs/PoseStamped` | 给任务管理器、LOS和frame_manager使用的NED位姿 |
| `navigation/velocity_world` | `geometry_msgs/TwistStamped` | 旋转到NED轴表示的线速度与角速度，不带协方差 |
| `navigation/quality` | `vehicle_interfaces/NavigationStatus` | valid、各来源新鲜度、采用的来源、失效原因 |

默认20Hz输出。`*_fresh`表示有新鲜且通过输入检查的样本；它不等于该样本通过了位置跳点门限。`position_source`是最后成功修正水平位置的来源，水下推算期间仍保留该标记；是否允许使用结果以valid为准。

同步修改了frame_manager的odometry订阅类型，以及安全/诊断节点的quality订阅类型，避免新旧消息不兼容。frame_manager仍负责TF，本次没有让融合节点重复发布相同TF。安全/诊断节点的具体保护算法和vehicle_state汇总仍待后续实现。

## 6. LOS如何工作

本实现使用直线航段的前视点方法。艇在航段中部时，与经典比例LOS的“航段方向减去横向误差修正角”一致；具体LOS背景可参考[Fossen的航迹引导资料](https://fossen.biz/php/research/path_following.php)和[比例LOS论文](https://www.fossen.biz/publications/2014%20Fossen%20and%20Pettersen%20Automatica.pdf)。本实现另对投影点和前视点作航段端点限幅，不将论文稳定性结论直接当作本工程版本的验收结论。

1. 记住固定航段起点和目标航点。第一个航段用第一次有效位姿作为起点；同任务连续下一个航点用上一个航点作为起点。
2. 求艇在航段上的投影位置，以及偏离航线多远。重复收到同一个航点只刷新有效期，不修改航段起点。
3. 从投影点向终点方向前进 `lookahead_m`，得到前视点；前视点不能越过终点。
4. 用 `atan2(前视点东向距离, 前视点北向距离)` 得到目标航迹角。
5. 根据前视点在航段上的比例，插值得到目标down；接近终点时按水平剩余距离减速。
6. 导航失效、模态转换/应急、目标或授权超时、任务取消时，发布空Path和valid=false的LOS参考。

例如航段朝北，艇偏在右侧3m，前视距离5m，LOS会给一个向左修正的航迹角；艇回到航线上后，修正角逐渐趋近0。

| Topic | 类型 | 用途 |
|---|---|---|
| `planning/path` | `nav_msgs/Path` | 固定航段两端点，供可视化或其他规划模块使用；不是每次从当前位置重新画线 |
| `control/set_los_guidance` | `vehicle_interfaces/srv/SetLosGuidance` | 导航向运动控制器异步提交最新 LOS 参考，包含失效参考 |
| `planning/los_guidance` | `vehicle_interfaces/LosGuidance` | valid、任务/航点ID、course_rad、target_down_m、target_speed_mps、横向误差、3D剩余距离、说明 |

**course_rad是对地航迹角，不是有海流/侧滑时的艏向角。** 后续控制器应根据速度、姿态和侧滑估计跟踪该参考。LOS没有直接生成推进器转速或舵机角度，也不推进航点索引。

到达半径按3D距离判断，进入后水平速度参考为零，等待mission_manager切换航点。纯垂向段或已经在目标水平位置时，保持当前姿态中的yaw作为退化角度参考、水平速度为零、深度参考为目标值，避免除零。能否在零水平速度下完成深度控制，取决于艇的执行能力；本次没有实现垂向动力定位或欠驱动AUV的最小航速策略。

当前Waypoint消息没有目标速度字段，LOS使用配置的统一 `cruise_speed_mps`。暂不包含障碍物规避、曲线路径平滑、ILOS海流补偿、转弯半径约束、模态转换动作和实艇控制律。

## 7. 启动、配置和测试

在项目目录执行：

```bash
source /opt/ros/humble/setup.bash
cd ros_ws
colcon build --base-paths src
source install/setup.bash
```

编辑 `src/onboard_bringup/config/navigation_los.yaml`，填入与任务一致的地理原点和适当的误差/超时门限，再启动：

```bash
ros2 run navigation navigation_fusion --ros-args \
  --params-file src/onboard_bringup/config/navigation_los.yaml
```

另一个终端启动LOS：

```bash
source /opt/ros/humble/setup.bash
source ros_ws/install/setup.bash
ros2 run navigation path_planner --ros-args \
  --params-file ros_ws/src/onboard_bringup/config/navigation_los.yaml
```

完整bringup已加载安装目录中的参数文件，也支持 `navigation_los_params:=/绝对路径/参数文件.yaml`。参数设置为启动时只读；修改源文件后可通过显式params-file使用，或重新构建安装。单独验证融合/LOS不必启动包含相机和IO占位节点的完整bringup。

如果已有DDS输入主题名字不同，可以重映射，例如：

```bash
ros2 run navigation navigation_fusion --ros-args \
  --params-file ros_ws/src/onboard_bringup/config/navigation_los.yaml \
  -r navigation/input/ins:=/my_ins_data \
  -r navigation/input/dvl:=/my_dvl_velocity
```

运行单元测试与本机DDS联调（项目根目录）：

```bash
source /opt/ros/humble/setup.bash
source ros_ws/install/setup.bash
python3 -m unittest discover -s ros_ws/tests -v
ROS_DOMAIN_ID=73 ROS_LOCALHOST_ONLY=1 \
  python3 ros_ws/tools/check_navigation_los_dds.py
```

联调脚本只用合成DDS消息，设置测试原点30°N、120°E，依次验证有效融合位姿、角速度、LOS输出以及传感器停发后的导航/引导失效，不连接硬件。

## 8. 本次验证与后续接入

纯数学和节点回调测试覆盖坐标方向、跨日期变更线、6个速度分量、RTK优先/GPS回退、DVL优先/INS速度回退、时间不匹配、重复/乱序/未来数据、未知原点、异常跳点、超时、时钟回退、固定LOS航段、左右偏差、终点减速、零长度航段和取消/模态撤销。全套46项测试通过（本次新增24项）。新增接口及相关包构建通过，本机真实DDS链路检查通过。

后续只需由DDS数据提供方按第3节约定发布数据，并配置任务共用的原点。本次不要求先确定设备二进制协议。参数应使用实际频率、误差、延迟和艇速做回放验证；当前结果证明软件链路与规定行为，不代表导航精度或实艇控制性能已经验收。
