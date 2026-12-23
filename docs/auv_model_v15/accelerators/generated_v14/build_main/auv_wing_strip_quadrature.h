//
// auv_wing_strip_quadrature.h
//
// Code generation for function 'auv_wing_strip_quadrature'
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

// Function Declarations
void auv_wing_strip_quadrature(real_T c, real_T b, real_T t, const real_T n[3],
                               real_T H, real_T nx, real_T ny, real_T offset,
                               coder::array<real_T, 2U> &points,
                               coder::array<real_T, 1U> &area_weights,
                               coder::array<real_T, 1U> &load_weights,
                               real_T wet_center[2], real_T load_center[2]);

// End of code generation (auv_wing_strip_quadrature.h)
