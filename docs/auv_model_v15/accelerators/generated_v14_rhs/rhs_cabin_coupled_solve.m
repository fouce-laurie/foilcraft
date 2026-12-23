function [nd,zd,extra,s]=rhs_cabin_coupled_solve(state,P,M,rhs,normal,volume_rate)
% Newton equations of all water/body particles + one relative coordinate.
% For fixed volume the resulting 7x7 inertia is symmetric positive definite.
% Schur elimination uses the existing 6x6 solve, including when modal mass=0.
s=rhs_cabin_longitudinal(state,P);b=s.coupling_axis;mu=s.mass_kg;
om=state(10:12);e=[1;0;0];r=s.center_b;v=s.modal_velocity_m_s;
centrifugal=cross(om,cross(om,r))+cross(om,state(7:9));
mixing=0;
if volume_rate>0
 % Incoming water is assumed initially at rest relative to the tank. This
 % dissipative mixing closure is distinct from a complete inlet CV model.
 mixing=volume_rate/max(state(13),P.flood.volume_tolerance_m3)*v;
end
% Generalized kinetic energy is .5*nu'*M*nu + mu*v*b'*nu + .5*mu*v^2.
% The last term also represents internal flow with zero centroid motion as
% the map saturates. Its positive metric avoids dividing by a vanishing
% map derivative; it is modal inertia, never added to the vessel mass.
free=s.coordinate_jacobian*(P.env.g*normal(1)-centrifugal(1))-...
 s.restoring_acceleration-s.damping_acceleration-mixing;
if mu==0
 free=-P.flood.internal.inactive_return_rad_s^2*s.modal_coordinate_m-...
     2*P.flood.internal.inactive_return_rad_s*v;
end
convective=2*mu*cross(om,e*s.relative_velocity_m_s);convective=[convective;cross(r,convective)];
map_bias=s.coordinate_curvature_per_m*v*v;
A=M-mu*(b*b');A=(A+A')/2;
nd=A\(rhs-convective-mu*b*free-mu*s.physical_axis*map_bias);
dd=free-b'*nd;if mu==0,dd=free;end
zd=[v;dd];
physical_acceleration=s.coordinate_jacobian*dd+map_bias;
extra=-convective-mu*s.physical_axis*physical_acceleration;
s.relative_acceleration_m_s2=physical_acceleration;s.reaction_wrench_b=extra;
s.relative_linear_momentum_b=mu*e*s.relative_velocity_m_s;
s.relative_angular_momentum_b=cross(r,s.relative_linear_momentum_b);
s.mixing_dissipation_W=mu*mixing*v;
s.acceleration_residual=norm(M*nd+mu*s.physical_axis*physical_acceleration+convective-rhs,Inf);
end
