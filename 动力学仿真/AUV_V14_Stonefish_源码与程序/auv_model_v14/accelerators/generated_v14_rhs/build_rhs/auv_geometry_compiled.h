//
// auv_geometry_compiled.h
//
// Code generation for function 'auv_geometry_compiled'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "emlrt.h"
#include "mex.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Type Declarations
struct g_struct_T;

struct m_struct_T;

struct s_struct_T;

struct cc_struct_T;

struct qc_struct_T;

// Function Declarations
void auv_geometry_compiled(
    real_T command_fold_front_deg, real_T command_fold_rear_deg,
    const real_T command_side_wing_rotation_deg[2],
    const real_T c_P_geom_main_wing_installation[4],
    const real_T P_geom_front_hinge_b[3],
    const real_T P_geom_front_secondary_hinge_b[3], real_T P_geom_front_arm_L,
    real_T P_geom_front_arm_zero_angle, real_T P_geom_front_wing_half_span,
    const real_T P_geom_front_wing_offset_tip_b[3],
    const real_T c_P_geom_front_wing_offset_tip_[3],
    boolean_T c_P_geom_front_wing_chord_follo,
    const real_T P_geom_rear_hinge_b[3],
    const real_T P_geom_rear_secondary_hinge_b[3], real_T P_geom_rear_arm_L,
    real_T P_geom_rear_arm_zero_angle, const g_struct_T &P_geom_rear_wing,
    const real_T P_geom_prop_offset_rear_tip_b[3],
    const real_T c_P_geom_prop_offset_rear_tip_l[3],
    real_T P_midwing_mount_angle, const real_T P_midwing_position_port_b[3],
    const real_T P_midwing_position_starboard_b[3],
    const real_T P_midwing_root_port_b[3],
    real_T P_midwing_fixed_incidence_port,
    const real_T P_midwing_root_starboard_b[3],
    real_T c_P_midwing_fixed_incidence_sta, const m_struct_T P_midwing_rotation,
    const real_T c_P_fixed_prop_offset_from_fold[3], const s_struct_T &P_rudder,
    const cc_struct_T &P_transition, qc_struct_T &geom);

// End of code generation (auv_geometry_compiled.h)
