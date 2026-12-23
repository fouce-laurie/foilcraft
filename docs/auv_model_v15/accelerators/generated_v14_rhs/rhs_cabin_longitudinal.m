function s=rhs_cabin_longitudinal(state,P,volume)
% Reduced longitudinal free-surface mode, using the EXISTING cabin water mass.
% Li (2023) motivates moving internal mass; the spring/mode reduction is an
% engineering approximation, not an equation copied from that paper.
if nargin<3,volume=state(13);end
d=P.flood.geometry.dimensions_m(:);a=P.flood.internal;
V=min(max(volume,0),P.flood.capacity_m3);h=V/(d(1)*d(2));
fill=V/P.flood.capacity_m3;
wet=min(max(fill/a.fill_blend_fraction,0),1);wet=wet*wet*(3-2*wet);
void=min(max((1-fill)/a.fill_blend_fraction,0),1);void=void*void*(3-2*void);
gate=double(a.enable && a.slosh_enable)*wet*void;
k=pi/d(1);omega2=max(a.minimum_frequency_rad_s^2,P.env.g*k*tanh(k*h));
% First longitudinal rectangular-tank modal mass. Near-empty/full taper is
% a numerical/physical transition approximation, not calibrated two-phase CFD.
ratio=8*tanh(k*h)/(pi^3*max(h/d(1),1e-12));
mu=P.env.rho*V*min(ratio,a.maximum_mass_fraction)*gate;
q=0;v=0;if a.enable && numel(state)>=18,q=state(15);v=state(16);end
% q is a generalized mode coordinate, NOT a freely translating water mass.
% A rectangular tank filled by f cannot shift its water centroid by more
% than L*(1-f)/2. Apply a smooth map to the SAME mass in every gravity,
% inertia and relative-motion calculation, including arbitrary saved states.
fraction=mu/max(P.env.rho*V,eps);cg_limit=d(1)*(1-fill)/2;
physical=0;jacobian=0;curvature=0;position_limit=0;
if mu>0
 position_limit=min(a.travel_fraction*d(1),cg_limit/fraction);
 z=tanh(q/position_limit);jacobian=max(0,1-z*z);
 physical=position_limit*z;curvature=-2*z*jacobian/position_limit;
end
r0=a.reference_center_b(:)+[0;0;(d(3)-h)/2];r=r0+[physical;0;0];
physical_axis=[1;0;0;0;r(3);-r(2)];b=jacobian*physical_axis;
limit=a.travel_fraction*d(1);penetration=max(abs(q)-limit,0);
stop=a.stop_frequency_rad_s^2*penetration^3/max(limit^2,eps)*sign(q);
stop_damping=2*a.stop_frequency_rad_s*(penetration/max(limit,eps))^2*v;
restoring=omega2*q+stop;
damping=2*a.damping_ratio*sqrt(omega2)*v+stop_damping;
s=struct('enabled',logical(a.enable && a.slosh_enable),'mass_kg',mu,...
 'mass_fraction',fraction,'gate',gate,'displacement_m',physical,...
 'relative_velocity_m_s',jacobian*v,'reference_center_b',r0,'center_b',r,...
 'modal_coordinate_m',q,'modal_velocity_m_s',v,...
 'coordinate_jacobian',jacobian,'coordinate_curvature_per_m',curvature,...
 'physical_axis',physical_axis,'centroid_limit_m',cg_limit,'position_limit_m',position_limit,...
 'coupling_axis',b,'frequency_rad_s',sqrt(omega2),'travel_limit_m',limit,...
 'restoring_acceleration',restoring,'damping_acceleration',damping,...
 'potential_energy_J',mu*(omega2*q*q/2+a.stop_frequency_rad_s^2*penetration^4/(4*max(limit^2,eps))),...
 'dissipation_W',mu*damping*v,'relative_acceleration_m_s2',0,...
 'reaction_wrench_b',zeros(6,1),'relative_linear_momentum_b',zeros(3,1),...
 'relative_angular_momentum_b',zeros(3,1),'mixing_dissipation_W',0,'acceleration_residual',0);
end
