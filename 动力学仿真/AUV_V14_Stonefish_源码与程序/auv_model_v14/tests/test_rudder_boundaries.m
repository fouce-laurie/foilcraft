function report=test_rudder_boundaries()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v14_prepare_paths();
P=auv_parameters();maximum=rad2deg(P.fold.delta_max);c=auv_command();c.rudder_deg=12;c.glide_rudder_deg=10;
c.fold_front_deg=maximum;c.fold_rear_deg=maximum;
x=auv_flood_initialize(zeros(12,1),P);x(3)=5;x(7)=.5;
[~,a]=auv_force_rudders(x,c,P,0);assert(norm(a.vertical.wrench_b)>0 && ~a.glide_allowed);
c.glide_deploy=1;[~,b]=auv_force_rudders(x,c,P,0);assert(isequal(a.vertical.wrench_b,b.vertical.wrench_b));
% 几何跨水面占位判据，不要求已静力平衡或速度超过2m/s。
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
z=[mesh.a(:,3);mesh.b(:,3);mesh.c(:,3)];x(3)=-(min(z)+max(z))/2;
c.glide_deploy=0;[T,b]=auv_force_rudders(x,c,P,0);assert(b.glide_allowed && b.glide.delta_rad~=0);
c.glide_deploy=1;[TT,bb]=auv_force_rudders(x,c,P,0);assert(isequal(T,TT) && isequal(b,bb));
c.fold_front_deg=20;c.fold_rear_deg=20;[~,b]=auv_force_rudders(x,c,P,0);assert(~b.glide_allowed && b.glide.delta_rad==0);
c.fold_front_deg=maximum;c.fold_rear_deg=maximum;
c.fold_front_deg=maximum-1;[~,b]=auv_force_rudders(x,c,P,0);assert(~b.glide_allowed && b.glide.delta_rad==0);
c.fold_front_deg=maximum;x(3)=-5;[T,b]=auv_force_rudders(x,c,P,0);assert(norm(T)==0 && b.vertical.immersion==0);
x(3)=5;x(7:12)=0;assert(norm(auv_force_rudders(x,c,P,0))==0);
report=struct('passed',true,'independent_rudders',true,'glide_geometry_gate',true,'no_old_speed_gate',true);disp(report);
end
