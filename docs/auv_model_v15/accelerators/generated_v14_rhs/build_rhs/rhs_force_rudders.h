//
// rhs_force_rudders.h
//
// Code generation for function 'rhs_force_rudders'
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

// Function Declarations
void rhs_force_rudders(const real_T state_data[], real_T command_fold_front_deg,
                       real_T command_fold_rear_deg, real_T command_rudder_deg,
                       real_T command_glide_rudder_deg, const bd_struct_T &P,
                       real_T tau[6]);

// End of code generation (rhs_force_rudders.h)
