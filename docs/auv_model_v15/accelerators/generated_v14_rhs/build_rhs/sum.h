//
// sum.h
//
// Code generation for function 'sum'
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
void sum(const real_T x[12], real_T y[6]);

real_T sum(const array<real_T, 2U> &x);

real_T sum(const array<real_T, 1U> &x);

void sum(const array<real_T, 2U> &x, real_T y[3]);

} // namespace coder

// End of code generation (sum.h)
