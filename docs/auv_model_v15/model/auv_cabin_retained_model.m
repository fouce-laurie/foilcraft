function [tau,zdot,detail]=auv_cabin_retained_model(state,command,P,time)
% 共用原舱水的CFD剩余动态模型接口；不另计重量、惯量或排水流量。
% 所需参数：P.cabin_retained.model/state_count/initial_state/model_data/source；P.flood.*。
% 剩余模型状态附于全部物理状态之后（当前为state(23:end)），不反馈泵吸口可用性。
s=P.cabin_retained;tau=zeros(6,1);zdot=zeros(0,1);
w=auv_flood_mass_properties(state,P,[],[],command);
detail=struct('enabled',logical(s.enable),'water_volume_m3',w.volume_m3,...
    'water_mass_already_counted_kg',w.mass_kg,'added_water_mass_kg',0,...
    'source',s.source,'dynamic_state',zeros(0,1),'status','awaiting_identified_model');
if ~s.enable,return;end
offset=14+4*double(P.flood.internal.enable)+4*double(P.flood.two_phase.enable);
assert(numel(state)==offset+s.state_count,'V14:CabinModel','内部动态状态未初始化或被截断。');
z=state(offset+1:end);detail.dynamic_state=z;
% 无水时无水载荷，内部变量仅为诊断保留，不新增/扣除水量。
zdot=zeros(s.state_count,1);
if w.volume_m3<=P.flood.volume_tolerance_m3,detail.status='empty';return;end
% 满舱无自由液面不激活普通晃荡；既有水质量及灌排水继续存在。
if P.flood.capacity_m3-w.volume_m3<=P.flood.volume_tolerance_m3 && state(14)<=P.flood.volume_tolerance_m3
    detail.status='full_without_free_surface';return;
end
[tau,zdot]=s.model(state,command,P,time,z,w);
validateattributes(tau,{'numeric'},{'real','finite','size',[6 1]});
validateattributes(zdot,{'numeric'},{'real','finite'});
assert(numel(zdot)==s.state_count,'V14:CabinModel','内部动态模型导数维数不匹配。');zdot=zdot(:);
detail.status='identified_residual';
end
