//
// rhs_force_propellers.h
//
// Code generation for function 'rhs_force_propellers'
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
struct ac_struct_T;

struct pc_struct_T;

struct r_struct_T;

struct cc_struct_T;

struct db_struct_T;

struct eb_struct_T;

struct sc_struct_T;

// Function Declarations
void rhs_force_propellers(
    const real_T state[14], real_T command_folding_prop_rpm,
    real_T command_fixed_prop_rpm, real_T P_env_rho, real_T P_geom_prop_length,
    real_T P_geom_prop_housing_diameter, real_T P_geom_prop_diameter,
    const ac_struct_T &P_fixed_prop, const pc_struct_T P_surface,
    const ac_struct_T &P_prop, const r_struct_T P_prop_loss,
    const cc_struct_T &P_transition, const db_struct_T P_buoy,
    const eb_struct_T &P_wave, const sc_struct_T &P_evaluation, real_T b_time,
    real_T tau[6]);

// End of code generation (rhs_force_propellers.h)
