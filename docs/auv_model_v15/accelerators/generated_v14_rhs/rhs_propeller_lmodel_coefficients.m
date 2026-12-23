function [cl,cd]=rhs_propeller_lmodel_coefficients(alpha,p)
% Hausler et al., CAMS 2013, equations (11)-(12), angles in radians.
% DOI 10.3182/20130918-4-JP-3022.00066. Published fit is a reference
% propeller, not measurements of this vehicle's propellers.
m=p.lmodel;oL=deg2rad(m.lift_offset_deg);oD=deg2rad(m.drag_offset_deg);
cl=m.CL_max*sin(2*(alpha-oL));
cd=m.CD_min+(m.CD_max-m.CD_min)*sin(alpha-oD)^2;
if m.normalize_bollard_enable
 % Scale the lift/drag curves BEFORE projection. This preserves a common
 % nonnegative-drag construction while matching existing static KT0/KQ0.
 theta=deg2rad(m.pitch_deg);base=.5*(pi/4)*(.7*pi)^2;
 cl_static=m.CL_max*sin(2*(theta-oL));
 cd_static=m.CD_min+(m.CD_max-m.CD_min)*sin(theta-oD)^2;
 cl=cl*(p.KT0/base)/cl_static;
 cd=cd*(p.KQ0/(.35*base))/cd_static;
end
end
