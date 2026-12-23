function [MRB,info]=auv_rigid_body_matrix(geom,P,water)
% MASS_PROPERTIES 计算整艇质量、重心、惯量和刚体质量矩阵。
% 各部件局部惯量经旋转和平行轴定理换算到固定艇体原点 Ob。
% 可选water来自统一舱水质量属性模型；旧活塞不额外增加质量。
% 不传water的机构惯性反作用内部调用仍只处理原固定/收放部件。
% 此文件只计算惯性，排水体积与浮心在独立浮力文件计算。
persistent execution_key dry_geometry dry_matrix dry_info
if isfield(P,'execution') && isequal(P.execution.id,execution_key) && isequaln(geom,dry_geometry)
 MRB=dry_matrix;info=dry_info;
else
masses=[P.mass.hull;P.mass.front_arm;P.mass.front_wing;P.mass.rear_arm;P.mass.rear_wing;P.mass.prop;P.midwing.mass_each;P.midwing.mass_each;...
    0;0;P.fixed_prop.mass_kg];
r=[P.mass.hull_cg_b,geom.r_fa,geom.r_fw,geom.r_ra,geom.r_rw,geom.r_prop,geom.r_mid_port,geom.r_mid_starboard,...
    P.piston.front_position_b(:),P.piston.rear_position_b(:),geom.r_fixed_prop];
R6={eye(3),geom.R_f_arm,geom.R_wf,geom.R_r_arm,geom.R_wr,geom.R_prop,geom.R_mid_port,geom.R_mid_starboard,eye(3),eye(3),geom.R_fixed_prop};
Ilocal={P.mass.inertia_body,P.mass.inertia_front_arm,P.mass.inertia_front_wing,P.mass.inertia_rear_arm,...
    P.mass.inertia_rear_wing,P.mass.inertia_prop,P.mass.inertia_midwing,P.mass.inertia_midwing,...
    zeros(3),zeros(3),P.fixed_prop.inertia_b};
m=sum(masses); rg=(r*masses)/m; I_O=zeros(3);
for k=1:numel(masses)
    Ik=R6{k}*Ilocal{k}*R6{k}'; rk=r(:,k);
    if k==3,Ik=.5*(geom.R_wfl*Ilocal{k}*geom.R_wfl'+geom.R_wfr*Ilocal{k}*geom.R_wfr');end
    if k==5,Ik=.5*(geom.R_wrl*Ilocal{k}*geom.R_wrl'+geom.R_wrr*Ilocal{k}*geom.R_wrr');end
    I_O=I_O+Ik+masses(k)*((rk'*rk)*eye(3)-rk*rk');
end
dry_mass=m;
MRB=[m*eye(3),-m*skew3(rg);m*skew3(rg),I_O];MRB=0.5*(MRB+MRB');
info=struct('mass_total',m,'dry_mass_kg',dry_mass,'water_mass_kg',0,...
    'center_of_gravity_b',rg,'inertia_about_origin',I_O);
if isfield(P,'execution')
 execution_key=P.execution.id;dry_geometry=geom;dry_matrix=MRB;dry_info=info;
end
end
if nargin>=3 && P.flood.enable
    m=info.mass_total;rg=info.center_of_gravity_b;I_O=info.inertia_about_origin;dry_mass=info.dry_mass_kg;
    rg=(m*rg+water.mass_kg*water.center_b)/(m+water.mass_kg);
    m=m+water.mass_kg;I_O=I_O+water.inertia_O;
MRB=[m*eye(3),-m*skew3(rg);m*skew3(rg),I_O]; MRB=0.5*(MRB+MRB');
info=struct('mass_total',m,'dry_mass_kg',dry_mass,'water_mass_kg',m-dry_mass,...
    'center_of_gravity_b',rg,'inertia_about_origin',I_O);
end
end


function S=skew3(v),S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0];end
