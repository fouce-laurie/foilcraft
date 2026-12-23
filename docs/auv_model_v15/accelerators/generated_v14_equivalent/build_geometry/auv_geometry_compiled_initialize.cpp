//
// auv_geometry_compiled_initialize.cpp
//
// Code generation for function 'auv_geometry_compiled_initialize'
//

// Include files
#include "auv_geometry_compiled_initialize.h"
#include "_coder_auv_geometry_compiled_mex.h"
#include "auv_geometry_compiled_data.h"
#include "rt_nonfinite.h"

// Function Declarations
static void auv_geometry_compiled_once();

// Function Definitions
static void auv_geometry_compiled_once()
{
  mex_InitInfAndNan();
}

void auv_geometry_compiled_initialize()
{
  mexFunctionCreateRootTLS();
  emlrtClearAllocCountR2012b(emlrtRootTLSGlobal, false, 0U, nullptr);
  emlrtEnterRtStackR2012b(emlrtRootTLSGlobal);
  if (emlrtFirstTimeR2012b(emlrtRootTLSGlobal)) {
    auv_geometry_compiled_once();
  }
}

// End of code generation (auv_geometry_compiled_initialize.cpp)
