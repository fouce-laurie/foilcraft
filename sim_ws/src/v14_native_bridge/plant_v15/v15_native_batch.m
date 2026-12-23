function [state,d,samples,P,time,packed]=v15_native_batch(state,command,dt,P,time,count,full,packed)
% Use the original V15 quaternion integrator and fold trajectory with its
% generated 22-state kernel. Fall back to the full V15 source for custom physics.
% Only the worker may reuse a validated pack during consecutive advances.
% Fold rates and accelerations are supplied separately at each RK4 stage.
if nargin<8 || isempty(packed)
 [P,execution]=auv_prepare_step_parameters(P);
 packed=[];
 if ~isempty(execution) && P.model.compiled_kernels_enable && P.model.exact_acceleration_enable && ...
        P.flood.enable && P.surface.foil_integration_enable && ~P.retained_water.enable && ...
        isempty(P.dynamics.mass_matrix)
    standard=auv_parameters();
    if isequal(P.dynamics.force_terms,standard.dynamics.force_terms)
     numeric=v15_kernel_parameters(P);
     if auv_rhs_kernel_compatible(numeric),packed=auv_rhs_pack_parameters(numeric);end
    end
 end

end
samples=cell(1,count);
for sample=1:count
 if isempty(packed)
  [state,d]=auv_step(state,command,dt,P,time);
 else
  if numel(state)==22 && P.buoy.lookup_enable
   state=v15_rk4(state,command,P,time,dt,packed);
  else
   state=auv_integrate_rk4(state,dt,P.model.maximum_rk4_step,@rhs);
  end
  state=auv_flood_initialize(state,P);
  [actual,final,motion]=auv_fold_motion(command,P,dt);
  if full && sample==count
   [~,d]=auv_dynamics_rhs(state,actual,final,time+dt);
  else
   d=observation(state,actual,final,time+dt,packed);
  end
  d.command=actual;d.fold_motion_next=motion;d.transition_next=final.transition;
  d.transition_next.fold_trajectory_time=P.transition.fold_trajectory_time+dt;
 end
 time=time+dt;P.transition=d.transition_next;
 if ~P.transition.fold_trajectory_enable,command=d.command;end
 samples{sample}=struct('time',time,'state',state,'wrench',d.total_wrench_b,...
   'acceleration',d.body_acceleration,...
   'water_mass_kg',d.flood.water.mass_kg,'pump_flows_m3_s',d.flood.pump_flows_m3_s,...
   'fold_front_deg',d.command.fold_front_deg);
 if isfield(d,'matrices')
  samples{sample}.model_wrench=d.total_wrench_b+d.inertial_wrench_b;
 end
end
d.compute_optimization=struct('native_rhs',~isempty(packed));
 function derivative=rhs(x,t)
  [actual,stage]=auv_fold_motion(command,P,t);
  values=auv_rhs_pack_command(actual,stage.transition);
  geometric=auv_rhs_geometric_environment(x,stage);
  derivative=v15_native_mex(x,values,packed,time+t,geometric);
 end
end

function d=observation(x,c,P,time,packed)
values=auv_rhs_pack_command(c,P.transition);
[rate,wrench]=v15_native_mex(x,values,packed,time,auv_rhs_geometric_environment(x,P));
context=auv_force_context(x,c,P);
P.evaluation=struct('context',context,'command',c);
P.evaluation.water=auv_flood_mass_properties(x,P,[],[],c);
flood=auv_flood_system(x,c,P,time);
[~,rudders]=auv_force_rudders(x,c,P,time);
d=struct('model_version','V15','total_wrench_b',wrench,'body_acceleration',rate(7:12),...
 'geometry',context.geometry,'flood',flood,'compact_observation',true,...
 'force_detail',struct('terms',struct('rudders',struct('detail',rudders))));
end
