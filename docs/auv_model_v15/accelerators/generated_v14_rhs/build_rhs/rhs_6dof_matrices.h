//
// rhs_6dof_matrices.h
//
// Code generation for function 'rhs_6dof_matrices'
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
struct dc_struct_T;

struct f_struct_T;

struct g_struct_T;

struct h_struct_T;

struct i_struct_T;

struct j_struct_T;

struct vc_struct_T;

struct n_struct_T;

struct gc_struct_T;

struct q_struct_T;

struct u_struct_T;

struct w_struct_T;

struct ic_struct_T;

struct kc_struct_T;

struct bc_struct_T;

struct ad_struct_T;

struct cd_struct_T;

// Function Declarations
void rhs_6dof_matrices(
    const real_T state_data[], const dc_struct_T &command,
    const real_T P_env_current_n[3], real_T P_geom_hull_L, real_T P_geom_hull_W,
    real_T P_geom_hull_H, const real_T P_geom_hull_center_b[3],
    const real_T c_P_geom_main_wing_installation[4],
    boolean_T P_geom_lateral_symmetry_enable,
    const real_T P_geom_front_hinge_b[3],
    const real_T P_geom_front_secondary_hinge_b[3],
    const f_struct_T P_geom_front_arm, const g_struct_T &P_geom_front_wing,
    const h_struct_T &P_geom_rear, const i_struct_T &P_geom_prop,
    const j_struct_T P_geom_midwing, const vc_struct_T &P_mass,
    const n_struct_T &P_midwing, const gc_struct_T &P_fixed_prop,
    const q_struct_T &P_piston, const u_struct_T &P_rudder,
    const w_struct_T P_fold, ic_struct_T &P_transition,
    const kc_struct_T &P_flood, const bc_struct_T &P_added_parameters,
    const ad_struct_T &P_evaluation, cd_struct_T &matrices);

// End of code generation (rhs_6dof_matrices.h)
