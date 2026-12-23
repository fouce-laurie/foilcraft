//
// _coder_auv_struts_compiled_mex.cpp
//
// Code generation for function '_coder_auv_struts_compiled_mex'
//

// Include files
#include "_coder_auv_struts_compiled_mex.h"
#include "_coder_auv_struts_compiled_api.h"
#include "auv_struts_compiled_data.h"
#include "auv_struts_compiled_initialize.h"
#include "auv_struts_compiled_terminate.h"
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
  mexAtExit(&auv_struts_compiled_atexit);
  auv_struts_compiled_initialize();
  try {
    unsafe_auv_struts_compiled_mexFunction(nlhs, plhs, nrhs, prhs);
    auv_struts_compiled_terminate();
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

void unsafe_auv_struts_compiled_mexFunction(int32_T nlhs, mxArray *plhs[2],
                                            int32_T nrhs,
                                            const mxArray *prhs[3])
{
  const mxArray *outputs[2];
  int32_T i;
  // Check for proper number of arguments.
  if (nrhs != 3) {
    emlrtErrMsgIdAndTxt(emlrtRootTLSGlobal, "EMLRT:runTime:WrongNumberOfInputs",
                        5, 12, 3, 4, 19, "auv_struts_compiled");
  }
  if (nlhs > 2) {
    emlrtErrMsgIdAndTxt(emlrtRootTLSGlobal,
                        "EMLRT:runTime:TooManyOutputArguments", 3, 4, 19,
                        "auv_struts_compiled");
  }
  // Call the function.
  auv_struts_compiled_api(prhs, nlhs, outputs);
  // Copy over outputs to the caller.
  if (nlhs < 1) {
    i = 1;
  } else {
    i = nlhs;
  }
  emlrtReturnArrays(i, &plhs[0], &outputs[0]);
}

// End of code generation (_coder_auv_struts_compiled_mex.cpp)
