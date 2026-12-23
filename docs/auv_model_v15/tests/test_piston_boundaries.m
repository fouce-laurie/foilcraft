function report=test_piston_boundaries()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.piston_front_m=P.piston.stroke_max_m;c.piston_rear_m=.5*P.piston.stroke_max_m;
assert(P.piston.cylinder_length_m==.6 && P.piston.stroke_max_m==.2);
assert(abs(P.piston.max_force_N-48.52/3)<1e-12);
x=auv_flood_initialize(zeros(12,1),P);x(3)=5;
[T,d]=auv_force_pistons(x,c,P,0);assert(d.front.enabled && norm(T)>0);
c.mode='underwater';assert(isequal(T,auv_force_pistons(x,c,P,0)));
assert(abs(d.front.upward_force_N-P.piston.max_force_N)<1e-12);
assert(abs(d.rear.upward_force_N-.5*P.piston.max_force_N)<1e-12);
over=c;over.piston_front_m=.6;[~,limited]=auv_force_pistons(x,auv_command(over),P,0);
assert(limited.front.stroke_m==P.piston.stroke_max_m && abs(limited.front.upward_force_N-P.piston.max_force_N)<1e-12);
x(3)=-5;[T,d]=auv_force_pistons(x,c,P,0);
assert(all(T==0) && ~d.front.enabled && d.front.stroke_m==P.piston.stroke_max_m);
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
z=[mesh.a(:,3);mesh.b(:,3);mesh.c(:,3)];x(3)=P.buoy.waterline_depth-(min(z)+max(z))/2;
[~,b]=auv_force_buoyancy(x,c,P,0);out=1-b.immersion;assert(out>0 && out<1);
Q=P;Q.piston.emerged_fraction_cutoff=out;assert(norm(auv_force_pistons(x,c,Q,0))==0);
Q.piston.emerged_fraction_cutoff=min(1,out+1e-6);assert(norm(auv_force_pistons(x,c,Q,0))>0);
x(3)=5;[T,d]=auv_force_pistons(x,c,P,0);assert(norm(T)>0 && d.front.stroke_m==P.piston.stroke_max_m);
report=struct('passed',true,'mode_independent',true,'threshold_inclusive',true,'stroke_preserved',true);disp(report);
end
