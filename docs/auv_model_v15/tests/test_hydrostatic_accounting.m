function report=test_hydrostatic_accounting()
% 独立对照原“几何浮力+含水总重力”，核验重新分项不改变完整六维静水载荷。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.fold_front_deg=28;c.fold_rear_deg=28;
x=auv_flood_initialize(zeros(12,1),P);cases=0;
for depth=[-5,0,5]
 for roll=[0,.2]
  for fill=[0,.4,1]
   x(3:5)=[depth;roll;-.15];x(13)=fill*P.flood.capacity_m3;
   x(14)=P.flood.capacity_m3-x(13);
   [B,b]=auv_force_buoyancy(x,c,P,0);[G,g]=auv_force_gravity(x,c,P,0);
   a=auv_force_context(x,c,P);w=auv_flood_mass_properties(x,P,[],[],c);
   [~,allmass]=auv_rigid_body_matrix(a.geometry,P,w);
   oldF=a.normal*allmass.mass_total*P.env.g;
   old=b.geometric_wrench_b+[oldF;cross(allmass.center_of_gravity_b,oldF)];
   assert(norm(B+G-old)<1e-8,'浮力/重力重分项改变了六维总载荷。');
   assert(abs(g.mass_kg-P.mass.declared_total)<1e-9);
   assert(abs(b.effective_buoyancy_N-b.geometric_buoyancy_N+w.mass_kg*P.env.g)<1e-9);
   if depth==-5 && fill>0,assert(b.upward_force_N<0 && ~b.center_valid);end
   c.mode='underwater';[B2,~]=auv_force_buoyancy(x,c,P,0);[G2,~]=auv_force_gravity(x,c,P,0);
   assert(isequal(B,B2) && isequal(G,G2));c.mode='surface';
   cases=cases+1;
  end
 end
end
[~,d]=auv_force_moment(x,c,P,0);
assert(isfield(d.buoyancy,'effective_base_buoyancy_N'));
report=struct('passed',true,'cases',cases,'six_dof_equivalence',true,'negative_effective_buoyancy',true);disp(report);
end
