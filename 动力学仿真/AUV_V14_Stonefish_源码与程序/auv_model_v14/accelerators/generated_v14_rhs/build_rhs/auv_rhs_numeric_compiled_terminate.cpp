//
// auv_rhs_numeric_compiled_terminate.cpp
//
// Code generation for function 'auv_rhs_numeric_compiled_terminate'
//

// Include files
#include "auv_rhs_numeric_compiled_terminate.h"
#include "_coder_auv_rhs_numeric_compiled_mex.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include "omp.h"

// Function Declarations
static void emlrtExitTimeCleanupDtorFcn(const void *r);

// Function Definitions
static void emlrtExitTimeCleanupDtorFcn(const void *r)
{
  emlrtExitTimeCleanup(&emlrtContextGlobal);
}

void auv_rhs_numeric_compiled_atexit()
{
  mexFunctionCreateRootTLS();
  // Initialize the memory manager.
  omp_init_lock(&emlrtLockGlobal);
  omp_init_nest_lock(&auv_rhs_numeric_compiled_nestLockGlobal);
  try {
    emlrtPushHeapReferenceStackR2021a(emlrtRootTLSGlobal, false, nullptr,
                                      (void *)&emlrtExitTimeCleanupDtorFcn,
                                      nullptr, nullptr, nullptr);
    emlrtEnterRtStackR2012b(emlrtRootTLSGlobal);
    emlrtDestroyRootTLS(&emlrtRootTLSGlobal);
    emlrtExitTimeCleanup(&emlrtContextGlobal);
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

void auv_rhs_numeric_compiled_terminate()
{
  emlrtDestroyRootTLS(&emlrtRootTLSGlobal);
}

// End of code generation (auv_rhs_numeric_compiled_terminate.cpp)
