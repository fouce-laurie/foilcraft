//
// unique.h
//
// Code generation for function 'unique'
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
void b_unique_vector(const real_T a[2], real_T b_data[], int32_T b_size[2]);

void unique_vector(const array<real_T, 2U> &a, array<real_T, 2U> &b);

void unique_vector(const real_T a[5], real_T b_data[], int32_T b_size[2]);

} // namespace coder

// End of code generation (unique.h)
