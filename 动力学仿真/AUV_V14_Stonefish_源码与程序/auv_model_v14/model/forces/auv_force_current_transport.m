function tau=auv_force_current_transport(state,matrices)
% 代表的力：海流坐标输运补偿的等效力与力矩。
% 包含内容：世界系恒定海流在转动艇体系中的速度导数，经附加质量矩阵转换得到的补偿项。
% 调用状态：由状态方程调用一次，属于惯性等效项；海流引起的阻力仍在各受力脚本计算。
% 所需参数：无独立物理参数；matrices.MA、matrices.current_b [m/s]、state(10:12) [rad/s]。
% 所需参数：海流来源P.env.current_n [m/s]，统一在auv_parameters.m设置；由方程调用一次。
% 世界系恒定海流在旋转艇体系中的输运补偿；由惯性装配调用一次。
nu_current_dot=[-cross(state(10:12),matrices.current_b);zeros(3,1)];
tau=matrices.MA*nu_current_dot;
end
