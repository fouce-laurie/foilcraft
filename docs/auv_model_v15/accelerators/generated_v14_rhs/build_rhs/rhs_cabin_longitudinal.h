//
// rhs_cabin_longitudinal.h
//
// Code generation for function 'rhs_cabin_longitudinal'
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
struct tc_struct_T;

// Function Declarations
void b_rhs_cabin_longitudinal(const real_T state_data[], int32_T state_size,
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
                              real_T P_flood_capacity_m3, tc_struct_T &s);

void rhs_cabin_longitudinal(const real_T state_data[], int32_T state_size,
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
                            real_T P_flood_capacity_m3, real_T volume,
                            tc_struct_T &s);

// End of code generation (rhs_cabin_longitudinal.h)
