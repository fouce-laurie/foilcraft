function report=test_cabin_geometric_bound()
% Regression: near-full water cannot translate farther than its empty volume
% permits, including old unbounded saved states. Check dynamics independently
% with a closed, fixed-volume kinetic+spring energy balance.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();rng(125);max_bound_excess=0;energy_error=0;derivative_error=0;mass_error=0;minimum_eigenvalue=Inf;
for fill=[0 1e-7 .001 .01 .06 .08 .2 .5 .8 .92 .9386595737 .99 .999999 1]
 for q=[-10 -1.2 -.67 -.2 0 .2 .67 1.2 10]
  x=auv_flood_initialize(zeros(12,1),P);x(13)=fill*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);
  x(15)=q;x(16)=.17;x(7:12)=.1*randn(6,1);
  w=auv_flood_mass_properties(x,P,[],[],c);s=auv_cabin_longitudinal(x,P);
  % Any water distribution in a uniform-section box satisfies this bound.
  limit=P.flood.geometry.dimensions_m(1)*(1-fill)/2;
  excess=abs(w.center_b(1)-P.flood.internal.reference_center_b(1))-limit;
  max_bound_excess=max(max_bound_excess,excess);assert(excess<1e-12);
  [M,r]=auv_rigid_body_matrix(auv_geometry(c,P),P,w);
  mass_error=max(mass_error,abs(r.mass_total-P.mass.declared_total-P.env.rho*x(13)));
  if s.mass_kg>1e-7
   metric=[M s.mass_kg*s.coupling_axis;s.mass_kg*s.coupling_axis' s.mass_kg];
   minimum_eigenvalue=min(minimum_eigenvalue,min(eig(metric)));assert(min(eig(metric))>0);
   [C,~]=auv_coriolis_matrices(x(7:12),x(7:12),r,zeros(6));
   [nd,zd,~,sd]=auv_cabin_coupled_solve(x,P,M,-C*x(7:12),zeros(3,1),0);
   assert(sd.acceleration_residual<1e-8);
   direction=zeros(22,1);direction(7:12)=nd;direction(15:16)=zd;
   delta=1e-6;numeric=(energy(x+delta*direction)-energy(x-delta*direction))/(2*delta);
   err=abs(numeric+sd.dissipation_W)/max(1,abs(sd.dissipation_W));energy_error=max(energy_error,err);assert(err<2e-5);
   xp=x;xm=x;xp(15)=q+delta;xm(15)=q-delta;
   wp=auv_flood_mass_properties(xp,P,[],[],c);wm=auv_flood_mass_properties(xm,P,[],[],c);
   measured=(wp.center_b(1)-wm.center_b(1))/(2*delta);
   derivative_error=max(derivative_error,abs(measured-s.mass_fraction*s.coordinate_jacobian));
  end
 end
end
% The reported 94%-full failure used q=.67055 m and a 45.6 cm water shift.
x=auv_flood_initialize(zeros(12,1),P);x(13)=.9386595737*P.flood.capacity_m3;x(15)=.67055;
w=auv_flood_mass_properties(x,P,[],[],c);shift=w.center_b(1)-P.flood.internal.reference_center_b(1);
assert(abs(shift)<.077 && mass_error<1e-10 && derivative_error<1e-8);
report=struct('passed',true,'centroid_bound_excess_m',max_bound_excess,'failure_snapshot_water_shift_m',shift,...
 'mass_error_kg',mass_error,'energy_relative_error',energy_error,'centroid_derivative_error',derivative_error,...
 'minimum_coupled_inertia_eigenvalue',minimum_eigenvalue);disp(report);
out=fullfile(root,'output','bounded_slosh_vent80');if ~exist(out,'dir'),mkdir(out);end
save(fullfile(out,'geometry_checks.mat'),'report');
 function E=energy(z)
  water=auv_flood_mass_properties(z,P,[],[],c);[A,~]=auv_rigid_body_matrix(auv_geometry(c,P),P,water);
  mode=auv_cabin_longitudinal(z,P);nu=z(7:12);v=z(16);
  E=.5*nu'*A*nu+mode.mass_kg*v*mode.coupling_axis'*nu+.5*mode.mass_kg*v*v+mode.potential_energy_J;
 end
end
