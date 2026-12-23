//
// _coder_auv_rhs_numeric_compiled_mex.cpp
//
// Code generation for function '_coder_auv_rhs_numeric_compiled_mex'
//

// Include files
#include "_coder_auv_rhs_numeric_compiled_mex.h"
#include "_coder_auv_rhs_numeric_compiled_api.h"
#include "auv_rhs_numeric_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_initialize.h"
#include "auv_rhs_numeric_compiled_terminate.h"
#include "rt_nonfinite.h"
#include "omp.h"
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
  mexAtExit(&auv_rhs_numeric_compiled_atexit);
  // Initialize the memory manager.
  omp_init_lock(&emlrtLockGlobal);
  omp_init_nest_lock(&auv_rhs_numeric_compiled_nestLockGlobal);
  auv_rhs_numeric_compiled_initialize();
  try {
    unsafe_auv_rhs_numeric_compiled_mexFunction(nlhs, plhs, nrhs, prhs);
    auv_rhs_numeric_compiled_terminate();
    omp_destroy_lock(&emlrtLockGlobal);
    omp_destroy_nest_lock(&auv_rhs_numeric_compiled_nestLockGlobal);
  } catch (...) {
    omp_destroy_lock(&emlrtLockGlobal);
    omp_destroy_nest_lock(&auv_rhs_numeric_compiled_nestLockGlobal);
    emlrtReportParallelRunTimeError(emlrtRootTLSGlobal);
    emlrtCleanupOnException((emlrtCTX *)emlrtRootTLSGlobal);
    throw;
  }
}

emlrtCTX mexFunctionCreateRootTLS()
{
  emlrtCreateRootTLSR2022a(&emlrtRootTLSGlobal, &emlrtContextGlobal,
                           &emlrtLockerFunction, omp_get_num_procs(),
                           (void *)&emlrtExceptionBridge, "GBK", true);
  return emlrtRootTLSGlobal;
}

void unsafe_auv_rhs_numeric_compiled_mexFunction(int32_T nlhs, mxArray *plhs[3],
                                                 int32_T nrhs,
                                                 const mxArray *prhs[5])
{
  const mxArray *outputs[3];
  int32_T i;
  // Check for proper number of arguments.
  if (nrhs != 5) {
    emlrtErrMsgIdAndTxt(emlrtRootTLSGlobal, "EMLRT:runTime:WrongNumberOfInputs",
                        5, 12, 5, 4, 24, "auv_rhs_numeric_compiled");
  }
  if (nlhs > 3) {
    emlrtErrMsgIdAndTxt(emlrtRootTLSGlobal,
                        "EMLRT:runTime:TooManyOutputArguments", 3, 4, 24,
                        "auv_rhs_numeric_compiled");
  }
  // Call the function.
  auv_rhs_numeric_compiled_api(prhs, nlhs, outputs);
  // Copy over outputs to the caller.
  if (nlhs < 1) {
    i = 1;
  } else {
    i = nlhs;
  }
  emlrtReturnArrays(i, &plhs[0], &outputs[0]);
}

// End of code generation (_coder_auv_rhs_numeric_compiled_mex.cpp)
