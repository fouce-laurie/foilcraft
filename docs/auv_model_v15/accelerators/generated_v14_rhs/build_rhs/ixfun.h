//
// ixfun.h
//
// Code generation for function 'ixfun'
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
namespace internal {
int32_T expand_atan2(const real_T a_data[], int32_T a_size,
                     const real_T b_data[], int32_T b_size, real_T c_data[]);

void expand_atan2(const array<real_T, 2U> &a, const array<real_T, 2U> &b,
                  array<real_T, 2U> &c);

void expand_min(const array<real_T, 2U> &a, const array<real_T, 2U> &b,
                array<real_T, 2U> &c);

} // namespace internal
} // namespace coder

// End of code generation (ixfun.h)
