//
// auv_rhs_numeric_compiled_internal_types.h
//
// Code generation for function 'auv_rhs_numeric_compiled'
//

#pragma once

// Include files
#include "auv_rhs_numeric_compiled_types.h"
#include "rtwtypes.h"
#include "coder_bounded_array.h"
#include "emlrt.h"

// Type Definitions
struct struct_T {
  real_T rho;
};

struct b_struct_T {
  real_T rho;
  real_T g;
};

struct c_struct_T {
  real_T rho;
  real_T g;
  real_T current_n[3];
  real_T rho_air;
};

struct d_struct_T {
  real_T L;
  real_T W;
  real_T H;
};

struct e_struct_T {
  real_T L;
  real_T W;
  real_T H;
  real_T center_b[3];
};

struct f_struct_T {
  real_T L;
  real_T W;
  real_T H;
  real_T zero_angle;
};

struct g_struct_T {
  real_T span;
  real_T chord;
  real_T area_each;
  boolean_T area_each_user_override;
  real_T thickness;
  real_T half_span;
  real_T offset_tip_b[3];
  real_T offset_tip_local[3];
  real_T reference_center_b[3];
  real_T cad_original_chord;
  boolean_T chord_follows_arm;
};

struct h_struct_T {
  real_T hinge_b[3];
  real_T secondary_hinge_b[3];
  f_struct_T arm;
  g_struct_T wing;
};

struct i_struct_T {
  real_T offset_rear_tip_b[3];
  real_T offset_rear_tip_local[3];
  real_T length;
  real_T housing_diameter;
  real_T diameter;
};

struct j_struct_T {
  real_T span;
  real_T chord;
  real_T thickness;
  real_T area_each;
  boolean_T area_each_user_override;
};

struct k_struct_T {
  e_struct_T hull;
  real_T main_wing_installation_deg[4];
  boolean_T lateral_symmetry_enable;
  h_struct_T front;
  h_struct_T rear;
  i_struct_T prop;
  j_struct_T midwing;
};

struct l_struct_T {
  boolean_T enable;
};

struct m_struct_T {
  boolean_T enable;
  real_T trim_deg[2];
  real_T min_deg[2];
  real_T max_deg[2];
};

struct n_struct_T {
  real_T mount_angle;
  real_T position_port_b[3];
  real_T position_starboard_b[3];
  real_T root_port_b[3];
  real_T fixed_incidence_port;
  real_T root_starboard_b[3];
  real_T fixed_incidence_starboard;
  m_struct_T rotation;
  real_T mass_each;
  real_T area_each;
  boolean_T area_each_user_override;
};

struct o_struct_T {
  boolean_T enable;
  real_T pitch_deg;
  real_T CL_max;
  real_T CD_min;
  real_T CD_max;
  real_T lift_offset_deg;
  real_T drag_offset_deg;
  boolean_T normalize_bollard_enable;
};

struct p_struct_T {
  boolean_T enable;
  real_T linear_loss;
  real_T quadratic_loss;
};

struct q_struct_T {
  real_T stroke_max_m;
  real_T cylinder_length_m;
  real_T cylinder_diameter_m;
  real_T max_force_N;
  real_T emerged_fraction_cutoff;
  real_T front_position_b[3];
  real_T rear_position_b[3];
};

struct r_struct_T {
  boolean_T enable;
  boolean_T use_common_table;
  boolean_T use_pressure_center_table;
  real_T incidence;
  real_T CL_alpha;
  real_T CD0;
  real_T K;
  real_T CL_max;
  real_T alpha_stall;
  real_T CM0;
  real_T Cy;
};

struct s_struct_T {
  real_T mac_le_offset;
};

struct t_struct_T {
  real_T coefficient;
  real_T depth_coefficient;
  real_T exponent;
  real_T zero_depth_ratio;
  real_T full_depth_ratio;
  real_T torque_exponent;
};

struct u_struct_T {
  boolean_T enable;
  real_T wet_lift_exponent;
  real_T wet_drag_exponent;
  real_T position_b[3];
  real_T area;
  real_T CL_alpha;
  real_T CD0;
  real_T CY_max;
  real_T induced_drag_factor;
  real_T delta_limit;
  real_T axis_b[3];
  real_T chord0_b[3];
  real_T chord;
  real_T span;
  real_T fold_tolerance_rad;
  real_T sync_tolerance_rad;
  real_T mount_fraction;
  real_T mount_offset_local[3];
};

struct v_struct_T {
  real_T delta_min;
  real_T delta_max;
};

struct w_struct_T {
  real_T delta_min;
  real_T delta_max;
  boolean_T synchronized;
};

struct x_struct_T {
  boolean_T enable;
  real_T CD;
  real_T reference_area;
  real_T position_b[3];
  boolean_T reference_area_user_override;
};

struct y_struct_T {
  boolean_T enable;
  real_T amplitude_N;
  real_T period_s;
  real_T phase_deg;
};

struct ab_struct_T {
  y_struct_T vertical_disturbance;
  real_T external_wrench_b[6];
};

struct bb_struct_T {
  boolean_T enable;
  boolean_T slosh_enable;
  boolean_T flow_enable;
  real_T initial_state[4];
  real_T reference_center_b[3];
  boolean_T reference_center_user_override;
  real_T damping_ratio;
  real_T maximum_mass_fraction;
  real_T fill_blend_fraction;
  real_T minimum_frequency_rad_s;
  real_T travel_fraction;
  real_T stop_frequency_rad_s;
  real_T inactive_return_rad_s;
  real_T pump_head_m[2];
  real_T pump_response_s[2];
  real_T pump_linear_loss_fraction;
  real_T dry_flow_decay_s;
};

struct cb_struct_T {
  boolean_T enable;
  real_T initial_state[4];
  real_T background_air_fraction[2];
  real_T lock_fraction[2];
  real_T recovery_fraction[2];
  real_T head_exponent[2];
  real_T ingestion_time_s[2];
  real_T purge_time_s[2];
  real_T loss_time_s[2];
  real_T reprime_time_s[2];
  boolean_T reprime_enable[2];
  real_T gas_head_scale[2];
  real_T minimum_inertance_fraction;
  real_T slosh_surface_gain;
  boolean_T gas_jet_enable;
};

struct db_struct_T {
  real_T center_b[3];
  real_T dimensions_m[3];
};

struct eb_struct_T {
  real_T position_b[3];
  boolean_T hull_top_enable;
  boolean_T riser_enable;
  real_T riser_height_m;
  real_T base_position_b[3];
  real_T applied_riser_height_m;
  real_T outward_normal_b[3];
  real_T diameter_m;
  real_T discharge_coefficient;
  real_T counterflow_scale;
  real_T boundary_width_m;
};

struct fb_struct_T {
  g_struct_T wing;
  f_struct_T arm;
};

struct gb_struct_T {
  fb_struct_T front;
  fb_struct_T rear;
};

struct hb_struct_T {
  real_T velocity_variation_limit;
  boolean_T strip_enable;
  real_T chord_subdivisions;
  real_T span_subdivisions;
};

struct ib_struct_T {
  real_T lift_scale[4];
  real_T drag_scale[4];
  real_T mean_CL_offset[4];
  real_T mean_CD_offset[4];
  real_T gain_Lf[4];
  real_T gain_Df[4];
  real_T phase_Lf_rad[4];
  real_T phase_Df_rad[4];
  real_T gain_Lw[4];
  real_T gain_Dw[4];
  real_T phase_Lw_rad[4];
  real_T phase_Dw_rad[4];
  boolean_T calibrated;
};

struct jb_struct_T {
  real_T waterline_depth;
};

struct kb_struct_T {
  real_T height_m;
  real_T period_s;
  real_T wavelength_m;
  real_T direction_n[3];
  real_T phase0_rad;
  real_T reference_position_n[3];
  real_T reference_time_s;
};

struct lb_struct_T {
  boolean_T strut_drag_enable;
  boolean_T stowed_shield_enable;
  real_T strut_CD_axial;
  real_T strut_CD_normal_y;
  real_T strut_CD_normal_z;
  real_T strut_area_scale;
};

struct mb_struct_T {
  boolean_T enable;
  real_T incidence;
  real_T Cy;
  real_T alpha_stall;
  real_T K;
  real_T CD0;
  real_T CM0;
  real_T CL_alpha;
  real_T CL_max;
  boolean_T use_common_table;
  boolean_T use_pressure_center_table;
};

struct nb_struct_T {
  boolean_T enable;
  boolean_T foil_empirical_enable;
  real_T foil_depth_coefficient;
  real_T foil_wave_drag_scale;
};

struct ob_struct_T {
  boolean_T foil_table_enable;
  boolean_T foil_table_enforce_symmetry;
  real_T foil_alpha_deg[29];
  real_T foil_CL[29];
  real_T foil_CD_alpha_deg[7];
  real_T foil_CD[7];
  real_T foil_xcp_alpha_deg[28];
  real_T foil_xcp_from_mac_m[28];
  real_T foil_CD90;
  real_T foil_speed_blend_width;
  real_T min_speed;
  real_T glide_KL_min;
  real_T glide_KL_depth;
  real_T glide_KD_surface;
  real_T glide_KD_depth;
  boolean_T underwater_drag_enable;
  s_struct_T foil;
};

struct pb_struct_T {
  real_T near_surface_drag_depth;
};

struct qb_struct_T {
  b_struct_T env;
  nb_struct_T surface;
  ob_struct_T hydro;
  pb_struct_T unified;
};

struct rb_struct_T {
  mb_struct_T side_hydro;
  qb_struct_T side_parameters;
};

struct sb_struct_T {
  real_T strip_count;
  real_T surface_smoothing;
  real_T residual_fraction;
  real_T hull_diagonal[6];
  real_T pod_diagonal[6];
  real_T fixed_pod_diagonal[6];
  real_T fin_thickness;
  real_T component_scale[14];
};

struct tb_struct_T {
  boolean_T enable;
  real_T waterline_depth;
};

struct ub_struct_T {
  real_T center_b[3];
  real_T L;
  real_T W;
  real_T H;
};

struct vb_struct_T {
  real_T chord;
  real_T span;
  real_T thickness;
};

struct wb_struct_T {
  d_struct_T arm;
  vb_struct_T wing;
};

struct xb_struct_T {
  real_T length;
  real_T housing_diameter;
};

struct yb_struct_T {
  ub_struct_T hull;
  wb_struct_T front;
  wb_struct_T rear;
  vb_struct_T midwing;
  xb_struct_T prop;
};

struct ac_struct_T {
  real_T chord;
  real_T span;
  real_T position_b[3];
};

struct bc_struct_T {
  sb_struct_T added_mass;
  tb_struct_T surface;
  struct_T env;
  yb_struct_T geom;
  xb_struct_T fixed_prop;
  ac_struct_T rudder;
};

struct cc_struct_T {
  boolean_T exact_acceleration_enable;
};

struct dc_struct_T {
  real_T fold_front_deg;
  real_T fold_rear_deg;
  real_T folding_prop_rpm;
  real_T rudder_deg;
  real_T foil_incidence_deg[4];
  real_T fixed_prop_rpm;
  real_T glide_deploy;
  real_T glide_rudder_deg;
  real_T piston_front_m;
  real_T piston_rear_m;
  real_T main_flap_deg[4];
  real_T side_wing_rotation_deg[2];
  real_T pump_front;
  real_T pump_rear;
  real_T pump_front_enable;
  real_T pump_rear_enable;
};

struct ec_struct_T {
  boolean_T enabled;
  real_T inlet_air_fraction[2];
  real_T gas_memory[2];
  real_T priming[2];
  real_T head_multiplier[2];
  real_T loss_multiplier[2];
  real_T inertia_multiplier[2];
  real_T state_rate[4];
  real_T water_fraction[2];
  real_T liquid_delivery_factor[2];
  boolean_T gas_locked[2];
};

struct fc_struct_T {
  real_T chord;
  real_T span;
  real_T thickness;
  boolean_T area_each_user_override;
  real_T area_each;
};

struct gc_struct_T {
  boolean_T enable;
  boolean_T direct_thrust_enable;
  real_T direct_thrust_N;
  real_T axis_b[3];
  real_T rpm_min;
  real_T rpm_max;
  real_T T_min;
  real_T T_max;
  real_T deadband;
  real_T KT1;
  real_T KT2;
  real_T KT_min;
  real_T KT_max;
  real_T KQ0;
  boolean_T empirical_enable;
  real_T empirical_pitch_deg;
  real_T empirical_drag_floor_fraction;
  o_struct_T lmodel;
  real_T KT0;
  p_struct_T advance_fit;
  real_T wake_fraction;
  real_T J_max;
  real_T reverse_efficiency;
  real_T oblique_inflow_factor;
  real_T thrust_scale;
  real_T torque_scale;
  boolean_T counter_rotating_enable;
  real_T residual_torque_fraction;
  real_T offset_from_folding_b[3];
  real_T position_b[3];
  real_T length;
  real_T housing_diameter;
  real_T mount_b[3];
  real_T diameter;
  real_T mass_kg;
  real_T inertia_b[9];
  boolean_T drag_enable;
  real_T CD_axial;
  real_T CD_cross;
};

struct hc_struct_T {
  real_T Dlin_diag[6];
  real_T Dquad_diag[6];
  real_T hull_damping_fraction;
  real_T hull_damping_reference_b[3];
  real_T min_speed;
  boolean_T underwater_drag_enable;
  real_T glide_KL_min;
  real_T glide_KD_surface;
  real_T glide_KL_depth;
  real_T glide_KD_depth;
  r_struct_T midwing;
  real_T foil_alpha_deg[29];
  real_T foil_CL[29];
  real_T foil_CD_alpha_deg[7];
  real_T foil_CD[7];
  real_T foil_xcp_alpha_deg[28];
  real_T foil_xcp_from_mac_m[28];
  s_struct_T foil;
  boolean_T foil_table_enable;
  real_T foil_CD90;
  boolean_T foil_table_enforce_symmetry;
  real_T foil_speed_blend_width;
  boolean_T directional_enable;
  real_T directional_matrix[4];
  real_T directional_reference_speed;
};

struct ic_struct_T {
  boolean_T MA_dot_enable;
  boolean_T MA_dot_auto_enable;
  real_T MA_dot_fd_step;
  real_T fold_accel_f;
  real_T fold_accel_r;
  real_T fold_accel_limit;
  boolean_T fold_trajectory_enable;
  real_T fold_trajectory_coeff[12];
  real_T fold_trajectory_time;
  real_T fold_trajectory_duration;
  real_T fold_rate_f;
  real_T fold_rate_r;
  real_T fold_rate_limit;
  real_T MA_dot[36];
  boolean_T strut_drag_enable;
  boolean_T stowed_shield_enable;
  real_T strut_CD_axial;
  real_T strut_CD_normal_y;
  real_T strut_CD_normal_z;
  real_T strut_area_scale;
  boolean_T motor_drag_enable;
  real_T motor_CD;
  real_T motor_CD_cross;
  real_T motor_area;
  boolean_T prop_immersion_enable;
  boolean_T motor_area_user_override;
};

struct jc_struct_T {
  real_T pickup_positions_b[6];
  real_T outlet_positions_b[6];
  real_T outlet_directions_b[6];
  real_T rated_flow_m3_s[2];
  real_T outlet_diameters_m[2];
  real_T pickup_diameters_m[2];
  real_T pickup_clearance_m;
  real_T longitudinal_fraction[2];
};

struct kc_struct_T {
  boolean_T enable;
  boolean_T preserve_dry_cg;
  bb_struct_T internal;
  cb_struct_T two_phase;
  char_T capacity_mode[15];
  db_struct_T geometry;
  real_T capacity_m3;
  real_T full_displacement_m3;
  real_T full_water_mass_kg;
  real_T initial_fill_fraction;
  real_T initial_water_volume_m3;
  real_T atmosphere_pressure_Pa;
  real_T initial_air_pressure_Pa;
  real_T air_relaxation_s;
  real_T flow_guard_s;
  real_T mass_rate_fd_s;
  real_T volume_tolerance_m3;
  real_T pressure_tolerance_Pa;
  eb_struct_T vent;
  jc_struct_T pumps;
  boolean_T positions_user_override;
  char_T source[39];
};

struct lc_struct_T {
  real_T mass_kg;
  real_T center_b[3];
  real_T inertia_O[9];
};

struct mc_struct_T {
  real_T buoyancy_tau[6];
  real_T immersion;
  real_T geometric_wrench_b[6];
  lc_struct_T water;
  real_T momentum_wrench_b[6];
  real_T water_mass_matrix_rate[36];
  real_T water_mass_configuration_rate[36];
  real_T volume_rate_m3_s;
  real_T air_content_rate_m3_s;
};

struct nc_struct_T {
  real_T volume_m3;
  real_T mass_kg;
  real_T center_b[3];
  real_T inertia_O[9];
  real_T geometric_center_b[3];
  real_T inertia_C[9];
  boolean_T preserve_dry_cg;
  real_T M[36];
  real_T normal_b[3];
  real_T surface_level_b;
  char_T source[39];
};

struct oc_struct_T {
  real_T mass_total;
  real_T dry_mass_kg;
  real_T water_mass_kg;
  real_T center_of_gravity_b[3];
  real_T inertia_about_origin[9];
};

struct pc_struct_T {
  nc_struct_T water;
  real_T volume_rate_m3_s;
  real_T air_content_rate_m3_s;
  real_T top_flow_m3_s;
  real_T pump_flow_rates_m3_s2[2];
  real_T pump_back_pressure_Pa[2];
  real_T pump_inertance_Pa_s2_m3[2];
  real_T pump_pressure_drive_Pa[2];
  real_T pump_flows_m3_s[2];
  real_T pump_wrenches_b[12];
  real_T top_wrench_b[6];
  real_T momentum_wrench_b[6];
  real_T water_mass_matrix_rate[36];
  real_T water_mass_configuration_rate[36];
  boolean_T water_available;
  boolean_T pump_available[2];
  boolean_T pump_running[2];
  boolean_T pump_enabled[2];
  real_T vent_air_fraction;
  real_T pump_jet_weight;
  boolean_T top_momentum_ignored;
  real_T air_pressure_Pa;
  real_T vent_wet_fraction;
  real_T pickup_wet_fraction[2];
  real_T vent_depth_m;
  char_T status[8];
  real_T pump_air_flows_m3_s[2];
  real_T pump_air_content_out_m3_s[2];
  real_T pump_air_fraction[2];
  real_T pump_gas_memory[2];
  real_T pump_priming[2];
  real_T pump_head_multiplier[2];
  boolean_T pump_gas_locked[2];
  real_T pump_two_phase_rate[4];
  real_T pump_gas_wrenches_b[12];
};

struct cell_wrap_14 {
  real_T f1[9];
};

struct qc_struct_T {
  coder::bounded_array<char_T, 16U, 2U> input_mode;
  real_T amplitude_deg[4];
  real_T frequency_hz[4];
  real_T phase_deg[4];
  real_T time_origin_s;
  real_T limit_deg[4];
};

struct rc_struct_T {
  boolean_T enable[4];
  real_T reference_speed_m_s;
  real_T min_speed_m_s;
  hb_struct_T integration;
  real_T alpha_zero_rad[4];
  real_T alpha_limit_rad[4];
  real_T CL_limit[4];
  real_T CD0[4];
  real_T CD90[4];
  real_T lift_slope_scale[4];
  real_T oswald_efficiency[4];
  real_T flap_chord_ratio[4];
  real_T flap_span_ratio[4];
  real_T flap_efficiency[4];
  real_T quarter_chord_offset_c[4];
  real_T CM0[4];
  real_T CM_delta_per_rad[4];
  real_T span_drag_coefficient[4];
  real_T near_full_hc;
  real_T deep_full_hc;
  real_T report_hc_range[2];
  qc_struct_T flap;
  ib_struct_T near;
};

struct sc_struct_T {
  gb_struct_T geom;
  rc_struct_T main_wings;
  struct_T env;
  jb_struct_T buoy;
  l_struct_T surface;
  kb_struct_T wave;
  lb_struct_T transition;
  v_struct_T fold;
};

struct tc_struct_T {
  real_T mass_kg;
  real_T displacement_m;
  real_T relative_velocity_m_s;
  real_T reference_center_b[3];
  real_T center_b[3];
  real_T modal_coordinate_m;
  real_T modal_velocity_m_s;
  real_T coordinate_jacobian;
  real_T coordinate_curvature_per_m;
  real_T physical_axis[6];
  real_T coupling_axis[6];
  real_T restoring_acceleration;
  real_T damping_acceleration;
};

struct uc_struct_T {
  real_T wet_centroid_local_m[2];
  real_T load_centroid_local_m[2];
};

struct rtBoundsCheckInfo {
  int32_T iFirst;
  int32_T iLast;
  int32_T lineNo;
  int32_T colNo;
  const char_T *aName;
  const char_T *fName;
  const char_T *pName;
  int32_T checkKind;
};

struct rtDesignRangeCheckInfo {
  int32_T lineNo;
  int32_T colNo;
  const char_T *fName;
  const char_T *pName;
};

struct vc_struct_T {
  real_T hull;
  real_T front_arm;
  real_T front_wing;
  real_T rear_arm;
  real_T rear_wing;
  real_T prop;
  real_T hull_cg_b[3];
  real_T inertia_front_arm[9];
  real_T inertia_rear_arm[9];
  real_T inertia_prop[9];
  real_T inertia_midwing[9];
  real_T inertia_body_reference[9];
  boolean_T inertia_geometry_scaling_enable;
  real_T inertia_geometry_scale[9];
  real_T inertia_front_wing_reference[9];
  real_T inertia_rear_wing_reference[9];
  real_T hull_reference_mass;
  real_T front_wing_reference_mass;
  real_T rear_wing_reference_mass;
  real_T inertia_body[9];
  real_T inertia_front_wing[9];
  real_T inertia_rear_wing[9];
  real_T declared_total;
  boolean_T inertia_body_user_override;
  boolean_T c_inertia_front_wing_user_overr;
  boolean_T inertia_rear_wing_user_override;
};

struct wc_struct_T {
  boolean_T enable;
  boolean_T foil_integration_enable;
  boolean_T foil_empirical_enable;
  real_T c_foil_strip_velocity_variation;
  boolean_T foil_strip_enable;
  real_T foil_quadrature_subdivisions;
  real_T foil_depth_coefficient;
  real_T foil_wave_drag_scale;
};

struct xc_struct_T {
  real_T R_f_arm[9];
  real_T R_r_arm[9];
  real_T R_wf[9];
  real_T R_wr[9];
  real_T R_prop[9];
  real_T front_hinge_b[3];
  real_T rear_hinge_b[3];
  real_T r_fa[3];
  real_T rdot_fa[3];
  real_T r_fwl[3];
  real_T r_fwr[3];
  real_T rdot_fwl[3];
  real_T rdot_fwr[3];
  real_T r_fw[3];
  real_T R_wfl[9];
  real_T R_wfr[9];
  real_T r_ra[3];
  real_T rdot_ra[3];
  real_T r_rwl[3];
  real_T r_rwr[3];
  real_T rdot_rwl[3];
  real_T rdot_rwr[3];
  real_T r_rw[3];
  real_T R_wrl[9];
  real_T R_wrr[9];
  real_T r_prop[3];
  real_T rdot_prop[3];
  real_T r_rudder[3];
  real_T rdot_rudder[3];
  real_T r_mid_port[3];
  real_T r_mid_starboard[3];
  real_T mid_port_root_b[3];
  real_T mid_starboard_root_b[3];
  real_T side_wing_rotation_deg[2];
  real_T c_side_wing_rotation_requested_[2];
  boolean_T side_wing_rotation_limited[2];
  real_T R_mid_port[9];
  real_T R_mid_starboard[9];
  real_T front_secondary_hinge_b[3];
  real_T rear_secondary_hinge_b[3];
  real_T front_rod_tip_b[3];
  real_T rear_rod_tip_b[3];
  real_T front_secondary_tip_b[3];
  real_T rear_secondary_tip_b[3];
  real_T fixed_prop_mount_b[3];
  real_T r_fixed_prop[3];
  real_T R_fixed_prop[9];
  real_T rdot_fixed_prop[3];
};

struct yc_struct_T {
  real_T R[9];
  real_T nu[6];
  real_T nu_r[6];
  xc_struct_T geometry;
  real_T normal[3];
  real_T fold_rates[2];
};

struct ad_struct_T {
  yc_struct_T context;
  mc_struct_T environment;
};

struct bd_struct_T {
  c_struct_T env;
  k_struct_T geom;
  vc_struct_T mass;
  n_struct_T midwing;
  gc_struct_T fixed_prop;
  q_struct_T piston;
  hc_struct_T hydro;
  wc_struct_T surface;
  pb_struct_T unified;
  gc_struct_T prop;
  t_struct_T prop_loss;
  u_struct_T rudder;
  u_struct_T glide_tail;
  w_struct_T fold;
  ic_struct_T transition;
  x_struct_T air;
  ab_struct_T test;
  kc_struct_T flood;
  jb_struct_T buoy;
  cc_struct_T model;
  sc_struct_T main_parameters;
  rc_struct_T main_wings;
  kb_struct_T wave;
  rb_struct_T execution;
  bc_struct_T added_parameters;
  ad_struct_T evaluation;
};

struct cd_struct_T {
  real_T MRB[36];
  real_T MA[36];
  real_T M[36];
  real_T CRB[36];
  real_T CA[36];
  real_T MA_dot[36];
  real_T MRB_dot[36];
  oc_struct_T rigid;
  real_T nu_r[6];
  real_T current_b[3];
  real_T joint_momentum[6];
  real_T tau_joint[6];
  real_T added_mass_parts[504];
  real_T added_mass_wet[14];
  xc_struct_T geometry;
  dc_struct_T command;
  real_T water_mass_matrix_rate[36];
  real_T water_mass_configuration_rate[36];
  mc_struct_T flood;
};

// End of code generation (auv_rhs_numeric_compiled_internal_types.h)
