//
// rhs_propeller_submergence.h
//
// Code generation for function 'rhs_propeller_submergence'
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
struct eb_struct_T;

// Function Declarations
real_T rhs_propeller_submergence(
    const real_T position_n[3], real_T axis_n[3], real_T diameter,
    boolean_T P_surface_enable, real_T P_prop_loss_coefficient,
    real_T P_prop_loss_depth_coefficient, real_T P_prop_loss_exponent,
    real_T P_prop_loss_zero_depth_ratio, real_T P_prop_loss_full_depth_ratio,
    real_T P_prop_loss_torque_exponent,
    boolean_T c_P_transition_prop_immersion_e, real_T P_buoy_waterline_depth,
    const eb_struct_T &P_wave, real_T b_time, real_T &s_submergence_ratio,
    real_T &s_disk_wet_fraction, real_T &s_beta_T, real_T &s_beta_Q,
    real_T &s_surface_z_n, real_T &s_vertical_radius_m);

// End of code generation (rhs_propeller_submergence.h)
