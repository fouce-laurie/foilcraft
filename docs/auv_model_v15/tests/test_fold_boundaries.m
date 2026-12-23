function report=test_fold_boundaries()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.fold_front_deg=12;c.fold_rear_deg=20;
assert(abs(rad2deg(P.fold.delta_max)-50)<1e-12);
invalid=c;invalid.fold_front_deg=50.01;rejected=false;
try,auv_command(invalid);catch,rejected=true;end
assert(rejected,'The 50 degree input limit must be enforced.');
P=auv_plan_fold_motion(c,50,.01,P);T=P.transition.fold_trajectory_duration;
for t=linspace(0,T,31)
 [a,Q,m]=auv_fold_motion(c,P,t);
 assert(a.fold_front_deg==a.fold_rear_deg && m(3)==m(4) && m(5)==m(6));
 assert(max(abs(m(3:4)))<=P.transition.fold_rate_limit+1e-10);
 assert(max(abs(m(5:6)))<=P.transition.fold_accel_limit+1e-10);
end
[a,Q,m]=auv_fold_motion(c,P,T);assert(abs(a.fold_front_deg-50)<1e-9 && norm(m(3:6))==0);
x=zeros(14,1);x(3)=-5;
R=auv_6dof_matrices(x,a,Q);assert(norm(R.tau_joint)==0);
[a,Q]=auv_fold_motion(c,P,T/2);A=auv_6dof_matrices(x,a,Q);
assert(norm(A.tau_joint)>0 && norm(A.MA)==0); % 空气中仍有实体惯性。
report=struct('passed',true,'synchronized',true,'smooth_endpoints',true,'limits_respected',true,'inertia_in_air',true);disp(report);
end
