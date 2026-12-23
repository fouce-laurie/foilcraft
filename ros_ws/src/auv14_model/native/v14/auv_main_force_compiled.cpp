//
// auv_main_force_compiled.cpp
//
// Code generation for function 'auv_main_force_compiled'
//

// Include files
#include "auv_main_force_compiled.h"
#include "all.h"
#include "auv_main_quadrature_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "auv_rhs_numeric_compiled_mexutil.h"
#include "auv_wave_compiled.h"
#include "div.h"
#include "eml_mtimes_helper.h"
#include "ifWhileCond.h"
#include "mtimes.h"
#include "norm.h"
#include "repmat.h"
#include "rt_nonfinite.h"
#include "strcmp.h"
#include "sum.h"
#include "vecnorm.h"
#include "coder_array.h"
#include "coder_bounded_array.h"
#include "mwmathutil.h"
#include <algorithm>
#include <emmintrin.h>

// Variable Definitions
static emlrtMCInfo c_emlrtMCI{
    56,                        // lineNo
    5,                         // colNo
    "auv_main_force_compiled", // fName
    "C:"
    "\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7\x9b\xae"
    "\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
    "ized\\auv_model_v14\\accelerators\\generated_v14\\auv_main_force_compiled."
    "m" // pName
};

static emlrtMCInfo d_emlrtMCI{
    87,                        // lineNo
    13,                        // colNo
    "auv_main_force_compiled", // fName
    "C:"
    "\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7\x9b\xae"
    "\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
    "ized\\auv_model_v14\\accelerators\\generated_v14\\auv_main_force_compiled."
    "m" // pName
};

// Function Declarations
static const mxArray *b_emlrt_marshallOut(const char_T u[37]);

static void b_error(const mxArray *m, const mxArray *m1, const mxArray *m2,
                    emlrtMCInfo &location);

static void binary_expand_op_10(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2);

static void binary_expand_op_11(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2);

static void binary_expand_op_12(coder::array<real_T, 2U> &in1,
                                const lc_struct_T &in2, int32_T in3, real_T in4,
                                const coder::array<real_T, 2U> &in6,
                                const coder::array<real_T, 2U> &in7,
                                const coder::array<real_T, 2U> &in8);

static void binary_expand_op_13(coder::array<real_T, 2U> &in1,
                                const lc_struct_T &in2, int32_T in3,
                                const coder::array<real_T, 2U> &in4,
                                const coder::array<real_T, 2U> &in5,
                                const coder::array<real_T, 2U> &in6);

static void binary_expand_op_14(coder::array<real_T, 2U> &in1,
                                const coder::array<int32_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3, real_T in4,
                                const coder::array<real_T, 2U> &in5,
                                const coder::array<int32_T, 2U> &in6);

static void binary_expand_op_15(coder::array<real_T, 2U> &in1, real_T in2,
                                const coder::array<real_T, 2U> &in3,
                                const coder::array<int32_T, 2U> &in4,
                                const coder::array<real_T, 2U> &in5,
                                const coder::array<real_T, 2U> &in6);

static void binary_expand_op_16(coder::array<boolean_T, 2U> &in1,
                                const coder::array<boolean_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3);

static void binary_expand_op_18(coder::array<boolean_T, 2U> &in1,
                                const coder::array<real_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3,
                                const lc_struct_T &in4, int32_T in5);

static void binary_expand_op_20(coder::array<boolean_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2,
                                const lc_struct_T &in3, int32_T in4,
                                const coder::array<real_T, 2U> &in5);

static void binary_expand_op_4(coder::array<real_T, 2U> &in1,
                               const cell_wrap_14 in2[4], int32_T in3,
                               const coder::array<real_T, 1U> &in4,
                               const struct_T in5, const lc_struct_T &in6,
                               real_T in7, real_T in8,
                               const coder::array<real_T, 2U> &in9,
                               const coder::array<real_T, 2U> &in10);

static void binary_expand_op_5(coder::array<real_T, 2U> &in1,
                               const coder::array<int32_T, 1U> &in2,
                               const coder::array<real_T, 1U> &in3,
                               const coder::array<int32_T, 2U> &in4,
                               const coder::array<real_T, 2U> &in5,
                               const coder::array<real_T, 2U> &in6);

static void binary_expand_op_6(
    coder::array<real_T, 2U> &in1, const coder::array<int32_T, 1U> &in2,
    real_T in3, const coder::array<real_T, 2U> &in4,
    const coder::array<int32_T, 2U> &in5, const coder::array<real_T, 2U> &in6,
    const coder::array<real_T, 2U> &in7, const coder::array<real_T, 2U> &in8,
    const coder::array<real_T, 2U> &in9, const coder::array<real_T, 2U> &in10);

static void binary_expand_op_7(coder::array<real_T, 2U> &in1,
                               const coder::array<int32_T, 1U> &in2, real_T in3,
                               const coder::array<real_T, 2U> &in4,
                               const coder::array<int32_T, 2U> &in5,
                               const real_T in6[3],
                               const coder::array<real_T, 2U> &in7,
                               const coder::array<real_T, 2U> &in8,
                               const coder::array<real_T, 2U> &in9);

static void binary_expand_op_9(coder::array<real_T, 2U> &in1,
                               const real_T in2[3],
                               const coder::array<real_T, 2U> &in3);

static const mxArray *c_emlrt_marshallOut(const char_T u[27]);

static const mxArray *emlrt_marshallOut(const char_T u[17]);

static const mxArray *emlrt_marshallOut(const real_T u);

static void plus(coder::array<real_T, 2U> &in1,
                 const coder::array<real_T, 2U> &in2);

// Function Definitions
static const mxArray *b_emlrt_marshallOut(const char_T u[37])
{
  static const int32_T b_iv[2]{1, 37};
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateCharArray(2, &b_iv[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 37, m, &u[0]);
  emlrtAssign(&y, m);
  return y;
}

static void b_error(const mxArray *m, const mxArray *m1, const mxArray *m2,
                    emlrtMCInfo &location)
{
  const mxArray *pArrays[3];
  pArrays[0] = m;
  pArrays[1] = m1;
  pArrays[2] = m2;
  emlrtCallMATLABR2012b(emlrtRootTLSGlobal, 0, nullptr, 3, &pArrays[0], "error",
                        true, &location);
}

static void binary_expand_op_10(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2)
{
  coder::array<real_T, 2U> b_in1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in2.size(1) == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = in2.size(1);
  }
  b_in1.set_size(1, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (in2.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in1[i] = in1[i * stride_0_1] + in2[2 * (i * stride_1_1) + 1];
  }
  in1.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = b_in1[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_11(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2)
{
  coder::array<real_T, 2U> b_in1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in2.size(1) == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = in2.size(1);
  }
  b_in1.set_size(1, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (in2.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in1[i] = in1[i * stride_0_1] + in2[2 * (i * stride_1_1)];
  }
  in1.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = b_in1[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_12(coder::array<real_T, 2U> &in1,
                                const lc_struct_T &in2, int32_T in3, real_T in4,
                                const coder::array<real_T, 2U> &in6,
                                const coder::array<real_T, 2U> &in7,
                                const coder::array<real_T, 2U> &in8)
{
  real_T b_in2;
  real_T c_in2;
  real_T d_in2;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  b_in2 = in2.near.drag_scale[in3];
  c_in2 = in2.CD0[in3];
  d_in2 = in2.near.mean_CD_offset[in3];
  in1.set_size(1, in1.size(1));
  if (in8.size(1) == 1) {
    if (in7.size(1) == 1) {
      loop_ub = in6.size(1);
    } else {
      loop_ub = in7.size(1);
    }
  } else {
    loop_ub = in8.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in6.size(1) != 1);
  stride_1_1 = (in7.size(1) != 1);
  stride_2_1 = (in8.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    real_T varargin_1;
    varargin_1 = in6[i * stride_0_1];
    in1[i] = ((b_in2 * (c_in2 + in4 * (varargin_1 * varargin_1)) + d_in2) +
              in7[2 * (i * stride_1_1) + 1]) +
             in8[2 * (i * stride_2_1) + 1];
  }
}

static void binary_expand_op_13(coder::array<real_T, 2U> &in1,
                                const lc_struct_T &in2, int32_T in3,
                                const coder::array<real_T, 2U> &in4,
                                const coder::array<real_T, 2U> &in5,
                                const coder::array<real_T, 2U> &in6)
{
  real_T b_in2;
  real_T c_in2;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  b_in2 = in2.near.lift_scale[in3];
  c_in2 = in2.near.mean_CL_offset[in3];
  in1.set_size(1, in1.size(1));
  if (in6.size(1) == 1) {
    if (in5.size(1) == 1) {
      loop_ub = in4.size(1);
    } else {
      loop_ub = in5.size(1);
    }
  } else {
    loop_ub = in6.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in4.size(1) != 1);
  stride_1_1 = (in5.size(1) != 1);
  stride_2_1 = (in6.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] =
        ((b_in2 * in4[i * stride_0_1] + c_in2) + in5[2 * (i * stride_1_1)]) +
        in6[2 * (i * stride_2_1)];
  }
}

static void binary_expand_op_14(coder::array<real_T, 2U> &in1,
                                const coder::array<int32_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3, real_T in4,
                                const coder::array<real_T, 2U> &in5,
                                const coder::array<int32_T, 2U> &in6)
{
  coder::array<real_T, 2U> b_in4;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(1) == 1) {
    loop_ub = in6.size(1);
  } else {
    loop_ub = in3.size(1);
  }
  b_in4.set_size(1, loop_ub);
  stride_0_1 = (in6.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in4[i] = in4 * in5[in6[i * stride_0_1]] * in3[i * stride_1_1];
  }
  stride_0_1 = in3.size(1);
  for (int32_T i{0}; i < stride_0_1; i++) {
    in1[2 * in2[i]] = in3[i];
  }
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[2 * in2[i] + 1] = b_in4[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_15(coder::array<real_T, 2U> &in1, real_T in2,
                                const coder::array<real_T, 2U> &in3,
                                const coder::array<int32_T, 2U> &in4,
                                const coder::array<real_T, 2U> &in5,
                                const coder::array<real_T, 2U> &in6)
{
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  in1.set_size(1, in1.size(1));
  if (in6.size(1) == 1) {
    loop_ub = in4.size(1);
  } else {
    loop_ub = in6.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in4.size(1) != 1);
  stride_1_1 = (in6.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    int32_T i1;
    i1 = i * stride_0_1;
    in1[i] = in2 / in3[in4[i1]] * in5[i1] * in6[i * stride_1_1];
  }
}

static void binary_expand_op_16(coder::array<boolean_T, 2U> &in1,
                                const coder::array<boolean_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3)
{
  coder::array<boolean_T, 2U> b_in2;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in1.size(1) == 1) {
    if (in3.size(1) == 1) {
      loop_ub = in2.size(1);
    } else {
      loop_ub = in3.size(1);
    }
  } else {
    loop_ub = in1.size(1);
  }
  b_in2.set_size(1, loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  stride_2_1 = (in1.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in2[i] = (in2[i * stride_0_1] && (in3[i * stride_1_1] > 0.0) &&
                (!in1[i * stride_2_1]));
  }
  in1.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = b_in2[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_18(coder::array<boolean_T, 2U> &in1,
                                const coder::array<real_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3,
                                const lc_struct_T &in4, int32_T in5)
{
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  boolean_T b_in4;
  b_in4 = in4.enable[in5];
  in1.set_size(1, in1.size(1));
  if (in3.size(1) == 1) {
    loop_ub = in2.size(0);
  } else {
    loop_ub = in3.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(0) != 1);
  stride_1_1 = (in3.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = ((in2[i * stride_0_1] > 0.0) &&
              (in3[i * stride_1_1] > in4.min_speed_m_s) && b_in4);
  }
}

static void binary_expand_op_20(coder::array<boolean_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2,
                                const lc_struct_T &in3, int32_T in4,
                                const coder::array<real_T, 2U> &in5)
{
  real_T b_in3;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  b_in3 = in3.alpha_limit_rad[in4];
  in1.set_size(1, in1.size(1));
  if (in5.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in5.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in5.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] =
        ((in2[i * stride_0_1] > b_in3) || (in5[3 * (i * stride_1_1)] <= 0.0));
  }
}

static void binary_expand_op_4(coder::array<real_T, 2U> &in1,
                               const cell_wrap_14 in2[4], int32_T in3,
                               const coder::array<real_T, 1U> &in4,
                               const struct_T in5, const lc_struct_T &in6,
                               real_T in7, real_T in8,
                               const coder::array<real_T, 2U> &in9,
                               const coder::array<real_T, 2U> &in10)
{
  __m128d r;
  coder::array<real_T, 2U> b_in1;
  coder::array<real_T, 2U> b_in2;
  coder::array<real_T, 2U> b_in4;
  real_T b_in6;
  int32_T aux_1_1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_in6 = in6.span_drag_coefficient[in3];
  if (in10.size(1) == 1) {
    if (in9.size(1) == 1) {
      loop_ub = in4.size(0);
    } else {
      loop_ub = in9.size(1);
    }
  } else {
    loop_ub = in10.size(1);
  }
  b_in4.set_size(1, loop_ub);
  stride_0_1 = (in4.size(0) != 1);
  stride_1_1 = (in9.size(1) != 1);
  stride_2_1 = (in10.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in4[i] = in4[i * stride_0_1] * 0.5 * in5.rho * b_in6 * in7 * in8 *
               in9[3 * (i * stride_1_1) + 1] * in10[i * stride_2_1];
  }
  b_in2.set_size(3, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    r = _mm_loadu_pd(&in2[in3].f1[3]);
    _mm_storeu_pd(&b_in2[3 * i], _mm_mul_pd(r, _mm_set1_pd(b_in4[i])));
    b_in2[3 * i + 2] = in2[in3].f1[5] * b_in4[i];
  }
  if (b_in2.size(1) == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = b_in2.size(1);
  }
  b_in1.set_size(3, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (b_in2.size(1) != 1);
  stride_2_1 = 0;
  aux_1_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r1;
    r = _mm_loadu_pd(&in1[3 * stride_2_1]);
    r1 = _mm_loadu_pd(&b_in2[3 * aux_1_1]);
    _mm_storeu_pd(&b_in1[3 * i], _mm_sub_pd(r, r1));
    b_in1[3 * i + 2] = in1[3 * stride_2_1 + 2] - b_in2[3 * aux_1_1 + 2];
    aux_1_1 += stride_1_1;
    stride_2_1 += stride_0_1;
  }
  in1.set_size(3, in1.size(1));
  loop_ub = b_in1.size(1);
  in1.set_size(in1.size(0), b_in1.size(1));
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[3 * i] = b_in1[3 * i];
    in1[3 * i + 1] = b_in1[3 * i + 1];
    in1[3 * i + 2] = b_in1[3 * i + 2];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_5(coder::array<real_T, 2U> &in1,
                               const coder::array<int32_T, 1U> &in2,
                               const coder::array<real_T, 1U> &in3,
                               const coder::array<int32_T, 2U> &in4,
                               const coder::array<real_T, 2U> &in5,
                               const coder::array<real_T, 2U> &in6)
{
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  stride_0_1 = (in4.size(1) != 1);
  stride_1_1 = (in5.size(1) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  loop_ub = in2.size(0);
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    r = _mm_loadu_pd(&in5[3 * aux_1_1]);
    r1 = _mm_loadu_pd(&in6[3 * aux_1_1]);
    _mm_storeu_pd(&in1[3 * in2[i]], _mm_mul_pd(_mm_set1_pd(in3[in4[aux_0_1]]),
                                               _mm_add_pd(r, r1)));
    in1[3 * in2[i] + 2] =
        in3[in4[aux_0_1]] * (in5[3 * aux_1_1 + 2] + in6[3 * aux_1_1 + 2]);
    aux_1_1 += stride_1_1;
    aux_0_1 += stride_0_1;
  }
}

static void binary_expand_op_6(
    coder::array<real_T, 2U> &in1, const coder::array<int32_T, 1U> &in2,
    real_T in3, const coder::array<real_T, 2U> &in4,
    const coder::array<int32_T, 2U> &in5, const coder::array<real_T, 2U> &in6,
    const coder::array<real_T, 2U> &in7, const coder::array<real_T, 2U> &in8,
    const coder::array<real_T, 2U> &in9, const coder::array<real_T, 2U> &in10)
{
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T aux_3_1;
  int32_T aux_4_1;
  int32_T aux_5_1;
  int32_T aux_6_1_tmp;
  int32_T loop_ub;
  int32_T stride_0_1_tmp;
  int32_T stride_1_1;
  int32_T stride_4_1;
  stride_0_1_tmp = (in5.size(1) != 1);
  stride_1_1 = (in6.size(1) != 1);
  stride_4_1 = (in9.size(1) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  aux_2_1 = 0;
  aux_3_1 = 0;
  aux_4_1 = 0;
  aux_5_1 = 0;
  aux_6_1_tmp = 0;
  loop_ub = in2.size(0);
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    real_T d;
    real_T d1;
    r = _mm_loadu_pd(&in6[3 * aux_1_1]);
    r1 = _mm_loadu_pd(&in9[3 * aux_4_1]);
    d = in3 * in4[in5[aux_0_1]];
    _mm_storeu_pd(
        &in1[3 * in2[i]],
        _mm_mul_pd(
            _mm_set1_pd(d),
            _mm_add_pd(
                _mm_mul_pd(_mm_div_pd(r, _mm_set1_pd(in7[in5[aux_2_1]])),
                           _mm_set1_pd(in8[in5[aux_3_1]])),
                _mm_mul_pd(_mm_div_pd(r1, _mm_set1_pd(in7[in5[aux_5_1]])),
                           _mm_set1_pd(in10[in5[aux_6_1_tmp]])))));
    d1 = in7[in5[aux_2_1]];
    in1[3 * in2[i] + 2] =
        d * (in6[3 * aux_1_1 + 2] / d1 * in8[in5[aux_3_1]] +
             in9[3 * aux_4_1 + 2] / d1 * in10[in5[aux_6_1_tmp]]);
    aux_6_1_tmp += stride_0_1_tmp;
    aux_5_1 = aux_6_1_tmp;
    aux_4_1 += stride_4_1;
    aux_3_1 = aux_6_1_tmp;
    aux_2_1 = aux_6_1_tmp;
    aux_1_1 += stride_1_1;
    aux_0_1 = aux_6_1_tmp;
  }
}

static void binary_expand_op_7(coder::array<real_T, 2U> &in1,
                               const coder::array<int32_T, 1U> &in2, real_T in3,
                               const coder::array<real_T, 2U> &in4,
                               const coder::array<int32_T, 2U> &in5,
                               const real_T in6[3],
                               const coder::array<real_T, 2U> &in7,
                               const coder::array<real_T, 2U> &in8,
                               const coder::array<real_T, 2U> &in9)
{
  __m128d r;
  coder::array<real_T, 2U> c_in6;
  real_T b_in6[3];
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T aux_3_1_tmp;
  int32_T loop_ub;
  int32_T stride_0_1_tmp;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  r = _mm_loadu_pd(&in6[0]);
  _mm_storeu_pd(&b_in6[0], _mm_mul_pd(r, _mm_set1_pd(-1.0)));
  b_in6[2] = -in6[2];
  loop_ub = in5.size(1);
  c_in6.set_size(3, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    r = _mm_loadu_pd(&b_in6[0]);
    _mm_storeu_pd(&c_in6[3 * i], _mm_mul_pd(r, _mm_set1_pd(in7[in5[i]])));
    c_in6[3 * i + 2] = b_in6[2] * in7[in5[i]];
  }
  stride_0_1_tmp = (in5.size(1) != 1);
  stride_1_1 = (c_in6.size(1) != 1);
  stride_2_1 = (in8.size(1) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  aux_2_1 = 0;
  aux_3_1_tmp = 0;
  loop_ub = in2.size(0);
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r1;
    real_T d;
    r = _mm_loadu_pd(&in8[3 * aux_2_1]);
    r1 = _mm_loadu_pd(&c_in6[3 * aux_1_1]);
    d = in3 * in4[in5[aux_0_1]];
    _mm_storeu_pd(
        &in1[3 * in2[i]],
        _mm_mul_pd(
            _mm_set1_pd(d),
            _mm_sub_pd(r1, _mm_mul_pd(r, _mm_set1_pd(in9[in5[aux_3_1_tmp]])))));
    in1[3 * in2[i] + 2] = d * (c_in6[3 * aux_1_1 + 2] -
                               in9[in5[aux_3_1_tmp]] * in8[3 * aux_2_1 + 2]);
    aux_3_1_tmp += stride_0_1_tmp;
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
    aux_0_1 = aux_3_1_tmp;
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_9(coder::array<real_T, 2U> &in1,
                               const real_T in2[3],
                               const coder::array<real_T, 2U> &in3)
{
  __m128d r;
  coder::array<real_T, 2U> b_in1;
  coder::array<real_T, 2U> b_in2;
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  loop_ub = in3.size(1);
  b_in2.set_size(3, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    r = _mm_loadu_pd(&in2[0]);
    _mm_storeu_pd(&b_in2[3 * i], _mm_mul_pd(r, _mm_set1_pd(in3[i])));
    b_in2[3 * i + 2] = in2[2] * in3[i];
  }
  if (b_in2.size(1) == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = b_in2.size(1);
  }
  b_in1.set_size(3, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (b_in2.size(1) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r1;
    r = _mm_loadu_pd(&in1[3 * aux_0_1]);
    r1 = _mm_loadu_pd(&b_in2[3 * aux_1_1]);
    _mm_storeu_pd(&b_in1[3 * i], _mm_sub_pd(r, r1));
    b_in1[3 * i + 2] = in1[3 * aux_0_1 + 2] - b_in2[3 * aux_1_1 + 2];
    aux_1_1 += stride_1_1;
    aux_0_1 += stride_0_1;
  }
  in1.set_size(3, in1.size(1));
  loop_ub = b_in1.size(1);
  in1.set_size(in1.size(0), b_in1.size(1));
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[3 * i] = b_in1[3 * i];
    in1[3 * i + 1] = b_in1[3 * i + 1];
    in1[3 * i + 2] = b_in1[3 * i + 2];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static const mxArray *c_emlrt_marshallOut(const char_T u[27])
{
  static const int32_T b_iv[2]{1, 27};
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateCharArray(2, &b_iv[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 27, m, &u[0]);
  emlrtAssign(&y, m);
  return y;
}

static const mxArray *emlrt_marshallOut(const char_T u[17])
{
  static const int32_T b_iv[2]{1, 17};
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateCharArray(2, &b_iv[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 17, m, &u[0]);
  emlrtAssign(&y, m);
  return y;
}

static const mxArray *emlrt_marshallOut(const real_T u)
{
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateDoubleScalar(u);
  emlrtAssign(&y, m);
  return y;
}

static void plus(coder::array<real_T, 2U> &in1,
                 const coder::array<real_T, 2U> &in2)
{
  coder::array<real_T, 2U> b_in1;
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in2.size(1) == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = in2.size(1);
  }
  b_in1.set_size(3, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (in2.size(1) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    r = _mm_loadu_pd(&in1[3 * aux_0_1]);
    r1 = _mm_loadu_pd(&in2[3 * aux_1_1]);
    _mm_storeu_pd(&b_in1[3 * i], _mm_add_pd(r, r1));
    b_in1[3 * i + 2] = in1[3 * aux_0_1 + 2] + in2[3 * aux_1_1 + 2];
    aux_1_1 += stride_1_1;
    aux_0_1 += stride_0_1;
  }
  in1.set_size(3, in1.size(1));
  loop_ub = b_in1.size(1);
  in1.set_size(in1.size(0), b_in1.size(1));
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[3 * i] = b_in1[3 * i];
    in1[3 * i + 1] = b_in1[3 * i + 1];
    in1[3 * i + 2] = b_in1[3 * i + 2];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void auv_main_force_compiled(
    const real_T state[12], const real_T command_main_flap_deg[4],
    real_T P_geom_front_wing_span, real_T P_geom_front_wing_chord,
    real_T P_geom_front_wing_area_each, real_T P_geom_front_wing_thickness,
    boolean_T c_P_geom_front_wing_chord_follo, real_T P_geom_rear_wing_span,
    real_T P_geom_rear_wing_chord, real_T P_geom_rear_wing_area_each,
    real_T P_geom_rear_wing_thickness,
    boolean_T c_P_geom_rear_wing_chord_follow, const lc_struct_T &P_main_wings,
    const struct_T P_env, const db_struct_T P_buoy, const l_struct_T P_surface,
    const eb_struct_T &P_wave, real_T b_time, const real_T a_R[9],
    const real_T a_nu[6], const real_T a_nu_r[6], const qc_struct_T &a_geometry,
    const real_T a_normal[3], const real_T a_fold_rates[2], real_T tau[6])
{
  static const char_T cv1[27]{'V', '1', '4', ':', 'M', 'a', 'i', 'n', 'W',
                              'i', 'n', 'g', 'W', 'a', 'v', 'e', 'C', 'a',
                              'l', 'i', 'b', 'r', 'a', 't', 'i', 'o', 'n'};
  static const char_T b_cv[17]{'V', '1', '4', ':', 'M', 'a', 'i', 'n', 'F',
                               'l', 'a', 'p', 'R', 'a', 'n', 'g', 'e'};
  coder::array<real_T, 2U> CDdeep;
  coder::array<real_T, 2U> CLdeep;
  coder::array<real_T, 2U> CLmean_deep;
  coder::array<real_T, 2U> CLnear;
  coder::array<real_T, 2U> GDf;
  coder::array<real_T, 2U> U;
  coder::array<real_T, 2U> a;
  coder::array<real_T, 2U> alpha;
  coder::array<real_T, 2U> alpha0;
  coder::array<real_T, 2U> b_center;
  coder::array<real_T, 2U> b_flap_response;
  coder::array<real_T, 2U> b_relative_rotation;
  coder::array<real_T, 2U> couples;
  coder::array<real_T, 2U> deep_force;
  coder::array<real_T, 2U> deep_wave;
  coder::array<real_T, 2U> depth;
  coder::array<real_T, 2U> flap_response;
  coder::array<real_T, 2U> forces;
  coder::array<real_T, 2U> local;
  coder::array<real_T, 2U> near_force;
  coder::array<real_T, 2U> near_wave;
  coder::array<real_T, 2U> offsets;
  coder::array<real_T, 2U> phase;
  coder::array<real_T, 2U> points_b;
  coder::array<real_T, 2U> r7;
  coder::array<real_T, 2U> rdot;
  coder::array<real_T, 2U> s;
  coder::array<real_T, 2U> vl;
  coder::array<real_T, 2U> wn;
  coder::array<real_T, 1U> area_weights;
  coder::array<real_T, 1U> load_weights;
  coder::array<int32_T, 2U> r4;
  coder::array<int32_T, 2U> r5;
  coder::array<int32_T, 2U> r8;
  coder::array<int32_T, 1U> r6;
  coder::array<int32_T, 1U> r9;
  coder::array<boolean_T, 2U> active;
  coder::array<boolean_T, 2U> outside;
  cell_wrap_14 rotations[4];
  nc_struct_T geometry;
  real_T b_state[12];
  real_T positions[12];
  real_T rates[12];
  real_T b_rotations[9];
  real_T b_tau[6];
  real_T center[3];
  real_T center_velocity[3];
  real_T center_velocity_tmp[3];
  real_T local_center[3];
  real_T relative_rotation[3];
  real_T a_tmp;
  real_T b_P_main_wings;
  real_T d;
  real_T wave_absolute_omega_rad_s;
  real_T wave_amplitude_m;
  real_T wave_height_m;
  int32_T i;
  boolean_T b;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  positions[0] = a_geometry.r_fwl[0];
  positions[3] = a_geometry.r_fwr[0];
  positions[6] = a_geometry.r_rwl[0];
  positions[9] = a_geometry.r_rwr[0];
  rates[0] = a_geometry.rdot_fwl[0];
  rates[3] = a_geometry.rdot_fwr[0];
  rates[6] = a_geometry.rdot_rwl[0];
  rates[9] = a_geometry.rdot_rwr[0];
  positions[1] = a_geometry.r_fwl[1];
  positions[4] = a_geometry.r_fwr[1];
  positions[7] = a_geometry.r_rwl[1];
  positions[10] = a_geometry.r_rwr[1];
  rates[1] = a_geometry.rdot_fwl[1];
  rates[4] = a_geometry.rdot_fwr[1];
  rates[7] = a_geometry.rdot_rwl[1];
  rates[10] = a_geometry.rdot_rwr[1];
  positions[2] = a_geometry.r_fwl[2];
  positions[5] = a_geometry.r_fwr[2];
  positions[8] = a_geometry.r_rwl[2];
  positions[11] = a_geometry.r_rwr[2];
  rates[2] = a_geometry.rdot_fwl[2];
  rates[5] = a_geometry.rdot_fwr[2];
  rates[8] = a_geometry.rdot_rwl[2];
  rates[11] = a_geometry.rdot_rwr[2];
  std::copy(&a_geometry.R_wfl[0], &a_geometry.R_wfl[9], &rotations[0].f1[0]);
  std::copy(&a_geometry.R_wfr[0], &a_geometry.R_wfr[9], &rotations[1].f1[0]);
  std::copy(&a_geometry.R_wrl[0], &a_geometry.R_wrl[9], &rotations[2].f1[0]);
  std::copy(&a_geometry.R_wrr[0], &a_geometry.R_wrr[9], &rotations[3].f1[0]);
  for (i = 0; i < 6; i++) {
    tau[i] = 0.0;
  }
  b = coder::internal::b_strcmp(P_main_wings.flap.input_mode.data,
                                P_main_wings.flap.input_mode.size);
  b_P_main_wings = P_main_wings.deep_full_hc - P_main_wings.near_full_hc;
  a_tmp = 0.5 * P_env.rho;
  d = a_nu_r[2];
  center_velocity_tmp[0] = a_nu_r[0];
  center_velocity_tmp[1] = a_nu_r[1];
  center_velocity_tmp[2] = a_nu_r[2];
  for (int32_T j{0}; j < 4; j++) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    __m128d r3;
    real_T K;
    real_T Ldelta;
    real_T b_b;
    real_T d1;
    real_T delta;
    real_T delta_a;
    real_T flap_bound;
    real_T foil_area_each;
    real_T foil_chord;
    real_T foil_span;
    real_T foil_thickness;
    real_T fold_rate;
    real_T plane_speed;
    real_T slope;
    real_T theta_f;
    real_T variation;
    int32_T b_center_velocity_tmp;
    int32_T b_i;
    int32_T b_loop_ub;
    int32_T b_loop_ub_tmp;
    int32_T c_loop_ub_tmp;
    int32_T end_tmp;
    int32_T i1;
    int32_T loop_ub;
    int32_T loop_ub_tmp;
    int32_T nHigh;
    boolean_T c_quadratureP_main_wings_integr;
    boolean_T crosses_branch;
    boolean_T exitg1;
    boolean_T foil_chord_follows_arm;
    if (j + 1 <= 2) {
      fold_rate = -a_fold_rates[0];
      foil_span = P_geom_front_wing_span;
      foil_chord = P_geom_front_wing_chord;
      foil_area_each = P_geom_front_wing_area_each;
      foil_thickness = P_geom_front_wing_thickness;
      foil_chord_follows_arm = c_P_geom_front_wing_chord_follo;
    } else {
      fold_rate = a_fold_rates[1];
      foil_span = P_geom_rear_wing_span;
      foil_chord = P_geom_rear_wing_chord;
      foil_area_each = P_geom_rear_wing_area_each;
      foil_thickness = P_geom_rear_wing_thickness;
      foil_chord_follows_arm = c_P_geom_rear_wing_chord_follow;
    }
    b_b = foil_span / 2.0;
    //  Resolve strong local-flow gradients with the original dense rule.
    c_quadratureP_main_wings_integr = P_main_wings.integration.strip_enable;
    nHigh = 3 * j + 2;
    Ldelta = positions[nHigh];
    b_center_velocity_tmp = 3 * j + 1;
    plane_speed = positions[b_center_velocity_tmp];
    center_velocity[0] =
        (a_nu_r[0] + (Ldelta * a_nu[4] - plane_speed * a_nu[5])) + rates[3 * j];
    flap_bound = positions[3 * j];
    center_velocity[1] =
        (a_nu_r[1] + (flap_bound * a_nu[5] - Ldelta * a_nu[3])) +
        rates[b_center_velocity_tmp];
    center_velocity[2] =
        (a_nu_r[2] + (plane_speed * a_nu[3] - flap_bound * a_nu[4])) +
        rates[nHigh];
    center[0] = flap_bound;
    relative_rotation[0] = a_nu[3];
    center[1] = plane_speed;
    relative_rotation[1] = a_nu[4];
    center[2] = Ldelta;
    relative_rotation[2] = a_nu[5];
    if (foil_chord_follows_arm) {
      relative_rotation[1] = a_nu[4] + fold_rate;
    }
    variation = coder::b_norm(relative_rotation) *
                muDoubleScalarHypot(foil_chord, b_b) / 2.0;
    d1 = center_velocity[0];
    flap_bound = center_velocity[1];
    theta_f = center_velocity[2];
    for (end_tmp = 0; end_tmp < 3; end_tmp++) {
      local_center[end_tmp] = (rotations[j].f1[3 * end_tmp] * d1 +
                               rotations[j].f1[3 * end_tmp + 1] * flap_bound) +
                              rotations[j].f1[3 * end_tmp + 2] * theta_f;
    }
    plane_speed = muDoubleScalarHypot(local_center[0], local_center[2]);
    flap_bound =
        0.017453292519943295 * muDoubleScalarAbs(command_main_flap_deg[j]);
    if (b) {
      flap_bound += 0.017453292519943295 * P_main_wings.flap.amplitude_deg[j];
    }
    if ((variation > 0.0) &&
        ((muDoubleScalarAbs(
              muDoubleScalarAbs(
                  muDoubleScalarAtan2(local_center[2], local_center[0]) -
                  P_main_wings.alpha_zero_rad[j]) -
              P_main_wings.alpha_limit_rad[j]) <=
          muDoubleScalarAsin(muDoubleScalarMin(
              variation /
                  muDoubleScalarMax(plane_speed, 2.2204460492503131E-16),
              1.0)) +
              flap_bound) ||
         (local_center[0] <= variation) ||
         (muDoubleScalarAbs(plane_speed - P_main_wings.min_speed_m_s) <=
          variation))) {
      crosses_branch = true;
    } else {
      crosses_branch = false;
    }
    if ((variation > P_main_wings.integration.velocity_variation_limit *
                         muDoubleScalarMax(coder::b_norm(center_velocity),
                                           P_main_wings.min_speed_m_s)) ||
        crosses_branch) {
      c_quadratureP_main_wings_integr = false;
    }
    std::copy(&rotations[j].f1[0], &rotations[j].f1[9], &b_rotations[0]);
    center_velocity[0] = positions[3 * j];
    center_velocity[1] = positions[1 + 3 * j];
    center_velocity[2] = positions[2 + 3 * j];
    std::copy(&state[0], &state[12], &b_state[0]);
    local_center[0] = P_wave.direction_n[0];
    local_center[1] = P_wave.direction_n[1];
    local_center[2] = P_wave.direction_n[2];
    relative_rotation[0] = P_wave.reference_position_n[0];
    relative_rotation[1] = P_wave.reference_position_n[1];
    relative_rotation[2] = P_wave.reference_position_n[2];
    auv_main_quadrature_compiled(
        foil_span, foil_chord, foil_thickness, b_rotations, center_velocity,
        b_state, c_quadratureP_main_wings_integr,
        P_main_wings.integration.chord_subdivisions,
        P_main_wings.integration.span_subdivisions, P_buoy.waterline_depth,
        P_surface.enable, P_wave.height_m, P_wave.period_s, P_wave.wavelength_m,
        local_center, P_wave.phase0_rad, relative_rotation,
        P_wave.reference_time_s, b_time, P_main_wings.quarter_chord_offset_c[j],
        local, area_weights, load_weights, geometry);
    if (local.size(0) == 0) {
      local.set_size(1, 2);
      local[0] = 0.0;
      local[1] = 0.0;
      load_weights.set_size(1);
      load_weights[0] = 0.0;
      //  仅供离水诊断，不产生载荷。
    }
    loop_ub_tmp = local.size(0);
    flap_response.set_size(2, local.size(0));
    for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
      flap_response[2 * end_tmp] = local[end_tmp];
      flap_response[2 * end_tmp + 1] = local[end_tmp + local.size(0)];
    }
    b_flap_response.set_size(3, local.size(0));
    for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
      for (i1 = 0; i1 < 2; i1++) {
        b_flap_response[i1 + b_flap_response.size(0) * end_tmp] =
            flap_response[i1 + 2 * end_tmp];
      }
    }
    for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
      b_flap_response[b_flap_response.size(0) * end_tmp + 2] = 0.0;
    }
    coder::internal::blas::mtimes(rotations[j].f1, b_flap_response, offsets);
    loop_ub = offsets.size(1);
    points_b.set_size(3, offsets.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      r = _mm_loadu_pd(&center[0]);
      r1 = _mm_loadu_pd(&offsets[3 * end_tmp]);
      _mm_storeu_pd(&points_b[3 * end_tmp], _mm_add_pd(r, r1));
      points_b[3 * end_tmp + 2] = Ldelta + offsets[3 * end_tmp + 2];
    }
    coder::repmat(&rates[3 * j], static_cast<real_T>(local.size(0)), rdot);
    if (foil_chord_follows_arm) {
      center[0] = 0.0;
      center[1] = fold_rate;
      center[2] = 0.0;
      coder::repmat(center, static_cast<real_T>(local.size(0)), a);
      b_relative_rotation.set_size(3, a.size(1));
      if (a.size(1) != 0) {
        nHigh = 3 * (a.size(1) - 1) + 1;
        for (b_center_velocity_tmp = 1; b_center_velocity_tmp <= nHigh;
             b_center_velocity_tmp += 3) {
          i = b_center_velocity_tmp - 2;
          for (i1 = b_center_velocity_tmp; i1 <= i; i1 += 2) {
            r = _mm_loadu_pd(&a[i1]);
            r1 = _mm_loadu_pd(&offsets[i1 + 1]);
            r2 = _mm_loadu_pd(&a[i1 + 1]);
            r3 = _mm_loadu_pd(&offsets[i1]);
            _mm_storeu_pd(&b_relative_rotation[i1 - 1],
                          _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
            r = _mm_loadu_pd(&a[i1 + 1]);
            r1 = _mm_loadu_pd(&offsets[i1 - 1]);
            r2 = _mm_loadu_pd(&a[i1 - 1]);
            r3 = _mm_loadu_pd(&offsets[i1 + 1]);
            _mm_storeu_pd(&b_relative_rotation[i1],
                          _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
            r = _mm_loadu_pd(&a[i1 - 1]);
            r1 = _mm_loadu_pd(&offsets[i1]);
            r2 = _mm_loadu_pd(&a[i1]);
            r3 = _mm_loadu_pd(&offsets[i1 - 1]);
            _mm_storeu_pd(&b_relative_rotation[i1 + 1],
                          _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
          }
          for (i1 = b_center_velocity_tmp; i1 <= b_center_velocity_tmp; i1++) {
            d1 = a[i1 + 1];
            flap_bound = offsets[i1 + 1];
            b_relative_rotation[i1 - 1] = a[i1] * flap_bound - d1 * offsets[i1];
            theta_f = a[i1 - 1];
            plane_speed = offsets[i1 - 1];
            b_relative_rotation[i1] = d1 * plane_speed - theta_f * flap_bound;
            b_relative_rotation[i1 + 1] =
                theta_f * offsets[i1] - a[i1] * plane_speed;
          }
        }
      }
      if (rdot.size(1) == b_relative_rotation.size(1)) {
        loop_ub = 3 * rdot.size(1);
        rdot.set_size(3, rdot.size(1));
        nHigh = (loop_ub / 2) << 1;
        i = nHigh - 2;
        for (end_tmp = 0; end_tmp <= i; end_tmp += 2) {
          r = _mm_loadu_pd(&rdot[end_tmp]);
          r1 = _mm_loadu_pd(&b_relative_rotation[end_tmp]);
          _mm_storeu_pd(&rdot[end_tmp], _mm_add_pd(r, r1));
        }
        for (end_tmp = nHigh; end_tmp < loop_ub; end_tmp++) {
          rdot[end_tmp] = rdot[end_tmp] + b_relative_rotation[end_tmp];
        }
      } else {
        plus(rdot, b_relative_rotation);
      }
    }
    coder::repmat(&a_nu[3], static_cast<real_T>(local.size(0)), a);
    offsets.set_size(3, a.size(1));
    if (a.size(1) != 0) {
      nHigh = 3 * (a.size(1) - 1) + 1;
      for (b_center_velocity_tmp = 1; b_center_velocity_tmp <= nHigh;
           b_center_velocity_tmp += 3) {
        i = b_center_velocity_tmp - 2;
        for (i1 = b_center_velocity_tmp; i1 <= i; i1 += 2) {
          r = _mm_loadu_pd(&a[i1]);
          r1 = _mm_loadu_pd(&points_b[i1 + 1]);
          r2 = _mm_loadu_pd(&a[i1 + 1]);
          r3 = _mm_loadu_pd(&points_b[i1]);
          _mm_storeu_pd(&offsets[i1 - 1],
                        _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&a[i1 + 1]);
          r1 = _mm_loadu_pd(&points_b[i1 - 1]);
          r2 = _mm_loadu_pd(&a[i1 - 1]);
          r3 = _mm_loadu_pd(&points_b[i1 + 1]);
          _mm_storeu_pd(&offsets[i1],
                        _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&a[i1 - 1]);
          r1 = _mm_loadu_pd(&points_b[i1]);
          r2 = _mm_loadu_pd(&a[i1]);
          r3 = _mm_loadu_pd(&points_b[i1 - 1]);
          _mm_storeu_pd(&offsets[i1 + 1],
                        _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
        }
        for (i1 = b_center_velocity_tmp; i1 <= b_center_velocity_tmp; i1++) {
          d1 = a[i1 + 1];
          flap_bound = points_b[i1 + 1];
          offsets[i1 - 1] = a[i1] * flap_bound - d1 * points_b[i1];
          theta_f = a[i1 - 1];
          plane_speed = points_b[i1 - 1];
          offsets[i1] = d1 * plane_speed - theta_f * flap_bound;
          offsets[i1 + 1] = theta_f * points_b[i1] - a[i1] * plane_speed;
        }
      }
    }
    if (offsets.size(1) == rdot.size(1)) {
      loop_ub = rdot.size(1);
      a.set_size(3, rdot.size(1));
      for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
        r = _mm_loadu_pd(&center_velocity_tmp[0]);
        r1 = _mm_loadu_pd(&offsets[3 * end_tmp]);
        r2 = _mm_loadu_pd(&rdot[3 * end_tmp]);
        _mm_storeu_pd(&a[3 * end_tmp], _mm_add_pd(_mm_add_pd(r, r1), r2));
        a[3 * end_tmp + 2] =
            (d + offsets[3 * end_tmp + 2]) + rdot[3 * end_tmp + 2];
      }
      loop_ub = a.size(1);
      offsets.set_size(3, a.size(1));
      for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
        offsets[3 * end_tmp] = a[3 * end_tmp];
        offsets[3 * end_tmp + 1] = a[3 * end_tmp + 1];
        offsets[3 * end_tmp + 2] = a[3 * end_tmp + 2];
      }
      coder::internal::blas::b_mtimes(rotations[j].f1, offsets, vl);
    } else {
      binary_expand_op_21(vl, rotations, j, center_velocity_tmp, offsets, rdot);
    }
    loop_ub = vl.size(1);
    phase.set_size(1, vl.size(1));
    alpha0.set_size(1, vl.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      phase[end_tmp] = vl[3 * end_tmp];
      alpha0[end_tmp] = vl[3 * end_tmp + 2];
    }
    i = phase.size(1);
    b_i = alpha0.size(1);
    end_tmp = muIntScalarMin_sint32(i, b_i);
    U.set_size(1, end_tmp);
    for (b_center_velocity_tmp = 0; b_center_velocity_tmp < end_tmp;
         b_center_velocity_tmp++) {
      U[b_center_velocity_tmp] = muDoubleScalarHypot(
          phase[b_center_velocity_tmp], alpha0[b_center_velocity_tmp]);
    }
    phase.set_size(1, vl.size(1));
    alpha0.set_size(1, vl.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      phase[end_tmp] = vl[3 * end_tmp + 2];
      alpha0[end_tmp] = vl[3 * end_tmp];
    }
    i = phase.size(1);
    b_i = alpha0.size(1);
    end_tmp = muIntScalarMin_sint32(i, b_i);
    alpha.set_size(1, end_tmp);
    for (b_center_velocity_tmp = 0; b_center_velocity_tmp < end_tmp;
         b_center_velocity_tmp++) {
      alpha[b_center_velocity_tmp] = muDoubleScalarAtan2(
          phase[b_center_velocity_tmp], alpha0[b_center_velocity_tmp]);
    }
    relative_rotation[0] = state[0];
    relative_rotation[1] = state[1];
    relative_rotation[2] = state[2];
    coder::internal::blas::c_mtimes(a_R, points_b, offsets);
    loop_ub = offsets.size(1);
    b_relative_rotation.set_size(3, offsets.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      r = _mm_loadu_pd(&relative_rotation[0]);
      r1 = _mm_loadu_pd(&offsets[3 * end_tmp]);
      _mm_storeu_pd(&b_relative_rotation[3 * end_tmp], _mm_add_pd(r, r1));
      b_relative_rotation[3 * end_tmp + 2] =
          relative_rotation[2] + offsets[3 * end_tmp + 2];
    }
    loop_ub = b_relative_rotation.size(1);
    offsets.set_size(3, b_relative_rotation.size(1));
    b_loop_ub_tmp = 3 * b_relative_rotation.size(1);
    for (end_tmp = 0; end_tmp < b_loop_ub_tmp; end_tmp++) {
      offsets[end_tmp] = b_relative_rotation[end_tmp];
    }
    center[0] = P_main_wings.quarter_chord_offset_c[j] * foil_chord;
    r = _mm_loadu_pd(&rotations[j].f1[0]);
    r = _mm_mul_pd(r, _mm_set1_pd(center[0]));
    r1 = _mm_loadu_pd(&rotations[j].f1[3]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&rotations[j].f1[6]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&positions[3 * j]);
    r = _mm_add_pd(r1, r);
    _mm_storeu_pd(&center_velocity[0], r);
    center_velocity[2] =
        positions[2 + 3 * j] +
        ((center[0] * rotations[j].f1[2] + rotations[j].f1[5] * 0.0) +
         rotations[j].f1[8] * 0.0);
    d1 = center_velocity[0];
    flap_bound = center_velocity[1];
    theta_f = center_velocity[2];
    r = _mm_loadu_pd(&a_R[0]);
    r = _mm_mul_pd(r, _mm_set1_pd(d1));
    r1 = _mm_loadu_pd(&a_R[3]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(flap_bound));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&a_R[6]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(theta_f));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&state[0]);
    r = _mm_add_pd(r1, r);
    _mm_storeu_pd(&relative_rotation[0], r);
    relative_rotation[2] =
        state[2] + ((a_R[2] * d1 + a_R[5] * flap_bound) + a_R[8] * theta_f);
    foil_chord_follows_arm = auv_wave_compiled(
        relative_rotation, b_time, P_buoy.waterline_depth, P_wave.height_m,
        P_wave.period_s, P_wave.wavelength_m, P_wave.direction_n,
        P_wave.phase0_rad, P_wave.reference_position_n, P_wave.reference_time_s,
        wave_height_m, wave_amplitude_m, flap_bound, variation, plane_speed,
        wave_absolute_omega_rad_s, center);
    depth.set_size(1, b_relative_rotation.size(1));
    a.set_size(3, b_relative_rotation.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      depth[end_tmp] = offsets[3 * end_tmp + 2] - P_buoy.waterline_depth;
      r = _mm_loadu_pd(&offsets[3 * end_tmp]);
      r1 = _mm_loadu_pd(&relative_rotation[0]);
      _mm_storeu_pd(&a[3 * end_tmp], _mm_sub_pd(r, r1));
      a[3 * end_tmp + 2] = offsets[3 * end_tmp + 2] - relative_rotation[2];
    }
    b_loop_ub = a.size(1);
    offsets.set_size(3, a.size(1));
    for (end_tmp = 0; end_tmp < b_loop_ub; end_tmp++) {
      offsets[3 * end_tmp] = a[3 * end_tmp];
      offsets[3 * end_tmp + 1] = a[3 * end_tmp + 1];
      offsets[3 * end_tmp + 2] = a[3 * end_tmp + 2];
    }
    coder::internal::blas::d_mtimes(center, offsets, phase);
    phase.set_size(1, phase.size(1));
    b_loop_ub = phase.size(1) - 1;
    nHigh = (phase.size(1) / 2) << 1;
    i = nHigh - 2;
    for (end_tmp = 0; end_tmp <= i; end_tmp += 2) {
      r = _mm_loadu_pd(&phase[end_tmp]);
      _mm_storeu_pd(&phase[end_tmp], _mm_sub_pd(_mm_set1_pd(plane_speed), r));
    }
    for (end_tmp = nHigh; end_tmp <= b_loop_ub; end_tmp++) {
      phase[end_tmp] = plane_speed - phase[end_tmp];
    }
    s.set_size(1, b_relative_rotation.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      variation = (depth[end_tmp] / foil_chord - P_main_wings.near_full_hc) /
                  b_P_main_wings;
      s[end_tmp] = muDoubleScalarMin(muDoubleScalarMax(variation, 0.0), 1.0);
    }
    s.set_size(1, s.size(1));
    loop_ub = s.size(1) - 1;
    nHigh = (s.size(1) / 2) << 1;
    i = nHigh - 2;
    for (end_tmp = 0; end_tmp <= i; end_tmp += 2) {
      r = _mm_loadu_pd(&s[end_tmp]);
      _mm_storeu_pd(&s[end_tmp],
                    _mm_mul_pd(_mm_mul_pd(r, r),
                               _mm_sub_pd(_mm_set1_pd(3.0),
                                          _mm_mul_pd(_mm_set1_pd(2.0), r))));
    }
    for (end_tmp = nHigh; end_tmp <= loop_ub; end_tmp++) {
      d1 = s[end_tmp];
      d1 = d1 * d1 * (3.0 - 2.0 * d1);
      s[end_tmp] = d1;
    }
    loop_ub = s.size(1);
    wn.set_size(1, s.size(1));
    nHigh = (s.size(1) / 2) << 1;
    i = nHigh - 2;
    for (end_tmp = 0; end_tmp <= i; end_tmp += 2) {
      r = _mm_loadu_pd(&s[end_tmp]);
      _mm_storeu_pd(&wn[end_tmp], _mm_sub_pd(_mm_set1_pd(1.0), r));
    }
    for (end_tmp = nHigh; end_tmp < loop_ub; end_tmp++) {
      wn[end_tmp] = 1.0 - s[end_tmp];
    }
    variation = 0.017453292519943295 * command_main_flap_deg[j];
    delta_a = 0.0;
    theta_f = 0.0;
    if (b) {
      delta_a = 0.017453292519943295 * P_main_wings.flap.amplitude_deg[j];
      theta_f = 6.2831853071795862 * P_main_wings.flap.frequency_hz[j] *
                    (b_time - P_main_wings.flap.time_origin_s) +
                0.017453292519943295 * P_main_wings.flap.phase_deg[j];
    }
    if (!(muDoubleScalarAbs(57.295779513082323 * variation) +
              57.295779513082323 * delta_a <=
          P_main_wings.flap.limit_deg[j])) {
      b_error(emlrt_marshallOut(b_cv), b_emlrt_marshallOut(cv),
              emlrt_marshallOut(static_cast<real_T>(j) + 1.0), c_emlrtMCI);
    }
    delta = variation + delta_a * muDoubleScalarSin(theta_f);
    //  每片翼只计算一次整翼AR及襟翼效率；面元不作为独立有限翼。
    flap_bound = b_b * b_b / foil_area_each;
    slope = P_main_wings.lift_slope_scale[j] * 2.0 * 3.1415926535897931 *
            flap_bound /
            (muDoubleScalarSqrt(flap_bound * flap_bound + 4.0) + 2.0);
    plane_speed =
        muDoubleScalarAcos(2.0 * P_main_wings.flap_chord_ratio[j] - 1.0);
    fold_rate = (1.0 - (plane_speed - muDoubleScalarSin(plane_speed)) /
                           3.1415926535897931) *
                P_main_wings.flap_span_ratio[j] *
                P_main_wings.flap_efficiency[j];
    Ldelta = slope * fold_rate;
    K = 1.0 /
        (3.1415926535897931 * P_main_wings.oswald_efficiency[j] * flap_bound);
    loop_ub = alpha.size(1);
    alpha0.set_size(1, alpha.size(1));
    foil_span = P_main_wings.alpha_zero_rad[j];
    nHigh = (alpha.size(1) / 2) << 1;
    i = nHigh - 2;
    for (end_tmp = 0; end_tmp <= i; end_tmp += 2) {
      r = _mm_loadu_pd(&alpha[end_tmp]);
      _mm_storeu_pd(&alpha0[end_tmp], _mm_sub_pd(r, _mm_set1_pd(foil_span)));
    }
    for (end_tmp = nHigh; end_tmp < loop_ub; end_tmp++) {
      alpha0[end_tmp] = alpha[end_tmp] - foil_span;
    }
    loop_ub = alpha0.size(1);
    GDf.set_size(1, alpha0.size(1));
    nHigh = (alpha0.size(1) / 2) << 1;
    b_center_velocity_tmp = nHigh - 2;
    for (end_tmp = 0; end_tmp <= b_center_velocity_tmp; end_tmp += 2) {
      r = _mm_loadu_pd(&alpha0[end_tmp]);
      _mm_storeu_pd(&GDf[end_tmp], _mm_mul_pd(_mm_set1_pd(slope), r));
    }
    for (end_tmp = nHigh; end_tmp < loop_ub; end_tmp++) {
      GDf[end_tmp] = slope * alpha0[end_tmp];
    }
    loop_ub = GDf.size(1);
    CLmean_deep.set_size(1, GDf.size(1));
    plane_speed = Ldelta * variation;
    foil_span = P_main_wings.CL_limit[j];
    CLdeep.set_size(1, GDf.size(1));
    flap_bound = Ldelta * delta;
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      d1 = GDf[end_tmp];
      CLmean_deep[end_tmp] = muDoubleScalarMin(
          muDoubleScalarMax(d1 + plane_speed, -foil_span), foil_span);
      CLdeep[end_tmp] = muDoubleScalarMin(
          muDoubleScalarMax(d1 + flap_bound, -foil_span), foil_span);
    }
    CDdeep.set_size(1, GDf.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      variation = CLdeep[end_tmp];
      CDdeep[end_tmp] = P_main_wings.CD0[j] + K * (variation * variation);
    }
    alpha0.set_size(1, alpha0.size(1));
    fold_rate *= delta;
    b_loop_ub = alpha0.size(1) - 1;
    for (end_tmp = 0; end_tmp <= b_center_velocity_tmp; end_tmp += 2) {
      r = _mm_loadu_pd(&alpha0[end_tmp]);
      _mm_storeu_pd(&alpha0[end_tmp], _mm_add_pd(r, _mm_set1_pd(fold_rate)));
    }
    for (end_tmp = nHigh; end_tmp <= b_loop_ub; end_tmp++) {
      alpha0[end_tmp] = alpha0[end_tmp] + fold_rate;
    }
    b_i = alpha0.size(1);
    GDf.set_size(1, alpha0.size(1));
    for (b_center_velocity_tmp = 0; b_center_velocity_tmp < b_i;
         b_center_velocity_tmp++) {
      GDf[b_center_velocity_tmp] =
          muDoubleScalarAbs(alpha0[b_center_velocity_tmp]);
    }
    if (GDf.size(1) == vl.size(1)) {
      outside.set_size(1, alpha0.size(1));
      for (end_tmp = 0; end_tmp < b_i; end_tmp++) {
        outside[end_tmp] = ((GDf[end_tmp] > P_main_wings.alpha_limit_rad[j]) ||
                            (vl[3 * end_tmp] <= 0.0));
      }
    } else {
      binary_expand_op_20(outside, GDf, P_main_wings, j, vl);
    }
    b_center_velocity_tmp = outside.size(1);
    nHigh = 0;
    for (i = 0; i < b_center_velocity_tmp; i++) {
      if (outside[i]) {
        nHigh++;
      }
    }
    r4.set_size(1, nHigh);
    i1 = 0;
    for (i = 0; i < b_center_velocity_tmp; i++) {
      if (outside[i]) {
        r4[i1] = i;
        i1++;
      }
    }
    b_loop_ub_tmp = r4.size(1);
    GDf.set_size(1, r4.size(1));
    for (end_tmp = 0; end_tmp < b_loop_ub_tmp; end_tmp++) {
      GDf[end_tmp] = 2.0 * alpha[r4[end_tmp]];
    }
    flap_bound = 0.5 * P_main_wings.CD90[j];
    for (b_center_velocity_tmp = 0; b_center_velocity_tmp < b_loop_ub_tmp;
         b_center_velocity_tmp++) {
      GDf[b_center_velocity_tmp] =
          muDoubleScalarSin(GDf[b_center_velocity_tmp]);
    }
    c_loop_ub_tmp = GDf.size(1) - 1;
    for (end_tmp = 0; end_tmp <= c_loop_ub_tmp; end_tmp++) {
      CLdeep[r4[end_tmp]] = flap_bound * GDf[end_tmp];
    }
    alpha0.set_size(1, r4.size(1));
    for (b_center_velocity_tmp = 0; b_center_velocity_tmp < b_loop_ub_tmp;
         b_center_velocity_tmp++) {
      alpha0[b_center_velocity_tmp] =
          muDoubleScalarSin(alpha[r4[b_center_velocity_tmp]]);
    }
    for (end_tmp = 0; end_tmp <= c_loop_ub_tmp; end_tmp++) {
      variation = alpha0[end_tmp];
      CDdeep[r4[end_tmp]] =
          P_main_wings.CD0[j] + P_main_wings.CD90[j] * (variation * variation);
    }
    variation = P_main_wings.near.gain_Lf[j];
    GDf.set_size(1, 1);
    d1 = P_main_wings.near.gain_Df[j];
    GDf[0] = d1;
    if (muDoubleScalarIsNaN(variation)) {
      variation = P_main_wings.near.lift_scale[j] * Ldelta;
    }
    c_quadratureP_main_wings_integr = muDoubleScalarIsNaN(d1);
    if (coder::internal::ifWhileCond(
            (const boolean_T *)&c_quadratureP_main_wings_integr)) {
      flap_bound = P_main_wings.near.drag_scale[j] * 2.0 * K;
      GDf.set_size(1, loop_ub);
      nHigh = (CLmean_deep.size(1) / 2) << 1;
      i = nHigh - 2;
      for (end_tmp = 0; end_tmp <= i; end_tmp += 2) {
        r = _mm_loadu_pd(&CLmean_deep[end_tmp]);
        _mm_storeu_pd(&GDf[end_tmp],
                      _mm_mul_pd(_mm_mul_pd(_mm_set1_pd(flap_bound), r),
                                 _mm_set1_pd(Ldelta)));
      }
      for (end_tmp = nHigh; end_tmp < loop_ub; end_tmp++) {
        GDf[end_tmp] = flap_bound * CLmean_deep[end_tmp] * Ldelta;
      }
    }
    b_b = muDoubleScalarSin(theta_f + P_main_wings.near.phase_Lf_rad[j]);
    plane_speed =
        muDoubleScalarSin(theta_f + P_main_wings.near.phase_Df_rad[j]);
    if (local.size(0) == GDf.size(1)) {
      flap_response.set_size(2, local.size(0));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        flap_response[2 * end_tmp] = delta_a * (variation * b_b);
      }
      b_loop_ub = GDf.size(1);
      for (end_tmp = 0; end_tmp < b_loop_ub; end_tmp++) {
        flap_response[2 * end_tmp + 1] = delta_a * (GDf[end_tmp] * plane_speed);
      }
    } else {
      binary_expand_op_19(flap_response, delta_a, variation, b_b, local, GDf,
                          plane_speed);
    }
    b_loop_ub = local.size(0);
    near_wave.set_size(2, local.size(0));
    loop_ub_tmp = local.size(0) << 1;
    deep_wave.set_size(2, local.size(0));
    for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
      near_wave[end_tmp] = 0.0;
      deep_wave[end_tmp] = 0.0;
    }
    if (load_weights.size(0) == U.size(1)) {
      nHigh = load_weights.size(0);
      active.set_size(1, load_weights.size(0));
      for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
        active[end_tmp] = ((load_weights[end_tmp] > 0.0) &&
                           (U[end_tmp] > P_main_wings.min_speed_m_s) &&
                           P_main_wings.enable[j]);
      }
    } else {
      binary_expand_op_18(active, load_weights, U, P_main_wings, j);
    }
    if (foil_chord_follows_arm) {
      foil_chord_follows_arm = false;
      nHigh = 1;
      exitg1 = false;
      while ((!exitg1) && (nHigh <= active.size(1))) {
        if (active[nHigh - 1]) {
          foil_chord_follows_arm = true;
          exitg1 = true;
        } else {
          nHigh++;
        }
      }
      if (foil_chord_follows_arm) {
        //  将整翼标量增益作为局部系数密度近似，按各点波相位分配；仍需CFD校核空间分布。
        coder::repmat(&a_nu[3], static_cast<real_T>(local.size(0)), a);
        offsets.set_size(3, a.size(1));
        if (a.size(1) != 0) {
          nHigh = 3 * (a.size(1) - 1) + 1;
          for (b_center_velocity_tmp = 1; b_center_velocity_tmp <= nHigh;
               b_center_velocity_tmp += 3) {
            i = b_center_velocity_tmp - 2;
            for (i1 = b_center_velocity_tmp; i1 <= i; i1 += 2) {
              r = _mm_loadu_pd(&a[i1]);
              r1 = _mm_loadu_pd(&points_b[i1 + 1]);
              r2 = _mm_loadu_pd(&a[i1 + 1]);
              r3 = _mm_loadu_pd(&points_b[i1]);
              _mm_storeu_pd(&offsets[i1 - 1],
                            _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
              r = _mm_loadu_pd(&a[i1 + 1]);
              r1 = _mm_loadu_pd(&points_b[i1 - 1]);
              r2 = _mm_loadu_pd(&a[i1 - 1]);
              r3 = _mm_loadu_pd(&points_b[i1 + 1]);
              _mm_storeu_pd(&offsets[i1],
                            _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
              r = _mm_loadu_pd(&a[i1 - 1]);
              r1 = _mm_loadu_pd(&points_b[i1]);
              r2 = _mm_loadu_pd(&a[i1]);
              r3 = _mm_loadu_pd(&points_b[i1 - 1]);
              _mm_storeu_pd(&offsets[i1 + 1],
                            _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
            }
            for (i1 = b_center_velocity_tmp; i1 <= b_center_velocity_tmp;
                 i1++) {
              d1 = a[i1 + 1];
              flap_bound = points_b[i1 + 1];
              offsets[i1 - 1] = a[i1] * flap_bound - d1 * points_b[i1];
              theta_f = a[i1 - 1];
              plane_speed = points_b[i1 - 1];
              offsets[i1] = d1 * plane_speed - theta_f * flap_bound;
              offsets[i1 + 1] = theta_f * points_b[i1] - a[i1] * plane_speed;
            }
          }
        }
        if (offsets.size(1) == rdot.size(1)) {
          nHigh = rdot.size(1);
          a.set_size(3, rdot.size(1));
          for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
            r = _mm_loadu_pd(&offsets[3 * end_tmp]);
            r1 = _mm_loadu_pd(&rdot[3 * end_tmp]);
            _mm_storeu_pd(
                &a[3 * end_tmp],
                _mm_add_pd(_mm_add_pd(_mm_loadu_pd(&a_nu[0]), r), r1));
            a[3 * end_tmp + 2] =
                (a_nu[2] + offsets[3 * end_tmp + 2]) + rdot[3 * end_tmp + 2];
          }
          nHigh = a.size(1);
          rdot.set_size(3, a.size(1));
          for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
            rdot[3 * end_tmp] = a[3 * end_tmp];
            rdot[3 * end_tmp + 1] = a[3 * end_tmp + 1];
            rdot[3 * end_tmp + 2] = a[3 * end_tmp + 2];
          }
          coder::internal::blas::c_mtimes(a_R, rdot, offsets);
        } else {
          binary_expand_op_17(offsets, a_R, a_nu, rdot);
        }
        coder::internal::blas::d_mtimes(center, offsets, b_center);
        if (active.size(1) == 1) {
          i = wn.size(1);
        } else {
          i = active.size(1);
        }
        if ((active.size(1) == wn.size(1)) && (i == outside.size(1))) {
          nHigh = active.size(1) - 1;
          outside.set_size(1, active.size(1));
          for (end_tmp = 0; end_tmp <= nHigh; end_tmp++) {
            outside[end_tmp] =
                (active[end_tmp] && (wn[end_tmp] > 0.0) && (!outside[end_tmp]));
          }
        } else {
          binary_expand_op_16(outside, active, wn);
        }
        foil_chord_follows_arm = false;
        nHigh = 1;
        exitg1 = false;
        while ((!exitg1) && (nHigh <= outside.size(1))) {
          if (outside[nHigh - 1]) {
            foil_chord_follows_arm = true;
            exitg1 = true;
          } else {
            nHigh++;
          }
        }
        if (foil_chord_follows_arm) {
          boolean_T bv[2];
          plane_speed = P_main_wings.near.gain_Lw[j];
          flap_bound = P_main_wings.near.gain_Dw[j];
          bv[0] = ((!muDoubleScalarIsInf(plane_speed)) &&
                   (!muDoubleScalarIsNaN(plane_speed)));
          bv[1] = ((!muDoubleScalarIsInf(flap_bound)) &&
                   (!muDoubleScalarIsNaN(flap_bound)));
          if (!coder::all(bv)) {
            b_error(c_emlrt_marshallOut(cv1), b_emlrt_marshallOut(cv),
                    d_emlrtMCI);
          }
          end_tmp = outside.size(1);
          nHigh = 0;
          for (i = 0; i < end_tmp; i++) {
            if (outside[i]) {
              nHigh++;
            }
          }
          r6.set_size(nHigh);
          i1 = 0;
          nHigh = 0;
          for (i = 0; i < end_tmp; i++) {
            if (outside[i]) {
              r6[i1] = i;
              nHigh = i1 + 1;
              i1++;
            }
          }
          alpha0.set_size(1, nHigh);
          i1 = 0;
          for (i = 0; i < end_tmp; i++) {
            if (outside[i]) {
              alpha0[i1] = phase[i] + P_main_wings.near.phase_Lw_rad[j];
              i1++;
            }
          }
          b_i = alpha0.size(1);
          for (b_center_velocity_tmp = 0; b_center_velocity_tmp < b_i;
               b_center_velocity_tmp++) {
            alpha0[b_center_velocity_tmp] =
                muDoubleScalarSin(alpha0[b_center_velocity_tmp]);
          }
          nHigh = 0;
          for (i = 0; i < end_tmp; i++) {
            if (outside[i]) {
              nHigh++;
            }
          }
          GDf.set_size(1, nHigh);
          i1 = 0;
          for (i = 0; i < end_tmp; i++) {
            if (outside[i]) {
              GDf[i1] = phase[i] + P_main_wings.near.phase_Dw_rad[j];
              i1++;
            }
          }
          nHigh = GDf.size(1);
          for (b_center_velocity_tmp = 0; b_center_velocity_tmp < nHigh;
               b_center_velocity_tmp++) {
            GDf[b_center_velocity_tmp] =
                muDoubleScalarSin(GDf[b_center_velocity_tmp]);
          }
          flap_bound = wave_height_m / foil_chord;
          for (end_tmp = 0; end_tmp < b_i; end_tmp++) {
            near_wave[2 * r6[end_tmp]] =
                flap_bound * (P_main_wings.near.gain_Lw[j] * alpha0[end_tmp]);
          }
          for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
            near_wave[2 * r6[end_tmp] + 1] =
                flap_bound * (P_main_wings.near.gain_Dw[j] * GDf[end_tmp]);
          }
        }
        b_center_velocity_tmp = active.size(1);
        nHigh = 0;
        for (i = 0; i < b_center_velocity_tmp; i++) {
          if (active[i]) {
            nHigh++;
          }
        }
        r5.set_size(1, nHigh);
        i1 = 0;
        for (i = 0; i < b_center_velocity_tmp; i++) {
          if (active[i]) {
            r5[i1] = i;
            i1++;
          }
        }
        plane_speed = slope * wave_amplitude_m * wave_absolute_omega_rad_s;
        flap_bound = -coder::b_norm(center);
        loop_ub_tmp = r5.size(1);
        r7.set_size(1, r5.size(1));
        for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
          variation = depth[r5[end_tmp]];
          r7[end_tmp] = flap_bound * muDoubleScalarMax(variation, 0.0);
        }
        alpha0.set_size(1, r5.size(1));
        for (b_center_velocity_tmp = 0; b_center_velocity_tmp < loop_ub_tmp;
             b_center_velocity_tmp++) {
          r7[b_center_velocity_tmp] =
              muDoubleScalarExp(r7[b_center_velocity_tmp]);
          alpha0[b_center_velocity_tmp] =
              muDoubleScalarCos(phase[r5[b_center_velocity_tmp]]);
        }
        if (r5.size(1) == alpha0.size(1)) {
          GDf.set_size(1, r5.size(1));
          for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
            GDf[end_tmp] =
                plane_speed / U[r5[end_tmp]] * r7[end_tmp] * alpha0[end_tmp];
          }
        } else {
          binary_expand_op_15(GDf, plane_speed, U, r5, r7, alpha0);
        }
        flap_bound = 2.0 * K;
        loop_ub_tmp = r5.size(1);
        r6.set_size(r5.size(1));
        for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
          r6[end_tmp] = r5[end_tmp];
        }
        if (r5.size(1) == GDf.size(1)) {
          nHigh = GDf.size(1);
          for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
            deep_wave[2 * r6[end_tmp]] = GDf[end_tmp];
          }
          for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
            deep_wave[2 * r6[end_tmp] + 1] =
                flap_bound * CLmean_deep[r5[end_tmp]] * GDf[end_tmp];
          }
        } else {
          binary_expand_op_14(deep_wave, r6, GDf, flap_bound, CLmean_deep, r5);
        }
      }
    }
    if (CLmean_deep.size(1) == 1) {
      i = flap_response.size(1);
    } else {
      i = CLmean_deep.size(1);
    }
    if ((CLmean_deep.size(1) == flap_response.size(1)) &&
        (i == near_wave.size(1))) {
      nHigh = CLmean_deep.size(1);
      CLnear.set_size(1, CLmean_deep.size(1));
      for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
        CLnear[end_tmp] =
            ((P_main_wings.near.lift_scale[j] * CLmean_deep[end_tmp] +
              P_main_wings.near.mean_CL_offset[j]) +
             flap_response[2 * end_tmp]) +
            near_wave[2 * end_tmp];
      }
    } else {
      binary_expand_op_13(CLnear, P_main_wings, j, CLmean_deep, flap_response,
                          near_wave);
    }
    if (CLmean_deep.size(1) == 1) {
      i = flap_response.size(1);
    } else {
      i = CLmean_deep.size(1);
    }
    if ((CLmean_deep.size(1) == flap_response.size(1)) &&
        (i == near_wave.size(1))) {
      nHigh = CLmean_deep.size(1);
      phase.set_size(1, CLmean_deep.size(1));
      for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
        variation = CLmean_deep[end_tmp];
        phase[end_tmp] =
            ((P_main_wings.near.drag_scale[j] *
                  (P_main_wings.CD0[j] + K * (variation * variation)) +
              P_main_wings.near.mean_CD_offset[j]) +
             flap_response[2 * end_tmp + 1]) +
            near_wave[2 * end_tmp + 1];
      }
    } else {
      binary_expand_op_12(phase, P_main_wings, j, K, CLmean_deep, flap_response,
                          near_wave);
    }
    if (CLdeep.size(1) == deep_wave.size(1)) {
      CLdeep.set_size(1, CLdeep.size(1));
      for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
        CLdeep[end_tmp] = CLdeep[end_tmp] + deep_wave[2 * end_tmp];
      }
    } else {
      binary_expand_op_11(CLdeep, deep_wave);
    }
    if (CDdeep.size(1) == deep_wave.size(1)) {
      CDdeep.set_size(1, CDdeep.size(1));
      for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
        CDdeep[end_tmp] = CDdeep[end_tmp] + deep_wave[2 * end_tmp + 1];
      }
    } else {
      binary_expand_op_10(CDdeep, deep_wave);
    }
    for (end_tmp = 0; end_tmp <= c_loop_ub_tmp; end_tmp++) {
      i1 = r4[end_tmp];
      CLnear[i1] = CLdeep[i1];
    }
    for (end_tmp = 0; end_tmp <= c_loop_ub_tmp; end_tmp++) {
      i1 = r4[end_tmp];
      phase[i1] = CDdeep[i1];
    }
    loop_ub = U.size(1);
    GDf.set_size(1, U.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      GDf[end_tmp] = U[end_tmp];
    }
    if (!muDoubleScalarIsNaN(P_main_wings.reference_speed_m_s)) {
      GDf.set_size(1, local.size(0));
      for (end_tmp = 0; end_tmp < b_loop_ub; end_tmp++) {
        GDf[end_tmp] = P_main_wings.reference_speed_m_s;
      }
    }
    b_loop_ub = GDf.size(1);
    alpha.set_size(1, GDf.size(1));
    for (end_tmp = 0; end_tmp < b_loop_ub; end_tmp++) {
      variation = GDf[end_tmp];
      alpha[end_tmp] = a_tmp * (variation * variation);
    }
    depth.set_size(1, U.size(1));
    for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
      variation = U[end_tmp];
      depth[end_tmp] = a_tmp * (variation * variation);
    }
    plane_speed =
        P_main_wings.CM0[j] + P_main_wings.CM_delta_per_rad[j] * delta;
    near_force.set_size(3, local.size(0));
    loop_ub_tmp = 3 * local.size(0);
    deep_force.set_size(3, local.size(0));
    forces.set_size(3, local.size(0));
    couples.set_size(3, local.size(0));
    for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
      near_force[end_tmp] = 0.0;
      deep_force[end_tmp] = 0.0;
      forces[end_tmp] = 0.0;
      couples[end_tmp] = 0.0;
    }
    foil_chord_follows_arm = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= active.size(1))) {
      if (active[nHigh - 1]) {
        foil_chord_follows_arm = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
    if (foil_chord_follows_arm) {
      end_tmp = active.size(1);
      nHigh = 0;
      for (i = 0; i < end_tmp; i++) {
        if (active[i]) {
          nHigh++;
        }
      }
      r8.set_size(1, nHigh);
      i1 = 0;
      for (i = 0; i < end_tmp; i++) {
        if (active[i]) {
          r8[i1] = i;
          i1++;
        }
      }
      if (active.size(1) == 0) {
        nHigh = 0;
      } else {
        nHigh = active[0];
        for (b_center_velocity_tmp = 2; b_center_velocity_tmp <= end_tmp;
             b_center_velocity_tmp++) {
          nHigh += active[b_center_velocity_tmp - 1];
        }
      }
      loop_ub_tmp = r8.size(1);
      GDf.set_size(1, r8.size(1));
      alpha0.set_size(1, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        i1 = r8[end_tmp];
        GDf[end_tmp] = vl[3 * i1];
        alpha0[end_tmp] = vl[3 * i1 + 2];
      }
      r = _mm_loadu_pd(&rotations[j].f1[0]);
      r1 = _mm_set1_pd(-1.0);
      _mm_storeu_pd(&b_rotations[0], _mm_mul_pd(r, r1));
      r = _mm_loadu_pd(&rotations[j].f1[2]);
      _mm_storeu_pd(&b_rotations[2], _mm_mul_pd(r, r1));
      r = _mm_loadu_pd(&rotations[j].f1[4]);
      _mm_storeu_pd(&b_rotations[4], _mm_mul_pd(r, r1));
      r = _mm_loadu_pd(&rotations[j].f1[6]);
      _mm_storeu_pd(&b_rotations[6], _mm_mul_pd(r, r1));
      b_rotations[8] = -rotations[j].f1[8];
      b_relative_rotation.set_size(3, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        b_relative_rotation[3 * end_tmp] = GDf[end_tmp];
      }
      for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
        b_relative_rotation[3 * end_tmp + 1] = 0.0;
      }
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        b_relative_rotation[3 * end_tmp + 2] = alpha0[end_tmp];
      }
      coder::internal::blas::c_mtimes(b_rotations, b_relative_rotation,
                                      offsets);
      GDf.set_size(1, r8.size(1));
      alpha0.set_size(1, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        i1 = r8[end_tmp];
        GDf[end_tmp] = vl[3 * i1 + 2];
        alpha0[end_tmp] = -vl[3 * i1];
      }
      b_relative_rotation.set_size(3, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        b_relative_rotation[3 * end_tmp] = GDf[end_tmp];
      }
      for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
        b_relative_rotation[3 * end_tmp + 1] = 0.0;
      }
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        b_relative_rotation[3 * end_tmp + 2] = alpha0[end_tmp];
      }
      coder::internal::blas::c_mtimes(rotations[j].f1, b_relative_rotation, a);
      GDf.set_size(1, r8.size(1));
      alpha0.set_size(1, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        i1 = r8[end_tmp];
        GDf[end_tmp] = vl[3 * i1];
        alpha0[end_tmp] = vl[3 * i1 + 2];
      }
      b_relative_rotation.set_size(3, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        b_relative_rotation[3 * end_tmp] = GDf[end_tmp];
      }
      for (end_tmp = 0; end_tmp < nHigh; end_tmp++) {
        b_relative_rotation[3 * end_tmp + 1] = 0.0;
      }
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        b_relative_rotation[3 * end_tmp + 2] = alpha0[end_tmp];
      }
      coder::internal::blas::c_mtimes(rotations[j].f1, b_relative_rotation,
                                      rdot);
      coder::internal::blas::d_mtimes(a_normal, rdot, GDf);
      if (rdot.size(1) == GDf.size(1)) {
        loop_ub = GDf.size(1);
        rdot.set_size(3, GDf.size(1));
        for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
          r = _mm_loadu_pd(&rdot[3 * end_tmp]);
          _mm_storeu_pd(
              &rdot[3 * end_tmp],
              _mm_sub_pd(r, _mm_add_pd(_mm_set1_pd(0.0),
                                       _mm_mul_pd(_mm_loadu_pd(&a_normal[0]),
                                                  _mm_set1_pd(GDf[end_tmp])))));
          rdot[3 * end_tmp + 2] =
              rdot[3 * end_tmp + 2] - a_normal[2] * GDf[end_tmp];
        }
      } else {
        binary_expand_op_9(rdot, a_normal, GDf);
      }
      coder::vecnorm(rdot, r7);
      if (rdot.size(1) == r7.size(1)) {
        loop_ub = rdot.size(1);
        b_relative_rotation.set_size(3, rdot.size(1));
        for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
          r = _mm_loadu_pd(&rdot[3 * end_tmp]);
          variation = r7[end_tmp];
          d1 = muDoubleScalarMax(variation, 2.2204460492503131E-16);
          _mm_storeu_pd(&b_relative_rotation[3 * end_tmp],
                        _mm_div_pd(r, _mm_set1_pd(d1)));
          b_relative_rotation[3 * end_tmp + 2] = rdot[3 * end_tmp + 2] / d1;
        }
        rdot.set_size(3, b_relative_rotation.size(1));
        c_loop_ub_tmp = 3 * b_relative_rotation.size(1);
        for (end_tmp = 0; end_tmp < c_loop_ub_tmp; end_tmp++) {
          rdot[end_tmp] = b_relative_rotation[end_tmp];
        }
      } else {
        binary_expand_op_8(rdot, r7);
      }
      r6.set_size(r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        r6[end_tmp] = r8[end_tmp];
      }
      if (rdot.size(1) == 1) {
        end_tmp = r8.size(1);
      } else {
        end_tmp = rdot.size(1);
      }
      if (r8.size(1) == 1) {
        i = end_tmp;
      } else {
        i = r8.size(1);
      }
      if ((rdot.size(1) == r8.size(1)) && (r8.size(1) == end_tmp) &&
          (r8.size(1) == i)) {
        _mm_storeu_pd(&center[0], _mm_mul_pd(_mm_loadu_pd(&a_normal[0]), r1));
        center[2] = -a_normal[2];
        for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
          i1 = r8[end_tmp];
          r = _mm_loadu_pd(&center[0]);
          r1 = _mm_loadu_pd(&rdot[3 * end_tmp]);
          d1 = foil_area_each * alpha[i1];
          _mm_storeu_pd(
              &near_force[3 * r6[end_tmp]],
              _mm_mul_pd(_mm_set1_pd(d1),
                         _mm_sub_pd(_mm_mul_pd(r, _mm_set1_pd(CLnear[i1])),
                                    _mm_mul_pd(r1, _mm_set1_pd(phase[i1])))));
          near_force[3 * r6[end_tmp] + 2] =
              d1 * (center[2] * CLnear[i1] - phase[i1] * rdot[3 * end_tmp + 2]);
        }
      } else {
        binary_expand_op_7(near_force, r6, foil_area_each, alpha, r8, a_normal,
                           CLnear, rdot, phase);
      }
      if (a.size(1) == 1) {
        end_tmp = r8.size(1);
      } else {
        end_tmp = a.size(1);
      }
      if (offsets.size(1) == 1) {
        i1 = r8.size(1);
      } else {
        i1 = offsets.size(1);
      }
      if (end_tmp == 1) {
        nHigh = r8.size(1);
      } else {
        nHigh = end_tmp;
      }
      if (i1 == 1) {
        b_center_velocity_tmp = r8.size(1);
      } else {
        b_center_velocity_tmp = i1;
      }
      if (nHigh == 1) {
        i = b_center_velocity_tmp;
      } else {
        i = nHigh;
      }
      if ((a.size(1) == r8.size(1)) && (end_tmp == r8.size(1)) &&
          (offsets.size(1) == r8.size(1)) && (i1 == r8.size(1)) &&
          (nHigh == b_center_velocity_tmp) && (r8.size(1) == i)) {
        loop_ub = r6.size(0);
        for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
          i1 = r8[end_tmp];
          r = _mm_loadu_pd(&a[3 * end_tmp]);
          r1 = _mm_loadu_pd(&offsets[3 * end_tmp]);
          r2 = _mm_set1_pd(U[i1]);
          d1 = foil_area_each * depth[i1];
          _mm_storeu_pd(
              &deep_force[3 * r6[end_tmp]],
              _mm_mul_pd(_mm_set1_pd(d1),
                         _mm_add_pd(_mm_mul_pd(_mm_div_pd(r, r2),
                                               _mm_set1_pd(CLdeep[i1])),
                                    _mm_mul_pd(_mm_div_pd(r1, r2),
                                               _mm_set1_pd(CDdeep[i1])))));
          deep_force[3 * r6[end_tmp] + 2] =
              d1 * (a[3 * end_tmp + 2] / U[i1] * CLdeep[i1] +
                    offsets[3 * end_tmp + 2] / U[i1] * CDdeep[i1]);
        }
      } else {
        binary_expand_op_6(deep_force, r6, foil_area_each, depth, r8, a, U,
                           CLdeep, offsets, CDdeep);
      }
      r9.set_size(r4.size(1));
      b_relative_rotation.set_size(3, r4.size(1));
      for (end_tmp = 0; end_tmp < b_loop_ub_tmp; end_tmp++) {
        r9[end_tmp] = r4[end_tmp];
        b_relative_rotation[3 * end_tmp] = deep_force[3 * r4[end_tmp]];
        b_relative_rotation[3 * end_tmp + 1] = deep_force[3 * r4[end_tmp] + 1];
        b_relative_rotation[3 * end_tmp + 2] = deep_force[3 * r4[end_tmp] + 2];
      }
      for (end_tmp = 0; end_tmp < b_loop_ub_tmp; end_tmp++) {
        near_force[3 * r9[end_tmp]] = b_relative_rotation[3 * end_tmp];
        near_force[3 * r9[end_tmp] + 1] = b_relative_rotation[3 * end_tmp + 1];
        near_force[3 * r9[end_tmp] + 2] = b_relative_rotation[3 * end_tmp + 2];
      }
      loop_ub_tmp = r8.size(1);
      b_relative_rotation.set_size(3, r8.size(1));
      offsets.set_size(3, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        i1 = r8[end_tmp];
        r = _mm_loadu_pd(&near_force[3 * i1]);
        _mm_storeu_pd(&b_relative_rotation[3 * end_tmp],
                      _mm_mul_pd(_mm_set1_pd(wn[i1]), r));
        r = _mm_loadu_pd(&deep_force[3 * i1]);
        _mm_storeu_pd(&offsets[3 * end_tmp], _mm_mul_pd(_mm_set1_pd(s[i1]), r));
        b_relative_rotation[3 * end_tmp + 2] = wn[i1] * near_force[3 * i1 + 2];
        offsets[3 * end_tmp + 2] = s[i1] * deep_force[3 * i1 + 2];
      }
      if (r8.size(1) == b_relative_rotation.size(1)) {
        loop_ub = r6.size(0);
        for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
          r = _mm_loadu_pd(&b_relative_rotation[3 * end_tmp]);
          r1 = _mm_loadu_pd(&offsets[3 * end_tmp]);
          d1 = load_weights[r8[end_tmp]];
          _mm_storeu_pd(&forces[3 * r6[end_tmp]],
                        _mm_mul_pd(_mm_set1_pd(d1), _mm_add_pd(r, r1)));
          forces[3 * r6[end_tmp] + 2] =
              d1 *
              (b_relative_rotation[3 * end_tmp + 2] + offsets[3 * end_tmp + 2]);
        }
      } else {
        binary_expand_op_5(forces, r6, load_weights, r8, b_relative_rotation,
                           offsets);
      }
      loop_ub_tmp = r8.size(1);
      phase.set_size(1, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        i1 = r8[end_tmp];
        phase[end_tmp] = load_weights[i1] *
                         (wn[i1] * alpha[i1] + s[i1] * depth[i1]) *
                         foil_area_each * foil_chord * plane_speed;
      }
      b_relative_rotation.set_size(3, r8.size(1));
      for (end_tmp = 0; end_tmp < loop_ub_tmp; end_tmp++) {
        r = _mm_loadu_pd(&rotations[j].f1[3]);
        _mm_storeu_pd(&b_relative_rotation[3 * end_tmp],
                      _mm_mul_pd(r, _mm_set1_pd(phase[end_tmp])));
        b_relative_rotation[3 * end_tmp + 2] =
            rotations[j].f1[5] * phase[end_tmp];
      }
      loop_ub = r6.size(0);
      for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
        couples[3 * r6[end_tmp]] = b_relative_rotation[3 * end_tmp];
        couples[3 * r6[end_tmp] + 1] = b_relative_rotation[3 * end_tmp + 1];
        couples[3 * r6[end_tmp] + 2] = b_relative_rotation[3 * end_tmp + 2];
      }
    }
    if (P_main_wings.enable[j]) {
      b_i = vl.size(1);
      GDf.set_size(1, vl.size(1));
      for (b_center_velocity_tmp = 0; b_center_velocity_tmp < b_i;
           b_center_velocity_tmp++) {
        GDf[b_center_velocity_tmp] =
            muDoubleScalarAbs(vl[3 * b_center_velocity_tmp + 1]);
      }
      if (load_weights.size(0) == 1) {
        end_tmp = vl.size(1);
      } else {
        end_tmp = load_weights.size(0);
      }
      if (end_tmp == 1) {
        i = GDf.size(1);
      } else {
        i = end_tmp;
      }
      if ((load_weights.size(0) == vl.size(1)) && (end_tmp == GDf.size(1)) &&
          (forces.size(1) == i)) {
        loop_ub = load_weights.size(0);
        phase.set_size(1, load_weights.size(0));
        for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
          phase[end_tmp] = load_weights[end_tmp] * 0.5 * P_env.rho *
                           P_main_wings.span_drag_coefficient[j] * foil_chord *
                           foil_thickness * vl[3 * end_tmp + 1] * GDf[end_tmp];
        }
        forces.set_size(3, load_weights.size(0));
        for (end_tmp = 0; end_tmp < loop_ub; end_tmp++) {
          r = _mm_loadu_pd(&rotations[j].f1[3]);
          r1 = _mm_loadu_pd(&forces[3 * end_tmp]);
          _mm_storeu_pd(
              &forces[3 * end_tmp],
              _mm_sub_pd(
                  r1, _mm_add_pd(_mm_set1_pd(0.0),
                                 _mm_mul_pd(r, _mm_set1_pd(phase[end_tmp])))));
          forces[3 * end_tmp + 2] =
              forces[3 * end_tmp + 2] - rotations[j].f1[5] * phase[end_tmp];
        }
      } else {
        binary_expand_op_4(forces, rotations, j, load_weights, P_env,
                           P_main_wings, foil_chord, foil_thickness, vl, GDf);
      }
    }
    offsets.set_size(3, points_b.size(1));
    if (points_b.size(1) != 0) {
      nHigh = 3 * (points_b.size(1) - 1) + 1;
      for (b_center_velocity_tmp = 1; b_center_velocity_tmp <= nHigh;
           b_center_velocity_tmp += 3) {
        i = b_center_velocity_tmp - 2;
        for (i1 = b_center_velocity_tmp; i1 <= i; i1 += 2) {
          r = _mm_loadu_pd(&points_b[i1]);
          r1 = _mm_loadu_pd(&forces[i1 + 1]);
          r2 = _mm_loadu_pd(&points_b[i1 + 1]);
          r3 = _mm_loadu_pd(&forces[i1]);
          _mm_storeu_pd(&offsets[i1 - 1],
                        _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&points_b[i1 + 1]);
          r1 = _mm_loadu_pd(&forces[i1 - 1]);
          r2 = _mm_loadu_pd(&points_b[i1 - 1]);
          r3 = _mm_loadu_pd(&forces[i1 + 1]);
          _mm_storeu_pd(&offsets[i1],
                        _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&points_b[i1 - 1]);
          r1 = _mm_loadu_pd(&forces[i1]);
          r2 = _mm_loadu_pd(&points_b[i1]);
          r3 = _mm_loadu_pd(&forces[i1 - 1]);
          _mm_storeu_pd(&offsets[i1 + 1],
                        _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2, r3)));
        }
        for (i1 = b_center_velocity_tmp; i1 <= b_center_velocity_tmp; i1++) {
          d1 = points_b[i1 + 1];
          flap_bound = forces[i1 + 1];
          offsets[i1 - 1] = points_b[i1] * flap_bound - d1 * forces[i1];
          theta_f = points_b[i1 - 1];
          plane_speed = forces[i1 - 1];
          offsets[i1] = d1 * plane_speed - theta_f * flap_bound;
          offsets[i1 + 1] = theta_f * forces[i1] - points_b[i1] * plane_speed;
        }
      }
    }
    coder::sum(forces, relative_rotation);
    coder::sum(offsets, local_center);
    coder::sum(couples, center);
    r = _mm_loadu_pd(&tau[0]);
    r1 = _mm_loadu_pd(&relative_rotation[0]);
    _mm_storeu_pd(&b_tau[0], _mm_add_pd(r, r1));
    r = _mm_loadu_pd(&local_center[0]);
    r1 = _mm_loadu_pd(&center[0]);
    r2 = _mm_loadu_pd(&tau[3]);
    _mm_storeu_pd(&b_tau[3], _mm_add_pd(r2, _mm_add_pd(r, r1)));
    b_tau[2] = tau[2] + relative_rotation[2];
    b_tau[5] = tau[5] + (local_center[2] + center[2]);
    for (end_tmp = 0; end_tmp < 6; end_tmp++) {
      tau[end_tmp] = b_tau[end_tmp];
    }
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (auv_main_force_compiled.cpp)
