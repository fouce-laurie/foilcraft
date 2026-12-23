//
// auv_flood_geometry_initialize.cpp
//
// Code generation for function 'auv_flood_geometry_initialize'
//

// Include files
#include "auv_flood_geometry_initialize.h"
#include "_coder_auv_flood_geometry_mex.h"
#include "auv_flood_geometry_data.h"
#include "rt_nonfinite.h"

// Function Declarations
static void auv_flood_geometry_once();

// Function Definitions
static void auv_flood_geometry_once()
{
  mex_InitInfAndNan();
}

void auv_flood_geometry_initialize()
{
  mexFunctionCreateRootTLS();
  emlrtClearAllocCountR2012b(emlrtRootTLSGlobal, false, 0U, nullptr);
  emlrtEnterRtStackR2012b(emlrtRootTLSGlobal);
  if (emlrtFirstTimeR2012b(emlrtRootTLSGlobal)) {
    auv_flood_geometry_once();
  }
}

// End of code generation (auv_flood_geometry_initialize.cpp)
