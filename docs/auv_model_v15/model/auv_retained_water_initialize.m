function water=auv_retained_water_initialize(P,input)
% 独立滞留水运行状态初始化/校验，不扩展当前12/14维主状态、不判断出水边界。
% volume_m3[m³]是需要持续保存和积分的物理状态；其他字段为本步显式输入。
% cabin_after_exit仅分类舱内现有残水，后续由统一出水边界设置，不创建第二份舱水。
% 移动部件可显式传入positions_b[m]、velocity_b[m/s]、acceleration_b[m/s²]。
s=P.retained_water;N=numel(s.names);
water=struct('volume_m3',s.initial_volume_m3,'inflow_m3_s',zeros(N,1),...
    'positions_b',s.positions_b,'velocity_b',zeros(3,N),'acceleration_b',zeros(3,N),...
    'inflow_relative_velocity_b',s.inflow_relative_velocity_b,...
    'outflow_relative_velocity_b',s.outflow_relative_velocity_b,'cabin_after_exit',false);
if nargin>1
 assert(isstruct(input) && isscalar(input),'V14:RetainedWaterState','滞留水输入需为标量结构体。');
 assert(isfield(input,'volume_m3'),'V14:RetainedWaterState','运行输入必须显式携带volume_m3，不能每步重置水量。');
 keys=fieldnames(input);
 for j=1:numel(keys)
  k=keys{j};assert(isfield(water,k),'V14:RetainedWaterState','未知滞留水输入：%s',k);water.(k)=input.(k);
 end
end
for key={'volume_m3','inflow_m3_s'}
 k=key{1};validateattributes(water.(k),{'numeric'},{'real','finite','numel',N});water.(k)=water.(k)(:);
end
tol=s.volume_tolerance_m3;
assert(all(water.volume_m3>=-tol & water.volume_m3<=s.capacity_m3+tol & water.inflow_m3_s>=0),...
    'V14:RetainedWaterState','携水体积越界或补水流量为负。');
water.volume_m3=min(max(water.volume_m3,0),s.capacity_m3);
for key={'positions_b','velocity_b','acceleration_b','inflow_relative_velocity_b','outflow_relative_velocity_b'}
 validateattributes(water.(key{1}),{'numeric'},{'real','finite','size',[3 N]});
end
validateattributes(water.cabin_after_exit,{'numeric','logical'},{'scalar','binary'});
end
