function report=test_propellers()
% 验证双尾推迁移、局部来流/阻力、Minsaas损失及矩阵/六自由度耦合。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();x=zeros(12,1);x(3)=9;
assert(isequal(P.fixed_prop.offset_from_folding_b,[0;0;-.18]));
dry_cg=P.mass.hull_cg_b;
for angle=[0 17 50]
 c.fold_rear_deg=angle;g=auv_geometry(c,P);
 assert(norm(g.r_fixed_prop-g.r_prop-[0;0;-.18])<1e-12);
 assert(isequal(g.R_fixed_prop,eye(3)) && isequal(g.fixed_prop_mount_b,g.r_prop));
end
c.fold_rear_deg=23;P.transition.fold_rate_r=.3;g=auv_geometry(c,P);dt=1e-5;
cp=c;cm=c;cp.fold_rear_deg=c.fold_rear_deg+rad2deg(.3*dt);cm.fold_rear_deg=c.fold_rear_deg-rad2deg(.3*dt);
gp=auv_geometry(cp,P);gm=auv_geometry(cm,P);
assert(norm((gp.r_fixed_prop-gm.r_fixed_prop)/(2*dt)-g.rdot_fixed_prop)<1e-9);
assert(norm(g.rdot_fixed_prop-g.rdot_prop)<1e-12 && norm(g.rdot_fixed_prop)>0);
Q=P;Q.fixed_prop.offset_from_folding_b=[.02;.01;-.22];Q=auv_parameters(Q);
g0=auv_geometry(auv_command(),Q);assert(norm(Q.fixed_prop.position_b-g0.r_fixed_prop)<1e-12);
assert(isequal(dry_cg,Q.mass.hull_cg_b));
% 文献给出的轴心水平面值beta_T=0.325，与几何半盘浸水0.5不同。
P=auv_parameters();R=P.geom.prop.diameter/2;
for ratio=[-2 -1 -.48 0 .5 1 1.3 4]
 s=auv_propeller_submergence([0;0;ratio*R],[1;0;0],2*R,P,0);
 if ratio<-.48,expected=0;elseif ratio>=1.3,expected=1;
 else,expected=min(max(1-.675*max(0,1-.769*ratio)^1.258,0),1);end
 assert(abs(s.beta_T-expected)<1e-12 && abs(s.beta_Q-expected^.8)<1e-12);
end
s=auv_propeller_submergence([0;0;0],[1;0;0],2*R,P,0);
assert(abs(s.disk_wet_fraction-.5)<1e-12 && abs(s.beta_T-.325)<1e-12);
values=zeros(1,201);
for k=1:201
 s=auv_propeller_submergence([0;0;(-1+3*(k-1)/200)*R],[1;0;0],2*R,P,0);values(k)=s.beta_T;
end
assert(all(diff(values)>=-1e-12) && min(values)==0 && max(values)==1);
% 轴倾斜时湿面积按实际桨盘投影；完全出水无水中推力。
s=auv_propeller_submergence([0;0;-.01],[0;0;1],2*R,P,0);
assert(s.disk_wet_fraction==0 && s.beta_T==0);
% 相同转速两台独立计算：下桨充分浸水，上桨轴心位于水面。
c=auv_command();g=auv_geometry(c,P);x(3)=-g.r_fixed_prop(3);
c.folding_prop_rpm=1500;c.fixed_prop_rpm=1500;
P.prop.counter_rotating_enable=false;P.fixed_prop.counter_rotating_enable=false;
[f,d]=auv_force_propellers(x,c,P,0);
assert(d.folding.beta_T==1 && abs(d.fixed.beta_T-.325)<1e-12);
assert(abs(d.fixed.thrust_N/d.folding.thrust_N-.325)<1e-12);
assert(abs(d.fixed.torque_Nm/d.folding.torque_Nm-.325^.8)<1e-12);
assert(norm(f-d.folding.wrench_b-d.fixed.wrench_b)<1e-12);
for part={'folding','fixed'}
 w=d.(part{1});F=w.thrust_N*w.axis_b;
 assert(norm(w.thrust_wrench_b-[F;cross(w.position_b,F)-w.torque_Nm*w.axis_b])<1e-12);
end
under=c;under.mode='underwater';fu=auv_force_propellers(x,under,P,0);assert(isequal(f,fu));
% 直接推力也受同一边界修正，反转保持符号，关桨保留真实舱体阻力。
Q=P;Q.fixed_prop.direct_thrust_enable=true;Q.fixed_prop.direct_thrust_N=100;
[~,d]=auv_force_propellers(x,c,Q,0);assert(abs(d.fixed.thrust_N-32.5)<1e-10 && d.fixed.torque_Nm==0);
c.fixed_prop_rpm=-1500;[~,d]=auv_force_propellers(x,c,P,0);assert(d.fixed.thrust_N<0 && d.fixed.torque_Nm<0);
x(3)=9;Q=P;Q.fixed_prop.enable=false;Q.prop.enable=false;Q.transition.fold_rate_r=.3;
c.fold_rear_deg=23;[~,d]=auv_force_propellers(x,c,Q,0);g=auv_geometry(c,Q);
v=g.rdot_fixed_prop;va=[v(1);0;0];vc=v-va;
expected=-.5*Q.env.rho*(Q.fixed_prop.CD_axial*pi*(Q.fixed_prop.housing_diameter/2)^2*norm(va)*va+...
 Q.fixed_prop.CD_cross*Q.fixed_prop.length*Q.fixed_prop.housing_diameter*norm(vc)*vc);
assert(norm(d.fixed.drag_wrench_b(1:3)-expected)<1e-10 && norm(expected)>0);
% 平移、姿态、空间变化波面各在桨轴世界位置查询。
Q=P;Q.wave.height_m=.04;Q.wave.period_s=2;Q.wave.wavelength_m=3;
x(1:6)=[1;2;.1;.1;-.2;.3];a=auv_force_context(x,c,Q);
[~,d]=auv_force_propellers(x,c,Q,.37);world=x(1:3)+a.R*a.geometry.r_fixed_prop;
w=auv_wave_environment(world,.37,Q);
assert(norm(d.fixed.position_n-world)<1e-12 && abs(d.fixed.shaft_depth_m-world(3)+w.surface_z_n)<1e-12);
assert(abs(d.fixed.surface_z_n-w.surface_z_n)<1e-12);
% 无边界/关闭损失是显式诊断选项，不按模态字符串改变结果。
Q=P;Q.transition.prop_immersion_enable=false;
s=auv_propeller_submergence([0;0;-1],[1;0;0],2*R,Q,0);assert(s.beta_T==1 && s.disk_wet_fraction==0);
% 附加质量第13分块随新上尾推位置移动；额外实测质量非零时进入惯性反作用。
P=auv_parameters();P.flood.enable=false;x=zeros(12,1);x(3)=9;c=auv_command();c.fold_rear_deg=23;
A=auv_6dof_matrices(x,c,P);Q=P;Q.fixed_prop.offset_from_folding_b=[0;0;-.3];Q=auv_parameters(Q);
B=auv_6dof_matrices(x,c,Q);
assert(norm(A.added_mass_parts(:,:,13)-B.added_mass_parts(:,:,13),'fro')>1e-6);
assert(isequal(A.MRB,B.MRB)); % 默认新增独立尾推质量为0，避免虚构CAD质量。
P.transition.fold_rate_r=.3;A=auv_6dof_matrices(x,c,P);Q=P;Q.fixed_prop.mass_kg=2;
B=auv_6dof_matrices(x,c,Q);g=auv_geometry(c,Q);
dh=[2*g.rdot_fixed_prop;cross(g.r_fixed_prop,2*g.rdot_fixed_prop)];
assert(norm(B.joint_momentum-A.joint_momentum-dh)<1e-9);
assert(norm(B.MRB_dot-A.MRB_dot,'fro')>1e-6);
assert(norm(A.M-A.M','fro')<1e-10 && min(eig(A.M))>0);
P=auv_parameters();c=auv_command();c.folding_prop_rpm=1000;c.fixed_prop_rpm=1000;
x=zeros(12,1);x(3)=9;x=auv_flood_initialize(x,P);
[dx,~]=auv_dynamics_rhs(x,c,P,0);assert(numel(dx)==numel(auv_flood_initialize(x,P)) && all(isfinite(dx)));
report=struct('pass',true,'center_surface_beta_T',.325,'upper_offset_m',.18);
disp('PASS: dual moving propellers, Minsaas losses, local flow, matrices and 14-state dynamics.');
end
