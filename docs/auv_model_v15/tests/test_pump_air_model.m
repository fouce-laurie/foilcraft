function report=test_pump_air_model()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.pump_front=1;c.pump_rear=1;
x=auv_flood_initialize(zeros(12,1),P);assert(numel(x)==22 && isequal(x(19:22),[0;0;1;1]));
old=P;old.flood.two_phase.enable=false;old=auv_parameters(old);
assert(numel(auv_flood_initialize(x,old))==18);
back=auv_flood_initialize(x(1:18),P);assert(isequal(back,x));
x(3)=4;x(17:18)=.5*P.flood.pumps.rated_flow_m3_s;
[new_rate,new_d]=auv_dynamics_rhs(x,c,P,0);[old_rate,old_d]=auv_dynamics_rhs(x(1:18),c,old,0);
assert_model_equivalent(new_rate(1:18),old_rate,1e-9,1e-10,'pure_water_limit');
assert(norm(new_rate(19:22))==0 && norm(new_d.total_wrench_b-old_d.total_wrench_b)<1e-9);
% Independent reservoir boundary: front pickup dry for 1 s, rear always wet,
% then front rewetted. Integrate only hydraulic/exposure/priming states.
y=x;y(3)=-3;y(13)=.5*P.flood.capacity_m3;y(14)=P.flood.capacity_m3-y(13);
y(17:18)=P.flood.pumps.rated_flow_m3_s;dt=.005;
trace=zeros(2201,8);trace(1,:)=[0;y(17:22);0]';
for k=1:2200
 wet=ones(2,1);if k<=200,wet(1)=0;end
 y=memory_step(y,wet,P,dt);
 ph=auv_pump_two_phase(y,P,ones(2,1),true(2,1),wet,P.flood.atmosphere_pressure_Pa);
 water=y(17:18).*ph.water_fraction.*ph.liquid_delivery_factor;
 trace(k+1,:)=[k*dt;y(17:22);water(1)]';
 if k==200,dry=y;assert(dry(19)>.99 && dry(21)<.03 && dry(20)==0 && dry(22)==1);end
 if k==201,assert(water(1)==0,'Rewetting must not instantly restore the water jet.');end
end
assert(y(19)<.001 && y(21)>.93 && trace(end,8)>.8*P.flood.pumps.rated_flow_m3_s(1));
assert(abs(y(18)-P.flood.pumps.rated_flow_m3_s(2))<1e-12);
blocked=P;blocked.flood.two_phase.reprime_enable(1)=false;z=dry;
for k=1:400,z=memory_step(z,ones(2,1),blocked,dt);end
assert(z(19)==dry(19) && z(21)<=dry(21));
% Actual gas extraction, air budget, and common outlet velocity momentum.
G=P;G.flood.positions_user_override=true;G=auv_parameters(G);
w=auv_flood_mass_properties(y,G,[],[],c);
G.flood.pumps.pickup_positions_b(3,:)=w.surface_level_b-.1;
f=auv_flood_system(y,c,G,0);assert(all(f.pump_flows_m3_s==0) && all(f.pump_air_flows_m3_s>0));
assert(abs(f.air_content_rate_m3_s+f.volume_rate_m3_s+sum(f.pump_air_content_out_m3_s))<1e-12);
for j=1:2
 area=pi*(G.flood.pumps.outlet_diameters_m(j)/2)^2;
 force=-G.env.rho_air*f.pump_air_flows_m3_s(j)^2/area*G.flood.pumps.outlet_directions_b(:,j);
 assert(norm(force-f.pump_wrenches_b(1:3,j))<1e-10);
end
tiny=y;tiny(14)=1e-10;f=auv_flood_system(tiny,c,G,0);
assert(f.air_content_rate_m3_s>=-tiny(14)/G.flood.flow_guard_s-1e-12);
% Full coupled integration, native parity, zero/partial/full water and both
% independent pump memories, including the retained-state offset.
native_error=0;rng(1112);
for k=1:18
 q=x;q(13)=P.flood.capacity_m3*mod(k,3)/2;q(14)=P.flood.capacity_m3-q(13);
 q(4:6)=.15*randn(3,1);q(17:18)=rand(2,1).*P.flood.pumps.rated_flow_m3_s;
 q(19:22)=rand(4,1);q(3)=-.2+rand;
 [Q,e]=auv_prepare_step_parameters(P);assert(~isempty(e.rhs_parameters),'Compiled pump-air RHS not available.');
 [reference,~]=auv_dynamics_rhs(q,c,Q,.3);Q.execution=e;fast=auv_dynamics_rhs(q,c,Q,.3);
 native_error=max(native_error,norm(reference-fast,Inf));
 assert_model_equivalent(reference,fast,1e-7,1e-9,'pump_air_native');
end
[next,~]=auv_step(x,c,.02,P,0);assert(numel(next)==22 && all(isfinite(next)) && all(next(19:22)>=0 & next(19:22)<=1));
R=P;R.cabin_retained.enable=true;R.cabin_retained.state_count=1;R.cabin_retained.initial_state=.37;R.cabin_retained.model=@residual;R=auv_parameters(R);
q=x;q(13)=.5*R.flood.capacity_m3;q(14)=R.flood.capacity_m3-q(13);q=auv_flood_initialize(q,R);
assert(numel(q)==23 && q(23)==.37);[~,zd]=auv_cabin_retained_model(q,c,R,0);assert(zd==-.37);
out=fullfile(root,'output','pump_air_model');if ~exist(out,'dir'),mkdir(out);end
writematrix(trace,fullfile(out,'dry_rewet_trace.csv'));
report=struct('passed',true,'pure_water_equivalent',true,'gas_lock_and_delayed_reprime',true,...
 'independent_pumps',true,'reprime_can_be_disabled',true,'air_balance_and_gas_jet',true,...
 'retained_state_offset',true,'native_max_error',native_error,'final_priming',y(21));disp(report);
save(fullfile(out,'checks.mat'),'report');
 function yy=memory_step(yy,wet,B,h)
  a=rate(yy,wet,B);b=rate(yy+h*a/2,wet,B);cc=rate(yy+h*b/2,wet,B);d=rate(yy+h*cc,wet,B);
  yy=yy+h*(a+2*b+2*cc+d)/6;
  assert(all(yy(19:22)>=0 & yy(19:22)<=1));
 end
 function r=rate(yy,wet,B)
  ph=auv_pump_two_phase(yy,B,ones(2,1),true(2,1),wet,B.flood.atmosphere_pressure_Pa);
  qr=auv_pump_inertia(yy,B,ones(2,1),true(2,1),wet,B.flood.atmosphere_pressure_Pa,[0;0;1],0,0);
  r=zeros(22,1);r(17:22)=[qr;ph.state_rate];
 end
end
function [tau,zd]=residual(~,~,~,~,z,~),tau=zeros(6,1);zd=-z;end
