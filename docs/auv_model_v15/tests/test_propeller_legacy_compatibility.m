function report=test_propeller_legacy_compatibility()
% Isolate the original propeller physics from historical inertia baselines.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
addpath(fullfile(root,'tests','reference'));
P=auv_parameters();P.prop.empirical_enable=false;P.fixed_prop.empirical_enable=false;
rng(1114);max_error=0;
for k=1:30
 Q=P;Q.transition.fold_rate_r=.2*randn;Q.env.current_n=.3*randn(3,1);
 Q.prop.counter_rotating_enable=mod(k,2)==0;Q.fixed_prop.counter_rotating_enable=mod(k,3)==0;
 if mod(k,7)==0,Q.prop.direct_thrust_enable=true;Q.prop.direct_thrust_N=-10;end
 c=auv_command();c.fold_front_deg=50*rand;c.fold_rear_deg=c.fold_front_deg;
 c.folding_prop_rpm=5000*(2*rand-1);c.fixed_prop_rpm=5000*(2*rand-1);
 if mod(k,5)==0,c.fixed_prop_rpm=0;end
 x=zeros(12,1);x(3)=-.5+2*rand;x(4:6)=.3*randn(3,1);x(7:12)=randn(6,1);
 [a,d]=auv_force_propellers(x,c,Q,.13*k);
 [b,ref]=auv_force_propellers_before_reuse(x,c,Q,.13*k);
 % Only the release label differs (V14 versus the frozen V13 source).
 ref.source=d.source;
 max_error=max(max_error,norm(a-b,Inf));assert(isequaln(a,b));
 for name={'folding','fixed'}
  d.(name{1})=rmfield(d.(name{1}),{'axial_inflow_m_s','KQ','advance_angle_rad','shaft_torque_Nm','shaft_power_W','model_code'});
 end
 assert(isequaln(d,ref));
end
assert(auv_compiled_kernels_ready('auv_rhs_numeric_v14_mex'));
report=struct('passed',true,'historical_propeller_cases',30,'exact_load_and_original_diagnostics',true,'maximum_load_error',max_error);
out=fullfile(root,'output','propeller_inflow');if ~exist(out,'dir'),mkdir(out);end
save(fullfile(out,'legacy_checks.mat'),'report');disp(report);
end
