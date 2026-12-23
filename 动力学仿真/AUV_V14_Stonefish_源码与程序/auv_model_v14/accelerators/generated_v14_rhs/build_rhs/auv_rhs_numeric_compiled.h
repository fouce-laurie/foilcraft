//
// auv_rhs_numeric_compiled.h
//
// Code generation for function 'auv_rhs_numeric_compiled'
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
void auv_rhs_numeric_compiled(const real_T state[14], const real_T values[27],
                              const real_T parameters[1728], real_T b_time,
                              const real_T geometric[7], real_T f_data[],
                              int32_T f_size[1], real_T tau[6], real_T M[36]);

emlrtCTX emlrtGetRootTLSGlobal();

void emlrtLockerFunction(EmlrtLockeeFunction aLockee, emlrtConstCTX aTLS,
                         void *aData);

// End of code generation (auv_rhs_numeric_compiled.h)
