//
// unsafeSxfun.cpp
//
// Code generation for function 'unsafeSxfun'
//

// Include files
#include "unsafeSxfun.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include "mwmathutil.h"

// Function Definitions
void binary_expand_op(coder::array<real_T, 2U> &in1,
                      const coder::array<int32_T, 2U> &in2, real_T in4,
                      const coder::array<real_T, 2U> &in6, real_T in7,
                      real_T in8, const coder::array<real_T, 2U> &in9)
{
  coder::array<real_T, 2U> c_in4;
  real_T b_in4;
  real_T varargin_1;
  int32_T i;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_in4 = in4 * in7;
  if (in9.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in9.size(1);
  }
  if (i == 1) {
    loop_ub = in6.size(1);
  } else {
    loop_ub = i;
  }
  c_in4.set_size(1, loop_ub);
  stride_0_1 = (in6.size(1) != 1);
  stride_1_1 = (in2.size(1) != 1);
  stride_2_1 = (in9.size(1) != 1);
  for (i = 0; i < loop_ub; i++) {
    varargin_1 = in6[i * stride_0_1];
    c_in4[i] = in4 * (varargin_1 * varargin_1) +
               (in1[in2[i * stride_1_1]] - b_in4) / in8 * in9[i * stride_2_1];
  }
  for (i = 0; i < loop_ub; i++) {
    varargin_1 = c_in4[i];
    in1[in2[i]] = muDoubleScalarMax(varargin_1, 0.0);
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_32(coder::array<real_T, 2U> &in1,
                         const coder::array<real_T, 2U> &in3,
                         const coder::array<real_T, 2U> &in4,
                         const coder::array<real_T, 2U> &in6,
                         const coder::array<real_T, 2U> &in7,
                         const fc_struct_T in8)
{
  coder::array<real_T, 2U> b_in1;
  real_T d;
  real_T varargin_1;
  int32_T i;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  int32_T stride_3_1;
  int32_T stride_4_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  d = 0.14 * in8.span / in8.chord + 0.2;
  if (in7.size(1) == 1) {
    i = in6.size(1);
  } else {
    i = in7.size(1);
  }
  if (i == 1) {
    if (in4.size(1) == 1) {
      i = in3.size(1);
    } else {
      i = in4.size(1);
    }
  }
  if (i == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = i;
  }
  b_in1.set_size(1, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  stride_2_1 = (in4.size(1) != 1);
  stride_3_1 = (in6.size(1) != 1);
  stride_4_1 = (in7.size(1) != 1);
  for (i = 0; i < loop_ub; i++) {
    real_T b_varargin_1;
    varargin_1 = in6[i * stride_3_1];
    b_varargin_1 = in7[i * stride_4_1] / d + 1.0;
    b_in1[i] = in1[i * stride_0_1] +
               in3[i * stride_1_1] * in4[i * stride_2_1] *
                   (varargin_1 * varargin_1 *
                        (muDoubleScalarPower(b_varargin_1, -2.0) + 1.0) -
                    1.0);
  }
  in1.set_size(1, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    in1[i] = b_in1[i];
  }
  in1.set_size(1, in1.size(1));
  for (i = 0; i < loop_ub; i++) {
    varargin_1 = in1[i];
    in1[i] = muDoubleScalarMax(varargin_1, 0.0);
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (unsafeSxfun.cpp)
