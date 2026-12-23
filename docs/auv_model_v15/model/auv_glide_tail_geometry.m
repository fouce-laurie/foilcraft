function mount=auv_glide_tail_geometry(command,P,g)
% The red flap is attached to the rear rod, not beyond its distal tip.
local=[P.glide_tail.mount_fraction*P.geom.rear.arm.L;0;0]+P.glide_tail.mount_offset_local;
angle=deg2rad(command.fold_rear_deg)+P.geom.rear.arm.zero_angle;
rate=min(max(P.transition.fold_rate_r,-P.transition.fold_rate_limit),P.transition.fold_rate_limit);
q=deg2rad(command.fold_rear_deg);
if (q<=P.fold.delta_min && rate<0) || (q>=P.fold.delta_max && rate>0),rate=0;end
dR=[-sin(angle) 0 cos(angle);0 0 0;-cos(angle) 0 -sin(angle)]*rate*diag([-1 1 -1]);
fractions=auv_mechanism_exposure(g,P);
mount=struct('position_b',P.geom.rear.hinge_b+g.R_r_arm*local,...
 'velocity_b',dR*local,'axis_b',g.R_r_arm*P.glide_tail.axis_b,...
 'chord0_b',g.R_r_arm*P.glide_tail.chord0_b,'local_position',local,'exposed_fraction',fractions(2));
end
