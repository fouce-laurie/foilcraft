//
// auv_foil_batch_compiled.h
//
// Code generation for function 'auv_foil_batch_compiled'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "coder_array.h"
#include "emlrt.h"
#include "mex.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Type Declarations
struct fc_struct_T;

struct qb_struct_T;

// Function Declarations
void auv_foil_batch_compiled(
    const real_T v[3], const real_T omega[3], const real_T r[3],
    const real_T R[9], boolean_T hydro_enable, real_T hydro_incidence,
    real_T hydro_Cy, real_T hydro_alpha_stall, real_T hydro_K, real_T hydro_CD0,
    real_T hydro_CM0, real_T hydro_CL_alpha, real_T hydro_CL_max,
    boolean_T hydro_use_common_table, boolean_T hydro_use_pressure_center_table,
    const fc_struct_T foil, real_T activation, const qb_struct_T &P, real_T H,
    const real_T rdot[3], const real_T normal[3],
    const coder::array<real_T, 2U> &points,
    const coder::array<real_T, 1U> &weights, real_T tau[6], real_T aux[3]);

// End of code generation (auv_foil_batch_compiled.h)
