function [next,d,sample]=v14_fast_step(state,command,Ts,P,time,full_diagnostics)
% Same V14 step: compiled quaternion RK4, then complete original diagnostics.
if nargin<6,full_diagnostics=true;end
[Q,execution]=auv_prepare_step_parameters(P);
[~,validated]=v14_performance_entries();
if strcmp(getenv('V14_VALIDATE_FAST_STEP'),'1'),validated=true;end
ready=exist('v14_native_step','file')==3 && ~isempty(execution) && ...
 ~isempty(execution.rhs_parameters) && Q.buoy.lookup_enable && ...
 ~strcmp(getenv('V14_DISABLE_FAST_STEP'),'1') && validated;
if ~ready,[next,d]=auv_step(state,command,Ts,P,time);sample=record(next,d,time+Ts);return;end
Q.execution=execution;state=auv_flood_initialize(state,Q);command=auv_command(command);
validateattributes(Ts,{'numeric'},{'scalar','finite','positive'});
validateattributes(time,{'numeric'},{'scalar','finite','nonnegative'});
validateattributes(Q.model.maximum_rk4_step,{'numeric'},{'scalar','finite','positive'});
T=auv_load_buoyancy_lookup(Q.buoy.lookup_path);
% Preserve non-global custom tables and their STL fallback through auv_step.
if ~isfield(T,'periodic_full_attitude') || ~T.periodic_full_attitude || ...
 T.pitch_axis(1)>-90 || T.pitch_axis(end)<90 || T.roll_axis(1)>-180 || T.roll_axis(end)<180
 [next,d]=auv_step(state,command,Ts,P,time);sample=record(next,d,time+Ts);return;
end
state=v14_resolve_full_water_roundoff(state,Q);
% The reference query enforces the table's mesh/origin/scale consistency.
auv_lookup_buoyancy(state(1:6),Q);
settings=[Q.env.rho;Q.env.g;Q.buoy.waterline_depth;double(Q.geom.lateral_symmetry_enable);Q.buoy.lookup_boundary_blend_deg];
t=Q.transition;fold=[Q.fold.delta_min;Q.fold.delta_max;t.fold_rate_limit;double(t.fold_trajectory_enable);t.fold_trajectory_time;t.fold_trajectory_duration;double(Q.fold.synchronized);t.fold_trajectory_coeff(:)];
values=auv_rhs_pack_command(command,t);
args={state,values,execution.rhs_parameters,time,Ts,Q.model.maximum_rk4_step,T,settings,fold,[Q.flood.capacity_m3;Q.flood.volume_tolerance_m3]};
if full_diagnostics,next=v14_native_step(args{:});else,[next,trace]=v14_native_step(args{:});end
next=auv_flood_initialize(next,Q);
[actual,finalP,motion]=auv_fold_motion(command,Q,Ts);
if full_diagnostics
 [~,d]=auv_dynamics_rhs(next,actual,finalP,time+Ts);sample=record(next,d,time+Ts);
else
 d=struct();sample=struct('time',time+Ts,'state',next,'wrench',trace(1:6),'model_wrench',trace(7:12),...
  'acceleration',trace(13:18),'fold_front_deg',actual.fold_front_deg,'water_mass_kg',trace(19),'pump_flows_m3_s',trace(20:21));
end
d.command=actual;d.fold_motion_next=motion;d.transition_next=finalP.transition;
d.transition_next.fold_trajectory_time=P.transition.fold_trajectory_time+Ts;d.elapsed_seconds=Ts;
n=ceil(Ts/Q.model.maximum_rk4_step-1e-12);
d.integration=struct('method','rk4','accepted_steps',n,'rejected_steps',0,'rhs_evaluations',4*n);
end
function sample=record(state,d,time)
sample=struct('time',time,'state',state,'wrench',d.total_wrench_b,'model_wrench',d.total_wrench_b+d.inertial_wrench_b,...
 'acceleration',d.body_acceleration,'fold_front_deg',d.command.fold_front_deg,...
 'water_mass_kg',d.flood.water.mass_kg,'pump_flows_m3_s',d.flood.pump_flows_m3_s);
end
