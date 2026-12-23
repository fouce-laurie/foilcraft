//
// auv_main_force_compiled_internal_types.h
//
// Code generation for function 'auv_main_force_compiled'
//

#pragma once

// Include files
#include "auv_main_force_compiled_types.h"
#include "rtwtypes.h"
#include "emlrt.h"

// Type Definitions
struct cell_wrap_0 {
  real_T f1[9];
};

struct struct_T {
  real_T wet_centroid_local_m[2];
  real_T load_centroid_local_m[2];
};

struct rtBoundsCheckInfo {
  int32_T iFirst;
  int32_T iLast;
  int32_T lineNo;
  int32_T colNo;
  const char_T *aName;
  const char_T *fName;
  const char_T *pName;
  int32_T checkKind;
};

struct rtDesignRangeCheckInfo {
  int32_T lineNo;
  int32_T colNo;
  const char_T *fName;
  const char_T *pName;
};

// End of code generation (auv_main_force_compiled_internal_types.h)
