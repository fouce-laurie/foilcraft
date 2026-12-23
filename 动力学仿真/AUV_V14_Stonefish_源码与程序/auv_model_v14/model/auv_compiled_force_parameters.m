function K=auv_compiled_force_parameters(P)
% 编译内核的数值参数适配；所有物理值仍来自总参数脚本，不保存默认值。
K=struct('geom',struct('front',struct('wing',P.geom.front.wing),...
    'rear',struct('wing',P.geom.rear.wing)), 'main_wings',P.main_wings,...
    'env',struct('rho',P.env.rho),'buoy',struct('waterline_depth',P.buoy.waterline_depth),...
    'surface',struct('enable',P.surface.enable),'wave',P.wave);
% 固定数值ABI允许参数由空变为标量；H=0时仍跳过波浪计算。
if isempty(K.main_wings.reference_speed_m_s),K.main_wings.reference_speed_m_s=NaN;end
if isempty(K.wave.period_s),K.wave.period_s=NaN;end
if isempty(K.wave.wavelength_m),K.wave.wavelength_m=NaN;end
K.main_wings.enable=logical(K.main_wings.enable);
K.main_wings.integration.strip_enable=logical(K.main_wings.integration.strip_enable);
K.main_wings.near.calibrated=logical(K.main_wings.near.calibrated);
K.surface.enable=logical(K.surface.enable);
K.wave.direction_n=K.wave.direction_n(:);
K.wave.reference_position_n=K.wave.reference_position_n(:);
K.geom.front.arm=P.geom.front.arm;K.geom.rear.arm=P.geom.rear.arm;
K.transition=struct('strut_drag_enable',logical(P.transition.strut_drag_enable),...
    'stowed_shield_enable',logical(P.transition.stowed_shield_enable),...
    'strut_CD_axial',P.transition.strut_CD_axial,'strut_CD_normal_y',P.transition.strut_CD_normal_y,...
    'strut_CD_normal_z',P.transition.strut_CD_normal_z,'strut_area_scale',P.transition.strut_area_scale);
K.fold=struct('delta_min',P.fold.delta_min,'delta_max',P.fold.delta_max);
end
