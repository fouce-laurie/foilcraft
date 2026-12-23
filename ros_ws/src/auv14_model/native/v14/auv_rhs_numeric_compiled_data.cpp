//
// auv_rhs_numeric_compiled_data.cpp
//
// Code generation for function 'auv_rhs_numeric_compiled_data'
//

// Include files
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"

// Variable Definitions
emlrtCTX emlrtRootTLSGlobal{nullptr};

emlrtContext emlrtContextGlobal{
    true,                                                 // bFirstTime
    false,                                                // bInitialized
    131659U,                                              // fVersionInfo
    nullptr,                                              // fErrorFunction
    "auv_rhs_numeric_compiled",                           // fFunctionName
    nullptr,                                              // fRTCallStack
    false,                                                // bDebugMode
    {2045744189U, 2170104910U, 2743257031U, 4284093946U}, // fSigWrd
    nullptr                                               // fSigMem
};

omp_lock_t emlrtLockGlobal;

omp_nest_lock_t auv_rhs_numeric_compiled_nestLockGlobal;

const int8_T iv[9]{1, 0, 0, 0, 1, 0, 0, 0, 1};

const int8_T iv1[9]{1, 0, 0, 0, -1, 0, 0, 0, 1};

const int8_T iv2[9]{-1, 0, 0, 0, 1, 0, 0, 0, -1};

const int8_T iv3[24]{-1, 1,  -1, 1, -1, 1,  -1, 1,  -1, -1, 1, 1,
                     -1, -1, 1,  1, -1, -1, -1, -1, 1,  1,  1, 1};

const int8_T iv4[24]{1, 1, 1, 2, 2, 3, 3, 4, 5, 5, 6, 7,
                     2, 3, 5, 4, 6, 4, 7, 8, 6, 7, 8, 8};

const char_T cv[37]{'V', '1', '4', ' ', 'n', 'u', 'm', 'e', 'r', 'i',
                    'c', ' ', 'k', 'e', 'r', 'n', 'e', 'l', ' ', 'v',
                    'a', 'l', 'i', 'd', 'a', 't', 'i', 'o', 'n', ' ',
                    'f', 'a', 'i', 'l', 'e', 'd', '.'};

const real_T dv[3]{0.55555555555555558, 0.88888888888888884,
                   0.55555555555555558};

// End of code generation (auv_rhs_numeric_compiled_data.cpp)
