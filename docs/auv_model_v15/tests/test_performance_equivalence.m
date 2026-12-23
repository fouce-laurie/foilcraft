function report=test_performance_equivalence()
% 优化必须保持相同数值算法；切片表本身另与独立八顶点权重核对。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
addpath(fullfile(root,'tests','reference'));P=auv_parameters();rng(17);
errors=zeros(36,7);
for k=1:36
 c=auv_command();c.fold_front_deg=50*rand;c.fold_rear_deg=c.fold_front_deg;
 c.foil_incidence_deg=8*(rand(4,1)-.5);c.side_wing_rotation_deg=10*(rand(2,1)-.5);
 x=auv_flood_initialize(zeros(12,1),P);
 x(3)=mod(k,3)*3-3;x(4:6)=[.25;1;2].*(rand(3,1)-.5);
 x(7:12)=[.8;.03;.1;.04;.03;.05].*randn(6,1);
 x(13)=P.flood.capacity_m3*(.05+.9*rand);x(14)=P.flood.capacity_m3-x(13);
 if k<=4,x(4:5)=[0;10^(k-12)];end
 if k>=34,x(4:5)=[pi*(k-34)/2;0];end
 g=auv_geometry(c,P);[m,a,w]=auv_added_mass(x(1:6),g,P);
 [mr,ar,wr]=auv_added_mass_reference(x(1:6),g,P);
 [f,fd]=auv_force_side_wings(x,c,P,0);[fr,fdr]=auv_force_side_wings_reference(x,c,P,0);
 water=auv_flood_mass_properties(x,P,[],[],c);ref=auv_flood_mass_properties_reference(x,P,[],[],c);
 errors(k,:)=[norm(m-mr,'fro'),norm(a(:)-ar(:),Inf),norm(w-wr,Inf),norm(f-fr,Inf),...
  norm(water.M-ref.M,'fro'),abs(water.surface_level_b-ref.surface_level_b),...
  max(abs([fd.port.lift_N-fdr.port.lift_N,fd.starboard.lift_N-fdr.starboard.lift_N]))];
end
disp(max(errors,[],1));assert(all(max(errors,[],1)<[1e-8,1e-8,1e-12,1e-7,1e-7,1e-9,1e-7]));
T=auv_load_buoyancy_lookup(P.buoy.lookup_path);Q=P;Q.geom.lateral_symmetry_enable=false;
max_interpolation_error=0;
for k=1:15
 i=10+k;j=24+k;hidx=3+mod(k,10);w=[.13,.37,.61];expectedV=0;expectedM=zeros(3,1);
 for di=0:1,for dj=0:1,for dh=0:1
  weight=prod(w.*[di,dj,dh]+(1-w).*(1-[di,dj,dh]));
  expectedV=expectedV+weight*T.volume_grid(i+di,j+dj,hidx+dh);
  expectedM=expectedM+weight*squeeze(T.moment_body_grid(i+di,j+dj,hidx+dh,:));
 end,end,end
 pitch=T.pitch_axis(i)+w(1)*diff(T.pitch_axis(i:i+1));roll=T.roll_axis(j)+w(2)*diff(T.roll_axis(j:j+1));
 h=T.height_axis(hidx)+w(3)*diff(T.height_axis(hidx:hidx+1));
 eta=[0;0;h-T.contact_function(pitch,roll);deg2rad(roll);deg2rad(pitch);0];
 [v,b,~,meta]=auv_lookup_buoyancy(eta,Q);
 max_interpolation_error=max(max_interpolation_error,max(abs([v-expectedV;v*b-expectedM])));
 assert(meta.mesh_blend_weight==0);
end
assert(max_interpolation_error<1e-12);
% 表外实际角度回退；不随surface受力开关强制满浸；满浸与完全离水端点。
for depth=[-5,0,5]
 eta=zeros(6,1);eta(3)=depth;eta(5)=deg2rad(35);
 [v,b,~,meta]=auv_lookup_buoyancy(eta,P);[vr,br]=auv_mesh_buoyancy(eta,P);
 assert(abs(v-vr)<1e-12 && (v==0 || norm(b-br,Inf)<1e-12) && meta.mesh_blend_weight==1);
end
Q=P;Q.surface.enable=false;eta=zeros(6,1);eta(3)=-5;
[v,~,wet]=auv_lookup_buoyancy(eta,Q);assert(v==0 && wet==0);
eta(3)=5;[v,b,wet]=auv_lookup_buoyancy(eta,P);mesh=auv_load_displacement_mesh(P.buoy.mesh_path,1,P.buoy.body_origin_mesh);
assert(abs(v-mesh.full_volume)<1e-12 && wet==1);
assert(norm(b-mesh.full_center_b.*[1;0;1])<1e-12);
% 参考STL扫描与本副本精确裁剪内核。
Q=P;Q.model.exact_acceleration_enable=false;eta=[0;0;.01;.07;-.13;0];
[v,b]=auv_mesh_buoyancy(eta,P);[vr,br]=auv_mesh_buoyancy(eta,Q);
assert(abs(v-vr)<1e-10 && norm(b-br,Inf)<1e-9);
report=struct('passed',true,'maximum_component_errors',max(errors,[],1),...
 'maximum_lookup_weight_error',max_interpolation_error,'lookup_axes',...
 {{T.pitch_axis([1,end]),T.roll_axis([1,end]),T.height_axis([1,end])}});
out=fullfile(root,'output','performance');save(fullfile(out,'equivalence.mat'),'report');disp(report);
end
