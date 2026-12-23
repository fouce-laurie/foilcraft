function e=auv_rhs_geometric_environment(state,P)
% RK4 stages need only geometric hydrostatics; water/pumps run in the kernel.
if P.buoy.lookup_enable
 [V,cb,immersion]=auv_lookup_buoyancy(state(1:6),P);
else
 [V,cb,immersion]=auv_mesh_buoyancy(state(1:6),P);
end
geometric=zeros(6,1);force=P.env.rho*P.env.g*V;
if force>1e-12
 p=state(4);t=state(5);normal=[-sin(t);cos(t)*sin(p);cos(t)*cos(p)];
 F=-force*normal;geometric=[F;cross(cb,F)];
end
e=[geometric;immersion];
end
