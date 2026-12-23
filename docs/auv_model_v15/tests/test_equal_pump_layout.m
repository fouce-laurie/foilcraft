function report=test_equal_pump_layout()
% Translate intake and outlet together; retain mass/buoyancy and real hydraulics.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();old=P;old.flood.pumps.longitudinal_fraction=[.3;-.3];old=auv_parameters(old);
assert(isequal(P.flood.pumps.outlet_diameters_m,[.025;.025]));
shift=repmat([.25;0;0],1,2);
assert(norm(P.flood.pumps.outlet_positions_b-old.flood.pumps.outlet_positions_b-shift,'fro')<1e-12);
assert(norm(P.flood.pumps.pickup_positions_b-old.flood.pumps.pickup_positions_b-shift,'fro')<1e-12);
assert(abs(diff(fliplr(P.flood.pumps.outlet_positions_b(1,:)))-1.5)<1e-12);
assert(isequal(P.mass,old.mass) && isequal(P.buoy,old.buoy));
assert(isequal(P.flood.internal.reference_center_b,old.flood.internal.reference_center_b));
again=auv_parameters(P);assert(isequal(again.flood.pumps,P.flood.pumps));
c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=10;
[~,new_dry]=auv_rigid_body_matrix(auv_geometry(c,P),P);
[~,old_dry]=auv_rigid_body_matrix(auv_geometry(c,old),old);
assert(isequal(new_dry,old_dry));
new_rate=auv_dynamics_rhs(x,c,P,0);old_rate=auv_dynamics_rhs(x,c,old,0);
assert_model_equivalent(new_rate,old_rate,1e-10,1e-10,'pumps_off_layout_invariant');
% With settled flow, the same upward forces gain exactly 2*F*0.25 pitching moment.
c.pump_front=1;c.pump_rear=1;y=x;y(17:18)=P.flood.pumps.rated_flow_m3_s;
f=auv_flood_system(y,c,P,0);g=auv_flood_system(y,c,old,0);
forces=sqrt(sum(f.pump_wrenches_b(1:3,:).^2,1));
assert(abs(diff(forces))<1e-12 && forces(1)>53 && forces(1)<54);
moment_gain=sum(f.pump_wrenches_b(5,:)-g.pump_wrenches_b(5,:));
assert(abs(moment_gain-.25*sum(forces))<1e-10);
% The deep start includes the actual pump spin-up and unconstrained 6-DOF motion.
trace=zeros(201,9);trace(1,:)=[0 0 0 10 1000*x(13) 0 0 0 0];
for k=1:200
 [x,d]=auv_step(x,c,.1,P,(k-1)*.1);P.transition=d.transition_next;f=d.flood;
 F=sqrt(sum(f.pump_wrenches_b(1:3,:).^2,1));
 trace(k+1,:)=[k*.1 rad2deg(x(5)) rad2deg(x(11)) x(3) 1000*x(13) F 60000*f.pump_flows_m3_s'];
 assert(all(f.pickup_wet_fraction==1) && f.vent_wet_fraction==1);
end
assert(max(abs(trace(:,6)-trace(:,7)))<1e-10);
assert(min(trace(11:end,2))>0 && trace(end,2)>1);
assert(max(abs(trace(:,5)-trace(1,5)))<1e-8);
report=struct('passed',true,'forward_shift_m',.25,'pump_spacing_m',1.5,...
 'outlet_positions_b',P.flood.pumps.outlet_positions_b,'pickup_positions_b',P.flood.pumps.pickup_positions_b,...
 'dry_cg_b',new_dry.center_of_gravity_b,'nominal_forces_N',forces,'pitch_moment_gain_Nm',moment_gain,...
 'min_pitch_after1s_deg',min(trace(11:end,2)),'final_pitch_deg',trace(end,2),...
 'max_force_difference_N',max(abs(trace(:,6)-trace(:,7))),'mass_and_buoyancy_unchanged',true);
out=fullfile(root,'output','equal_pump_layout');if ~exist(out,'dir'),mkdir(out);end
writematrix(trace,fullfile(out,'default_deep_trace.csv'));save(fullfile(out,'checks.mat'),'report');disp(report);
end
