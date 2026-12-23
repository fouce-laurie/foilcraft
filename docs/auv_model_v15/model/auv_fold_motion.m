function [command,P,motion]=auv_fold_motion(command,P,time)
% V12 explicit prescribed trajectory; input angles are actual angles at step start.
u=[command.fold_front_deg;command.fold_rear_deg];
if P.fold.synchronized
    u(2)=u(1);P.transition.fold_rate_r=P.transition.fold_rate_f;
    P.transition.fold_accel_r=P.transition.fold_accel_f;
    P.transition.fold_trajectory_coeff(2,:)=P.transition.fold_trajectory_coeff(1,:);
end
[u,P,motion]=fold_motion(u,P,time);
command.fold_front_deg=u(1);command.fold_rear_deg=u(2);
end
function [input,P,motion]=fold_motion(input,P,time)
% Explicit prescribed fold trajectory, with no persistent/history state.
% Angles in input are initial actual angles, not actuator targets.
q0=deg2rad(input(1:2));v=[P.transition.fold_rate_f;P.transition.fold_rate_r];
q0=min(max(q0,P.fold.delta_min),P.fold.delta_max);
a=[P.transition.fold_accel_f;P.transition.fold_accel_r];
lim=P.transition.fold_rate_limit;v=min(max(v,-lim),lim);
if P.transition.fold_trajectory_enable
    t=min(max(P.transition.fold_trajectory_time+time,0),P.transition.fold_trajectory_duration);
    c=P.transition.fold_trajectory_coeff;
    q=c*[1;t;t^2;t^3;t^4;t^5];
    v=c*[0;1;2*t;3*t^2;4*t^3;5*t^4];
    a=c*[0;0;2;6*t;12*t^2;20*t^3];
    if t>=P.transition.fold_trajectory_duration,v=zeros(2,1);a=zeros(2,1);end
else
    q=q0+time*v+.5*time^2*a;initial_rate=v;v=v+time*a;
    % Integrate to a speed-limit event, then continue at the limited speed.
    for j=1:2
        if abs(v(j))>lim && a(j)~=0
            bound=sign(v(j))*lim;hit=(bound-initial_rate(j))/a(j);
            q(j)=q0(j)+initial_rate(j)*hit+.5*a(j)*hit^2+bound*(time-hit);
            v(j)=bound;a(j)=0;
        end
    end
end
v=min(max(v,-lim),lim);
for j=1:2
    if q(j)<=P.fold.delta_min
        q(j)=P.fold.delta_min;if v(j)<0 || (v(j)==0 && a(j)<0),v(j)=0;a(j)=0;end
    elseif q(j)>=P.fold.delta_max
        q(j)=P.fold.delta_max;if v(j)>0 || (v(j)==0 && a(j)>0),v(j)=0;a(j)=0;end
    end
end
input(1:2)=rad2deg(q);P.transition.fold_rate_f=v(1);P.transition.fold_rate_r=v(2);
P.transition.fold_accel_f=a(1);P.transition.fold_accel_r=a(2);
motion=[q;v;a];
end
