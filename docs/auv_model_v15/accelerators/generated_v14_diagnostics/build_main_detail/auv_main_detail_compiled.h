//
// auv_main_detail_compiled.h
//
// Code generation for function 'auv_main_detail_compiled'
//

#pragma once

// Include files
#include "auv_main_detail_compiled_types.h"
#include "rtwtypes.h"
#include "emlrt.h"
#include "mex.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Function Declarations
void auv_main_detail_compiled(const real_T state[12], const struct0_T *command,
                              const struct1_T *P, real_T b_time,
                              const struct16_T *a, real_T tau[6],
                              struct18_T *detail);

// End of code generation (auv_main_detail_compiled.h)
