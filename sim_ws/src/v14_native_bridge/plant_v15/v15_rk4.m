function state=v15_rk4(state,command,P,time,dt,packed)
n=max(1,ceil(dt/P.model.maximum_rk4_step-1e-12));
t=P.transition;
if ~t.fold_trajectory_enable && ~any([t.fold_rate_f t.fold_rate_r t.fold_accel_f t.fold_accel_r])
 [actual,stage]=auv_fold_motion(command,P,0);
 commands=repmat(auv_rhs_pack_command(actual,stage.transition),1,2*n+1);
else
 commands=zeros(27,2*n+1);
 for i=0:2*n
  [actual,stage]=auv_fold_motion(command,P,i*dt/(2*n));
  commands(:,i+1)=auv_rhs_pack_command(actual,stage.transition);
 end
end
cfg=[time;dt;P.buoy.waterline_depth;P.buoy.lookup_boundary_blend_deg;P.geom.lateral_symmetry_enable;P.env.rho*P.env.g];
state=v15_native_mex(state,commands,packed,cfg,P.buoy.lookup_path,n);
end
