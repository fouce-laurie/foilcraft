//
// auv_struts_compiled_types.h
//
// Code generation for function 'auv_struts_compiled'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "coder_bounded_array.h"
#include "emlrt.h"

// Type Definitions
struct struct3_T {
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

struct struct4_T {
  real_T L;
  real_T W;
  real_T H;
  real_T zero_angle;
};

struct struct2_T {
  struct3_T wing;
  struct4_T arm;
};

struct struct1_T {
  struct2_T front;
  struct2_T rear;
};

struct struct6_T {
  real_T velocity_variation_limit;
  boolean_T strip_enable;
  real_T chord_subdivisions;
  real_T span_subdivisions;
};

struct struct8_T {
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

struct struct9_T {
  real_T rho;
};

struct struct10_T {
  real_T waterline_depth;
};

struct struct11_T {
  boolean_T enable;
};

struct struct12_T {
  real_T height_m;
  real_T period_s;
  real_T wavelength_m;
  real_T direction_n[3];
  real_T phase0_rad;
  real_T reference_position_n[3];
  real_T reference_time_s;
};

struct struct13_T {
  boolean_T strut_drag_enable;
  boolean_T stowed_shield_enable;
  real_T strut_CD_axial;
  real_T strut_CD_normal_y;
  real_T strut_CD_normal_z;
  real_T strut_area_scale;
};

struct struct14_T {
  real_T delta_min;
  real_T delta_max;
};

struct cell_0 {
  char_T f1[13];
  char_T f2[15];
  char_T f3[12];
  char_T f4[14];
};

struct struct17_T {
  cell_0 part_names;
  real_T wrenches_b[24];
  real_T exposed_fraction[4];
};

struct struct7_T {
  coder::bounded_array<char_T, 16U, 2U> input_mode;
  real_T amplitude_deg[4];
  real_T frequency_hz[4];
  real_T phase_deg[4];
  real_T time_origin_s;
  real_T limit_deg[4];
};

struct struct5_T {
  boolean_T enable[4];
  real_T reference_speed_m_s;
  real_T min_speed_m_s;
  struct6_T integration;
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
  struct7_T flap;
  struct8_T near;
};

struct struct0_T {
  struct1_T geom;
  struct5_T main_wings;
  struct9_T env;
  struct10_T buoy;
  struct11_T surface;
  struct12_T wave;
  struct13_T transition;
  struct14_T fold;
};

struct struct16_T {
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

struct struct15_T {
  real_T R[9];
  real_T nu[6];
  real_T nu_r[6];
  struct16_T geometry;
  real_T normal[3];
  real_T fold_rates[2];
};

// End of code generation (auv_struts_compiled_types.h)
