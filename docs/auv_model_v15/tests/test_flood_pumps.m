function report=test_flood_pumps()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters(struct('flood',struct('internal',struct('enable',false),'two_phase',struct('enable',false),'preserve_dry_cg',true)));c=auv_command();x=zeros(12,1);x(3)=9;x=auv_flood_initialize(x,P);
assert(numel(x)==14 && x(13)==P.flood.capacity_m3 && x(14)==0);
assert(abs(P.mass.declared_total-156.9947)<1e-10);
assert(abs(P.mass.declared_total+P.flood.full_water_mass_kg-P.env.rho*P.flood.full_displacement_m3)<1e-10);
% 满舱只标定总重量，不强制消除重心/浮心不一致产生的真实力矩。
[B,b]=auv_force_buoyancy(x,c,P,0);[G,g]=auv_force_gravity(x,c,P,0);
assert(norm(B(1:3)+G(1:3))<1e-9 && abs(g.mass_kg-P.mass.declared_total)<1e-10);
c.mode='underwater';[B2,b2]=auv_force_buoyancy(x,c,P,0);assert(isequal(B,B2) && isequal(b,b2));
assert(~b.underwater_reference_neutral);
% 同一姿态改变舱水，STL几何浮力/浮心相同；有效浮力/MRB改变，干艇重力不变。
y=x;y(13)=x(13)/2;y(14)=x(13)/2;
[By,by]=auv_force_buoyancy(y,c,P,0);[Gy,gy]=auv_force_gravity(y,c,P,0);
assert(isequal(b.geometric_wrench_b,by.geometric_wrench_b) && isequal(G,Gy) && By(3)<B(3));
A=auv_6dof_matrices(x,c,P);D=auv_6dof_matrices(y,c,P);
assert(norm(A.MRB-D.MRB,'fro')>1 && abs(D.rigid.mass_total-gy.mass_kg-P.env.rho*y(13))<1e-10);
assert(isequal(A.MA,D.MA)); % 外部附加质量未把舱内水重复计入。
% 满舱潜水开泵可循环，水量不变但两泵出口仍有喷流反作用。
c.pump_front=1;c.pump_rear=1;f=auv_flood_system(x,c,P,0);
assert(f.volume_rate_m3_s==0 && abs(f.top_flow_m3_s-sum(f.pump_flows_m3_s))<1e-14);
assert(norm(f.momentum_wrench_b)>0 && all(f.pump_flows_m3_s>0) && all(f.top_wrench_b==0));
[next,diag]=auv_step(x,c,.02,P,0);assert(abs(next(13)-x(13))<1e-12 && all(isfinite(next)));
assert(isfield(diag.inertia_terms,'water_mass_rate'));
% 上口露出：无海水补入，排水量与重量下降率守恒；不依赖mode标签。
x(3)=-P.flood.vent.position_b(3)-.2;
f=auv_flood_system(x,c,P,.1);assert(f.vent_wet_fraction==0 && f.volume_rate_m3_s<0 && f.top_flow_m3_s==0);
old=c;c.mode='surface';fa=auv_flood_system(x,c,P,.1);assert(isequal(f,fa));c=old;
assert(abs(f.volume_rate_m3_s+sum(f.pump_flows_m3_s))<1e-14);
% 只积分内部状态，固定艇体姿态，核验实际净排水与气量连续传递。
startV=x(13);h=.005;
for j=1:20
    a=internal_rhs(x,(j-1)*h);b1=internal_rhs(x+h*a/2,(j-.5)*h);
    a2=internal_rhs(x+h*b1/2,(j-.5)*h);b3=internal_rhs(x+h*a2,j*h);
    x=x+h*(a+2*b1+2*a2+b3)/6;
end
assert(abs(startV-x(13)-.1*sum(P.flood.pumps.rated_flow_m3_s))<1e-10,...
    '固定姿态排水量不符：实际 %.12g，目标 %.12g，气量 %.12g。',startV-x(13),.1*sum(P.flood.pumps.rated_flow_m3_s),x(14));
assert(abs(x(14)-(P.flood.capacity_m3-x(13)))<1e-10);
% 从部分排空再入水：上口能补入水，气压/气量为有限状态。
y=x;y(3)=1;y(13)=P.flood.capacity_m3/2;y(14)=P.flood.capacity_m3/2;
c.pump_front=0;c.pump_rear=0;f=auv_flood_system(y,c,P,0);
assert(f.top_flow_m3_s>0 && f.volume_rate_m3_s>0 && isfinite(f.air_pressure_Pa));
% 固定姿态再灌水与开口半浸没：显式积分保持水量/气量有界，不能因边界抖动产生负水量。
for scenario=1:2
    z=y;z(3)=.5;
    if scenario==2,z=x;z(3)=-P.flood.vent.position_b(3);c.pump_front=1;c.pump_rear=1;end
    for j=1:100
        a=internal_rhs(z,(j-1)*h);b1=internal_rhs(z+h*a/2,(j-.5)*h);
        a2=internal_rhs(z+h*b1/2,(j-.5)*h);b3=internal_rhs(z+h*a2,j*h);
        z=z+h*(a+2*b1+2*a2+b3)/6;
        assert(z(13)>=0 && z(13)<=P.flood.capacity_m3 && z(14)>=0 && all(isfinite(z)));
    end
end
c.pump_front=0;c.pump_rear=0;
% 开口允许向外排水，不能只写成单向进水口。
Q=P;Q.flood.positions_user_override=true;
Q.flood.vent.position_b=Q.flood.geometry.center_b+[0;0;Q.flood.geometry.dimensions_m(3)/2];
Q=auv_parameters(Q);y(3)=-Q.flood.vent.position_b(3)-.1;
f=auv_flood_system(y,c,Q,0);assert(f.top_flow_m3_s<0);
% 无水吸入口不能继续按额定流量喷水；独立前后泵指令和力矩。
y=x;y(13)=0;y(14)=P.flood.capacity_m3;c.pump_front=1;c.pump_rear=1;
f=auv_flood_system(y,c,P,0);assert(all(f.pump_flows_m3_s==0));
c.pump_rear=0;y=x;f=auv_flood_system(y,c,P,0);assert(f.pump_flows_m3_s(1)>0 && f.pump_flows_m3_s(2)==0);
port=P.flood.pumps.outlet_positions_b(:,1);
assert(norm(f.pump_wrenches_b(4:6,1)-cross(port,f.pump_wrenches_b(1:3,1)))<1e-12);
% 忽略绝对动量通量后的简化表达：只保留姿态水形导数，不能虚构“减重推力”。
y=x;y(7)=2;y(13)=.6*P.flood.capacity_m3;y(14)=P.flood.capacity_m3-y(13);
f=auv_flood_system(y,c,P,0);
rate=-f.water_mass_configuration_rate*y(7:12);
assert(abs(rate(1)+f.momentum_wrench_b(1))<1e-10);
assert(abs(f.water_mass_matrix_rate(1,1))>0); % 真实质量导数仍诊断，不作为额外推进项。
% 上口始终无动量；露出时仅有各自出口的相对射流，大小rho*Q²/A。
assert(all(f.top_wrench_b==0));
for k=1:2
    area=pi*(P.flood.pumps.outlet_diameters_m(k)/2)^2;
    expected=-P.env.rho*f.pump_flows_m3_s(k)^2/area*P.flood.pumps.outlet_directions_b(:,k);
    assert(norm(f.pump_wrenches_b(1:3,k)-expected)<1e-12);
end
% 倾斜液面裁剪同时改变重心与惯量，质量矩阵保持对称正定。
y(4:5)=[.13;.21];w=auv_flood_mass_properties(y,P);
assert(abs(w.mass_kg-P.env.rho*y(13))<1e-10 && min(eig(w.inertia_O))>0);
T=auv_6dof_matrices(y,c,P);assert(norm(T.M-T.M','fro')<1e-10 && min(eig(T.M))>0);
% 单位立方体被z=x平面均分：水体形心(-1/6,0,1/6)，关于原点惯量rho/12*I。
Q=P;Q.flood.geometry.center_b=zeros(3,1);Q.flood.geometry.dimensions_m=ones(3,1);Q.flood.capacity_m3=1;
Q.flood.preserve_dry_cg=false; % 此段专门验证真实裁剪几何积分，不启用等效重心假设。
unit=zeros(14,1);unit(13)=.5;normal=[-1;0;1]/sqrt(2);
w=auv_flood_mass_properties(unit,Q,.5,normal);
assert(norm(w.center_b-[-1/6;0;1/6])<1e-9);
assert(norm(w.inertia_O-P.env.rho/12*eye(3),'fro')<1e-7);
% 关掉舱水机构后也不能恢复已删除的水下强制B=W。
Q=P;Q.flood.enable=false;Q=auv_parameters(Q);z=zeros(12,1);z(3)=9;
[bb,~]=auv_force_buoyancy(z,c,Q,0);[gg,~]=auv_force_gravity(z,c,Q,0);
assert(norm(bb(1:3)+gg(1:3))>100);
report=struct('passed',true,'dry_mass_kg',P.mass.declared_total,'full_water_mass_kg',P.flood.full_water_mass_kg,...
    'full_displacement_m3',P.flood.full_displacement_m3,'stl_unchanged_by_water',true,...
    'mass_conservation',true,'submerged_jet_retained',true,'relative_jet_only',true,'variable_mass_transport',true);
disp(report);
    function dx=internal_rhs(z,time)
        f=auv_flood_system(z,c,P,time);dx=zeros(14,1);dx(13:14)=[f.volume_rate_m3_s;f.air_content_rate_m3_s];
    end
end
