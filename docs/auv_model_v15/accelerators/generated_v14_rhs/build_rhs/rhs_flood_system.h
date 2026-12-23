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
struct bd_struct_T;

struct nc_struct_T;

struct pc_struct_T;

// Function Declarations
void rhs_flood_system(const real_T state_data[], int32_T state_size,
                      real_T command_fold_front_deg,
                      real_T command_fold_rear_deg,
                      const real_T command_side_wing_rotation_deg[2],
                      real_T command_pump_front, real_T command_pump_rear,
                      real_T command_pump_front_enable,
                      real_T command_pump_rear_enable, const bd_struct_T &P,
                      real_T b_time, const nc_struct_T &w, pc_struct_T &f);

// End of code generation (rhs_flood_system.h)
