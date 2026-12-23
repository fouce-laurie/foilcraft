//
// auv_geometry_compiled_types.h
//
// Code generation for function 'auv_geometry_compiled'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "emlrt.h"

// Type Definitions
struct struct0_T {
  real_T fold_front_deg;
  real_T fold_rear_deg;
  real_T foil_incidence_deg[4];
  real_T side_wing_rotation_deg[2];
};

struct struct3_T {
  real_T L;
  real_T W;
  real_T H;
  real_T center_b[3];
};

struct struct5_T {
  real_T L;
  real_T W;
  real_T H;
  real_T zero_angle;
};

struct struct6_T {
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
  real_T hinge_b[3];
  real_T secondary_hinge_b[3];
  struct5_T arm;
  struct6_T wing;
};

struct struct7_T {
  real_T offset_rear_tip_b[3];
  real_T offset_rear_tip_local[3];
  real_T length;
  real_T housing_diameter;
  real_T diameter;
};

struct struct8_T {
  real_T span;
  real_T chord;
  real_T thickness;
};

struct struct2_T {
  struct3_T hull;
  real_T main_wing_installation_deg[4];
  boolean_T lateral_symmetry_enable;
  struct4_T front;
  struct4_T rear;
  struct7_T prop;
  struct8_T midwing;
};

struct struct10_T {
  boolean_T enable;
  real_T trim_deg[2];
  real_T min_deg[2];
  real_T max_deg[2];
};

struct struct9_T {
  real_T mount_angle;
  real_T position_port_b[3];
  real_T position_starboard_b[3];
  real_T root_port_b[3];
  real_T fixed_incidence_port;
  real_T root_starboard_b[3];
  real_T fixed_incidence_starboard;
  struct10_T rotation;
  real_T mass_each;
  real_T area_each;
  boolean_T area_each_user_override;
};

struct struct11_T {
  real_T offset_from_folding_b[3];
};

struct struct12_T {
  real_T position_b[3];
};

struct struct13_T {
  real_T fold_rate_f;
  real_T fold_rate_r;
};

struct struct1_T {
  struct2_T geom;
  struct9_T midwing;
  struct11_T fixed_prop;
  struct12_T rudder;
  struct13_T transition;
};

struct struct14_T {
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

// End of code generation (auv_geometry_compiled_types.h)
