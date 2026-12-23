//
// rhs_force_side_wings.h
//
// Code generation for function 'rhs_force_side_wings'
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
struct mb_struct_T;

struct qb_struct_T;

struct yc_struct_T;

// Function Declarations
void clip_polygon(const real_T poly[8], const real_T n[2], real_T H,
                  real_T bound, coder::array<real_T, 2U> &out);

void clip_polygon(const coder::array<real_T, 2U> &poly, const real_T n[2],
                  real_T H, real_T bound, coder::array<real_T, 2U> &out);

void rhs_force_side_wings(
    const real_T state_data[], real_T P_geom_midwing_span,
    real_T P_geom_midwing_chord, real_T P_geom_midwing_thickness,
    real_T P_midwing_area_each, boolean_T c_P_midwing_area_each_user_over,
    real_T P_hydro_min_speed, boolean_T P_surface_enable,
    boolean_T c_P_surface_foil_integration_en,
    real_T c_P_surface_foil_strip_velocity,
    boolean_T P_surface_foil_strip_enable,
    real_T c_P_surface_foil_quadrature_sub, real_T P_buoy_waterline_depth,
    const mb_struct_T &P_execution_side_hydro,
    const qb_struct_T &P_execution_side_parameters,
    const yc_struct_T &P_evaluation_context, real_T tau[6]);

// End of code generation (rhs_force_side_wings.h)
