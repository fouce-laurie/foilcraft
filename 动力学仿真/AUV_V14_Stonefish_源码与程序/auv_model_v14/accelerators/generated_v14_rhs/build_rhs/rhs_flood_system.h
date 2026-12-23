//
// rhs_flood_system.h
//
// Code generation for function 'rhs_flood_system'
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

struct hc_struct_T;

struct jc_struct_T;

// Function Declarations
void rhs_flood_system(const real_T state[14], real_T command_fold_front_deg,
                      real_T command_fold_rear_deg,
                      const real_T command_side_wing_rotation_deg[2],
                      real_T command_pump_front, real_T command_pump_rear,
                      real_T command_pump_front_enable,
                      real_T command_pump_rear_enable, const tc_struct_T &P,
                      real_T b_time, const hc_struct_T &w, jc_struct_T &f);

// End of code generation (rhs_flood_system.h)
