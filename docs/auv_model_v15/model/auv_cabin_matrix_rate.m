function rate=auv_cabin_matrix_rate(state,P,volume_rate)
% Diagnostic total water inertia derivative without re-clipping the tank.
dt=P.flood.mass_rate_fd_s;plus=state;minus=state;
vp=min(max(state(13)+dt*volume_rate,0),P.flood.capacity_m3);
vm=min(max(state(13)-dt*volume_rate,0),P.flood.capacity_m3);
plus(15)=state(15)+dt*state(16);minus(15)=state(15)-dt*state(16);
sp=auv_cabin_longitudinal(plus,P,vp);sm=auv_cabin_longitudinal(minus,P,vm);
mp=auv_cabin_mass_matrix(vp,P,sp);mm=auv_cabin_mass_matrix(vm,P,sm);
rate=(mp-mm)/(2*dt);
end
