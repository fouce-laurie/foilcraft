//
// sumMatrixIncludeNaN.h
//
// Code generation for function 'sumMatrixIncludeNaN'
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
namespace coder {
real_T sumColumnB(const real_T x[3]);

real_T sumColumnB(const real_T x_data[], const int32_T x_size[2], int32_T col,
                  int32_T vlen);

} // namespace coder

// End of code generation (sumMatrixIncludeNaN.h)
