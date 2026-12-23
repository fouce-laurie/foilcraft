function [rate,detail]=auv_pump_inertia(state,P,controls,enabled,pickup_wet,pair,normal,level,time)
% Siddall-inspired unsteady water inertia with a provisional equivalent pump
% pressure/loss curve. Effective inertia includes unresolved motor response.
% This is NOT the compressed-gas model and does not resolve pipe-wall loads.
a=P.flood.internal;settings=P.flood;rho=P.env.rho;g=P.env.g;
phase=auv_pump_two_phase(state,P,controls,enabled,pickup_wet,pair);
q=max(state(17:18),0);rated=settings.pumps.rated_flow_m3_s;
rate=zeros(2,1);head=zeros(2,1);drive=zeros(2,1);inertance=zeros(2,1);
for j=1:2
 r=settings.pumps.outlet_positions_b(:,j);ctx=auv_wave_environment(state(1:3)+rotation(state)*r,time,P);
 depth=state(3)+normal'*r-ctx.surface_z_n;
 external=settings.atmosphere_pressure_Pa+rho*g*max(depth,0);
 suction_weight=1;if phase.enabled,suction_weight=phase.water_fraction(j);end
 demand=external-pair-suction_weight*rho*g*max(normal'*r-level,0);
 % Fully flooded open circulation: the depth head cancels. The top opening
 % loss remains; using atmospheric cabin pressure here creates a false head.
 if settings.capacity_m3-state(13)<=settings.volume_tolerance_m3 && state(14)<=settings.volume_tolerance_m3
  area=pi*(settings.vent.diameter_m/2)^2;
  demand=rho/2*(sum(q)/max(settings.vent.discharge_coefficient*area,eps))^2;
 end
 head(j)=max(demand,0);nominal=rho*g*a.pump_head_m(j);
 fraction=a.pump_linear_loss_fraction;u=q(j)/max(rated(j),eps);
 request=double(enabled(j))*controls(j);
 drive(j)=nominal*(fraction*request+(1-fraction)*request^2);
 loss=nominal*(fraction*u+(1-fraction)*u*u);
 inertance(j)=nominal/max(rated(j),eps)*(2-fraction)*a.pump_response_s(j);
 if phase.enabled
  drive(j)=drive(j)*phase.head_multiplier(j);loss=loss*phase.loss_multiplier(j);
  inertance(j)=inertance(j)*phase.inertia_multiplier(j);
 end
 rate(j)=(drive(j)-head(j)-loss)/max(inertance(j),eps);
 % Nonreturn-flow relaxation bounds also keep intermediate RK4 stages on
 % the admissible side during a sudden increase in back pressure.
 rate(j)=max(rate(j),-q(j)/a.dry_flow_decay_s);
 if q(j)<=0 && rate(j)<0,rate(j)=0;end
 if (~phase.enabled && (state(13)<=settings.volume_tolerance_m3 || pickup_wet(j)<=0)) || rated(j)==0
  rate(j)=-q(j)/a.dry_flow_decay_s;
 end
end
detail=struct('inertance_Pa_s2_m3',inertance,'pressure_drive_Pa',drive,'back_pressure_Pa',head);
end
function R=rotation(state)
p=state(4);t=state(5);y=state(6);
R=[cos(y)*cos(t),cos(y)*sin(t)*sin(p)-sin(y)*cos(p),cos(y)*sin(t)*cos(p)+sin(y)*sin(p);...
sin(y)*cos(t),sin(y)*sin(t)*sin(p)+cos(y)*cos(p),sin(y)*sin(t)*cos(p)-cos(y)*sin(p);...
-sin(t),cos(t)*sin(p),cos(t)*cos(p)];
end
