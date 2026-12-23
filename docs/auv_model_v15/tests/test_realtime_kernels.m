function report=test_realtime_kernels()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();P=auv_parameters();rng(145);
assert(auv_compiled_kernels_ready('auv_rhs_numeric_v14_mex') && auv_compiled_kernels_ready('auv_main_diagnostics_v14_mex'));
N=120;max_derivative=0;max_wrench=0;max_matrix=0;
volumes=[0,1e-8,1e-4,.1,.4,.9,1-1e-8,1];
for k=1:N
 Q=P;c=auv_command();c.fold_front_deg=50*rand;c.fold_rear_deg=50*rand;
 Q.fold.synchronized=false;Q.transition.fold_rate_f=.1*randn;Q.transition.fold_rate_r=.1*randn;
 Q.transition.fold_accel_f=.03*randn;Q.transition.fold_accel_r=.03*randn;
 Q.geom.main_wing_installation_deg=8*(rand(4,1)-.5);c.foil_incidence_deg=20*(rand(4,1)-.5);c.side_wing_rotation_deg=12*(rand(2,1)-.5);
 c.main_flap_deg=5*(rand(4,1)-.5);c.rudder_deg=10*randn;c.glide_rudder_deg=5*randn;
 c.fixed_prop_rpm=2000*(2*rand-1);c.folding_prop_rpm=2000*(2*rand-1);
 c.pump_front=rand;c.pump_rear=rand;c.pump_front_enable=double(mod(k,3)~=0);
 Q.env.current_n=[.04;-.02;.01];Q.flood.preserve_dry_cg=mod(k,2)==0;
 if mod(k,5)==0,Q.surface.enable=false;end
 if mod(k,6)==0,Q.hydro.midwing.use_common_table=false;end
 if mod(k,7)==0,Q.prop.direct_thrust_enable=true;Q.prop.direct_thrust_N=-3;end
 if mod(k,8)==0,Q.main_wings.flap.input_mode='harmonic';end
 if mod(k,9)==0
  Q.wave.height_m=.03;Q.wave.period_s=1.1;Q.wave.wavelength_m=.7;
  Q.main_wings.near.gain_Lw=ones(4,1)*.3;Q.main_wings.near.gain_Dw=ones(4,1)*.1;
  Q.main_wings.flap.amplitude_deg=ones(4,1)*2;
 end
 if mod(k,10)==0
  Q.main_wings.integration.chord_subdivisions=3;
  Q.main_wings.integration.span_subdivisions=5;
 end
 Q=auv_parameters(Q);x=auv_flood_initialize(zeros(12,1),Q);x(3)=3*(mod(k,3)-1);
 x(4:6)=deg2rad([150;150;360].*(rand(3,1)-.5));x(7:12)=[.8;.1;.2;.05;.07;.04].*randn(6,1);
 if mod(k,9)==0,x(3)=.02;x(4:5)=.15*(rand(2,1)-.5);end
 if mod(k,12)==0,c.fold_front_deg=50;c.fold_rear_deg=50;c.glide_deploy=0;x(3)=0;x(4:5)=0;end
 x(13)=volumes(mod(k-1,numel(volumes))+1)*Q.flood.capacity_m3;x(14)=Q.flood.capacity_m3-x(13);
 [PP,execution]=auv_prepare_step_parameters(Q);assert(~isempty(execution.rhs_parameters));PP.execution=execution;
 actual=auv_dynamics_rhs(x,c,PP,.1*k);[expected,d]=auv_dynamics_rhs(x,c,Q,.1*k);
 max_derivative=max(max_derivative,max(abs(actual-expected)));
 [f,tau,M]=auv_rhs_numeric_v14_mex(x,auv_rhs_pack_command(c,Q.transition),execution.rhs_parameters,.1*k,auv_rhs_geometric_environment(x,Q)); %#ok<ASGLU>
 max_wrench=max(max_wrench,max(abs(tau-d.total_wrench_b)));max_matrix=max(max_matrix,max(abs(M-d.matrices.M),[],'all'));
 assert_model_equivalent(actual,expected,1e-6,1e-9,'derivative');
 a=auv_force_main_wings(x,c,Q,.1*k);[b,bd]=auv_force_main_wings(x,c,Q,.1*k);
 [compiled,cd]=auv_main_wing_diagnostics(x,c,PP,.1*k);
 assert_model_equivalent(compiled,b,1e-8,1e-10,'wing_wrench');
 assert_model_equivalent(cd,bd,1e-8,1e-10,'wing_diagnostics');
 assert_model_equivalent(a,b,1e-8,1e-10,'one_output_wings');
end
% Unsupported callback/integration/table layouts keep the original path.
Q=P;Q.surface.foil_integration_enable=false;[~,e]=auv_prepare_step_parameters(Q);assert(isempty(e.rhs_parameters));
Q=P;Q.hydro.foil_CL(end+1)=0;Q.hydro.foil_alpha_deg(end+1)=max(Q.hydro.foil_alpha_deg)+1;
Q.hydro.foil_CL=Q.hydro.foil_CL(:);Q.hydro.foil_alpha_deg=Q.hydro.foil_alpha_deg(:);
[~,e]=auv_prepare_step_parameters(Q);assert(isempty(e.rhs_parameters));
report=struct('passed',true,'cases',N,'max_derivative_error',max_derivative,'max_wrench_error',max_wrench,'max_matrix_error',max_matrix);
save(fullfile(root,'output','gui_speed_v14','realtime_kernel_checks.mat'),'report');disp(report);
end
