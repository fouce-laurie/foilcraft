function phase=rhs_pump_two_phase(state,P,controls,enabled,pickup_wet,pair)
% Empirical gas-exposure/priming memory, NOT a pump-cavity gas inventory.
t=P.flood.two_phase;active=double(enabled(:)).*controls(:);
phase=struct('enabled',logical(t.enable),'inlet_air_fraction',zeros(2,1),...
 'gas_memory',zeros(2,1),'priming',ones(2,1),'head_multiplier',ones(2,1),...
 'loss_multiplier',ones(2,1),'inertia_multiplier',ones(2,1),...
 'state_rate',zeros(4,1),'water_fraction',pickup_wet(:),'liquid_delivery_factor',ones(2,1),'gas_locked',false(2,1));
if ~t.enable,return;end
b=min(max(state(19:20),0),1);p=min(max(state(21:22),0),1);
alpha=1-pickup_wet(:).*(1-t.background_air_fraction);
if state(14)<=P.flood.volume_tolerance_m3,alpha(:)=0;end
rho_ratio=P.env.rho_air*max(pair,0)/P.flood.atmosphere_pressure_Pa/P.env.rho;
effective=max(alpha,b);head=max(1-effective./t.lock_fraction,0).^t.head_exponent;
db=zeros(2,1);dp=zeros(2,1);
for j=1:2
 if alpha(j)>=b(j),db(j)=active(j)*(alpha(j)-b(j))/t.ingestion_time_s(j);
 elseif t.reprime_enable(j),db(j)=active(j)*pickup_wet(j)*(alpha(j)-b(j))/t.purge_time_s(j);end
 if effective(j)>=t.lock_fraction(j)
  dp(j)=-active(j)*p(j)/t.loss_time_s(j);
 elseif effective(j)<=t.recovery_fraction(j) && pickup_wet(j)>=.99 && t.reprime_enable(j)
  dp(j)=active(j)*(1-p(j))/t.reprime_time_s(j);
 end
end
phase.inlet_air_fraction=alpha;phase.gas_memory=b;phase.priming=p;
phase.water_fraction=pickup_wet(:).*(1-t.background_air_fraction);
if state(14)<=P.flood.volume_tolerance_m3,phase.water_fraction=pickup_wet(:);end
phase.head_multiplier=phase.water_fraction.*head.*p+alpha*rho_ratio.*t.gas_head_scale;
phase.liquid_delivery_factor=head.*p;
phase.loss_multiplier=max(phase.water_fraction+alpha*rho_ratio,eps);
phase.inertia_multiplier=max(phase.loss_multiplier,t.minimum_inertance_fraction);
phase.state_rate=[db;dp];phase.gas_locked=effective>=t.lock_fraction | p<.1;
end
