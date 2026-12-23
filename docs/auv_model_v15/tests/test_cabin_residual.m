function report=test_cabin_residual()
% 只用合成动态模型验证接口/记账/历史积分，不把合成系数作为实艇参数。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters(struct('flood',struct('internal',struct('enable',false),'two_phase',struct('enable',false),'preserve_dry_cg',true)));c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
x(3)=-5;x(13)=.5*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);
[~,base]=auv_dynamics_rhs(x,c,P,0);target=[1;0;-.2;0;.03;0];
identified=auv_identify_cabin_residual(x,c,P,0,base.body_acceleration+base.matrices.M\target);
assert(norm(identified.tau_extra_b-target)<1e-8);
Q=P;Q.cabin_retained.enable=true;Q.cabin_retained.model=@synthetic;
Q.cabin_retained.state_count=1;Q.cabin_retained.initial_state=1;Q=auv_parameters(Q);
y=auv_flood_initialize(x,Q);assert(numel(y)==15 && y(15)==1);
[f,d]=auv_dynamics_rhs(y,c,Q,0);assert(f(15)==-1 && d.cabin_retained.dynamic_state==1);
assert(norm(d.matrices.M-base.matrices.M,'fro')==0);
assert(abs(d.total_wrench_b(1)-base.total_wrench_b(1)+1)<1e-10);
a=auv_flood_system(y,c,Q,0);z=y;z(15)=100;b=auv_flood_system(z,c,Q,0);
assert(isequal(a.pump_flows_m3_s,b.pump_flows_m3_s) && a.volume_rate_m3_s==b.volume_rate_m3_s);
[next,~]=auv_step(y,c,.01,Q,0);assert(abs(next(15)-exp(-.01))<1e-10);
disabled=Q;disabled.cabin_retained.enable=false;
restored=auv_flood_initialize(next,disabled);assert(numel(restored)==14 && isequal(restored,next(1:14)));
y(13)=0;[T,~]=auv_cabin_retained_model(y,c,Q,0);assert(norm(T)==0);
y(13)=Q.flood.capacity_m3;y(14)=0;[T,~]=auv_cabin_retained_model(y,c,Q,0);assert(norm(T)==0);
report=struct('passed',true,'shared_water_and_inertia',true,'history_integrated',true,...
 'no_pump_feedback',true,'full_baseline_identification',true,'physical_coefficients_pending',true);disp(report);
end
function [tau,zdot]=synthetic(~,~,~,~,z,~)
tau=[-z(1);0;0;0;0;0];zdot=-z;
end
