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
struct gb_struct_T;

struct kb_struct_T;

// Function Declarations
real_T auv_foil_surface_quadrature(real_T foil_span, real_T foil_chord,
                                   real_T foil_thickness, const real_T R[9],
                                   const real_T normal[3], real_T H,
                                   boolean_T P_surface_enable,
                                   boolean_T P_surface_foil_strip_enable,
                                   real_T c_P_surface_foil_quadrature_sub,
                                   coder::array<real_T, 2U> &points,
                                   coder::array<real_T, 1U> &weights);

void clip_polygon(const real_T poly[8], const real_T n[2], real_T H,
                  real_T bound, coder::array<real_T, 2U> &out);

void clip_polygon(const coder::array<real_T, 2U> &poly, const real_T n[2],
                  real_T H, real_T bound, coder::array<real_T, 2U> &out);

void foil_wrench(real_T v_origin[3], real_T omega[3], real_T r_cp[3],
                 real_T R_bw[9], real_T foil_span, real_T foil_chord,
                 real_T foil_thickness, real_T foil_area_each,
                 boolean_T foil_area_each_user_override, real_T imm,
                 boolean_T P_surface_enable,
                 boolean_T P_surface_foil_strip_enable,
                 real_T c_P_surface_foil_quadrature_sub,
                 const gb_struct_T &P_execution_side_hydro,
                 const kb_struct_T &P_execution_side_parameters, real_T H,
                 real_T normal[3], real_T tau[6], real_T aux[3]);

// End of code generation (rhs_force_side_wings.h)
