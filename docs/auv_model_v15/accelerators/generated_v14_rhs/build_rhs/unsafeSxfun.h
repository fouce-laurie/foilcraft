//
// unsafeSxfun.h
//
// Code generation for function 'unsafeSxfun'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "coder_array.h"
#include "emlrt.h"
#include "mex.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Type Declarations
struct fc_struct_T;

// Function Declarations
void binary_expand_op(coder::array<real_T, 2U> &in1,
                      const coder::array<int32_T, 2U> &in2, real_T in4,
                      const coder::array<real_T, 2U> &in6, real_T in7,
                      real_T in8, const coder::array<real_T, 2U> &in9);

void binary_expand_op_32(coder::array<real_T, 2U> &in1,
                         const coder::array<real_T, 2U> &in3,
                         const coder::array<real_T, 2U> &in4,
                         const coder::array<real_T, 2U> &in6,
                         const coder::array<real_T, 2U> &in7,
                         const fc_struct_T in8);

// End of code generation (unsafeSxfun.h)
