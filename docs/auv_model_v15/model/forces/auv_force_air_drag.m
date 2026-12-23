function [tau,detail]=auv_force_air_drag(state,command,P,time) %#ok<INUSD>
% 代表的力：露出水面艇体的空气阻力及其力矩。
% 包含内容：按艇体露出比例计算的等效空气阻力，以及阻力作用点产生的力矩。
% 调用状态：已接入外部载荷汇总；沿用V12绝对速度模型，尚无独立风速输入。
% 露出艇体空气阻力：沿用V12。
% 参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
% 所需参数：P.air.enable、CD [-]、reference_area [m^2]、position_b [m]；P.env.rho_air [kg/m^3]。
% 所需参数：P.buoy.*及基础浮力脚本所需环境参数：使用同一STL浸没率计算露出比例。
% 输入：state位姿与绝对速度（V12不含风速模型）；command.mode。
% 输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。

tau=zeros(6,1);wet=NaN;
if P.air.enable
 [~,b]=auv_force_buoyancy(state,command,P,time);wet=b.immersion;
 tau=axial_drag_wrench(P.env.rho_air,P.air.CD,P.air.reference_area*max(1-wet,0),state(7:9),state(10:12),P.air.position_b,zeros(3,1));
end
detail=struct('enabled',P.air.enable,'hull_immersion',wet,'position_b',P.air.position_b,'wrench_b',tau);
end
function tau=axial_drag_wrench(rho,CD,A,v,omega,r,rdot)
% AXIAL_DRAG_WRENCH 用等效迎流面积计算支柱、电机包络或空气阻力。
if nargin < 7 || isempty(rdot), rdot=zeros(3,1); end
v_local=v+cross(omega,r)+rdot;
V=norm(v_local); if A<=0 || V<1e-9, tau=zeros(6,1); return; end
F=-.5*rho*CD*A*V*v_local; tau=[F;cross(r,F)];
end
