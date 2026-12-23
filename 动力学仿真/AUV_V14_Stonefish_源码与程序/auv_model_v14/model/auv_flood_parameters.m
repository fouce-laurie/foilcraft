function P=auv_flood_parameters(P)
% 灌排水派生量和校验；所有可调初值只在auv_parameters.m设置。
f=P.flood;
validateattributes(f.enable,{'logical','numeric'},{'scalar','binary'});
validateattributes(f.preserve_dry_cg,{'logical','numeric'},{'scalar','binary'});
assert(any(strcmp(f.capacity_mode,{'neutral_initial','geometry'})),'V14:FloodParameters','未知舱容设置模式。');
validateattributes(f.geometry.center_b,{'numeric'},{'real','finite','numel',3});
d=f.geometry.dimensions_m(:);validateattributes(d(1:2),{'numeric'},{'real','finite','positive'});
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
f.full_displacement_m3=mesh.full_volume;
if strcmp(f.capacity_mode,'neutral_initial')
    f.capacity_m3=mesh.full_volume-P.mass.declared_total/P.env.rho;
    assert(f.capacity_m3>0,'V14:FloodCapacity','干艇质量已大于全浸没排水质量，无法反算正的满舱水量。');
    d(3)=f.capacity_m3/prod(d(1:2));
else
    validateattributes(d,{'numeric'},{'numel',3,'real','finite','positive'});f.capacity_m3=prod(d);
end
f.geometry.dimensions_m=d;f.geometry.center_b=f.geometry.center_b(:);
f.full_water_mass_kg=P.env.rho*f.capacity_m3;
validateattributes(f.initial_fill_fraction,{'numeric'},{'scalar','real','finite','>=',0,'<=',1});
f.initial_water_volume_m3=f.capacity_m3*f.initial_fill_fraction;
for k={'atmosphere_pressure_Pa','initial_air_pressure_Pa','air_relaxation_s','flow_guard_s','mass_rate_fd_s','volume_tolerance_m3','pressure_tolerance_Pa'}
    validateattributes(f.(k{1}),{'numeric'},{'scalar','real','finite','positive'});
end
assert(f.flow_guard_s>=4*P.model.maximum_rk4_step,'V14:FloodParameters','flow_guard_s至少为最大RK4子步的4倍。');
assert(f.air_relaxation_s>=4*P.model.maximum_rk4_step,'V14:FloodParameters','通气松弛时间至少为最大RK4子步的4倍。');
validateattributes(f.vent.diameter_m,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(f.vent.boundary_width_m,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(f.vent.discharge_coefficient,{'numeric'},{'scalar','real','finite','>',0,'<=',1});
validateattributes(f.vent.counterflow_scale,{'numeric'},{'scalar','real','finite','>=',0,'<=',1});
validateattributes(f.vent.outward_normal_b,{'numeric'},{'numel',3,'real','finite'});
assert(norm(f.vent.outward_normal_b)>0,'V14:FloodParameters','上口法向不能为零。');
f.vent.outward_normal_b=f.vent.outward_normal_b(:)/norm(f.vent.outward_normal_b);
for k={'rated_flow_m3_s','outlet_diameters_m','pickup_diameters_m','longitudinal_fraction'}
    name=k{1};validateattributes(f.pumps.(name),{'numeric'},{'numel',2,'real','finite'});f.pumps.(name)=f.pumps.(name)(:);
end
assert(all(f.pumps.rated_flow_m3_s>=0 & f.pumps.outlet_diameters_m>0 & f.pumps.pickup_diameters_m>0),...
    'V14:FloodParameters','泵流量非负，孔径为正。');
validateattributes(f.pumps.outlet_directions_b,{'numeric'},{'size',[3 2],'real','finite'});
for j=1:2
    assert(norm(f.pumps.outlet_directions_b(:,j))>0,'V14:FloodParameters','排口方向不能为零。');
    f.pumps.outlet_directions_b(:,j)=f.pumps.outlet_directions_b(:,j)/norm(f.pumps.outlet_directions_b(:,j));
end
validateattributes(f.positions_user_override,{'logical','numeric'},{'scalar','binary'});
validateattributes(f.pumps.pickup_clearance_m,{'numeric'},{'scalar','real','finite','nonnegative','<',d(3)});
if ~f.positions_user_override
    center=f.geometry.center_b;
    f.vent.position_b=P.geom.hull.center_b(:)+[0;0;-P.geom.hull.H/2];
    f.pumps.outlet_positions_b=center+[d(1)*f.pumps.longitudinal_fraction';zeros(1,2);d(3)/2*ones(1,2)];
    f.pumps.pickup_positions_b=f.pumps.outlet_positions_b-[0;0;f.pumps.pickup_clearance_m];
end
validateattributes(f.vent.position_b,{'numeric'},{'numel',3,'real','finite'});f.vent.position_b=f.vent.position_b(:);
validateattributes(f.pumps.pickup_positions_b,{'numeric'},{'size',[3 2],'real','finite'});
validateattributes(f.pumps.outlet_positions_b,{'numeric'},{'size',[3 2],'real','finite'});
P.flood=f;
end
