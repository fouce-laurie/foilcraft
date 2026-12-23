# 真机部署说明

## 交付边界

`ros_ws` 是机载软件工作空间，构建需提供 V15 数值源码和浮力表。控制器依赖通用数学库 `auv14_model`，不导入或订阅 Stonefish 真值、物理步、外力 Topic，也不依赖仿真包。数学库的参数仍需实艇/台架标定，软件结构可部署不等于已完成实艇控制验收。

当前HiPNUC INS与MCU_A/B的IO协议已有实现，现场通信参数、标定及硬件安全判据尚待验收。原有定时 Empty 假遥测已停止。操作员核实准备情况后在网页确认 AUV 就绪；任务和确认齐备后模式才能从 S1 进入 S2。缺少真实导航或执行反馈时控制器仍失能，地面站确认不能代替硬件反馈。USB 相机、导航/LOS、任务状态机、网页上位机和最小控制算法已有实现。

## 配置位置

复制并修改以下配置到目标机自己的目录，避免构建时覆盖现场配置：

```bash
mkdir -p ~/foilcraft_config
cp -n src/device_io/config/io.yaml ~/foilcraft_config/io.yaml
cp -n src/onboard_bringup/config/hardware.yaml ~/foilcraft_config/hardware.yaml
cp -n src/onboard_bringup/config/model_calibration.yaml ~/foilcraft_config/model_calibration.yaml
```

- `hardware.yaml`：NED 原点、导航质量/超时、LOS 航速、控制增益和控制开关。
- `model_module: auv14` 是真机默认数学库。原 V14 数学核、参数来源与覆盖方法见 [共享模型](../src/auv14_model/README.md)；仿真控制配置位于相邻的 `sim_ws/`。
- `model_calibration.yaml`：实测模型参数覆盖，按 `auv14_model/data/v15_nominal.json` 的键层级填写。空映射 `{}` 使用未标定参考值。
- 真机模板默认 `enable_control: false`、`enable_foil_control: false`、`origin_configured: false`。首次调试时保持两个开关关闭；全浸没 B=W 工程选项默认关闭，不要直接复用仿真配置作为真机配置。
- `lower_prop_pair` 是实际安装构型选项；共享模型保留 V14 上下电机相对偏移和随机构移动的修正，仍需实物确认。

完成真实驱动、坐标/单位/反馈核对和标定后，使用现场配置启动：

```bash
bash tools/run_hardware.sh \
  io_config_file:=$HOME/foilcraft_config/io.yaml \
  params_file:=$HOME/foilcraft_config/hardware.yaml \
  model_overrides_file:=$HOME/foilcraft_config/model_calibration.yaml
```

默认`device_backend:=hardware`：`io_gateway`进程直接实例化MCU_A/B、电调和独立传感器组件，不新增节点。端点和写使能仍由统一`device_io/config/io.yaml`控制，默认全部关闭；用`io_config_file:=绝对路径`指定现场配置。真实驱动另行启动时显式使用`device_backend:=external`，该模式不装配上述硬件组件，但 ground_link 仍受 io.yaml 独立控制。HiPNUC惯导HI91/HI83驱动沿用独立`ins_gateway`入口，默认`ins_enabled:=false`；现场填写同一io.yaml的`ins_gateway`段并确认安装、COORD、航向参考及上游延迟界限后，使用`ins_enabled:=true`启用。具体接线和验证见 [设备 IO](../src/device_io/README.md) 第7节。选配 USB 相机：`camera_enabled:=true`；关闭网页：`web_ui:=false`。网页默认绑定本机回环地址，远程访问可用 SSH 转发 `ssh -L 8765:127.0.0.1:8765 user@vehicle`。

## 构建与迁移

硬件构建由 `tools/build_hardware.sh` 仅编译 `src/`。Stonefish 桥和仿真依赖位于仓库根目录的 `sim_ws/`，不参与真机默认构建。同时交付 `docs/auv_model_v15/`，保留与 `ros_ws/` 的相对位置，或用 `V15_SOURCE` 指定其绝对路径；在 Jetson/ARM64 上重新 `rosdep install` 和构建，开发机的 x86 install 目录不是跨架构交付物。ROS 2 Humble 和系统 NumPy/SciPy 由 rosdep 管理，避免用户 pip 包覆盖不兼容版本。

现场部署仅 source `/opt/ros/humble/setup.bash` 与本工作空间的 `install/setup.bash`。不要 source `sim_ws/install`、已退役仿真工作空间或旧 V8 工程来运行真机工程。验收记录、标定数据和现场配置应独立保存。

## 前后排水仓

实际驱动还需提供 `ballast/state`，接收 `ballast/command`。V15 采用连通舱、前后两泵与被动下部进水孔。`BallastCommand.inlet_open` 仅作兼容，不可据此控制阀门。常规定深由四片主翼舵面完成。实测容量、泵流量及水量反馈未核实前保持排水关闭，见 [双仓说明](TWO_CHAMBER_BALLAST.md)。
