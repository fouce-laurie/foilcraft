//
// auv_wave_compiled.h
//
// Code generation for function 'auv_wave_compiled'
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
boolean_T auv_wave_compiled(
    const real_T position_n[3], real_T b_time, real_T P_buoy_waterline_depth,
    real_T P_wave_height_m, real_T P_wave_period_s, real_T P_wave_wavelength_m,
    const real_T P_wave_direction_n[3], real_T P_wave_phase0_rad,
    const real_T P_wave_reference_position_n[3], real_T P_wave_reference_time_s,
    real_T &wave_height_m, real_T &wave_amplitude_m, real_T &wave_elevation_m,
    real_T &wave_surface_z_n, real_T &wave_phase_rad,
    real_T &wave_absolute_omega_rad_s, real_T wave_wavevector_n[3]);

// End of code generation (auv_wave_compiled.h)
