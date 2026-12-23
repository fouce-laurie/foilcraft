# FOILCRAFT 多模态水翼艇

ROS 2 Humble 项目，支持水下航行、起滑、水翼巡航和收翼回落。机载与仿真共用任务、导航和控制代码。仿真默认使用 V15 动力学模型，部分包名沿用 V14。

| 开发任务 | 入口 |
| --- | --- |
| 机载构建与首次无动力联调 | [机载工作空间](ros_ws/README.md) · [联调指南](ros_ws/docs/COMMISSIONING.md) |
| 控制器与任务切换 | [控制律](ros_ws/src/control/control/) · [任务与模态](ros_ws/src/mission/mission/) |
| ROS 消息与设备 | [接口约定](ros_ws/docs/INTERFACES.md) · [设备 IO](ros_ws/src/device_io/README.md) |
| 闭环仿真与网页上位机 | [仿真工作空间](sim_ws/README.md) · [网页源码](ros_ws/src/ground_station_web/) |
| 浮力、翼面与灌排水 | [V15 模型](docs/auv_model_v15/README_V15.md) · [双仓控制](ros_ws/docs/TWO_CHAMBER_BALLAST.md) |

## 首次构建

建议使用 Ubuntu 22.04 和 ROS 2 Humble。安装 Git LFS 后在仓库根目录执行以下命令。

```bash
git lfs install --local
git lfs pull
git lfs fsck
source /opt/ros/humble/setup.bash
python3 ros_ws/tools/audit_workspace.py
bash ros_ws/tools/build_hardware.sh
```

以上步骤仅构建机载软件。实艇接电、标定和控制使能前，请先阅读联调指南。仿真构建另见仿真工作空间。

## 代码与数据边界

- `docs/auv_model_v15/` 包含 C++ 内核、MATLAB 源码和 Git LFS 管理的浮力表。缺少浮力表时请先检查 LFS 下载。
- `动力学仿真/` 提供 Stonefish 部署源码和三维资源。`auv_model_v8/data/buoyancy_lookup.mat` 供兼容层初始化使用。
- 网页地面站随仓库提供。三屏桌面端单独维护，联调时将其放到根目录下的 `auv_hmi - 副本 (2)/`，安装 PySide6 后再使用 `sim_ws/tools/run_hmi_v11_route.py`。
- 只提交源码、配置模板、必要数据、测试输入及维护文档。现场配置、遥测、构建目录、汇报材料和历史实验输出留在本地。部分历史分析脚本需要自行提供对应的原始数据。
