function [tau,detail]=auv_force_internal_pump(state,command,P,time)
% 代表的力：前后两台舱内排水泵的水射流反作用力与力矩，上口动量按用户要求忽略。
% 包含内容：两泵有实际向外流量即计算相对喷流载荷，包括水下循环；同机构只登记一次。
% 调用状态：已接入；双泵额定流量、开口位置与尺寸暂定，待CAD/台架/CFD确认。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.flood.*，见总参数4.3节；几何[m]、流量[m³/s]、压强[Pa]、时间[s]。
% 所需参数：flood.enable/capacity_m3/initial_water_volume_m3、geometry.center_b/dimensions_m。
% 所需参数：flood.vent.position_b/outward_normal_b/diameter_m、discharge_coefficient/counterflow_scale/boundary_width_m。
% 所需参数：flood.pumps.pickup_positions_b/outlet_positions_b/outlet_directions_b、rated_flow_m3_s、outlet_diameters_m/pickup_diameters_m。
% 所需参数：flood.atmosphere_pressure_Pa/initial_air_pressure_Pa、air_relaxation_s、flow_guard_s、mass_rate_fd_s、volume_tolerance_m3/pressure_tolerance_Pa。
% 所需参数：P.env.rho/rho_air [kg/m³]、g [m/s²]；P.wave.*；P.buoy.waterline_depth [m]。
% 输入：state前12维为艇体状态，13为舱水体积[m³]，14为气体大气压等效体积[m³]。
% 输入：command.pump_front/pump_rear均为0~1流量指令，pump_front_enable/pump_rear_enable为独立0/1启停接口。
% 边界：泵不按整艇模态禁用，空舱/准静态吸口无水时无实际排水，指令保留；不以顶部口空气接触比例缩放喷流。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
% 注意：此处已包含出口喷流rho*Q²/A，不能再叠加；水量影响M，姿态水形导数由主方程计一次。
% 完整水质量矩阵导数仅诊断，不再用完整-Mwater_dot*nu配合已删除的绝对动量通量。
detail=auv_flood_system(state,command,P,time);tau=detail.momentum_wrench_b;
end
