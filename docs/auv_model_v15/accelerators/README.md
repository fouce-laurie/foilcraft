# V15 数值加速器

本目录使用本机 MATLAB R2024b、MATLAB Coder 和 Visual Studio Build Tools 2022 编译。MEX执行本V15模型的数值运算；参数由总参数入口及数值适配器传入。时间推进仍为最大5 ms子步的四元数RK4。

| 构建入口 | 内核用途 |
| --- | --- |
| `auv_build_compiled_kernels` | 四片主翼、四根连杆的纯载荷计算 |
| `auv_build_equivalent_kernels` | 原构型公式和舱内水域质量矩 |
| `auv_build_rhs_kernel` | 标准RHS的载荷、质量矩阵、灌排水数值计算 |
| `auv_build_main_diagnostics_kernel` | 主翼完整诊断，保留全部积分点和数组 |
| `auv_build_lookup_kernels` | 离线STL批量切片与在线浸高PCHIP插值 |

按表格顺序构建；先关闭正在使用内核的GUI和计算池。生成代码位于`generated_v14*`，应修改模型源码及构建入口，避免手动修改生成文件。`compiled_kernel_manifest.mat`用于启动时检查内核是否过期。

继承的数值叶函数为`auv_exact_clip_mex`（STL半空间体积/一阶矩）、`auv_added_mass_exact_mex`（附加质量）、`auv_foil_surface_exact_mex`（分布侧翼载荷）。源文件分别为`auv_exact_clip_mex.cpp`、`auv_added_mass_compiled.m`、`auv_foil_batch_compiled.m`。它们由`exact_acceleration_enable`控制。

`compiled_kernels_enable`控制当前模型的编译路径；两个开关都设为false可恢复MATLAB计算。非标准受力回调、未支持的数值布局或缺失/过期内核使用原MATLAB路径。完整RHS由原脚本生成，编译舍入误差通过`test_realtime_kernels`和历史轨迹对照校验；物理边界另行验证。

主要测试为`test_realtime_kernels`、`test_compiled_kernels`、`test_lookup_kernels`、`test_full_pose_lookup`、`validate_equivalent_trajectory`、`run_mechanism_boundary_tests`及GUI测试。

2026-11-09机构修正后，构建清单包含镜像水翼积分、收起外露比例、小尾舵随杆几何和连杆附加质量遮蔽函数。MATLAB与编译RHS统一处理这些边界。`validate_equivalent_trajectory`仅在测试内恢复历史小浮力表、旧尾舵位置和旧遮蔽设置，以隔离编译优化误差；当前实物布局由`test_stowed_shielding`、`test_glide_tail_mount`、`test_symmetric_straight_run`及当前模型的`test_realtime_kernels`验证。

GUI使用连续后台步进、输入版本和采样队列。GUI刷新参数不进入数值内核的物理参数向量。

2026-11-10固定安装角接口调整后，构型、舱水几何与RHS的新MEX位于`fixed_installation_v14`，由路径准备函数优先加载；清单同时验证二进制路径。该目录可与已打开GUI加载的旧DLL并存，重新启动GUI后使用新内核。主翼、连杆和诊断内核的数值参数布局保持不变。
