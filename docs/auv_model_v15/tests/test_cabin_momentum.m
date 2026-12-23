function report=test_cabin_momentum()
% Conservation, coupled inertia, flow transients, state compatibility, native parity.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters(struct('flood',struct('two_phase',struct('enable',false))));c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
assert(numel(x)==18 && all(x(15:18)==0) && ~P.flood.preserve_dry_cg);
assert(isequal(auv_flood_initialize(x,P),x));
old=P;old.flood.internal.enable=false;old.flood.preserve_dry_cg=true;old=auv_parameters(old);
assert(numel(auv_flood_initialize(x,old))==14);
assert(numel(auv_flood_initialize(zeros(12,1),old))==14);
empty=P;empty.flood.enable=false;assert(numel(auv_flood_initialize(x,empty))==12);
rng(114);mass_error=0;residual=0;energy_error=0;min_eigenvalue=Inf;
for fill=[0 1e-7 .01 .08 .25 .5 .92 .99 1]
 y=x;y(13)=fill*P.flood.capacity_m3;y(14)=P.flood.capacity_m3-y(13);
 for q=[-.25 0 .25]
  y(15)=q;y(16)=.07;y(7:12)=randn(6,1)*.15;
  w=auv_flood_mass_properties(y,P,[],[],c);g=auv_geometry(c,P);
  [M,rigid]=auv_rigid_body_matrix(g,P,w);s=auv_cabin_longitudinal(y,P);
  full=[M,s.mass_kg*s.coupling_axis;s.mass_kg*s.coupling_axis',s.mass_kg];
  if s.mass_kg>1e-8,min_eigenvalue=min(min_eigenvalue,min(eig(full)));assert(min(eig(full))>0);end
  mass_error=max(mass_error,abs(rigid.mass_total-P.mass.declared_total-P.env.rho*y(13)));
  assert(w.mass_kg>=s.mass_kg && s.mass_kg>=0 && norm(M-M','fro')<1e-10);
  [C,~]=auv_coriolis_matrices(y(7:12),y(7:12),rigid,zeros(6));
  [nd,zd,~,s]=auv_cabin_coupled_solve(y,P,M,-C*y(7:12),zeros(3,1),0);
  residual=max(residual,s.acceleration_residual);
  if s.mass_kg>1e-5
   dir=zeros(18,1);dir(7:12)=nd;dir(15:16)=zd;
   eps0=1e-6;numeric=(energy(y+eps0*dir)-energy(y-eps0*dir))/(2*eps0);
   expected=-s.dissipation_W;
   energy_error=max(energy_error,abs(numeric-expected)/max(1,abs(expected)));
  end
 end
end
assert(mass_error<1e-10 && residual<1e-9 && energy_error<1e-6,...
 'V14:CabinConservation','mass %.12g equation %.12g energy %.12g',mass_error,residual,energy_error);
% Longitudinal shift genuinely moves the SAME water mass and its gravity arm.
y=x;y(13)=.5*P.flood.capacity_m3;y(14)=y(13);w0=auv_flood_mass_properties(y,P,[],[],c);
y(15)=.2;w1=auv_flood_mass_properties(y,P,[],[],c);s=auv_cabin_longitudinal(y,P);
assert(abs(w1.center_b(1)-w0.center_b(1)-s.mass_fraction*s.displacement_m)<1e-12);
assert(w0.mass_kg==w1.mass_kg && w0.surface_level_b==w1.surface_level_b);
% Disabling the slosh coordinate keeps the SAME static mass reference.
y(15:16)=0;on=auv_flood_mass_properties(y,P,[],[],c);
Q=P;Q.flood.internal.slosh_enable=false;off=auv_flood_mass_properties(y,Q,[],[],c);
assert(norm(on.M-off.M,'fro')<1e-10 && norm(on.center_b-off.center_b)<1e-12);
% Pump start/stop with fixed pose/water level: continuous, monotone, converged.
y=x;y(13)=.5*P.flood.capacity_m3;y(14)=y(13);y(3)=-3;
q=zeros(2,1);dt=.005;peak=zeros(2,1);
for k=1:700
 request=double(k<=300)*ones(2,1);q=flow_step(q,dt,request);peak=max(peak,q);
 if k==1,first=q;end
 if k==300,steady=q;end
 if k==301,coast=q;end
 assert(all(q>=0 & q<=P.flood.pumps.rated_flow_m3_s*(1+1e-9)));
end
assert(all(first>0 & first<.05*P.flood.pumps.rated_flow_m3_s));
assert(all(steady>.99*P.flood.pumps.rated_flow_m3_s) && all(coast>0 & coast<steady));
assert(all(q<.05*P.flood.pumps.rated_flow_m3_s));
qa=zeros(2,1);qb=qa;
for k=1:200,qa=flow_step(qa,.005,ones(2,1));end
for k=1:400,qb=flow_step(qb,.0025,ones(2,1));end
assert(norm(qa-qb,Inf)<1e-10);
y=x;y(3)=-3;c.pump_front=1;c.pump_rear=1;
f=auv_flood_system(y,c,P,0);assert(all(f.pump_flows_m3_s==0) && all(f.pump_flow_rates_m3_s2>0));
y(17:18)=P.flood.pumps.rated_flow_m3_s;
f=auv_flood_system(y,c,P,0);assert(abs(f.volume_rate_m3_s+sum(f.pump_flows_m3_s)-f.top_flow_m3_s)<1e-14);
for j=1:2
 area=pi*(P.flood.pumps.outlet_diameters_m(j)/2)^2;
 expected=-P.env.rho*f.pump_flows_m3_s(j)^2/area*P.flood.pumps.outlet_directions_b(:,j);
 assert(norm(f.pump_wrenches_b(1:3,j)-expected)<1e-10);
end
y(13)=0;y(14)=P.flood.capacity_m3;f=auv_flood_system(y,c,P,0);
assert(all(f.pump_flows_m3_s==0) && all(f.pump_flow_rates_m3_s2<0));
% Integrate water/air and both actual pump flows using identical RK4 stages.
% The diagnostic flow integral must match water removed, including startup.
F=P;F.evaluation=struct();z=x;z(3)=-3;integral=zeros(2,1);h=.005;
for k=1:200
 [a,fa]=drain(z,(k-1)*h);[b,fb]=drain(z+h*a/2,(k-.5)*h);
 [cc,fc]=drain(z+h*b/2,(k-.5)*h);[dd,fd]=drain(z+h*cc,k*h);
 z=z+h*(a+2*b+2*cc+dd)/6;integral=integral+h*(fa+2*fb+2*fc+fd)/6;
end
volume_balance_error=abs(z(13)-x(13)-integral(1)+integral(2));
assert(volume_balance_error<1e-12 && z(13)<x(13) && all(z(17:18)>0));
% Compare the full compiled derivative, including 4 physical tail states.
native_error=NaN;
if auv_compiled_kernels_ready('auv_rhs_numeric_v14_mex')
 native_error=0;
 for variant=1:4
  internal=variant~=1;Q=P;Q.flood.internal.enable=internal;
  Q.flood.internal.slosh_enable=variant~=3;Q.flood.internal.flow_enable=variant~=4;
  Q=auv_parameters(Q);[Q,execution]=auv_prepare_step_parameters(Q);
  assert(~isempty(execution.rhs_parameters),'V14:CabinNative','Compiled path was not selected.');
  for k=1:24
   y=auv_flood_initialize(zeros(12,1),Q);y(3)=-.2+rand*.8;y(4:6)=randn(3,1)*.1;y(7:12)=randn(6,1)*.3;
   fill=[0 .5 1];y(13)=fill(mod(k,3)+1)*Q.flood.capacity_m3;y(14)=Q.flood.capacity_m3-y(13);
   if internal,y(15:16)=randn(2,1)*.1;y(17:18)=rand(2,1).*Q.flood.pumps.rated_flow_m3_s;end
   c.fold_front_deg=50;c.fold_rear_deg=50;c.pump_front=.8;c.pump_rear=.6;
   [matlab,~]=auv_dynamics_rhs(y,c,Q,.37);
   fast=Q;fast.execution=execution;native=auv_dynamics_rhs(y,c,fast,.37);
   native_error=max(native_error,norm(native-matlab,Inf));
  end
 end
 assert(native_error<1e-7);
end
report=struct('passed',true,'mass_error_kg',mass_error,'equation_residual',residual,...
 'energy_relative_error',energy_error,'minimum_coupled_inertia_eigenvalue',min_eigenvalue,...
 'pump_first_sample_L_min',60000*first,'pump_steady_L_min',60000*steady,...
 'pump_stop_first_sample_L_min',60000*coast,'native_max_abs_error',native_error,...
 'volume_balance_error_m3',volume_balance_error);
disp(report);
 function E=energy(z)
  water=auv_flood_mass_properties(z,P,[],[],c);[A,~]=auv_rigid_body_matrix(auv_geometry(c,P),P,water);
  mode=auv_cabin_longitudinal(z,P);nu=z(7:12);v=z(16);
  E=.5*nu'*A*nu+mode.mass_kg*v*mode.coupling_axis'*nu+.5*mode.mass_kg*v*v+mode.potential_energy_J;
 end
 function qnext=flow_step(qold,h,request)
  a=flow_rhs(qold,request);b=flow_rhs(qold+h*a/2,request);cc=flow_rhs(qold+h*b/2,request);d=flow_rhs(qold+h*cc,request);
  qnext=qold+h*(a+2*b+2*cc+d)/6;
 end
 function rate=flow_rhs(qvalue,request)
  yy=y;yy(17:18)=qvalue;
  rate=auv_pump_inertia(yy,P,request,true(2,1),ones(2,1),P.flood.atmosphere_pressure_Pa,[0;0;1],0,0);
 end
 function [rate,flux]=drain(yy,time)
  ff=auv_flood_system(yy,c,F,time);rate=zeros(18,1);
  rate(13:14)=[ff.volume_rate_m3_s;ff.air_content_rate_m3_s];rate(17:18)=ff.pump_flow_rates_m3_s2;
  flux=[ff.top_flow_m3_s;sum(ff.pump_flows_m3_s)];
 end
end
