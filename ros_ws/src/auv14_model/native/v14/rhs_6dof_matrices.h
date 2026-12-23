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
struct xb_struct_T;

struct f_struct_T;

struct g_struct_T;

struct h_struct_T;

struct i_struct_T;

struct j_struct_T;

struct oc_struct_T;

struct n_struct_T;

struct ac_struct_T;

struct o_struct_T;

struct s_struct_T;

struct u_struct_T;

struct cc_struct_T;

struct ec_struct_T;

struct ub_struct_T;

struct sc_struct_T;

struct uc_struct_T;

// Function Declarations
void rhs_6dof_matrices(
    const real_T state[14], const xb_struct_T &command,
    const real_T P_env_current_n[3], real_T P_geom_hull_L, real_T P_geom_hull_W,
    real_T P_geom_hull_H, const real_T P_geom_hull_center_b[3],
    const real_T c_P_geom_main_wing_installation[4],
    boolean_T P_geom_lateral_symmetry_enable,
    const real_T P_geom_front_hinge_b[3],
    const real_T P_geom_front_secondary_hinge_b[3],
    const f_struct_T P_geom_front_arm, const g_struct_T &P_geom_front_wing,
    const h_struct_T &P_geom_rear, const i_struct_T &P_geom_prop,
    const j_struct_T P_geom_midwing, const oc_struct_T &P_mass,
    const n_struct_T &P_midwing, const ac_struct_T &P_fixed_prop,
    const o_struct_T &P_piston, const s_struct_T &P_rudder,
    const u_struct_T P_fold, cc_struct_T &P_transition,
    const ec_struct_T &P_flood, const ub_struct_T &P_added_parameters,
    const sc_struct_T &P_evaluation, uc_struct_T &matrices);

// End of code generation (rhs_6dof_matrices.h)
