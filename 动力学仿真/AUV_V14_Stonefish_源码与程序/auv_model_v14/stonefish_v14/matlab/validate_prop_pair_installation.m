function validate_prop_pair_installation()
deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);
addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();assert(isequal(P.geom.main_wing_installation_deg,4*ones(4,1)));
shift=[0;0;-P.fixed_prop.offset_from_folding_b(3)];
Q=P;Q.geom.prop.offset_rear_tip_b=P.geom.prop.offset_rear_tip_b+shift;Q=auv_parameters(Q);
state=auv_flood_initialize(zeros(12,1),P);state(3)=10;
max_position_error=0;max_moment_error=0;
for angle=[0 25 50]
 c=auv_command(struct('fold_front_deg',angle,'fold_rear_deg',angle,'folding_prop_rpm',1200,'fixed_prop_rpm',1200));
 before=auv_geometry(c,P);after=auv_geometry(c,Q);
 err=max(abs([after.r_prop-before.r_prop-shift;after.r_fixed_prop-before.r_fixed_prop-shift;after.r_fixed_prop-before.r_prop]));
 max_position_error=max(max_position_error,err);assert(err<1e-12);
 assert(max(abs((after.r_fixed_prop-after.r_prop)-P.fixed_prop.offset_from_folding_b))<1e-12);
 assert(isequal(before.R_prop,after.R_prop) && isequal(before.R_fixed_prop,after.R_fixed_prop));
 for key={'R_wfl','R_wfr','R_wrl','R_wrr'}
  R=after.(key{1});assert(abs(atan2(R(1,3),R(1,1))-deg2rad(4))<1e-12);
 end
 [tau0,details0]=auv_force_propellers(state,c,P,0);
 [tau1,details1]=auv_force_propellers(state,c,Q,0);
 assert(max(abs(tau1(1:3)-tau0(1:3)))<1e-12);
 expected=cross(shift,tau0(1:3));err=max(abs(tau1(4:6)-tau0(4:6)-expected));
 max_moment_error=max(max_moment_error,err);assert(err<1e-10);
 assert(max(abs(details1.fixed.position_b-after.r_fixed_prop))<1e-12);
 assert(max(abs(details1.folding.position_b-after.r_prop))<1e-12);
end
% Near the surface, both disk immersion calculations must use the new depth.
c=auv_command(struct('folding_prop_rpm',1200,'fixed_prop_rpm',1200));
state(3)=0;[~,a]=auv_force_propellers(state,c,P,0);[~,b]=auv_force_propellers(state,c,Q,0);
assert(b.fixed.beta_T>a.fixed.beta_T && b.folding.beta_T>=a.folding.beta_T);
assert(abs(rad2deg(P.fold.delta_max)-50)<1e-12);
rejected=false;try,auv_command(struct('fold_front_deg',50.1));catch,rejected=true;end;assert(rejected);
old=P;old.fold.delta_max=deg2rad(55);old=auv_parameters(old);assert(old.fold.delta_max==P.fold.delta_max);
Q=P;Q.transition.fold_rate_f=.2;Q.transition.fold_rate_r=.2;
c=auv_command(struct('fold_front_deg',49,'fold_rear_deg',49));
[c,Q,motion]=auv_fold_motion(c,Q,10);
assert(abs(c.fold_front_deg-50)<1e-12 && abs(c.fold_rear_deg-50)<1e-12 && all(motion(3:6)==0));
state=zeros(14,1);state=auv_flood_initialize(state,P);state(3)=0;
c.glide_rudder_deg=5;[~,rudder]=auv_force_rudders(state,c,P,0);
assert(rudder.fully_deployed && rudder.glide_allowed && abs(rad2deg(rudder.glide.delta_rad)-5)<1e-12);
report=struct('passed',true,'angles_deg',[0 25 50],'installation_deg',P.geom.main_wing_installation_deg,...
 'fold_limit_deg',rad2deg(P.fold.delta_max),'rejects_over_50_deg',rejected,'glide_allowed_at_50',rudder.glide_allowed,...
 'shift_b_m',shift,'max_position_error_m',max_position_error,'max_moment_error_Nm',max_moment_error,...
 'surface_upper_thrust_factor_before',a.fixed.beta_T,'surface_upper_thrust_factor_after',b.fixed.beta_T);
fid=fopen(fullfile(deploy,'results/prop_pair_physics_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
disp(report);
end
