//
// _coder_auv_main_force_compiled_mex.cpp
//
// Code generation for function '_coder_auv_main_force_compiled_mex'
//

// Include files
#include "_coder_auv_main_force_compiled_mex.h"
#include "_coder_auv_main_force_compiled_api.h"
#include "auv_main_force_compiled_data.h"
#include "auv_main_force_compiled_initialize.h"
#include "auv_main_force_compiled_terminate.h"
#include "rt_nonfinite.h"
#include <stdexcept>

void emlrtExceptionBridge();
void emlrtExceptionBridge()
{
  throw std::runtime_error("");
}
// Function Definitions
void mexFunction(int32_T nlhs, mxArray *plhs[], int32_T nrhs,
                 const mxArray *prhs[])
{
  mexAtExit(&auv_main_force_compiled_atexit);
  auv_main_force_compiled_initialize();
  try {
    unsafe_auv_main_force_compiled_mexFunction(nlhs, plhs, nrhs, prhs);
    auv_main_force_compiled_terminate();
  } catch (...) {
    emlrtCleanupOnException((emlrtCTX *)emlrtRootTLSGlobal);
    throw;
  }
}

emlrtCTX mexFunctionCreateRootTLS()
{
  emlrtCreateRootTLSR2022a(&emlrtRootTLSGlobal, &emlrtContextGlobal, nullptr, 1,
                           (void *)&emlrtExceptionBridge, "GBK", true);
  return emlrtRootTLSGlobal;
}

void unsafe_auv_main_force_compiled_mexFunction(int32_T nlhs, mxArray *plhs[1],
                                                int32_T nrhs,
                                                const mxArray *prhs[5])
{
  const mxArray *outputs;
  // Check for proper number of arguments.
  if (nrhs != 5) {
    emlrtErrMsgIdAndTxt(emlrtRootTLSGlobal, "EMLRT:runTime:WrongNumberOfInputs",
                        5, 12, 5, 4, 23, "auv_main_force_compiled");
  }
  if (nlhs > 1) {
    emlrtErrMsgIdAndTxt(emlrtRootTLSGlobal,
                        "EMLRT:runTime:TooManyOutputArguments", 3, 4, 23,
                        "auv_main_force_compiled");
  }
  // Call the function.
  auv_main_force_compiled_api(prhs, &outputs);
  // Copy over outputs to the caller.
  emlrtReturnArrays(1, &plhs[0], &outputs);
}

// End of code generation (_coder_auv_main_force_compiled_mex.cpp)
