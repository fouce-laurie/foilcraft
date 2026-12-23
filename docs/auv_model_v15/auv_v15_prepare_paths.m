function root=auv_v15_prepare_paths()
root=fileparts(mfilename('fullpath'));project=fileparts(root);
entries=strsplit(path,pathsep);versions=dir(fullfile(project,'auv_model_v*'));
for j=1:numel(versions)
    if ~versions(j).isdir,continue;end
    other=fullfile(project,versions(j).name);
    if strcmpi(other,root),continue;end
    for k=1:numel(entries)
        if strcmpi(entries{k},other) || startsWith(lower(entries{k}),lower([other filesep]))
            rmpath(entries{k});
        end
    end
end
% Current-directory precedence also needs to be isolated from old versions.
cwd=pwd;
for j=1:numel(versions)
    other=fullfile(project,versions(j).name);
    if ~strcmpi(other,root) && (strcmpi(cwd,other) || startsWith(lower(cwd),lower([other filesep])))
        cd(root);break;
    end
end
addpath(root,'-begin');addpath(fullfile(root,'model'),'-begin');addpath(fullfile(root,'gui'),'-begin');
force_dir=fullfile(root,'model','forces');addpath(force_dir,'-begin');
addpath(fullfile(root,'accelerators'),'-begin');
diagnostics_dir=fullfile(root,'accelerators','diagnostics_rt_v15');if exist(diagnostics_dir,'dir'),addpath(diagnostics_dir,'-begin');end
lookup_dir=fullfile(root,'accelerators','lookup_rt_v15');if exist(lookup_dir,'dir'),addpath(lookup_dir,'-begin');end
rhs_dir=fullfile(root,'accelerators','heave_rhs_v14');if exist(rhs_dir,'dir'),addpath(rhs_dir,'-begin');end
fixed_dir=fullfile(root,'accelerators','fixed_installation_v14');if exist(fixed_dir,'dir'),addpath(fixed_dir,'-begin');end
disturbance_dir=fullfile(root,'accelerators','vertical_disturbance_v14');if exist(disturbance_dir,'dir'),addpath(disturbance_dir,'-begin');end
cabin_dir=fullfile(root,'accelerators','cabin_momentum_v14');if exist(cabin_dir,'dir'),addpath(cabin_dir,'-begin');end
pump_air_dir=fullfile(root,'accelerators','pump_air_v14');if exist(pump_air_dir,'dir'),addpath(pump_air_dir,'-begin');end
propeller_dir=fullfile(root,'accelerators','propeller_inflow_v14');if exist(propeller_dir,'dir'),addpath(propeller_dir,'-begin');end
lmodel_dir=fullfile(root,'accelerators','propeller_lmodel_v15');if exist(lmodel_dir,'dir'),addpath(lmodel_dir,'-begin');end
vent_dir=fullfile(root,'accelerators','vent_hull_top_v15');if exist(vent_dir,'dir'),addpath(vent_dir,'-begin');end
bounded_dir=fullfile(root,'accelerators','bounded_slosh_vent80_v15');if exist(bounded_dir,'dir'),addpath(bounded_dir,'-begin');end
% 重新启动时清除各独立受力函数缓存，以加载刚修改的实现。
force_files=dir(fullfile(force_dir,'auv_force_*.m'));
for j=1:numel(force_files)
    [~,force_name]=fileparts(force_files(j).name);clear(force_name);
end
clear auv_parameters auv_prune_legacy_parameters auv_dynamics_rhs auv_force_moment
clear auv_integrate_rk4 auv_geometry auv_command auv_step
clear auv_prepare_step_parameters auv_force_context
clear auv_rhs_numeric_v14_mex auv_rhs_kernel_compatible auv_rhs_numeric_parameters
clear auv_main_diagnostics_v14_mex auv_main_wing_diagnostics
clear auv_gui_renderer
clear auv_dynamics_parameters auv_6dof_matrices auv_rigid_body_matrix
clear auv_added_mass auv_added_mass_rate auv_coriolis_matrices auv_fold_motion
clear auv_wave_environment auv_propeller_submergence
clear auv_propeller_empirical
clear auv_propeller_lmodel_coefficients
clear auv_main_wing_quadrature
clear auv_compiled_kernels_ready auv_main_wings_v14_mex auv_struts_v14_mex
clear auv_geometry_numeric_parameters auv_flood_geometry auv_geometry_v14_mex auv_flood_geometry_v14_mex
clear auv_load_buoyancy_lookup auv_lookup_buoyancy auv_mesh_buoyancy auv_exact_clip_mex
clear auv_lookup_cubic_height auv_lookup_cubic_v14_mex
clear auv_load_displacement_mesh auv_flood_parameters auv_flood_initialize auv_flood_mass_properties auv_flood_system
clear auv_retained_water_parameters auv_retained_water_initialize
clear auv_cabin_longitudinal auv_cabin_mass_matrix auv_cabin_coupled_solve auv_cabin_matrix_rate auv_pump_inertia
rehash;
assert(strcmpi(which('auv_step'),fullfile(root,'model','auv_step.m')),...
    'V15:Path','V15模型路径冲突。');
end
