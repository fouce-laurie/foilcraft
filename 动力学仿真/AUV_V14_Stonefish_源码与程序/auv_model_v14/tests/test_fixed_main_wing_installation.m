function report=test_fixed_main_wing_installation()
% Fixed installation must affect geometry, hydrodynamics and moving inertias once.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();assert(isequal(P.geom.main_wing_installation_deg,zeros(4,1)));
old=c;old.foil_incidence_deg=[19;-7;11;-13];old.mode='underwater';
g0=auv_geometry(c,P);assert(isequal(g0,auv_geometry(old,P)));
P.geom.main_wing_installation_deg=[5 3 -2 -4];P=auv_parameters(P);
assert(isequal(size(P.geom.main_wing_installation_deg),[4 1]));
g=auv_geometry(c,P);names={'R_wfl','R_wfr','R_wrl','R_wrr'};
for k=1:4
 a=deg2rad(P.geom.main_wing_installation_deg(k));R=[cos(a),0,sin(a);0,1,0;-sin(a),0,cos(a)];
 assert(norm(g.(names{k})-R,'fro')<1e-14);
end
assert(isequal(g,auv_geometry(old,P)));
x=auv_flood_initialize(zeros(12,1),P);x(3)=4;x(7)=1.5;
T=auv_force_moment(x,c,P,0);assert(isequal(T,auv_force_moment(x,old,P,0)));
Q=P;Q.geom.main_wing_installation_deg=zeros(4,1);
assert(norm(T-auv_force_moment(x,c,Q,0))>1,'V14:FixedAngle','Fixed installation did not change wing loads.');
% Mechanism derivatives must not apply the installation a second time.
P.transition.fold_rate_f=.08;P.transition.fold_rate_r=.06;
c.fold_front_deg=23;c.fold_rear_deg=31;x(7:12)=0;
m=auv_6dof_matrices(x,c,P,0);h=P.transition.MA_dot_fd_step;
cp=c;cm=c;cp.fold_front_deg=c.fold_front_deg+rad2deg(h*P.transition.fold_rate_f);
cp.fold_rear_deg=c.fold_rear_deg+rad2deg(h*P.transition.fold_rate_r);
cm.fold_front_deg=c.fold_front_deg-rad2deg(h*P.transition.fold_rate_f);
cm.fold_rear_deg=c.fold_rear_deg-rad2deg(h*P.transition.fold_rate_r);
gp=auv_geometry(cp,P);gm=auv_geometry(cm,P);
expected=(auv_added_mass(x(1:6),gp,P)-auv_added_mass(x(1:6),gm,P))/(2*h);
assert(norm(m.MA_dot-expected,'fro')<1e-6,'V14:FixedAngle','Moving added mass uses inconsistent fixed installation.');
P.model.exact_acceleration_enable=false;h=1e-5;
cp.fold_front_deg=c.fold_front_deg+rad2deg(h*P.transition.fold_rate_f);cp.fold_rear_deg=c.fold_rear_deg+rad2deg(h*P.transition.fold_rate_r);
cm.fold_front_deg=c.fold_front_deg-rad2deg(h*P.transition.fold_rate_f);cm.fold_rear_deg=c.fold_rear_deg-rad2deg(h*P.transition.fold_rate_r);
expected=(auv_rigid_body_matrix(auv_geometry(cp,P),P)-auv_rigid_body_matrix(auv_geometry(cm,P),P))/(2*h);
assert(norm(m.MRB_dot-expected,'fro')<1e-6,'V14:FixedAngle','Moving rigid inertia uses inconsistent fixed installation.');
report=struct('passed',true,'fixed_angles_authoritative',true,'legacy_commands_inert',true,'moving_inertia_consistent',true);disp(report);
end
