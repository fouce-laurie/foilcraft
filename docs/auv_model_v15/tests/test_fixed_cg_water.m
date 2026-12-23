function report=test_fixed_cg_water()
% 用户假设：任意水量/姿态下，进排水不移动当前构型干艇重心；重量与惯性必须一致。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters(struct('flood',struct('internal',struct('enable',false),'two_phase',struct('enable',false),'preserve_dry_cg',true)));assert(P.flood.preserve_dry_cg);c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=3;
cases=0;
for fold=[0 17 50]
 c.fold_front_deg=fold;c.fold_rear_deg=fold;g=auv_geometry(c,P);[~,dry]=auv_rigid_body_matrix(g,P);
 for pose=[0 0;.18 -.25]'
  x(4:5)=pose;
  for fill=[0 .25 .7 1]
   x(13)=fill*P.flood.capacity_m3;x(14)=P.flood.capacity_m3-x(13);
   w=auv_flood_mass_properties(x,P,[],[],c);[MRB,mass]=auv_rigid_body_matrix(g,P,w);
   assert(norm(mass.center_of_gravity_b-dry.center_of_gravity_b)<1e-12);
   assert(abs(mass.mass_total-dry.mass_total-w.mass_kg)<1e-10);
   assert(norm(MRB-MRB','fro')<1e-10 && min(eig(MRB))>0);
   if fill>0,assert(norm(w.center_b-dry.center_of_gravity_b)<1e-12);end
   Q=P;Q.flood.preserve_dry_cg=false;geometric=auv_flood_mass_properties(x,Q,[],[],c);
   assert(norm(w.inertia_C-geometric.inertia_C,'fro')<1e-10);
   assert(w.surface_level_b==geometric.surface_level_b && isequal(w.geometric_center_b,geometric.center_b));
   cc=c;cc.pump_front=1;cc.pump_rear=.6;
   a=auv_flood_system(x,cc,P,0);b=auv_flood_system(x,cc,Q,0);
   assert(isequal(a.pump_flows_m3_s,b.pump_flows_m3_s) && a.volume_rate_m3_s==b.volume_rate_m3_s);
   [~,buoy]=auv_force_buoyancy(x,c,P,0);n=w.normal_b;F=w.mass_kg*P.env.g*n;
   assert(norm(buoy.water_weight_wrench_b-[F;cross(dry.center_of_gravity_b,F)])<1e-9);
   cases=cases+1;
  end
 end
end
% 水下收起满舱、零姿态和输入：不应再存在旧暂定水重心带来的337.6N·m低头矩。
c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=3;
[~,d]=auv_dynamics_rhs(x,c,P,0);static=d.force_detail.terms.buoyancy.wrench_b+d.force_detail.terms.gravity.wrench_b;
assert(norm(static,Inf)<1e-8 && norm(d.body_acceleration,Inf)<1e-10);
Q=P;Q.flood.preserve_dry_cg=false;[~,old]=auv_dynamics_rhs(x,c,Q,0);
assert(abs(old.total_wrench_b(5)+337.573894)<1e-5);
% 收放导致当前构型干重心变化时，水的矩阵导数也跟随，不能遗漏。
c.fold_front_deg=25;c.fold_rear_deg=25;P.transition.fold_rate_f=.15;P.transition.fold_rate_r=.15;
f=auv_flood_system(x,c,P,0);dt=P.flood.mass_rate_fd_s;cp=c;cm=c;
cp.fold_front_deg=c.fold_front_deg+rad2deg(dt*.15);cp.fold_rear_deg=cp.fold_front_deg;
cm.fold_front_deg=c.fold_front_deg-rad2deg(dt*.15);cm.fold_rear_deg=cm.fold_front_deg;
wp=auv_flood_mass_properties(x,P,[],[],cp);wm=auv_flood_mass_properties(x,P,[],[],cm);
assert(norm(f.water_mass_configuration_rate-(wp.M-wm.M)/(2*dt),'fro')<1e-7);
assert(norm(f.water_mass_configuration_rate,'fro')>1e-6);
report=struct('passed',true,'cases',cases,'gravity_inertia_same_center',true,...
 'flow_geometry_preserved',true,'initial_hydrostatic_wrench',static,'initial_acceleration',d.body_acceleration);
disp(report);
end
