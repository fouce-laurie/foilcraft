function P=auv_flood_parameters(P)
% 灌排水派生量和校验；所有可调初值只在auv_parameters.m设置。
f=P.flood;
t=f.two_phase;
validateattributes(t.enable,{'logical','numeric'},{'scalar','binary'});
validateattributes(t.gas_jet_enable,{'logical','numeric'},{'scalar','binary'});
validateattributes(t.initial_state,{'numeric'},{'real','finite','numel',4,'>=',0,'<=',1});t.initial_state=t.initial_state(:);
validateattributes(t.reprime_enable,{'logical','numeric'},{'numel',2,'binary'});t.reprime_enable=logical(t.reprime_enable(:));
for name={'background_air_fraction','lock_fraction','recovery_fraction','head_exponent','ingestion_time_s','purge_time_s','loss_time_s','reprime_time_s','gas_head_scale'}
 n=name{1};validateattributes(t.(n),{'numeric'},{'real','finite','numel',2,'nonnegative'});t.(n)=t.(n)(:);
end
assert(all(t.lock_fraction>t.recovery_fraction & t.lock_fraction<=1 & t.recovery_fraction>=0));
assert(all(t.background_air_fraction<1 & t.head_exponent>0));
times=[t.ingestion_time_s;t.purge_time_s;t.loss_time_s;t.reprime_time_s];
assert(min(times)>=4*P.model.maximum_rk4_step,'V14:PumpAirStep','泵吸气模型时间常数须不小于4个RK4子步。');
validateattributes(t.minimum_inertance_fraction,{'numeric'},{'scalar','real','finite','>',0,'<=',1});
validateattributes(t.slosh_surface_gain,{'numeric'},{'scalar','real','finite','nonnegative'});
if t.enable && f.enable,assert(f.internal.enable && f.internal.flow_enable,'V14:PumpAirFlow','两相泵模型需要舱水内部模型及动态流量。');end
f.two_phase=t;
a=f.internal;
for name={'enable','slosh_enable','flow_enable','reference_center_user_override'}
 validateattributes(a.(name{1}),{'logical','numeric'},{'scalar','binary'});
end
validateattributes(a.initial_state,{'numeric'},{'real','finite','numel',4});a.initial_state=a.initial_state(:);
assert(all(a.initial_state(3:4)>=0),'V14:CabinInitial','初始实际泵流量不能为负。');
for name={'damping_ratio','minimum_frequency_rad_s','stop_frequency_rad_s','inactive_return_rad_s','dry_flow_decay_s'}
 validateattributes(a.(name{1}),{'numeric'},{'scalar','real','finite','positive'});
end
validateattributes(a.maximum_mass_fraction,{'numeric'},{'scalar','real','finite','>',0,'<',1});
validateattributes(a.fill_blend_fraction,{'numeric'},{'scalar','real','finite','>',0,'<=',.5});
validateattributes(a.travel_fraction,{'numeric'},{'scalar','real','finite','>',0,'<',.5});
validateattributes(a.pump_linear_loss_fraction,{'numeric'},{'scalar','real','finite','>',0,'<=',1});
for name={'pump_head_m','pump_response_s'}
 validateattributes(a.(name{1}),{'numeric'},{'real','finite','positive','numel',2});a.(name{1})=a.(name{1})(:);
end
assert(min([a.pump_response_s;a.dry_flow_decay_s])>=4*P.model.maximum_rk4_step,...
 'V14:CabinTimeStep','流量响应时间至少为最大RK4子步的4倍。');
f.internal=a;
if a.enable,f.preserve_dry_cg=false;end
if f.enable && a.enable
 assert(isempty(P.dynamics.mass_matrix) && isequal(P.dynamics.matrix_model,@auv_6dof_matrices),...
  'V14:CabinInertia','舱水纵向/流量动态需使用标准六自由度质量矩阵入口。');
end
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
if ~a.reference_center_user_override
 nominal=auv_geometry(auv_command(),P);[~,dry]=auv_rigid_body_matrix(nominal,P);
 a.reference_center_b=dry.center_of_gravity_b;
end
validateattributes(a.reference_center_b,{'numeric'},{'real','finite','numel',3});
a.reference_center_b=a.reference_center_b(:);f.internal=a;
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
validateattributes(f.vent.hull_top_enable,{'logical','numeric'},{'scalar','binary'});
f.vent.hull_top_enable=logical(f.vent.hull_top_enable);
validateattributes(f.vent.riser_enable,{'logical','numeric'},{'scalar','binary'});
f.vent.riser_enable=logical(f.vent.riser_enable);
validateattributes(f.vent.riser_height_m,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(f.vent.base_position_b,{'numeric'},{'numel',3,'real','finite'});
validateattributes(f.vent.applied_riser_height_m,{'numeric'},{'scalar','real','finite','nonnegative'});
validateattributes(f.pumps.pickup_clearance_m,{'numeric'},{'scalar','real','finite','nonnegative','<',d(3)});
if ~f.positions_user_override
    center=f.geometry.center_b;
    f.vent.position_b=center+[0;0;-d(3)/2];
    if f.vent.hull_top_enable
        % Equivalent cabin height follows capacity, not the outer hull skin.
        % Locate the external opening on the actual mesh at this same X/Y.
        f.vent.position_b(3)=hull_top_at(mesh,center(1:2));
    end
    f.pumps.outlet_positions_b=center+[d(1)*f.pumps.longitudinal_fraction';zeros(1,2);d(3)/2*ones(1,2)];
    f.pumps.pickup_positions_b=f.pumps.outlet_positions_b-[0;0;f.pumps.pickup_clearance_m];
end
validateattributes(f.vent.position_b,{'numeric'},{'numel',3,'real','finite'});f.vent.position_b=f.vent.position_b(:);
if f.positions_user_override
 previous=f.vent.base_position_b(:)-[0;0;f.vent.applied_riser_height_m];
 if isequal(f.vent.position_b,previous)
  f.vent.position_b=f.vent.base_position_b(:);
 end % Otherwise position_b is an explicitly edited, new manual base.
end
f.vent.base_position_b=f.vent.position_b;
f.vent.applied_riser_height_m=double(f.vent.riser_enable)*f.vent.riser_height_m;
f.vent.position_b=f.vent.base_position_b-[0;0;f.vent.applied_riser_height_m];
validateattributes(f.pumps.pickup_positions_b,{'numeric'},{'size',[3 2],'real','finite'});
validateattributes(f.pumps.outlet_positions_b,{'numeric'},{'size',[3 2],'real','finite'});
P.flood=f;
end

function height=hull_top_at(mesh,xy)
% Vertical line / triangle intersections; no nearest vertex or global Z guess.
a=mesh.a;b=mesh.b;c=mesh.c;
v=b-a;w=c-a;dx=xy(1)-a(:,1);dy=xy(2)-a(:,2);
determinant=v(:,1).*w(:,2)-v(:,2).*w(:,1);
valid=abs(determinant)>1e-14;
s=zeros(size(dx));t=s;
s(valid)=(dx(valid).*w(valid,2)-dy(valid).*w(valid,1))./determinant(valid);
t(valid)=(v(valid,1).*dy(valid)-v(valid,2).*dx(valid))./determinant(valid);
inside=valid & s>=-1e-9 & t>=-1e-9 & s+t<=1+1e-9;
assert(any(inside),'V15:VentHullIntersection',...
    '自动顶部口的X/Y不在艇壳投影内，请使用positions_user_override指定实际口位。');
z=a(:,3)+s.*v(:,3)+t.*w(:,3);height=min(z(inside));
end
