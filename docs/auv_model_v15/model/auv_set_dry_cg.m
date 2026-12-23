function [P,info]=auv_set_dry_cg(P,command,target_b)
% Set the instantaneous dry-vehicle CG by moving only the hull mass centre.
% Coordinates are relative to the fixed body origin: x forward, y right, z down.
validateattributes(target_b,{'numeric'},{'real','finite','numel',3});
assert(P.mass.hull>0,'V14:HullCG','艇体质量须大于零才能调整整艇重心。');
if isfield(P,'execution'),P=rmfield(P,'execution');end
if isfield(P,'evaluation'),P=rmfield(P,'evaluation');end
g=auv_geometry(command,P);
[~,before]=auv_rigid_body_matrix(g,P);
gain=P.mass.hull/before.mass_total;
P.mass.hull_cg_b=P.mass.hull_cg_b+(target_b(:)-before.center_of_gravity_b)/gain;
% Preserve all water and local-inertia parameters; only the hull CG changes.
% No parameter reassembly is needed until the next normal step entry.
[~,info]=auv_rigid_body_matrix(g,P);
end
