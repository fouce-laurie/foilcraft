//
// eml_mtimes_helper.h
//
// Code generation for function 'eml_mtimes_helper'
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
struct struct16_T;

struct cell_wrap_0;

// Function Declarations
void binary_expand_op_13(coder::array<real_T, 2U> &in1, const struct16_T *in2,
                         const coder::array<real_T, 2U> &in3);

void binary_expand_op_15(coder::array<real_T, 2U> &in1, real_T in2, real_T in3,
                         real_T in4, const coder::array<real_T, 2U> &in5,
                         const coder::array<real_T, 2U> &in6, real_T in7);

void binary_expand_op_17(coder::array<real_T, 2U> &in1,
                         const cell_wrap_0 in2[4], int32_T in3,
                         const real_T in4[3],
                         const coder::array<real_T, 2U> &in5,
                         const coder::array<real_T, 2U> &in6);

// End of code generation (eml_mtimes_helper.h)
