function f=auv_propeller_empirical(va,vt,n,D,rho,p)
% Quasi-steady four-quadrant blade lift/drag approximation; n is rev/s.
% Coefficients are engineering assumptions, NOT a fit to this propeller.
% T and Q share one force construction. At equal thrust/torque scales,
% Q*omega-T*va is nonnegative before actuator/submergence corrections.
va=(1-p.wake_fraction)*va;
ut=.7*pi*D*n;speed2=va^2+ut^2;
beta=atan2(va,ut);
if p.lmodel.enable
 theta=deg2rad(p.lmodel.pitch_deg);
 [cl,cd]=auv_propeller_lmodel_coefficients(theta-beta,p);
else
 % Previous empirical model, retained for saved sessions and comparisons.
 theta=deg2rad(p.empirical_pitch_deg);base=.5*(pi/4)*(.7*pi)^2;
 cl0=p.KT0/base;cd0=p.KQ0/(.35*base);
 clmax=cl0/sin(2*theta);
 cdmin=p.empirical_drag_floor_fraction*cd0;
 cdspan=(cd0-cdmin)/sin(theta)^2;
 alpha=theta-beta;
 cl=clmax*sin(2*alpha);cd=cdmin+cdspan*sin(alpha)^2;
end
% Smooth cross-flow penalty; unlike sign(n)*vt, no jump through zero rpm.
oblique=1;reverse=1;
if speed2>0
 oblique=speed2/(speed2+(p.oblique_inflow_factor*vt)^2);
 if n<0,reverse=1-(1-p.reverse_efficiency)*ut^2/speed2;end
end
load=.5*rho*(pi*D^2/4)*speed2*oblique*reverse;
T=p.thrust_scale*load*(cl*cos(beta)-cd*sin(beta));
Q=p.torque_scale*load*.35*D*(cl*sin(beta)+cd*cos(beta));
% The fitted thrust retains the static reference and the cross-flow factor.
% Blend back to the four-quadrant model beyond the fitted advance range.
advance_fit_used=false;
if p.lmodel.enable && p.lmodel.normalize_bollard_enable && isfield(p,'advance_fit') && ...
        p.advance_fit.enable && n>0 && va>=0 && va<.9*n*D
 advance=va/(n*D);
 static_thrust=p.thrust_scale*rho*D^4*p.KT0*n^2;
 thrust_retention=1-p.advance_fit.linear_loss*advance-p.advance_fit.quadratic_loss*advance^2;
 fitted_thrust=static_thrust*oblique*thrust_retention;
 blend=max(0,(advance-.8)/.1);
 blend=blend^2*(3-2*blend);
 T=(1-blend)*fitted_thrust+blend*T;
 advance_fit_used=true;
end
% Pair the actuator limit so T and shaft Q retain their common force scale.
limited=min(max(T,p.T_min),p.T_max);
if abs(T)>0,Q=Q*(limited/T);end
T=limited;
J=NaN;KT=NaN;KQ=NaN;
if abs(n)>1e-8
 J=va/(n*D);
 KT=T/(p.thrust_scale*rho*D^4*n*abs(n));
 KQ=Q/(p.torque_scale*rho*D^5*n*abs(n));
end
f=struct('thrust_N',T,'shaft_torque_Nm',Q,'advance_ratio',J,'KT',KT,'KQ',KQ,...
 'advance_angle_rad',beta,'axial_velocity_m_s',va,'oblique_factor',oblique,'advance_fit_used',advance_fit_used);
end
