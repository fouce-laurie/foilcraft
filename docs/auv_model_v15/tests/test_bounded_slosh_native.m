function report=test_bounded_slosh_native()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.pump_front=1;c.pump_rear=.8;rng(126);error_max=0;samples=0;
assert(auv_compiled_kernels_ready('auv_rhs_numeric_v14_mex'));
for riser=[false true]
 Q=P;Q.flood.vent.riser_enable=riser;Q=auv_parameters(Q);[B,e]=auv_prepare_step_parameters(Q);
 assert(~isempty(e.rhs_parameters));fast=B;fast.execution=e;
 for fill=[0 .01 .06 .5 .92 .94 .99 1]
  for q=[-.67 0 .67 1.2]
   x=auv_flood_initialize(zeros(12,1),Q);x(3)=.1+rand;x(4:6)=.2*randn(3,1);x(7:12)=.15*randn(6,1);
   x(13)=fill*Q.flood.capacity_m3;x(14)=Q.flood.capacity_m3-x(13);x(15:16)=[q;.2];x(17:18)=.004;
   a=auv_dynamics_rhs(x,c,B,.37);b=auv_dynamics_rhs(x,c,fast,.37);
   assert_model_equivalent(a,b,1e-7,1e-9,'bounded_slosh_native');error_max=max(error_max,norm(a-b,Inf));samples=samples+1;
  end
 end
end
report=struct('passed',true,'samples',samples,'maximum_derivative_error',error_max);disp(report);
out=fullfile(root,'output','bounded_slosh_vent80');if ~exist(out,'dir'),mkdir(out);end
save(fullfile(out,'native_checks.mat'),'report');
end
