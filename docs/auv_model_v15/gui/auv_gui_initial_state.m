function state=auv_gui_initial_state(state,P)
% User initialization: unfilled cabin space contains air, never zero gas.
% Keep valid trapped/compressed air when loading a running session. This
% helper is deliberately not used inside RK4 or the pressure model.
state=state(:);
if P.flood.enable && numel(state)==13
 air=max(P.flood.capacity_m3-state(13),0)*P.flood.initial_air_pressure_Pa/P.flood.atmosphere_pressure_Pa;
 state=[state;air];
end
state=auv_flood_initialize(state,P);
if P.flood.enable
 void=max(P.flood.capacity_m3-state(13),0);
 if void>P.flood.volume_tolerance_m3 && state(14)<=P.flood.volume_tolerance_m3
  state(14)=void*P.flood.initial_air_pressure_Pa/P.flood.atmosphere_pressure_Pa;
 end
end
end
