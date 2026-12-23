//
// auv_main_force_compiled.h
//
// Code generation for function 'auv_main_force_compiled'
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
struct rc_struct_T;

struct struct_T;

struct jb_struct_T;

struct l_struct_T;

struct kb_struct_T;

struct xc_struct_T;

// Function Declarations
void auv_main_force_compiled(
    const real_T state[12], const real_T command_main_flap_deg[4],
    real_T P_geom_front_wing_span, real_T P_geom_front_wing_chord,
    real_T P_geom_front_wing_area_each, real_T P_geom_front_wing_thickness,
    boolean_T c_P_geom_front_wing_chord_follo, real_T P_geom_rear_wing_span,
    real_T P_geom_rear_wing_chord, real_T P_geom_rear_wing_area_each,
    real_T P_geom_rear_wing_thickness,
    boolean_T c_P_geom_rear_wing_chord_follow, const rc_struct_T &P_main_wings,
    const struct_T P_env, const jb_struct_T P_buoy, const l_struct_T P_surface,
    const kb_struct_T &P_wave, real_T b_time, const real_T a_R[9],
    const real_T a_nu[6], const real_T a_nu_r[6], const xc_struct_T &a_geometry,
    const real_T a_normal[3], const real_T a_fold_rates[2], real_T tau[6]);

// End of code generation (auv_main_force_compiled.h)
