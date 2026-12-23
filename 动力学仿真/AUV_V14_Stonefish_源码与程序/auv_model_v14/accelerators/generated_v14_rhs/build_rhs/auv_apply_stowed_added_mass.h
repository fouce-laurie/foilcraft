//
// auv_apply_stowed_added_mass.h
//
// Code generation for function 'auv_apply_stowed_added_mass'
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

// Function Declarations
void auv_apply_stowed_added_mass(
    real_T MA[36], real_T parts[504], real_T wet[14], const real_T g_R_f_arm[9],
    const real_T g_R_r_arm[9], real_T P_geom_front_arm_zero_angle,
    real_T P_geom_rear_arm_zero_angle, real_T P_fold_delta_min,
    real_T P_fold_delta_max, boolean_T c_P_transition_stowed_shield_en);

// End of code generation (auv_apply_stowed_added_mass.h)
