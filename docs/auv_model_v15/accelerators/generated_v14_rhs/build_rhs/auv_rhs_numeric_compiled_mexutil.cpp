//
// auv_rhs_numeric_compiled_mexutil.cpp
//
// Code generation for function 'auv_rhs_numeric_compiled_mexutil'
//

// Include files
#include "auv_rhs_numeric_compiled_mexutil.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"

// Function Definitions
void b_error(const mxArray *m, const mxArray *m1, emlrtMCInfo &location)
{
  const mxArray *pArrays[2];
  pArrays[0] = m;
  pArrays[1] = m1;
  emlrtCallMATLABR2012b(emlrtRootTLSGlobal, 0, nullptr, 2, &pArrays[0], "error",
                        true, &location);
}

// End of code generation (auv_rhs_numeric_compiled_mexutil.cpp)
