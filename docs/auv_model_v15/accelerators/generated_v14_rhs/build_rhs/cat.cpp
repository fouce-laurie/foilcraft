//
// cat.cpp
//
// Code generation for function 'cat'
//

// Include files
#include "cat.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include "coder_array.h"

// Function Definitions
void binary_expand_op_37(coder::array<real_T, 2U> &in1,
                         const coder::array<real_T, 2U> &in2,
                         const coder::array<real_T, 2U> &in3)
{
  coder::array<real_T, 2U> b_in2;
  coder::array<real_T, 2U> b_in3;
  coder::array<real_T, 2U> c_in2;
  int32_T b_in2_tmp;
  int32_T b_loop_ub;
  int32_T i;
  int32_T in2_tmp;
  int32_T in3_tmp;
  int32_T loop_ub;
  int32_T stride_0_1_tmp;
  int32_T stride_1_1_tmp;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in2.size(1) == 1) {
    i = in3.size(1);
  } else {
    i = in2.size(1);
  }
  if (in3.size(1) == 1) {
    in3_tmp = in2.size(1);
  } else {
    in3_tmp = in3.size(1);
  }
  if (i == 1) {
    loop_ub = in3_tmp;
  } else {
    loop_ub = i;
  }
  b_in2.set_size(1, loop_ub);
  stride_0_1_tmp = (in2.size(1) != 1);
  stride_1_1_tmp = (in3.size(1) != 1);
  for (b_loop_ub = 0; b_loop_ub < loop_ub; b_loop_ub++) {
    in2_tmp = b_loop_ub * stride_1_1_tmp;
    b_in2_tmp = b_loop_ub * stride_0_1_tmp;
    b_in2[b_loop_ub] = in2[3 * b_in2_tmp + 1] * in3[3 * in2_tmp + 2] -
                       in3[3 * in2_tmp + 1] * in2[3 * b_in2_tmp + 2];
  }
  if (in3_tmp == 1) {
    b_loop_ub = i;
  } else {
    b_loop_ub = in3_tmp;
  }
  b_in3.set_size(1, b_loop_ub);
  for (i = 0; i < b_loop_ub; i++) {
    in3_tmp = i * stride_0_1_tmp;
    in2_tmp = i * stride_1_1_tmp;
    b_in3[i] = in3[3 * in2_tmp] * in2[3 * in3_tmp + 2] -
               in2[3 * in3_tmp] * in3[3 * in2_tmp + 2];
  }
  c_in2.set_size(1, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    in2_tmp = i * stride_1_1_tmp;
    b_in2_tmp = i * stride_0_1_tmp;
    c_in2[i] = in2[3 * b_in2_tmp] * in3[3 * in2_tmp + 1] -
               in3[3 * in2_tmp] * in2[3 * b_in2_tmp + 1];
  }
  in1.set_size(3, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    in1[3 * i] = b_in2[i];
  }
  for (i = 0; i < b_loop_ub; i++) {
    in1[3 * i + 1] = b_in3[i];
  }
  for (i = 0; i < loop_ub; i++) {
    in1[3 * i + 2] = c_in2[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (cat.cpp)
