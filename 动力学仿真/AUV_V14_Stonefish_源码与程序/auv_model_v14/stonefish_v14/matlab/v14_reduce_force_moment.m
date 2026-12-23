% Generated from model/auv_force_moment.m.
function [tau,detail]=v14_reduce_force_moment(state,command,P,time)
% 仅汇总独立受力文件，禁止在此添加具体受力公式。
% 每项返回艇体系、关于固定原点O的 [X;Y;Z;K;M;N]，单位N / N*m。
terms=P.dynamics.force_terms;
persistent validated cached_names dispatch_id dispatch
current_id='';
if isfield(P,'execution') && isfield(P.execution,'id'),current_id=P.execution.id;end
if isempty(validated) || isempty(dispatch) || ...
 (~isempty(current_id) && ~strcmp(current_id,dispatch_id)) || ...
 (isempty(current_id) && ~isequaln(terms,validated))
assert(isstruct(terms) && all(isfield(terms,{'name','model'})),...
    'V14:ForceTerms','force_terms必须为包含name/model的结构体数组。');
names=cell(1,numel(terms));
for j=1:numel(terms)
    name=terms(j).name;
    assert(ischar(name) && isrow(name) && isvarname(name),...
        'V14:ForceName','受力项name必须是有效的字符向量字段名。');
    assert(isa(terms(j).model,'function_handle'),...
        'V14:ForceModel','受力项%s必须使用独立函数句柄。',name);
    names{j}=name;
end
assert(numel(unique(names))==numel(names),'V14:DuplicateForce','受力项名称不能重复。');
validated=terms;cached_names=names;
dispatch=zeros(1,numel(terms));
for j=1:numel(terms)
 model=terms(j).model;
 if isequal(model,@auv_force_main_wings),dispatch(j)=1;
 elseif isequal(model,@auv_force_retained_water),dispatch(j)=2;
 elseif isequal(model,@auv_force_side_wings),dispatch(j)=3;end
end
dispatch_id=current_id;
end
names=cached_names;

if nargout<2
 tau=zeros(6,1);
 for j=1:numel(terms)
  part=terms(j).model(state,command,P,time);
  validateattributes(part,{'numeric'},{'real','finite','size',[6 1]});tau=tau+part;
 end
 assert(all(isfinite(tau)),'V14:ForceOverflow','汇总载荷超出有限数值范围。');
 return;
end
tau=zeros(6,1);detail=struct('status','unmodeled','terms',struct());
for j=1:numel(terms)
    if isfield(P,'execution') && P.model.compiled_kernels_enable && ...
      dispatch(j)==1 && auv_compiled_kernels_ready('auv_main_diagnostics_v14_mex')
        [part,info]=auv_main_wing_diagnostics(state,command,P,time);
    elseif dispatch(j)==2
        [part,info]=v14_retained_diagnostics(state,command,P,time);
    elseif dispatch(j)==3
        [part,info]=v14_reduce_side_wings(state,command,P,time);    else
        [part,info]=terms(j).model(state,command,P,time);
    end
    validateattributes(part,{'numeric'},{'real','finite','size',[6 1]});
    tau=tau+part;
    detail.terms.(names{j})=struct('wrench_b',part,'detail',info);
end
assert(all(isfinite(tau)),'V14:ForceOverflow','汇总载荷超出有限数值范围。');
if ~isempty(terms),detail.status='assembled';end
% 平行向上的基础浮力与活塞调节力：仅计算等效中心，不增加新载荷。
if isfield(detail.terms,'buoyancy')
    b=detail.terms.buoyancy.detail;
    total_up=b.geometric_buoyancy_N;moment=zeros(3,1);
    if total_up>0,moment=total_up*b.geometric_center_b;end
    if isfield(detail.terms,'pistons')
        for name={'front','rear'}
            part=detail.terms.pistons.detail.(name{1});
            total_up=total_up+part.upward_force_N;
            moment=moment+part.upward_force_N*part.position_b;
        end
    end
    center=nan(3,1);if total_up>0,center=moment/total_up;end
    detail.buoyancy=struct('base_buoyancy_N',b.geometric_buoyancy_N,...
        'base_center_b',b.position_b,'total_buoyancy_N',total_up,...
        'effective_base_buoyancy_N',b.effective_buoyancy_N,...
        'water_weight_wrench_b',b.water_weight_wrench_b,...
        'center_of_total_buoyancy_b',center,'immersion',b.immersion,...
        'surface_boundary_reached',b.surface_boundary_reached);
end
end
