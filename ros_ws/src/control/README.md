# 多模态艇运动控制

ROS 2 入口为 `ros2 run control motion_controller`。表中的模块位于本包的 `control/` 目录。

| 模态或职责 | 文件 | 阅读入口 |
|---|---|---|
| S2 水下航行 | [auv_control.py](control/auv_control.py) | `lateral_reference` 计算方向舵参考，`FeedbackControl` 提供深度、姿态和航速反算 |
| S3 起滑 | [takeoff_control.py](control/takeoff_control.py) | 从 `TakeoffRun.entry`、`advance` 和 `ready_for_cruise` 读起。三种策略分别管理进场、展翼和出水，五阶段参考由 `takeoff_open_loop_command` 更新 |
| S4 水翼巡航 | [foil_control.py](control/foil_control.py) | `CascadePD.compute` 处理串级反馈，`update_load` 估计扰动，`lateral_bank_reference` 计算横倾参考 |
| S5 回收与进入 S1 待命 | [recovery_control.py](control/recovery_control.py) | `NativeReentry`、`coast_damping` 和 `NativeStandby`。回收完成后按请求进入 S2 或 S1 |
| 浮力调节 | [ballast_control.py](control/ballast_control.py) | `TakeoffDrainGate`、`drain_complete` 和水泵分配函数 `allocate` |
| 状态与遥测 | [state_processing.py](control/state_processing.py) | 海流有效性、水翼浸深及高度参考、`controller_snapshot` |
| 运动控制分配 | [control_allocation.py](control/control_allocation.py) | `allocate` 计算局部雅可比并求解有界加权最小二乘。S4 联合求解六个舵面及推进转速，独立航速反算使用 `speed_rpm` |
| ROS 2 调度与 S6 保护 | [motion_controller.py](control/motion_controller.py) | `control_tick` 检查输入并发布指令，`check_transition` 核验连续保持时间 |

S3 和 S5 复用 `FeedbackControl` 的模型反算和观测记忆。S4 原生巡航由它转交给独立的 `CascadePD` 实例。修改 S2 的共用反算时，请同时验证过渡模态。

节点的 `foil_feedback_mode` 仅接受 `cascade_pd`。默认启用扰动观测，预测提前量为 0.02 s。历史 PID 与旧回潜调度保存在 [离线验证目录](../../tests/legacy_control/)，不随控制包安装。旧版分配器和起滑函数的模型包入口转发到本包。

在仓库根目录加载已构建的 ROS 2 环境后运行回归测试。

```bash
source /opt/ros/humble/setup.bash
source sim_ws/install/setup.bash
PYTHONNOUSERSITE=1 /usr/bin/python3 -m pytest -q ros_ws/src/control/test ros_ws/tests
```
