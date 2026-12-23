//
// rhs_flood_mass_properties.h
//
// Code generation for function 'rhs_flood_mass_properties'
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

struct n_struct_T;

struct gc_struct_T;

struct u_struct_T;

struct ic_struct_T;

struct kc_struct_T;

struct nc_struct_T;

// Function Declarations
void rhs_flood_mass_properties(
    const real_T state_data[], int32_T state_size, real_T P_env_rho,
    real_T P_env_g, const real_T c_P_geom_main_wing_installation[4],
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
    const real_T c_P_geom_prop_offset_rear_tip_l[3], real_T P_mass_hull,
    real_T P_mass_front_arm, real_T P_mass_front_wing, real_T P_mass_rear_arm,
    real_T P_mass_rear_wing, real_T P_mass_prop,
    const real_T P_mass_hull_cg_b[3], const n_struct_T &P_midwing,
    const gc_struct_T &P_fixed_prop, const u_struct_T &P_rudder,
    const ic_struct_T &P_transition, const kc_struct_T &P_flood, real_T volume,
    real_T normal[3], real_T command_fold_front_deg,
    real_T command_fold_rear_deg,
    const real_T command_side_wing_rotation_deg[2], nc_struct_T &water);

// End of code generation (rhs_flood_mass_properties.h)
