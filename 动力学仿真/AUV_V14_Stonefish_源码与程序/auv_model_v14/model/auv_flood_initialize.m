function state=auv_flood_initialize(state,P)
% 舱水扩展状态：[原12维;水体积m³;气体在大气压下的等效体积m³]。
% 气量用于上口再次入水后的困气压缩/冒泡闭合；不计空气质量。
% 12维输入只在初始化时补充；后续必须传回完整state，不能每步丢弃尾部。
validateattributes(state,{'numeric'},{'real','finite','vector'});state=state(:);
extra=double(P.cabin_retained.enable)*P.cabin_retained.state_count;
assert(any(numel(state)==[12 14 14+P.cabin_retained.state_count]),'V14:FloodState','状态应为12/14维，或附带完整舱内动态状态。');
if ~P.cabin_retained.enable && numel(state)>14,state=state(1:14);end
if ~P.flood.enable,state=state(1:12);return;end
if numel(state)==12
    V=P.flood.initial_water_volume_m3;
    A=(P.flood.capacity_m3-V)*P.flood.initial_air_pressure_Pa/P.flood.atmosphere_pressure_Pa;
    state=[state;V;A];
end
tol=P.flood.volume_tolerance_m3;
assert(state(13)>=-tol && state(13)<=P.flood.capacity_m3+tol && state(14)>=-tol,...
    'V14:FloodState','舱水体积或气量超出有效范围。');
state(13)=min(max(state(13),0),P.flood.capacity_m3);state(14)=max(state(14),0);
if extra>0 && numel(state)==14,state=[state;P.cabin_retained.initial_state(:)];end
end
