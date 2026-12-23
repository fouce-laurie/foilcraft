//
// auv_main_detail_compiled_initialize.cpp
//
// Code generation for function 'auv_main_detail_compiled_initialize'
//

// Include files
#include "auv_main_detail_compiled_initialize.h"
#include "_coder_auv_main_detail_compiled_mex.h"
#include "auv_main_detail_compiled_data.h"
#include "rt_nonfinite.h"

// Function Declarations
static void auv_main_detail_compiled_once();

// Function Definitions
static void auv_main_detail_compiled_once()
{
  mex_InitInfAndNan();
}

void auv_main_detail_compiled_initialize()
{
  mexFunctionCreateRootTLS();
  emlrtClearAllocCountR2012b(emlrtRootTLSGlobal, false, 0U, nullptr);
  emlrtEnterRtStackR2012b(emlrtRootTLSGlobal);
  if (emlrtFirstTimeR2012b(emlrtRootTLSGlobal)) {
    auv_main_detail_compiled_once();
  }
}

// End of code generation (auv_main_detail_compiled_initialize.cpp)
