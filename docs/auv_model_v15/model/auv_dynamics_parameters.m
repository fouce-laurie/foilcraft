function P=auv_dynamics_parameters(P)
% 仅同步派生参数并校验；全部可设置参数及默认值集中在auv_parameters.m。
validateattributes(P.model.geometry_acceleration_enable,{'logical','numeric'},{'scalar','binary'});
validateattributes(P.model.flood_geometry_acceleration_enable,{'logical','numeric'},{'scalar','binary'});
names={'hull','front_arm','front_wing','rear_arm','rear_wing','prop'};
for j=1:numel(names),validateattributes(P.mass.(names{j}),{'numeric'},{'scalar','real','finite','nonnegative'});end
P.mass.declared_total=P.mass.hull+P.mass.front_arm+P.mass.front_wing+P.mass.rear_arm+P.mass.rear_wing+P.mass.prop+2*P.midwing.mass_each+P.fixed_prop.mass_kg;
assert(P.mass.declared_total>0,'V14:Mass','总质量必须为正。');
names={'inertia_body','inertia_front_wing','inertia_rear_wing'};parts={'hull','front_wing','rear_wing'};
for j=1:3
 n=names{j};part=parts{j};
 if ~P.mass.([n '_user_override'])
  ratio=P.mass.(part)/P.mass.([part '_reference_mass']);
  P.mass.(n)=ratio*P.mass.([n '_reference']);
  if P.mass.inertia_geometry_scaling_enable
   P.mass.(n)=auv_inertia_affine(P.mass.([n '_reference']),P.mass.inertia_geometry_scale(:,j),ratio);
  end
 end
end
validateattributes(P.mass.hull_cg_b,{'numeric'},{'numel',3,'real','finite'});P.mass.hull_cg_b=P.mass.hull_cg_b(:);
validateattributes(P.env.current_n,{'numeric'},{'numel',3,'real','finite'});P.env.current_n=P.env.current_n(:);
A=P.added_mass;
validateattributes(A.strip_count,{'numeric'},{'scalar','integer','>=',1,'<=',64});
validateattributes(A.component_scale,{'numeric'},{'numel',14,'real','finite','nonnegative'});
validateattributes(A.residual_fraction,{'numeric'},{'scalar','>=',0,'<=',1});
validateattributes(A.surface_smoothing,{'numeric'},{'scalar','positive','finite'});
validateattributes(A.fin_thickness,{'numeric'},{'scalar','positive','finite'});
validateattributes(P.transition.MA_dot_fd_step,{'numeric'},{'scalar','positive','finite'});
validateattributes(P.transition.MA_dot,{'numeric'},{'size',[6 6],'real','finite'});
validateattributes(P.transition.fold_rate_limit,{'numeric'},{'scalar','positive','finite'});
validateattributes([P.transition.fold_rate_f P.transition.fold_rate_r P.transition.fold_accel_f P.transition.fold_accel_r],{'numeric'},{'numel',4,'real','finite'});

% 由基础尺寸派生的面积保持同步；显式实测覆盖可通过标志锁定。
for side={'front','rear'}
 n=side{1};wing=P.geom.(n).wing;
 if ~wing.area_each_user_override,wing.area_each=.5*wing.span*wing.chord;end
 validateattributes(wing.area_each,{'numeric'},{'scalar','finite','real','nonnegative'});
 P.geom.(n).wing=wing;
end
if ~P.midwing.area_each_user_override,P.midwing.area_each=P.geom.midwing.span*P.geom.midwing.chord;end
if ~P.transition.motor_area_user_override,P.transition.motor_area=pi*(P.geom.prop.housing_diameter/2)^2;end
if ~P.air.reference_area_user_override,P.air.reference_area=P.geom.hull.W*P.geom.hull.H;end
validateattributes(P.midwing.area_each,{'numeric'},{'scalar','finite','real','nonnegative'});
validateattributes(P.env.rho_air,{'numeric'},{'scalar','finite','real','positive'});
validateattributes(P.surface.foil_strip_velocity_variation_limit,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(P.surface.foil_strip_enable,{'numeric','logical'},{'scalar','binary'});
validateattributes(P.surface.foil_quadrature_subdivisions,{'numeric'},{'scalar','integer','>=',1,'<=',12});
validateattributes(P.surface.foil_depth_coefficient,{'numeric'},{'scalar','finite','positive'});
validateattributes(P.surface.foil_wave_drag_scale,{'numeric'},{'scalar','finite','nonnegative'});
validateattributes(P.test.external_wrench_b,{'numeric'},{'numel',6,'real','finite'});
validateattributes(P.fixed_prop.offset_from_folding_b,{'numeric'},{'numel',3,'real','finite'});
P.fixed_prop.offset_from_folding_b=P.fixed_prop.offset_from_folding_b(:);
g0=auv_geometry(auv_command(),P);
P.fixed_prop.position_b=g0.r_fixed_prop;P.fixed_prop.mount_b=g0.fixed_prop_mount_b;
for part={'prop','fixed_prop'}
 a=P.(part{1});
 validateattributes(a.rpm_max,{'numeric'},{'scalar','real','finite','nonnegative'});
 validateattributes(a.axis_b,{'numeric'},{'numel',3,'real','finite'});
 assert(norm(a.axis_b)>0,'V14:PropAxis','推进器轴向不能为零。');
 validateattributes(a.direct_thrust_N,{'numeric'},{'scalar','real','finite'});
 assert(a.rpm_min<=a.rpm_max && a.T_min<=a.T_max,'V14:PropLimits','推进器上下限无效。');
end
validateattributes([P.geom.prop.diameter P.fixed_prop.diameter],{'numeric'},{'numel',2,'real','finite','positive'});
for field={'coefficient','depth_coefficient','exponent','full_depth_ratio'}
 validateattributes(P.prop_loss.(field{1}),{'numeric'},{'scalar','real','finite','positive'});
end
validateattributes(P.prop_loss.zero_depth_ratio,{'numeric'},{'scalar','real','finite'});
assert(P.prop_loss.zero_depth_ratio<P.prop_loss.full_depth_ratio,'V14:PropLoss','Minsaas浸深比上下界无效。');
validateattributes(P.prop_loss.torque_exponent,{'numeric'},{'scalar','real','finite','>',0,'<=',1});
% 主翼全部默认值在总参数脚本；此处只做形状规范和合法性校验。
m=P.main_wings;
validateattributes(m.polar.CL_break_deg,{'numeric'},{'row','numel',4,'real','finite','increasing'});
validateattributes(m.polar.CL_coeff,{'numeric'},{'size',[4 6],'real','finite'});
validateattributes(m.polar.CD_break_deg,{'numeric'},{'row','numel',7,'real','finite','increasing'});
validateattributes(m.polar.CD_coeff,{'numeric'},{'size',[7 5],'real','finite'});
fields={'enable','alpha_zero_rad','alpha_limit_rad','CL_limit','CD0','CD90',...
    'lift_slope_scale','oswald_efficiency','flap_chord_ratio','flap_span_ratio',...
    'flap_efficiency','quarter_chord_offset_c','CM0','CM_delta_per_rad','span_drag_coefficient'};
for j=1:numel(fields)
    k=fields{j};validateattributes(m.(k),{'numeric','logical'},{'real','finite','numel',4});m.(k)=m.(k)(:);
end
assert(all(m.enable==0 | m.enable==1),'V14:MainWingParameters','主翼enable只能取true/false。');
for k={'alpha_limit_rad','CL_limit','CD90','lift_slope_scale','oswald_efficiency'}
    assert(all(m.(k{1})>0),'V14:MainWingParameters','主翼%s必须为正。',k{1});
end
assert(all(m.CD0>=0 & m.span_drag_coefficient>=0),'V14:MainWingParameters','阻力参数不能为负。');
assert(all(m.oswald_efficiency<=1 & m.flap_chord_ratio>0 & m.flap_chord_ratio<1 & ...
    m.flap_span_ratio>0 & m.flap_span_ratio<=1 & m.flap_efficiency>0 & m.flap_efficiency<=1),...
    'V14:MainWingParameters','襟翼尺寸比/效率或展向效率超出范围。');
validateattributes(m.near_full_hc,{'numeric'},{'scalar','finite','positive'});
validateattributes(m.deep_full_hc,{'numeric'},{'scalar','finite','>',m.near_full_hc});
validateattributes(m.report_hc_range,{'numeric'},{'numel',2,'finite','positive','increasing'});
validateattributes(m.min_speed_m_s,{'numeric'},{'scalar','finite','positive'});
validateattributes(m.integration.velocity_variation_limit,{'numeric'},{'scalar','real','finite','positive'});
validateattributes(m.integration.strip_enable,{'numeric','logical'},{'scalar','binary'});
validateattributes(m.integration.chord_subdivisions,{'numeric'},{'scalar','integer','>=',1,'<=',32});
validateattributes(m.integration.span_subdivisions,{'numeric'},{'scalar','integer','>=',1,'<=',32});
assert(all(abs(m.quarter_chord_offset_c)<.5),'V14:MainWingReference',...
    '主翼受力参考点必须在弦内：abs(quarter_chord_offset_c)<0.5。');
if ~isempty(m.reference_speed_m_s),validateattributes(m.reference_speed_m_s,{'numeric'},{'scalar','finite','positive'});end
assert(any(strcmp(m.flap.input_mode,{'harmonic','quasi_static'})),...
    'V14:MainWingParameters','襟翼模式必须为harmonic或quasi_static。');
for k={'amplitude_deg','frequency_hz','phase_deg','limit_deg'}
    name=k{1};validateattributes(m.flap.(name),{'numeric'},{'real','finite','numel',4});m.flap.(name)=m.flap.(name)(:);
end
assert(all(m.flap.amplitude_deg>=0 & m.flap.frequency_hz>=0 & m.flap.limit_deg>0 & ...
    m.flap.amplitude_deg<=m.flap.limit_deg),'V14:MainWingParameters','襟翼幅值/频率/限位无效。');
assert(all(m.flap.amplitude_deg==0 | m.flap.frequency_hz>0),...
    'V14:MainWingParameters','非零正弦幅值需要正摆动频率。');
validateattributes(m.flap.time_origin_s,{'numeric'},{'scalar','real','finite'});
for k={'lift_scale','drag_scale','mean_CL_offset','mean_CD_offset','phase_Lf_rad','phase_Df_rad','phase_Lw_rad','phase_Dw_rad'}
    name=k{1};validateattributes(m.near.(name),{'numeric'},{'real','finite','numel',4});m.near.(name)=m.near.(name)(:);
end
assert(all(m.near.lift_scale>0 & m.near.drag_scale>0),'V14:MainWingParameters','近水面倍率必须为正。');
for k={'gain_Lf','gain_Df','gain_Lw','gain_Dw'}
    name=k{1};validateattributes(m.near.(name),{'numeric'},{'real','numel',4});
    assert(~any(isinf(m.near.(name))),'V14:MainWingParameters','响应增益只允许有限值或待定NaN。');
    m.near.(name)=m.near.(name)(:);
end
validateattributes(m.near.calibrated,{'logical','numeric'},{'scalar','binary'});
for side={'front','rear'}
    f=P.geom.(side{1}).wing;
    validateattributes([f.span f.chord f.thickness f.area_each],{'numeric'},{'real','finite','positive'});
end
P.main_wings=m;
P=auv_flood_parameters(P);
P=auv_retained_water_parameters(P);
end
function inertia=auv_inertia_affine(reference,scale,mass_ratio)
% Uniform affine transformation of a known reference mass distribution.
% scale=[chord/span/thickness] or body x/y/z scale, NOT a CAD substitute.
validateattributes(reference,{'numeric'},{'size',[3 3],'finite','real'});
validateattributes(scale,{'numeric'},{'numel',3,'finite','positive','real'});
validateattributes(mass_ratio,{'numeric'},{'scalar','finite','nonnegative','real'});
second=.5*trace(reference)*eye(3)-reference;
if min(eig((second+second')/2))<-1e-10
    error('V11:InertiaReference','参考惯量不满足质量二阶矩的非负性。');
end
S=diag(scale);second=mass_ratio*S*second*S';
inertia=trace(second)*eye(3)-second;inertia=(inertia+inertia')/2;
end
