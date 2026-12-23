function report=test_side_wing_rotation()
% 验证整翼指令进入来流、湿面积、力矩、附加质量与收放差分，零指令兼容原构型。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();x=zeros(12,1);x(3)=3;x(7)=2;
[base,d0]=auv_force_side_wings(x,c,P,0);A0=auv_6dof_matrices(x,c,P);
c.side_wing_rotation_deg=[5;0];[changed,d]=auv_force_side_wings(x,c,P,0);
assert(d.port.rotation_applied_deg==5 && d.starboard.rotation_applied_deg==0);
assert(d.port.alpha_rad>d0.port.alpha_rad && d.port.lift_N>d0.port.lift_N);
assert(norm(changed-base)>1e-3 && isequal(d.starboard.wrench_b,d0.starboard.wrench_b));
% 单侧正角增加向上升力与正横滚力矩；另一侧及其受力保持不变。
assert(d.port.wrench_b(3)<d0.port.wrench_b(3) && changed(4)>base(4));
c.side_wing_rotation_deg=[5;5];[both,~]=auv_force_side_wings(x,c,P,0);
assert(norm(both([2 4 6]))<1e-10);
A=auv_6dof_matrices(x,c,P);
assert(isequal(A.MRB,A0.MRB)); % 当前独立侧翼质量/惯量为0，不能凭转角猜加质量。
assert(norm(A.added_mass_parts(:,:,10)-A0.added_mass_parts(:,:,10),'fro')>1e-3);
assert(norm(A.added_mass_parts(:,:,11)-A0.added_mass_parts(:,:,11),'fro')>1e-3);
assert(min(eig(A.M))>0);
% 配平与指令只叠加一次；限位限制总增量，不修改原安装角。
Q=auv_parameters(struct('midwing',struct('rotation',struct('trim_deg',[2 -3],...
    'min_deg',[-8 -9],'max_deg',[9 10]))));
c.side_wing_rotation_deg=[30;-30];g=auv_geometry(c,Q);
assert(isequal(g.side_wing_rotation_deg,[9;-9]) && all(g.side_wing_rotation_limited));
assert(isequal(Q.midwing.rotation.trim_deg,[2;-3]));
Q.midwing.rotation.enable=false;assert(isequal(auv_force_side_wings(x,c,Q,0),base));
c=auv_command(struct('side_wing_rotation_deg',[3 -2]));assert(isequal(c.side_wing_rotation_deg,[3;-2]));
failed=false;try,auv_command(struct('side_wing_rotation_deg',[1;2;3]));catch,failed=true;end;assert(failed);
% 部分浸水：转角实际改变面元几何与浸水权重，非仅在CL上加数。
x(3)=-.11;[~,flat]=auv_force_side_wings(x,auv_command(),P,0);
c.side_wing_rotation_deg=[12;0];[~,rotated]=auv_force_side_wings(x,c,P,0);
assert(flat.port.wet_fraction>0 && flat.port.wet_fraction<1);
assert(abs(rotated.port.wet_fraction-flat.port.wet_fraction)>1e-7);
assert(isequal(rotated.starboard.wrench_b,flat.starboard.wrench_b));
% 左右边界独立：横滚时可一侧全干、另一侧仍湿。
x(4)=.4;x(3)=-.16;[~,rolled]=auv_force_side_wings(x,c,P,0);
assert(rolled.port.wet_fraction==0 && rolled.starboard.wet_fraction>0);
x(3)=-3;assert(all(auv_force_side_wings(x,c,P,0)==0));
% 收放与平移时的MA_dot必须保留侧翼转角，不能在差分中回到零指令。
x=zeros(12,1);x(3)=-.17;x(4:6)=[.1;.05;.2];x(7:9)=[.6;.1;.04];
c=auv_command();c.side_wing_rotation_deg=[12;-8];c.fold_front_deg=20;c.fold_rear_deg=25;
Q=P;Q.transition.fold_rate_f=.07;Q.transition.fold_rate_r=-.04;
A=auv_6dof_matrices(x,c,Q);h=Q.transition.MA_dot_fd_step;
a=auv_force_context(x,c,Q);xp=x(1:6);xm=xp;
xp(1:3)=xp(1:3)+h*a.R*x(7:9);xm(1:3)=xm(1:3)-h*a.R*x(7:9);
cp=c;cm=c;cp.fold_front_deg=c.fold_front_deg+rad2deg(h*.07);cm.fold_front_deg=c.fold_front_deg-rad2deg(h*.07);
cp.fold_rear_deg=c.fold_rear_deg-rad2deg(h*.04);cm.fold_rear_deg=c.fold_rear_deg+rad2deg(h*.04);
Mp=auv_added_mass(xp,auv_geometry(cp,Q),Q);Mm=auv_added_mass(xm,auv_geometry(cm,Q),Q);
assert(norm(A.MA_dot-(Mp-Mm)/(2*h),'fro')<1e-6);
[rhs,~]=auv_dynamics_rhs(x,c,Q,0);assert(numel(rhs)==numel(auv_flood_initialize(x,Q)) && all(isfinite(rhs)));
report='PASS: side-wing rotation, independent forces, immersion, limits and configuration inertia.';disp(report);
end
