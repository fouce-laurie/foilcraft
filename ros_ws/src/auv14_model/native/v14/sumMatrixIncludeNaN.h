//
// sumMatrixIncludeNaN.h
//
// Code generation for function 'sumMatrixIncludeNaN'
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
namespace coder {
real_T b_sumColumnB(const real_T x[2]);

real_T c_sumColumnB(const real_T x[9]);

real_T d_sumColumnB(const real_T x[3]);

real_T sumColumnB(const array<real_T, 2U> &x, int32_T col);

real_T sumColumnB(const array<real_T, 2U> &x, int32_T col, int32_T vlen,
                  int32_T vstart);

real_T sumColumnB(const array<real_T, 2U> &x, int32_T col, int32_T vlen);

real_T sumColumnB(const real_T x[8], int32_T col);

real_T sumColumnB(const array<real_T, 1U> &x, int32_T vlen, int32_T vstart);

real_T sumColumnB(const array<real_T, 1U> &x, int32_T vlen);

real_T sumColumnB(const real_T x[11]);

real_T sumColumnB4(const array<real_T, 2U> &x, int32_T col, int32_T vstart);

real_T sumColumnB4(const array<real_T, 1U> &x, int32_T vstart);

} // namespace coder

// End of code generation (sumMatrixIncludeNaN.h)
