//
// rhs_pump_inertia.h
//
// Code generation for function 'rhs_pump_inertia'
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
struct cb_struct_T;

struct eb_struct_T;

struct jc_struct_T;

struct kb_struct_T;

// Function Declarations
void rhs_pump_inertia(
    const real_T state_data[], real_T P_env_rho, real_T P_env_g,
    real_T P_env_rho_air, const real_T P_flood_internal_pump_head_m[2],
    const real_T c_P_flood_internal_pump_respons[2],
    real_T c_P_flood_internal_pump_linear_,
    real_T c_P_flood_internal_dry_flow_dec,
    const cb_struct_T &P_flood_two_phase, real_T P_flood_capacity_m3,
    real_T P_flood_atmosphere_pressure_Pa, real_T P_flood_volume_tolerance_m3,
    const eb_struct_T &P_flood_vent, const jc_struct_T &P_flood_pumps,
    real_T P_buoy_waterline_depth, const kb_struct_T &P_wave,
    const real_T controls[2], const boolean_T enabled[2],
    const real_T pickup_wet[2], real_T pair, const real_T normal[3],
    real_T level, real_T b_time, real_T rate[2],
    real_T detail_inertance_Pa_s2_m3[2], real_T detail_pressure_drive_Pa[2],
    real_T detail_back_pressure_Pa[2]);

// End of code generation (rhs_pump_inertia.h)
