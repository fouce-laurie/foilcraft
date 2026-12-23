function [V,cb,immersion,meta]=auv_lookup_buoyancy(eta,P)
% File-format adapter for the published V15 MATLAB v7.3 lookup.
data=v15_native_mex(P.buoy.lookup_path,eta(1:6),P.buoy.waterline_depth,...
 P.buoy.lookup_boundary_blend_deg,logical(P.geom.lateral_symmetry_enable));
persistent validated
key={P.buoy.lookup_path,P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh};
if ~isequal(key,validated)
 mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
 assert(abs(data(7)-mesh.full_volume)<1e-10 && norm(data(8:10)-mesh.full_center_b,Inf)<1e-10 && ...
  norm(data(11:13)-P.buoy.body_origin_mesh(:),Inf)<1e-12 && abs(data(14)-P.buoy.mesh_length_scale)<1e-12,...
  'V15:LookupGeometry','V15 buoyancy table and displacement mesh geometry disagree.');
 validated=key;
end
V=data(1);cb=data(2:4);immersion=data(5);
if V<=1e-12,cb=nan(3,1);end
meta=struct('source','v15_full_attitude','inside_table_angles',true,...
 'mesh_blend_weight',0,'submergence_height_m',data(6));
end
