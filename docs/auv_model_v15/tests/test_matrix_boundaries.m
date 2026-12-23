function report=test_matrix_boundaries()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.fold_front_deg=28;c.fold_rear_deg=28;
x=auv_flood_initialize(zeros(12,1),P);x(3)=5;x(7)=1;
A=auv_6dof_matrices(x,c,P);assert(norm(A.MA_dot,'fro')<1e-9);
assert(min(eig(A.M))>0 && norm(A.CRB+A.CRB','fro')<1e-9);
Q=P;Q.transition.fold_rate_f=.2;Q.transition.fold_rate_r=.2;
B=auv_6dof_matrices(x,c,Q);assert(norm(B.MA_dot,'fro')>0 && norm(B.tau_joint)>0);
x(3)=-5;D=auv_6dof_matrices(x,c,Q);
assert(norm(D.MA,'fro')==0 && norm(D.MA_dot,'fro')==0 && norm(D.MRB,'fro')>0);
assert(norm(D.tau_joint)>0 && norm(auv_force_current_transport(x,D))==0);
x(3)=5;Q=P;Q.env.current_n=[.4;0;0];A=auv_6dof_matrices(x,c,Q);
assert(norm(auv_force_current_transport(x,A))==0);
x(12)=.2;A=auv_6dof_matrices(x,c,Q);assert(norm(auv_force_current_transport(x,A))>0);
assert(norm(auv_force_external(x,c,P,0))==0);
Q.test.external_wrench_b=(1:6)';assert(isequal(auv_force_external(x,c,Q,0),(1:6)'));
names={P.dynamics.force_terms.name};assert(~any(ismember(names,{'joint_reaction','added_mass_rate','current_transport'})));
report=struct('passed',true,'added_mass_endpoints',true,'constant_current_transport',true,...
    'inertial_terms_once',true,'external_wrench_at_O',true);disp(report);
end
