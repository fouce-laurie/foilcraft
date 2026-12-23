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
struct gc_struct_T;

struct wc_struct_T;

struct t_struct_T;

struct ic_struct_T;

struct jb_struct_T;

struct kb_struct_T;

struct ad_struct_T;

// Function Declarations
void rhs_force_propellers(
    const real_T state_data[], real_T command_folding_prop_rpm,
    real_T command_fixed_prop_rpm, real_T P_env_rho, real_T P_geom_prop_length,
    real_T P_geom_prop_housing_diameter, real_T P_geom_prop_diameter,
    const gc_struct_T &P_fixed_prop, const wc_struct_T P_surface,
    const gc_struct_T &P_prop, const t_struct_T P_prop_loss,
    const ic_struct_T &P_transition, const jb_struct_T P_buoy,
    const kb_struct_T &P_wave, const ad_struct_T &P_evaluation, real_T b_time,
    real_T tau[6]);

// End of code generation (rhs_force_propellers.h)
