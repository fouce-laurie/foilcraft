//
// auv_main_quadrature_compiled.h
//
// Code generation for function 'auv_main_quadrature_compiled'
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
struct uc_struct_T;

// Function Declarations
void auv_main_quadrature_compiled(
    real_T foil_span, real_T foil_chord, real_T foil_thickness, real_T Q[9],
    real_T center[3], real_T state[12],
    boolean_T c_P_main_wings_integration_stri,
    real_T c_P_main_wings_integration_chor,
    real_T c_P_main_wings_integration_span, real_T P_buoy_waterline_depth,
    boolean_T P_surface_enable, real_T P_wave_height_m, real_T P_wave_period_s,
    real_T P_wave_wavelength_m, real_T P_wave_direction_n[3],
    real_T P_wave_phase0_rad, real_T P_wave_reference_position_n[3],
    real_T P_wave_reference_time_s, real_T b_time, real_T reference_offset_c,
    coder::array<real_T, 2U> &points, coder::array<real_T, 1U> &area_weights,
    coder::array<real_T, 1U> &load_weights, uc_struct_T &geometry);

// End of code generation (auv_main_quadrature_compiled.h)
