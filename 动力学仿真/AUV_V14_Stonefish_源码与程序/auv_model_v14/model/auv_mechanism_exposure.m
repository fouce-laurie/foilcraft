function fractions=auv_mechanism_exposure(g,P)
% Recover commanded joint angles from actual rotations, including zero offsets.
front=atan2(-g.R_f_arm(1,3),g.R_f_arm(1,1))-P.geom.front.arm.zero_angle;
rear=atan2(-g.R_r_arm(1,3),-g.R_r_arm(1,1))-P.geom.rear.arm.zero_angle;
angles=[front;rear];
for k=1:2
 if abs(angles(k)-P.fold.delta_min)<=8*eps(max(1,abs(P.fold.delta_min))),angles(k)=P.fold.delta_min;end
 if abs(angles(k)-P.fold.delta_max)<=8*eps(max(1,abs(P.fold.delta_max))),angles(k)=P.fold.delta_max;end
end
fractions=[auv_fold_exposure(angles(1),P.fold.delta_min,P.fold.delta_max,P.transition.stowed_shield_enable);...
 auv_fold_exposure(angles(2),P.fold.delta_min,P.fold.delta_max,P.transition.stowed_shield_enable)];
end
