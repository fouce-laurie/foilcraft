function [tau,detail]=auv_force_hull_damping(state,command,P,time) %#ok<INUSD>
% 代表的力：艇体水动力阻尼及可选方向导数力与力矩。
% 包含内容：艇体局部六自由度线性/二次阻尼，以及可选的横向力Y和偏航力矩N方向导数项。
% 调用状态：已接入外部载荷汇总；翼面、连杆和推进舱阻力在各自机构脚本计算。
% 艇体水阻：V12局部阻尼及可选方向导数，不含翼/杆/推进舱重复阻力。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.hydro.Dlin_diag、Dquad_diag：艇体局部六自由度线性/二次阻尼系数，SI单位。
% 所需参数：P.hydro.hull_damping_fraction [-]、hull_damping_reference_b [m，除Z平移外]。
% Z向局部来流及力矩统一使用P.geom.hull.center_b [m]作为投影面积形心的工程近似。
% 所需参数：P.hydro.directional_enable、directional_matrix [SI]、directional_reference_speed [m/s]。
% 所需参数：P.env.current_n [m/s]；浮力脚本所需P.buoy.*、P.geom.lateral_symmetry_enable、P.env.rho/g。
% 输入：state位姿/速度；command.mode及构型。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。

a=auv_force_context(state,command,P);[~,b]=auv_force_buoyancy(state,command,P,time);
wet=b.immersion;D=hull_damping_matrix(a.nu_r,wet,P);damping=-D*a.nu_r;directional=zeros(6,1);
if P.hydro.directional_enable
 directional([2 6])=P.hydro.directional_matrix*a.nu_r([2 6])*abs(a.nu_r(1))/max(P.hydro.directional_reference_speed,1e-6)*wet;
end
tau=damping+directional;
detail=struct('D',D,'immersion',wet,'damping_wrench_b',damping,'directional_wrench_b',directional,...
 'heave_reference_b',P.geom.hull.center_b(:));
end
function D=hull_damping_matrix(nu_r,hull_immersion,P)
% HULL_DAMPING_MATRIX 仅将艇体局部粘性阻尼平移到固定原点 Ob。
% 翼面/支柱/电机使用显式受力，不再复制整艇系数生成其阻尼矩阵。
% 局部参考点固定，不随配重目标/舱内水质量改变；系数仍需 CFD/PMM 标定。
r=P.hydro.hull_damping_reference_b(:); Pk=[eye(3),-skew3(r);zeros(3),eye(3)];
% 只修正Z平移阻力这一行；X/Y和直接转动阻尼保持原定义。
% 同一行同时用于速度与载荷平移，保证nu'*tau=-nu_local'*Dloc*nu_local<=0。
heave=P.geom.hull.center_b(:);Pk(3,4:6)=[heave(2),-heave(1),0];
nu_hull=Pk*nu_r;
Dloc=diag(P.hydro.hull_damping_fraction*...
    (P.hydro.Dlin_diag(:)+P.hydro.Dquad_diag(:).*abs(nu_hull)));
D=clip(hull_immersion,0,1)*(Pk'*Dloc*Pk);
end
function y=clip(x,a,b), y=min(max(x,a),b); end

function S=skew3(v), S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0]; end

