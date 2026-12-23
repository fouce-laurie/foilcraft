//
// auv_struts_compiled.h
//
// Code generation for function 'auv_struts_compiled'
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
struct f_struct_T;

struct xc_struct_T;

// Function Declarations
void auv_struts_compiled(
    const real_T state[12], const f_struct_T P_geom_front_arm,
    const f_struct_T P_geom_rear_arm, real_T P_env_rho,
    real_T P_buoy_waterline_depth, boolean_T P_surface_enable,
    boolean_T P_transition_strut_drag_enable,
    boolean_T c_P_transition_stowed_shield_en,
    real_T P_transition_strut_CD_axial, real_T P_transition_strut_CD_normal_y,
    real_T P_transition_strut_CD_normal_z, real_T P_transition_strut_area_scale,
    real_T P_fold_delta_min, real_T P_fold_delta_max, const real_T a_nu[6],
    const real_T a_nu_r[6], const xc_struct_T &a_geometry, real_T tau[6]);

// End of code generation (auv_struts_compiled.h)
