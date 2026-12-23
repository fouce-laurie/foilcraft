//
// rhs_added_mass_rate.h
//
// Code generation for function 'rhs_added_mass_rate'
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
void pose_offset(const real_T eta[6], const real_T eta_dot[6],
                 const real_T omega[3], real_T b_time, real_T future[6]);

// End of code generation (rhs_added_mass_rate.h)
