//
// sortIdx.h
//
// Code generation for function 'sortIdx'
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
void b_merge(int32_T idx[29], real_T x[29], int32_T offset, int32_T np,
             int32_T nq, int32_T iwork[29], real_T xwork[29]);

void c_merge(int32_T idx[28], real_T x[28], int32_T offset, int32_T np,
             int32_T nq, int32_T iwork[28], real_T xwork[28]);

void merge(int32_T idx_data[], real_T x_data[], int32_T offset, int32_T np,
           int32_T nq, int32_T iwork_data[], real_T xwork_data[]);

} // namespace internal
} // namespace coder

// End of code generation (sortIdx.h)
