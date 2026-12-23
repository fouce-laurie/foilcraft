function [M,cg,I,Ic]=rhs_cabin_mass_matrix(volume,P,s)
% Replace the longitudinal quasi-static mass distribution, not add water.
d=P.flood.geometry.dimensions_m(:);m=P.env.rho*volume;
h=volume/(d(1)*d(2));r0=s.reference_center_b;r=s.center_b;
Ic0=m/12*diag([d(2)^2+h*h,d(1)^2+h*h,d(1)^2+d(2)^2]);
I=Ic0+m*((r0'*r0)*eye(3)-r0*r0');
I=I+s.mass_kg*((r'*r)*eye(3)-r*r'-(r0'*r0)*eye(3)+r0*r0');
cg=r0+[s.mass_kg/max(m,eps)*s.displacement_m;0;0];
Ic=I-m*((cg'*cg)*eye(3)-cg*cg');
S=skew(m*cg);M=[m*eye(3),-S;S,I];
end
function S=skew(v),S=[0 -v(3) v(2);v(3) 0 -v(1);-v(2) v(1) 0];end
