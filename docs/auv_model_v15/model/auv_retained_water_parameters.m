function P=auv_retained_water_parameters(P)
% 滞留水基础参数校验；默认值仅位于总参数脚本，不判断出水或模态。
s=P.retained_water;
validateattributes(s.enable,{'numeric','logical'},{'scalar','binary'});
assert(iscellstr(s.names) && ~isempty(s.names) && numel(unique(s.names))==numel(s.names),...
    'V14:RetainedWaterParameters','携水区域需为不重复的非空名称列表。');
N=numel(s.names);s.names=reshape(s.names,1,[]);
for key={'capacity_m3','initial_volume_m3','drain_time_s'}
 k=key{1};validateattributes(s.(k),{'numeric'},{'real','finite','numel',N});s.(k)=s.(k)(:);
end
assert(all(s.capacity_m3>0 & s.drain_time_s>0 & s.initial_volume_m3>=0 & ...
    s.initial_volume_m3<=s.capacity_m3),'V14:RetainedWaterParameters','携水容量、初值或排水时间无效。');
for key={'positions_b','inflow_relative_velocity_b','outflow_relative_velocity_b'}
 validateattributes(s.(key{1}),{'numeric'},{'real','finite','size',[3 N]});
end
validateattributes(s.volume_tolerance_m3,{'numeric'},{'real','finite','scalar','positive'});
validateattributes(s.flow_guard_s,{'numeric'},{'real','finite','scalar','positive'});
assert(s.flow_guard_s>=4*P.model.maximum_rk4_step,'V14:RetainedWaterParameters','携水流量保护时间至少为最大RK4子步的4倍。');
P.retained_water=s;
end
