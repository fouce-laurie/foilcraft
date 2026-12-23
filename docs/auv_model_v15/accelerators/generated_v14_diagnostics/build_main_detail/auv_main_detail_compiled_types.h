//
// auv_main_detail_compiled_types.h
//
// Code generation for function 'auv_main_detail_compiled'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "coder_array.h"
#include "coder_bounded_array.h"
#include "emlrt.h"

// Type Definitions
struct struct0_T {
  real_T main_flap_deg[4];
};

struct struct4_T {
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

struct struct5_T {
  real_T L;
  real_T W;
  real_T H;
  real_T zero_angle;
};

struct struct3_T {
  struct4_T wing;
  struct5_T arm;
};

struct struct2_T {
  struct3_T front;
  struct3_T rear;
};

struct struct7_T {
  real_T velocity_variation_limit;
  boolean_T strip_enable;
  real_T chord_subdivisions;
  real_T span_subdivisions;
};

struct struct9_T {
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

struct struct10_T {
  real_T rho;
};

struct struct11_T {
  real_T waterline_depth;
};

struct struct12_T {
  boolean_T enable;
};

struct struct13_T {
  real_T height_m;
  real_T period_s;
  real_T wavelength_m;
  real_T direction_n[3];
  real_T phase0_rad;
  real_T reference_position_n[3];
  real_T reference_time_s;
};

struct struct14_T {
  boolean_T strut_drag_enable;
  boolean_T stowed_shield_enable;
  real_T strut_CD_axial;
  real_T strut_CD_normal_y;
  real_T strut_CD_normal_z;
  real_T strut_area_scale;
};

struct struct15_T {
  real_T delta_min;
  real_T delta_max;
};

struct struct8_T {
  coder::bounded_array<char_T, 16U, 2U> input_mode;
  real_T amplitude_deg[4];
  real_T frequency_hz[4];
  real_T phase_deg[4];
  real_T time_origin_s;
  real_T limit_deg[4];
};

struct struct6_T {
  boolean_T enable[4];
  real_T reference_speed_m_s;
  real_T min_speed_m_s;
  struct7_T integration;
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
  struct8_T flap;
  struct9_T near;
};

struct struct1_T {
  struct2_T geom;
  struct6_T main_wings;
  struct10_T env;
  struct11_T buoy;
  struct12_T surface;
  struct13_T wave;
  struct14_T transition;
  struct15_T fold;
};

struct struct22_T {
  coder::array<real_T, 2U> positions_b;
  coder::array<real_T, 2U> area_weights;
  coder::array<real_T, 2U> load_weights;
  coder::array<real_T, 2U> forces_b;
  coder::array<real_T, 2U> intrinsic_moments_b;
  coder::array<real_T, 2U> depth_m;
  coder::array<real_T, 2U> h_over_c;
  coder::array<real_T, 2U> near_weight;
  coder::array<real_T, 2U> deep_weight;
  coder::array<real_T, 2U> speed_m_s;
  coder::array<real_T, 2U> alpha_rad;
  coder::array<real_T, 2U> wave_phase_rad;
  coder::array<real_T, 2U> CL_near;
  coder::array<real_T, 2U> CD_near;
  coder::array<real_T, 2U> CL_deep;
  coder::array<real_T, 2U> CD_deep;
  coder::array<real_T, 2U> near_wave_response;
  coder::array<real_T, 2U> deep_wave_response;
};

struct struct21_T {
  real_T wet_fraction;
  real_T wet_load_fraction;
  real_T wet_centroid_local_m[2];
  real_T load_centroid_local_m[2];
  real_T shallowest_depth_m;
  real_T deepest_depth_m;
  real_T chord_load_power;
  boolean_T c_wave_surface_linearized_per_c;
};

struct struct20_T {
  real_T wrench_b[6];
  real_T force_b[3];
  real_T intrinsic_moment_b[3];
  real_T position_b[3];
  real_T lift_N;
  real_T drag_N;
  real_T force_moment_b[3];
  real_T distributed_moment_b[3];
  real_T depth_m;
  real_T h_over_c;
  real_T wet_fraction;
  real_T wet_area_m2;
  real_T wet_load_fraction;
  real_T near_weight;
  real_T deep_weight;
  real_T speed_m_s;
  real_T alpha_rad;
  real_T delta_rad;
  real_T delta_mean_rad;
  real_T delta_amplitude_rad;
  real_T aspect_ratio;
  real_T lift_slope_per_rad;
  real_T flap_effectiveness;
  real_T CL_mean_near;
  real_T CD_mean_near;
  real_T near_flap_response[2];
  real_T near_wave_response[2];
  real_T deep_wave_response[2];
  real_T CL_near;
  real_T CD_near;
  real_T CL_deep;
  real_T CD_deep;
  real_T wave_phase_rad;
  real_T encounter_omega_rad_s;
  real_T near_force_b[3];
  real_T deep_force_b[3];
  boolean_T empirical_fallback;
  boolean_T partial_immersion_unvalidated;
  boolean_T outside_report_depth;
  boolean_T provisional_parameters;
  boolean_T near_data_marked_calibrated;
  real_T reference_speed_m_s;
  real_T integration_points;
  real_T load_evaluation_points;
  struct21_T wet_geometry;
  struct22_T quadrature;
};

struct struct19_T {
  struct20_T front_port;
  struct20_T front_starboard;
  struct20_T rear_port;
  struct20_T rear_starboard;
};

struct struct18_T {
  char_T status[23];
  char_T integration[20];
  struct19_T wings;
};

struct struct17_T {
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

struct struct16_T {
  real_T R[9];
  real_T nu[6];
  real_T nu_r[6];
  struct17_T geometry;
  real_T normal[3];
  real_T fold_rates[2];
};

// End of code generation (auv_main_detail_compiled_types.h)
