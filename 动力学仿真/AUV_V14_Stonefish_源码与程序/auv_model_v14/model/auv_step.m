function [state_next,diagnostics]=auv_step(state,command,Ts,P,time)
% Preferred stepping entry: time is absolute simulation time, diagnostics final.
if nargin<4,P=auv_parameters();end
[P,execution]=auv_prepare_step_parameters(P);
if ~isempty(execution)
 P.execution=execution; % 本步只读静态参数；轨迹、速率、姿态和水量仍逐级计算。
end
if nargin<5,time=0;end
state=auv_flood_initialize(state,P);
validateattributes(Ts,{'numeric'},{'real','finite','scalar','positive'});
validateattributes(time,{'numeric'},{'real','finite','scalar','nonnegative'});
validateattributes(P.model.maximum_rk4_step,{'numeric'},{'real','finite','scalar','positive'});
command=auv_command(command);
% STL几何浮力适用于全浸/部分浸没，不再以旧水下标签阻止跨越水面。
rhs_calls=0;
state_next=auv_integrate_rk4(state,Ts,P.model.maximum_rk4_step,@rhs);
integration=struct('method','rk4','accepted_steps',ceil(Ts/P.model.maximum_rk4_step-1e-12),...
 'rejected_steps',0);
assert(all(isfinite(state_next)),'V14:NonFinite','积分状态非有限。');
state_next=auv_flood_initialize(state_next,P);
[actual,finalP,motion]=auv_fold_motion(command,P,Ts);
[~,diagnostics]=auv_dynamics_rhs(state_next,actual,finalP,time+Ts);
diagnostics.command=actual;
diagnostics.fold_motion_next=motion;
diagnostics.transition_next=finalP.transition;
diagnostics.transition_next.fold_trajectory_time=P.transition.fold_trajectory_time+Ts;
diagnostics.elapsed_seconds=Ts;
diagnostics.integration=integration;
diagnostics.integration.rhs_evaluations=rhs_calls;
    function f=rhs(x,t)
        rhs_calls=rhs_calls+1;
        [u,PP]=auv_fold_motion(command,P,t);
        f=auv_dynamics_rhs(x,u,PP,time+t);
    end
end
