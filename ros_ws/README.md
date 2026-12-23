# FOILCRAFT 真机 ROS 2 工作空间

> **从这里开始** · [首次无动力联调](docs/COMMISSIONING.md) · [机载端点清单](../docs/ROS2端点清单.md)
>

V15 构建需同时交付仓库的 `docs/auv_model_v15/`，也可用环境变量 `V15_SOURCE` 指向该目录。包含控制、导航、任务、消息、上位机和数学模型库；不包含 Stonefish、图形仿真器、PyQt 或 MATLAB 依赖。

| 包 | 职责 |
|---|---|
| `vehicle_interfaces` | 传感、导航、任务、模式和执行器消息契约 |
| `auv14_model` | 控制器使用的共享几何/动力学数学库及浮力数据；参数尚未实艇标定 |
| `navigation` | 传感融合、NED 坐标、质量判断和 LOS 航段制导 |
| `mission` | 主模态与任务状态机 |
| `control` | 接收 LOS 服务参考，基于测量状态分配翼舵和推进指令 |
| `device_io` | USB 相机、MCU与独立设备IO、HiPNUC HI91/HI83惯导；现场配置和标定待确认 |
| `onboard_system` | 地面通信、诊断与安全接口；硬件安全判据仍待完善 |
| `ground_station_web` | 通用网页任务/航迹上位机，独立于仿真后端 |
| `onboard_bringup` | 通用启动、真机配置和模型标定覆盖文件 |

```bash
# Ubuntu 22.04 / ROS 2 Humble，目标机上构建，不复制开发机二进制。
cd /path/to/ros_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
bash tools/build_hardware.sh
python3 tools/check_bench.py
# 按联调指南单独复制现场配置并复查后再启动。
```

网页：[http://127.0.0.1:8765](http://127.0.0.1:8765)。真机模板默认关闭控制、FOIL 控制及排水，NED 原点未配置；实际运行前必须完成设备接入、安全检查和模型标定。实际INS/MCU驱动通过统一Topic接入；端点默认关闭，HiPNUC惯导配置后以`ins_enabled:=true`启用原有入口，详见`src/device_io/README.md`第7节。部署与验收边界见 [部署说明](docs/DEPLOYMENT.md)；驱动实现见 [接口契约](docs/INTERFACES.md)。

仿真工作空间独立位于仓库根目录的 `sim_ws/`，复用本目录的机载代码。详细依赖与操作见 [仿真使用说明](../sim_ws/README.md)。

前后排水仓的物理接口、AUV主调深与水翼转换排水逻辑见 [双仓接入说明](docs/TWO_CHAMBER_BALLAST.md)。实艇默认关闭该功能，需真实水量/流量反馈和标定后再启用。

## 文档入口

| 内容 | 文档 |
|---|---|
| 接手、参数配置和实艇联调步骤 | [实艇接手与联调指南](docs/COMMISSIONING.md) |
| 构建、现场配置与部署边界 | [真机部署](docs/DEPLOYMENT.md) |
| Topic、消息、坐标与执行反馈 | [接口契约](docs/INTERFACES.md) |
| MCU、惯导、电调、独立传感器和地面链路 | [设备 IO](src/device_io/README.md) |
| 控制模型来源与原 V14 数学核 | [共享模型](src/auv14_model/README.md) |
