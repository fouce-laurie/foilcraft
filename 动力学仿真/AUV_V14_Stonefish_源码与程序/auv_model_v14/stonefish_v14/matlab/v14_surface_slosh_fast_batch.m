function [state,d,samples,P,time]=v14_surface_slosh_fast_batch(state,command,dt,P,time,count,wave)
preparation_at=tic;
% One parameter boundary and one native call for all complete samples.
validateattributes(count,{'numeric'},{'scalar','integer','>=',1,'<=',8});
if nargin<7,wave=v14_disturbance_default();end
assert(v14_slosh_ready(),'V14:SloshDemo','晃荡演示内核尚未通过校验。');
state=auv_flood_initialize(state,P);base=v14_slosh_base_parameters(P);[Q,execution]=auv_prepare_step_parameters(base);[~,validated]=v14_performance_entries();
if strcmp(getenv('V14_VALIDATE_FAST_STEP'),'1'),validated=true;end
ready=validated && exist('v14_native_step','file')==3 && ~isempty(execution) && ...
 ~isempty(execution.rhs_parameters) && Q.buoy.lookup_enable && ...
 ~strcmp(getenv('V14_DISABLE_FAST_STEP'),'1') && ~strcmp(getenv('V14_DISABLE_BATCH'),'1');
if ready
 Q.execution=execution;state=auv_flood_initialize(state,P);command=auv_command(command);
 validateattributes(dt,{'numeric'},{'scalar','finite','positive'});
 validateattributes(time,{'numeric'},{'scalar','finite','nonnegative'});
 validateattributes(Q.model.maximum_rk4_step,{'numeric'},{'scalar','finite','positive'});
 T=auv_load_buoyancy_lookup(Q.buoy.lookup_path);
 ready=isfield(T,'periodic_full_attitude') && T.periodic_full_attitude && ...
  T.pitch_axis(1)<=-90 && T.pitch_axis(end)>=90 && T.roll_axis(1)<=-180 && T.roll_axis(end)>=180;
end
assert(ready && exist('v14_slosh_step','file')==3,'V14:SloshDemo','演示原生积分器尚未准备就绪。');
state=v14_resolve_full_water_roundoff(state,Q);
% Mesh/table consistency is static; check once for each validated parameter id.
persistent validated_id
if isempty(validated_id) || ~strcmp(validated_id,execution.id)
 auv_lookup_buoyancy(state(1:6),Q);validated_id=execution.id;
end
settings=[Q.env.rho;Q.env.g;Q.buoy.waterline_depth;double(Q.geom.lateral_symmetry_enable);Q.buoy.lookup_boundary_blend_deg];
t=Q.transition;motion=[Q.fold.delta_min;Q.fold.delta_max;t.fold_rate_limit;double(t.fold_trajectory_enable);t.fold_trajectory_time;t.fold_trajectory_duration;double(Q.fold.synchronized);t.fold_trajectory_coeff(:)];
values=auv_rhs_pack_command(command,t);
preparation_seconds=toc(preparation_at);native_at=tic;
[states,traces,last,lastmotion,snapshot,slosh,water_stats]=v14_surface_slosh_step(state,values,execution.rhs_parameters,time,dt,Q.model.maximum_rk4_step,T,settings,motion,[Q.flood.capacity_m3;Q.flood.volume_tolerance_m3],count,v14_slosh_config(P),v14_disturbance_config(wave));
native_seconds=toc(native_at);diagnostics_at=tic;
samples=cell(1,count);
for k=1:count
 time=time+dt;trace=traces(:,k);
 samples{k}=struct('time',time,'state',states(:,k),'wrench',trace(1:6),...
  'model_wrench',trace(7:12),'acceleration',trace(13:18),'fold_front_deg',0,...
  'water_mass_kg',trace(19),'pump_flows_m3_s',trace(20:21),'slosh',slosh(:,k));
 if wave.enabled,samples{k}.vertical_disturbance_N=wave.amplitude_N*sin(2*pi*(time-wave.origin_s)/wave.period_s);end
end
% Advance only dynamic motion fields; retain the complete source-owned command.
command.fold_front_deg=last(1);command.fold_rear_deg=last(2);
Q.transition.fold_rate_f=last(24);Q.transition.fold_rate_r=last(25);
Q.transition.fold_accel_f=last(26);Q.transition.fold_accel_r=last(27);
Q.transition.fold_trajectory_time=lastmotion(5);
if Q.fold.synchronized,Q.transition.fold_trajectory_coeff(2,:)=Q.transition.fold_trajectory_coeff(1,:);end
state=states(:,end);
[~,d]=v14_reduce_rhs_diagnostics(state(1:14),command,Q,time,snapshot);
row=slosh(:,end);extra=row(5:10);d.total_wrench_b=d.total_wrench_b+extra;d.body_acceleration=row(21:26);
d.force_detail.terms.cabin_retained.wrench_b=extra;
d.force_detail.terms.cabin_retained.detail.cabin_extra_wrench_b=extra;
d.force_detail.terms.cabin_retained.detail.cabin_dynamic.enabled=true;
d.force_detail.terms.cabin_retained.detail.cabin_dynamic.status='uncalibrated_demo';
d.force_detail.terms.cabin_retained.detail.cabin_dynamic.dynamic_state=state(15:16);
d.cabin_retained=v14_slosh_info(P,row);
d=v14_apply_vertical_disturbance(d,state,time,wave,true);
d.command=command;d.transition_next=Q.transition;
d.fold_motion_next=[last(1:2)*(pi/180);last(24:27)];d.elapsed_seconds=dt;
n=ceil(dt/Q.model.maximum_rk4_step-1e-12);
d.integration=struct('method','rk4','accepted_steps',n,'rejected_steps',0,'rhs_evaluations',4*n);
% Folding angle is an observation from each completed native sample.
for k=1:count,samples{k}.fold_front_deg=traces(22,k);end
d.water_geometry_execution=struct('method','planar_exact_with_3d_fallback','planar_calls',water_stats(1),'spatial_calls',water_stats(2),'preparation_seconds',preparation_seconds,'native_seconds',native_seconds,'diagnostics_seconds',toc(diagnostics_at));
d.compute_optimization=struct('quadrature_cache_hits',water_stats(3),'quadrature_cache_misses',water_stats(4),'native_rhs',~isempty(execution.rhs_parameters));
d.compute_optimization.surface_rule_hits=water_stats(5);d.compute_optimization.surface_rule_misses=water_stats(6);d.compute_optimization.foil_force_hits=water_stats(7);d.compute_optimization.foil_force_misses=water_stats(8);
P.transition=Q.transition;
end
