function P=auv_plan_fold_motion(command,target_deg,duration_s,P)
% 同步五次规定轨迹：起终速度/加速度为0，必要时延长时间满足暂定能力上限。
% 所需参数：P.fold.delta_min/max/synchronized，P.transition.fold_rate_limit/fold_accel_limit。
% target_deg为共同目标角[deg]，duration_s为请求时间[s]；不是驱动电机动力学。
validateattributes(target_deg,{'numeric'},{'scalar','real','finite'});
validateattributes(duration_s,{'numeric'},{'scalar','real','finite','positive'});
assert(all([P.transition.fold_rate_f,P.transition.fold_rate_r,P.transition.fold_accel_f,P.transition.fold_accel_r]==0),...
    'V14:FoldTrajectory','该起停轨迹规划器要求初始机构静止。');
q0=deg2rad([command.fold_front_deg;command.fold_rear_deg]);
if P.fold.synchronized,q0(2)=q0(1);end
target=deg2rad(target_deg);
assert(target>=P.fold.delta_min && target<=P.fold.delta_max,'V14:FoldTrajectory','目标角超出限位。');
delta=target-q0;distance=max(abs(delta));
T=max([duration_s,1.875*distance/P.transition.fold_rate_limit,...
    sqrt((10*sqrt(3)/3)*distance/P.transition.fold_accel_limit)]);
P.transition.fold_trajectory_coeff=[q0,zeros(2,2),10*delta/T^3,-15*delta/T^4,6*delta/T^5];
P.transition.fold_trajectory_duration=T;P.transition.fold_trajectory_time=0;
P.transition.fold_trajectory_enable=true;
end
