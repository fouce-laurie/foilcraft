function [command,P]=v14_ros_command(actual,requested,P,Ts)
% MCU position adapter only. Original FoldMotion integrates the actual mechanism.
next=auv_command(requested);target=deg2rad([next.fold_front_deg;next.fold_rear_deg]);
% Authorized servo speed; independent of the slower folding mechanism.
for field={'main_flap_deg','rudder_deg','glide_rudder_deg'}
 key=field{1};next.(key)=actual.(key)+min(max(next.(key)-actual.(key),-90*Ts),90*Ts);
end
if P.fold.synchronized,target(2)=target(1);end
q=deg2rad([actual.fold_front_deg;actual.fold_rear_deg]);
rate=[P.transition.fold_rate_f;P.transition.fold_rate_r];
amax=P.transition.fold_accel_limit;vmax=P.transition.fold_rate_limit;
error=target-q;desired=sign(error).*min(vmax,sqrt(2*amax*abs(error)));
acceleration=min(max((desired-rate)/Ts,-amax),amax);
P.transition.fold_trajectory_enable=false;P.transition.fold_accel_f=acceleration(1);P.transition.fold_accel_r=acceleration(2);
next.fold_front_deg=actual.fold_front_deg;next.fold_rear_deg=actual.fold_rear_deg;command=next;
end
