function state=auv_flood_initialize(state,P)
% 12 body states; 13:14 water/air; 15:18 slosh/flow; 19:22 pump air/priming.
validateattributes(state,{'numeric'},{'real','finite','vector'});state=state(:);
if ~P.flood.enable,state=state(1:12);return;end
internal=4*double(P.flood.internal.enable);air=4*double(P.flood.two_phase.enable);
base=14+internal+air;extra=double(P.cabin_retained.enable)*P.cabin_retained.state_count;
if numel(state)==12
 V=P.flood.initial_water_volume_m3;A=(P.flood.capacity_m3-V)*P.flood.initial_air_pressure_Pa/P.flood.atmosphere_pressure_Pa;
 state=[state;V;A];
end
% Insert missing physical states before any retained-model states.
if internal>0
 if numel(state)==14 || (extra>0 && numel(state)==14+extra && ~any(numel(state)==[18 22 base]))
  state=[state(1:14);P.flood.internal.initial_state(:);state(15:end)];
 end
 if air>0 && (numel(state)==18 || (extra>0 && numel(state)==18+extra && numel(state)~=base))
  state=[state(1:18);P.flood.two_phase.initial_state(:);state(19:end)];
 elseif air==0 && numel(state)>=22 && (numel(state)==22+extra || (extra==0 && numel(state)==22))
  state=[state(1:18);state(23:end)];
 end
elseif numel(state)>=18 && numel(state)~=base+extra
 state=state(1:14);
end
if ~P.cabin_retained.enable && numel(state)>base,state=state(1:base);end
if extra>0 && numel(state)==base,state=[state;P.cabin_retained.initial_state(:)];end
assert(numel(state)==base+extra,'V14:FloodState','State dimension does not match the enabled water/pump models.');
tol=P.flood.volume_tolerance_m3;
assert(state(13)>=-tol && state(13)<=P.flood.capacity_m3+tol && state(14)>=-tol,'V14:FloodState','Water/air volume out of range.');
state(13)=min(max(state(13),0),P.flood.capacity_m3);state(14)=max(state(14),0);
if internal>0
 assert(all(state(17:18)>=-1e-8),'V14:PumpFlowState','Negative pump flow state.');
 state(17:18)=max(state(17:18),0);
end
if air>0
 assert(all(state(19:22)>=-1e-8 & state(19:22)<=1+1e-8),'V14:PumpAirState','Pump air/priming state outside [0,1].');
 state(19:22)=min(max(state(19:22),0),1);
end
end
