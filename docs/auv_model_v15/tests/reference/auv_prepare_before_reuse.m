function P=auv_prepare_before_reuse(input)
% 本轮开始时的参数准备实现，仅在测试路径使用。
persistent previous prepared
key=input;has_clock=isstruct(input) && isscalar(input) && isfield(input,'transition') && ...
 isstruct(input.transition) && isfield(input.transition,'fold_trajectory_time');
if has_clock,key.transition.fold_trajectory_time=0;end
if isempty(prepared) || ~isequaln(key,previous)
 prepared=auv_parameters(input);previous=key;
end
P=prepared;
if has_clock,P.transition.fold_trajectory_time=input.transition.fold_trajectory_time;end
end
