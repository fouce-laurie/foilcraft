function [P,execution]=auv_prepare_step_parameters(input)
% 复用已校验的相同参数；任何物理参数/回调变化均重新调用总参数脚本。
% 折叠轨迹时钟/速率/加速度逐步校验并回填，不冻结机构运动；其他参数变化重新准备。
persistent previous prepared cached_execution execution_ready
key=input;dynamic={};
if isstruct(input) && isscalar(input) && isfield(input,'transition') && isstruct(input.transition)
 fields={'fold_trajectory_time','fold_rate_f','fold_rate_r','fold_accel_f','fold_accel_r'};
 for k=1:numel(fields)
  if isfield(input.transition,fields{k}),dynamic{end+1}=fields{k};key.transition.(fields{k})=0;end %#ok<AGROW>
 end
end
if isempty(prepared) || ~isequaln(key,previous)
 prepared=auv_parameters(input);previous=key;
 cached_execution=[];
 execution_ready=false;
end
P=prepared;
for k=1:numel(dynamic),name=dynamic{k};P.transition.(name)=input.transition.(name);end
% 与auv_dynamics_parameters原校验相同；运动输入不因缓存命中绕过校验。
validateattributes([P.transition.fold_rate_f P.transition.fold_rate_r P.transition.fold_accel_f P.transition.fold_accel_r],...
 {'numeric'},{'numel',4,'real','finite'});
if nargout>1
 if ~execution_ready
  % 仅供auv_step内部使用：静态参数完整校验后的唯一凭证，不存入物理参数/会话。
  standard={@auv_force_buoyancy,@auv_force_gravity,@auv_force_pistons,@auv_force_propellers,...
   @auv_force_hull_damping,@auv_force_struts,@auv_force_side_wings,@auv_force_main_wings,...
   @auv_force_internal_pump,@auv_force_rudders,@auv_force_air_drag,@auv_force_external,@auv_force_retained_water};
  compatible=isequal(P.dynamics.force_model,@auv_force_moment) && ...
   isequal(P.dynamics.matrix_model,@auv_6dof_matrices) && ~P.cabin_retained.enable;
  for k=1:numel(P.dynamics.force_terms)
   compatible=compatible && any(cellfun(@(h)isequal(P.dynamics.force_terms(k).model,h),standard));
  end
  if compatible
   cached_execution=struct('id',tempname);
   [cached_execution.side_hydro,cached_execution.side_parameters]=auv_foil_batch_numeric_parameters(P.hydro.midwing,P);
   cached_execution.main_parameters=auv_compiled_force_parameters(P);
   cached_execution.geometry_parameters=auv_geometry_numeric_parameters(P);
   cached_execution.rhs_parameters=[];
   if P.model.exact_acceleration_enable && P.model.compiled_kernels_enable && ...
     P.flood.enable && P.surface.foil_integration_enable && ~P.retained_water.enable && ...
     isempty(P.dynamics.mass_matrix) && isequal({P.dynamics.force_terms.model},standard) && ...
     auv_compiled_kernels_ready('auv_rhs_numeric_v14_mex')
    numeric=auv_rhs_numeric_parameters(P);
    if auv_rhs_kernel_compatible(numeric),cached_execution.rhs_parameters=auv_rhs_pack_parameters(numeric);end
   end
  end
  execution_ready=true;
 end
 execution=cached_execution;
end
end
