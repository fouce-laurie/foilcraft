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
struct cell_wrap_14;

// Function Declarations
void binary_expand_op_17(coder::array<real_T, 2U> &in1, const real_T in2[9],
                         const real_T in3[6],
                         const coder::array<real_T, 2U> &in4);

void binary_expand_op_19(coder::array<real_T, 2U> &in1, real_T in2, real_T in3,
                         real_T in4, const coder::array<real_T, 2U> &in5,
                         const coder::array<real_T, 2U> &in6, real_T in7);

void binary_expand_op_21(coder::array<real_T, 2U> &in1,
                         const cell_wrap_14 in2[4], int32_T in3,
                         const real_T in4[3],
                         const coder::array<real_T, 2U> &in5,
                         const coder::array<real_T, 2U> &in6);

void binary_expand_op_26(coder::array<real_T, 2U> &in1, const real_T in2[9],
                         const coder::array<real_T, 2U> &in3,
                         const coder::array<int32_T, 2U> &in4,
                         const uint32_T in5[2],
                         const coder::array<real_T, 2U> &in6,
                         const coder::array<real_T, 2U> &in7,
                         const coder::array<real_T, 2U> &in8);

void binary_expand_op_38(coder::array<real_T, 2U> &in1, const real_T in2[9],
                         const coder::array<real_T, 2U> &in3, real_T in4,
                         real_T in5, const coder::array<real_T, 2U> &in6,
                         const coder::array<real_T, 2U> &in7,
                         const coder::array<boolean_T, 2U> &in8);

void binary_expand_op_40(coder::array<real_T, 2U> &in1, const real_T in2[9],
                         const real_T in3[3], const real_T in4[3],
                         const coder::array<real_T, 2U> &in5,
                         const real_T in6[3],
                         const coder::array<real_T, 2U> &in7);

// End of code generation (eml_mtimes_helper.h)
