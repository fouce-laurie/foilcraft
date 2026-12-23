# V15 动力学模型

机载数学库和仿真桥共用此目录。修改模型时从 [参数入口](model/auv_parameters.m) 和 [力模型](model/forces/) 开始。

- [数值内核](accelerators/README.md)中的 `generated_v14_rhs/build_rhs/` 保留旧版目录名。ROS 构建会直接编译其中的 C++ 源码。
- `data/buoyancy_lookup.mat` 是 Git LFS 管理的全姿态浮力表。通过 `git lfs fsck` 检查本地对象。
- [灌排水设计](docs/灌排水模型与模态边界设计.md)记录模型假设，当前实现见 [auv_flood_system.m](model/auv_flood_system.m)。
- [tests](tests/) 包含模型测试和参考输入。历史实验输出和本机编译的 MEX 文件不随源码分发。
