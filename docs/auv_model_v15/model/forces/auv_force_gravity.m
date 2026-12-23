function [tau,detail]=auv_force_gravity(state,command,P,time) %#ok<INUSD>
% 代表的力：干艇重力及其力矩，各模态持续存在。
% 包含内容：干艇部件重量，作用于当前实际构型的干艇重心，力矩关于O。
% 舱水重量由有效浮力脚本计一次；完整质量矩阵仍包含舱水惯性。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.env.g [m/s^2]；P.mass.* 各部件质量[kg]、重心[m]与惯量[kg*m^2]。
% 所需参数：P.geom.*、P.midwing.*、P.fixed_prop.*、P.piston.* 几何安装位置，与MRB共用。
% 所需参数：P.transition.fold_rate_f/r [rad/s]、P.fold.* 构型限位。
% 输入：state姿态；command实际收放角/翼片角[deg]。不读取舱水或mode门控。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。

a=auv_force_context(state,command,P);
[~,m]=auv_rigid_body_matrix(a.geometry,P);
F=a.R'*[0;0;m.mass_total*P.env.g];r=m.center_of_gravity_b;tau=[F;cross(r,F)];
detail=struct('mass_kg',m.mass_total,'position_b',r,'force_b',F,'moment_b',tau(4:6));
end
