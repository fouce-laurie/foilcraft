# FOILCRAFT 多模态水翼艇

ROS 2 Humble 项目，支持水下航行、起滑、水翼巡航和收翼回落。机载与仿真共用任务、导航和控制代码。仿真默认使用 V15 动力学模型，部分包名沿用 V14。

| 开发任务 | 入口 |
| --- | --- |
| 机载构建与首次无动力联调 | [机载工作空间](ros_ws/README.md) · [联调指南](ros_ws/docs/COMMISSIONING.md) |
| 控制器与任务切换 | [控制律](ros_ws/src/control/control/) · [任务与模态](ros_ws/src/mission/mission/) |
| ROS 消息与设备 | [接口约定](ros_ws/docs/INTERFACES.md) · [设备 IO](ros_ws/src/device_io/README.md) |
| 闭环仿真与网页上位机 | [仿真工作空间](sim_ws/README.md) · [网页源码](ros_ws/src/ground_station_web/) |
| 浮力、翼面与灌排水 | [V15 模型](docs/auv_model_v15/README_V15.md) · [双仓控制](ros_ws/docs/TWO_CHAMBER_BALLAST.md) |

## 项目演示

| PPT | 主要内容 |
| --- | --- |
| [三屏联调与海流对照 · 15 页](docs/slides/水翼艇_口头汇报_三屏联调版.pptx) | 从起滑、航点跟踪到收翼待命，对照三屏遥测与仿真状态。第 12–14 页展示桌面端联调。 |
| [控制系统与仿真图解 · 48 页](docs/slides/水翼艇控制系统_仿真图解增强版.pptx) | 从 ROS 2 架构到控制分配。第 45–48 页展示模态切换和水下盘旋误差。 |

两份演示采用不同任务。末点为水翼航点时收翼后返回 S1 待命，后续有水下航点时转入 S2。曲线和数值对应各自的仿真记录。

## 惊鲨三屏桌面端

在安装 PySide6 的 Python 环境中，从仓库根目录启动总览监控、遥控与调参、地图与任务三个窗口。

```bash
python3 auv_hmi/main.py --screen all
```

[桌面端使用说明](auv_hmi/README.md) · [V1.1 接口说明](ros_ws/src/device_io/docs/HMI_V11.md)

完成[仿真构建](sim_ws/README.md)后，可单独执行 `python3 sim_ws/tools/run_hmi_v11_route.py --fresh` 启动三航点联调。先关闭上一轮联调实例，避免端口冲突。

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
- 网页地面站和三屏桌面端均随仓库提供。桌面端的 V4 艇体模型由 Git LFS 管理。
- 只提交源码、配置模板、必要数据、测试输入及维护文档。现场配置、遥测、构建目录、汇报材料和历史实验输出留在本地。部分历史分析脚本需要自行提供对应的原始数据。
