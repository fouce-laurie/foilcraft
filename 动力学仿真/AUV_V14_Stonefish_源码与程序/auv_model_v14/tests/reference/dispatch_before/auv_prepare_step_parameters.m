function P=auv_prepare_step_parameters(input)
% 复用已校验的相同参数；任何物理参数/回调变化均重新调用总参数脚本。
% 折叠轨迹时钟/速率/加速度逐步校验并回填，不冻结机构运动；其他参数变化重新准备。
persistent previous prepared
key=input;dynamic={};
if isstruct(input) && isscalar(input) && isfield(input,'transition') && isstruct(input.transition)
 fields={'fold_trajectory_time','fold_rate_f','fold_rate_r','fold_accel_f','fold_accel_r'};
 for k=1:numel(fields)
  if isfield(input.transition,fields{k}),dynamic{end+1}=fields{k};key.transition.(fields{k})=0;end %#ok<AGROW>
 end
end
if isempty(prepared) || ~isequaln(key,previous)
 prepared=auv_parameters(input);previous=key;
end
P=prepared;
for k=1:numel(dynamic),name=dynamic{k};P.transition.(name)=input.transition.(name);end
% 与auv_dynamics_parameters原校验相同；运动输入不因缓存命中绕过校验。
validateattributes([P.transition.fold_rate_f P.transition.fold_rate_r P.transition.fold_accel_f P.transition.fold_accel_r],...
 {'numeric'},{'numel',4,'real','finite'});
end
