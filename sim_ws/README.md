# V15 闭环仿真

从仓库根目录运行。需要 ROS 2 Humble、C++17、CMake、HDF5、json-c 开发库及 Stonefish 1.6。Stonefish 默认前缀为 `/usr/local`，可设置 `V14_STONEFISH_ROOT`。首次构建会下载 Octave 兼容环境到 `sim_ws/native/`。先按[项目说明](../README.md)获取 LFS 数据。

```bash
bash sim_ws/tools/build_native.sh
bash sim_ws/tools/build_ros.sh
bash sim_ws/tools/build_v15_plant.sh
bash sim_ws/tools/run_connected.sh headless:=true
```

打开 [网页上位机](http://127.0.0.1:8765)，在“仿真调试”中点击“运行”，等待导航初始化，再从“任务航线”提交航点。去掉 `headless:=true` 可打开三维窗口。后端默认端口为 8140。需要切换至 V14 时，在启动命令前加 `FOIL_MODEL_VERSION=14`。

## 收翼后待命回归

构建完成后，在独立终端从仓库根目录运行 `bash sim_ws/verification/20261221_recovery/run.sh standby 24`。该脚本使用独立端口，读取同目录的 `route_input.json`，检查末个水翼航点结束后是否经 S5 进入 S1，并继续观察 60 秒。S1 允许漂移。若后续还有水下航点，S5 转入 S2 继续任务。

运行输出留在本地。两个旧版 `initial_session.json` 是诊断脚本读取的初态样本。
