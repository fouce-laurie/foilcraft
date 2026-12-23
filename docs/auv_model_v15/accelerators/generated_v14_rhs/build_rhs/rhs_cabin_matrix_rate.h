//
// rhs_cabin_matrix_rate.h
//
// Code generation for function 'rhs_cabin_matrix_rate'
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
void rhs_cabin_matrix_rate(const real_T state_data[], int32_T state_size,
                           real_T P_env_rho, real_T P_env_g,
                           boolean_T P_flood_internal_enable,
                           boolean_T P_flood_internal_slosh_enable,
                           const real_T c_P_flood_internal_reference_ce[3],
                           real_T P_flood_internal_damping_ratio,
                           real_T c_P_flood_internal_maximum_mass,
                           real_T c_P_flood_internal_fill_blend_f,
                           real_T c_P_flood_internal_minimum_freq,
                           real_T c_P_flood_internal_travel_fract,
                           real_T c_P_flood_internal_stop_frequen,
                           const real_T P_flood_geometry_dimensions_m[3],
                           real_T P_flood_capacity_m3,
                           real_T P_flood_mass_rate_fd_s, real_T volume_rate,
                           real_T rate[36]);

// End of code generation (rhs_cabin_matrix_rate.h)
