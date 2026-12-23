function report=test_vent_riser()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();assert(~P.flood.vent.riser_enable);shift=[0;0;-.8];
for manual=[false true]
 Q=P;Q.flood.positions_user_override=manual;
 if manual,Q.flood.vent.position_b=[-.4;.02;-.3];end
 Q=auv_parameters(Q);base=Q.flood.vent.position_b;pumps=Q.flood.pumps;
 for k=1:12
  Q.flood.vent.riser_enable=true;Q=auv_parameters(Q);
  assert(norm(Q.flood.vent.position_b-base-shift)<1e-12);
  for j=1:3,Q=auv_parameters(Q);assert(norm(Q.flood.vent.position_b-base-shift)<1e-12);end
  assert(isequal(Q.flood.pumps,pumps));
  Q.flood.vent.riser_enable=false;Q=auv_parameters(Q);assert(norm(Q.flood.vent.position_b-base)<1e-12);
 end
end
Q=P;Q.flood.vent.riser_enable=true;Q=auv_parameters(Q);c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
x(3)=.6;x(13)=.8*P.flood.capacity_m3;x(14)=.2*P.flood.capacity_m3;
f0=auv_flood_system(x,c,P,0);f1=auv_flood_system(x,c,Q,0);
assert(abs(f1.vent_depth_m-f0.vent_depth_m+.8)<1e-12 && f0.vent_air_fraction==0 && f1.vent_air_fraction==1);
x(5)=deg2rad(30);f0=auv_flood_system(x,c,P,0);f1=auv_flood_system(x,c,Q,0);
assert(abs(f1.vent_depth_m-f0.vent_depth_m+.8*cos(x(5)))<1e-12);
% Once explicitly edited, a manual position is the new unraised base.
Q.flood.positions_user_override=true;Q.flood.vent.position_b=[-.5;.03;-.4];Q=auv_parameters(Q);
assert(norm(Q.flood.vent.position_b-[-.5;.03;-1.2])<1e-12);
report=struct('passed',true,'body_upward_shift_m',.8,'no_accumulation',true,...
 'manual_base_supported',true,'tilted_position_and_air_boundary',true);disp(report);
end
