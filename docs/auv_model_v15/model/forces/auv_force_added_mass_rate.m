function tau=auv_force_added_mass_rate(matrices)
% 代表的力：附加质量变化率产生的等效力与力矩。
% 包含内容：按tau=-MA_dot*nu_r计算构型/浸没等变化引起的附加质量变化率项。
% 调用状态：由状态方程调用一次，属于惯性等效项，不重复登记为外载荷。
% 所需参数：无独立物理参数；matrices.MA_dot [质量矩阵单位/s]、matrices.nu_r [m/s;rad/s]。
% 所需参数：来源：P.added_mass.*、P.transition.MA_dot_* 等，统一在auv_parameters.m设置；由方程调用一次。
% V12附加质量变化率的等效广义力；由惯性装配调用一次。
tau=-matrices.MA_dot*matrices.nu_r;
end
