function P=auv_prune_legacy_parameters(P)
% 迁移旧会话/完整参数结构：仅删除确认停用的字段，不接受其他未知字段。
% 已移除参数的原值和原因见output/parameter_cleanup_v14/removed_parameters.csv。
if ~isstruct(P) || ~isscalar(P),return;end
P=remove_fields(P,{}, {'glide','mode','pending'});
P=remove_fields(P,{'geom','hull'},{'stern_b'});
P=remove_fields(P,{'geom','front','wing'},{'overall_span'});
P=remove_fields(P,{'geom','rear','wing'},{'overall_span'});
P=remove_fields(P,{'geom'},{'rod_spacing','x_af0','x_ar0','mechanism_z0'});
P=remove_fields(P,{'mass'},{'raw_component_total','mass_closure_note','hull_cg_note'});
P=remove_fields(P,{'added_mass'},{'source'});
P=remove_fields(P,{'transition'},{'fold_rate_reset'});
P=remove_fields(P,{'rudder'},{'cad_fin_area'});
% The old tip extension placed the attached red rudder outside its rod.
% Restored sessions adopt the corrected mount_fraction/mount_offset_local.
P=remove_fields(P,{'glide_tail'},{'offset_rear_tip_local'});
P=remove_fields(P,{'hydro'},{'front','rear','hull_damping_source','directional_calibrated'});
P=remove_fields(P,{'hydro','foil'},{'mac_chord'});
P=remove_fields(P,{'unified'},{'fold_transition_width','glide_speed_blend_width'});
P=remove_fields(P,{'retained_water'},{'calibrated'});
% 兼容此前撤回的快算/简化显示配置。
P=remove_fields(P,{'model'},{'integration_method','gui_integration_method','gui_display_mode',...
    'adaptive_max_step','adaptive_min_step','adaptive_relative_tolerance','adaptive_absolute_tolerances'});
end

function P=remove_fields(P,parents,names)
if ~isstruct(P) || ~isscalar(P),return;end
if isempty(parents)
    present=intersect(fieldnames(P),names);
    if ~isempty(present),P=rmfield(P,present);end
else
    name=parents{1};
    if isfield(P,name),P.(name)=remove_fields(P.(name),parents(2:end),names);end
end
end
