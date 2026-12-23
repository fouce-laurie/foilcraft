function [tau,detail]=auv_force_external(state,command,P,time)
% 外载荷：原艇体系试验端口，加惯性系竖直方向的零均值持续小扰动。
% 扰动作用于当前构型干艇重心；力矩关于O计一次，不直接修改状态或绘图数据。
% 默认舱水保持干艇重心时，扰动也通过整艇重心，不额外施加绕重心力偶。
% 参数与开关统一见P.test.vertical_disturbance；不随干湿/起滑状态切换。
tau=P.test.external_wrench_b(:);validateattributes(tau,{'numeric'},{'size',[6 1],'real','finite'});
d=P.test.vertical_disturbance;force_z=0;F=zeros(3,1);r=zeros(3,1);disturbance=zeros(6,1);
if d.enable && d.amplitude_N>0
 force_z=d.amplitude_N*sin(2*pi*time/d.period_s+deg2rad(d.phase_deg));
 a=auv_force_context(state,command,P);[~,mass]=auv_rigid_body_matrix(a.geometry,P);
 r=mass.center_of_gravity_b;F=force_z*a.normal;
 disturbance=[F;cross(r,F)];tau=tau+disturbance;
end
detail=struct('source','external_and_vertical_disturbance','wrench_b',tau,...
 'constant_wrench_b',P.test.external_wrench_b(:),'disturbance_wrench_b',disturbance,...
 'vertical_disturbance_enabled',d.enable,'vertical_force_n_N',force_z,'force_b',F,'position_b',r);
end
