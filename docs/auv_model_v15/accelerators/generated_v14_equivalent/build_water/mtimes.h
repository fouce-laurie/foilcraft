//
// mtimes.h
//
// Code generation for function 'mtimes'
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
namespace blas {
int32_T mtimes(const real_T A_data[], const int32_T A_size[2],
               const real_T B[3], real_T C_data[]);

}
} // namespace internal
} // namespace coder

// End of code generation (mtimes.h)
