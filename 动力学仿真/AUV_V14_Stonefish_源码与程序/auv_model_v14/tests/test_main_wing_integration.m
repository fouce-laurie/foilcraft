function report=test_main_wing_integration()
% 用可解析的湿面积、一阶矩和转动来流验证积分，另检查空间波相位及网格收敛。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v14_prepare_paths();
P=auv_parameters();P.main_wings.integration.strip_enable=false;c=auv_command();x=zeros(12,1);x(3)=9;x(7)=2;
foil=P.geom.front.wing;chord=foil.chord;span=foil.span/2;
[points,area,loads,geom]=auv_main_wing_quadrature(foil,eye(3),zeros(3,1),x,P,0,.25);
assert(geom.wet_fraction==1 && abs(sum(area)-1)<1e-12 && abs(sum(loads)-1)<1e-12);
assert(norm(points'*area)<1e-12);
assert(norm(points'*loads-[chord/4;0])<1e-12);
% 竖直展向，恰好半片浸水：湿面积1/2，湿区展向形心b/4。
x(3)=0;x(4)=pi/2;
[points,area,loads,geom]=auv_main_wing_quadrature(foil,eye(3),zeros(3,1),x,P,0,.25);
assert(abs(geom.wet_fraction-.5)<1e-12 && abs(sum(loads)-.5)<1e-12);
assert(norm(points'*area/sum(area)-[0;span/4])<1e-12);
assert(norm(points'*loads/sum(loads)-[chord/4;span/4])<1e-12);
% 竖直弦向，前缘半片浸水：几何半湿，但原四分之一弦分布保留7/8载荷。
x(4)=0;x(5)=-pi/2;
[points,area,loads,geom]=auv_main_wing_quadrature(foil,eye(3),zeros(3,1),x,P,0,.25);
assert(abs(sum(area)-.5)<1e-12 && abs(sum(loads)-7/8)<1e-12);
assert(abs(points(:,1)'*loads/sum(loads)/chord-17/56)<1e-12);
assert(abs(geom.load_centroid_local_m(1)-17*chord/56)<1e-12);
% 同一半翼切面，后缘方向分布的剩余载荷应为1/8，而非把湿区重新归一化。
[~,~,loads]=auv_main_wing_quadrature(foil,eye(3),zeros(3,1),x,P,0,-.25);
assert(abs(sum(loads)-1/8)<1e-12);
% 全浸均匀流合力与原整翼公式一致，有限翼AR不随面元数重复计算。
x=zeros(12,1);x(3)=9;x(7)=2;c.main_flap_deg=[5;0;0;0];
Q=P;Q.main_wings.enable=[true;false;false;false];Q.main_wings.span_drag_coefficient(:)=0;
[coarse,~]=auv_force_main_wings(x,c,Q,0);
AR=span^2/foil.area_each;slope=2*pi*AR/(2+sqrt(4+AR^2));theta=acos(2*.25-1);
eff=(1-(theta-sin(theta))/pi)*.8*.8;CL=slope*eff*deg2rad(5);CD=.015+CL^2/(pi*.8*AR);
F=.5*P.env.rho*4*foil.area_each*[-CD;0;-CL];g=auv_geometry(c,Q);
r=g.r_fwl+[chord/4;0;0];
assert(norm(coarse-[F;cross(r,F)])<1e-10);
[~,diagnostic]=auv_force_main_wings(x,c,Q,0);displayed=diagnostic.wings.front_port;
assert(abs(displayed.lift_N-.5*P.env.rho*4*foil.area_each*CL)<1e-10);
assert(abs(displayed.drag_N-.5*P.env.rho*4*foil.area_each*CD)<1e-10);
Q.main_wings.integration.chord_subdivisions=5;Q.main_wings.integration.span_subdivisions=7;
assert(norm(auv_force_main_wings(x,c,Q,0)-coarse)<1e-10);
% 半展长浸水时，积分力矩反映真实湿区位置，而非固定原参考点。
Q=P;Q.main_wings.enable=[true;false;false;false];Q.main_wings.span_drag_coefficient(:)=0;
x(4)=.4;x(3)=-sin(.4)*g.r_fwl(2)-cos(.4)*g.r_fwl(3);
[part,d]=auv_force_main_wings(x,c,Q,0);w=d.wings.front_port;
% 有限厚度在水面处的线性湿过渡使形心略向中线回移，可解析求出该修正。
transition_half=foil.thickness*cos(.4)/(2*sin(.4));
expected_point=g.r_fwl+[chord/4;span/4-transition_half^2/(3*span);0];
assert(abs(w.wet_fraction-.5)<1e-12 && abs(w.wet_load_fraction-.5)<1e-12);
assert(norm(part(4:6)-cross(expected_point,part(1:3)))<1e-9);
assert(norm(w.distributed_moment_b)>1e-3);
assert(norm(part(4:6)-cross(w.position_b,w.force_b)-w.distributed_moment_b-w.intrinsic_moment_b)<1e-10);
% 偏航引起沿展向非均匀速度：解析积分检验合力与横滚力矩。
x=zeros(12,1);x(3)=9;x(7)=2;x(12)=.4;
[part,d]=auv_force_main_wings(x,c,Q,0);w=d.wings.front_port;yc=g.r_fwl(2);
speed=2-.4*yc;mean_square=speed^2+.4^2*span^2/12;
expected_Fz=-.5*P.env.rho*foil.area_each*CL*mean_square;
expected_y=yc-2*speed*.4*(span^2/12)/mean_square;
assert(abs(part(3)-expected_Fz)<1e-9 && abs(part(4)/part(3)-expected_y)<1e-10);
assert(max(w.quadrature.speed_m_s)-min(w.quadrature.speed_m_s)>.01);
% 面元力与力矩可独立复核，固有力偶只能积分一次。
Q.main_wings.CM0(1)=.07;[part,d]=auv_force_main_wings(x,c,Q,0);w=d.wings.front_port;
q=w.quadrature;expected=sum(cross(q.positions_b,q.forces_b,1)+q.intrinsic_moments_b,2);
assert(norm(part-[sum(q.forces_b,2);expected])<1e-10);
% 混合姿态、部分浸水和角速度下检查网格收敛。
x=zeros(12,1);x(4:6)=[.26;.08;.2];x(7:12)=[1.6;.12;.07;.03;-.02;.08];
a=auv_force_context(x,c,P);x(3)=-a.normal'*a.geometry.r_fwl+.004;
grids=[1 2;2 4;4 8;8 16];values=zeros(6,4);
for k=1:4
    Q=P;Q.main_wings.integration.chord_subdivisions=grids(k,1);Q.main_wings.integration.span_subdivisions=grids(k,2);
    values(:,k)=auv_force_main_wings(x,c,Q,0);
end
assert(norm(values(:,3)-values(:,4))<1e-4*max(1,norm(values(:,4))));
assert(norm(values(:,2)-values(:,4))<1e-3*max(1,norm(values(:,4))));
% 全出水为零，四片独立求和；不改变浮力网格、质量矩阵或其他机构登记。
Q=P;x(3)=-3;assert(all(auv_force_main_wings(x,c,Q,0)==0));
x(3)=.03;[total,d]=auv_force_main_wings(x,c,Q,0);names=fieldnames(d.wings);sum_parts=zeros(6,1);
for k=1:4,sum_parts=sum_parts+d.wings.(names{k}).wrench_b;end
assert(isequal(total,sum_parts));
% 非零波浪时，水面沿翼变化；对称奇波面穿过中心时几何湿面积应为1/2。
Q=P;Q.wave.height_m=.02;Q.wave.period_s=1;Q.wave.wavelength_m=.4;
Q.main_wings.integration.chord_subdivisions=8;x=zeros(12,1);
[~,area,loads,geom]=auv_main_wing_quadrature(foil,eye(3),zeros(3,1),x,Q,0,.25);
assert(abs(sum(area)-.5)<1e-12 && geom.wave_surface_linearized_per_cell);
assert(sum(loads)>0 && sum(loads)<.5); % 本相位前缘更干，载荷比例小于几何湿比例。
report='PASS: main-wing wet-area integrals, analytic centroids/moments, local flow and grid convergence.';disp(report);
end
