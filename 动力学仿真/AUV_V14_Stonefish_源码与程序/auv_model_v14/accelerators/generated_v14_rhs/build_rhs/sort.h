//
// sort.h
//
// Code generation for function 'sort'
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
namespace internal {
void b_sort(real_T x[5]);

void b_sort(real_T x[7], int32_T idx[7]);

void c_sort(real_T x[28], int32_T idx[28]);

void sort(real_T x[3]);

int32_T sort(real_T x_data[], const int32_T &x_size, int32_T idx_data[]);

void sort(real_T x[29], int32_T idx[29]);

} // namespace internal
} // namespace coder

// End of code generation (sort.h)
