//
// eml_mtimes_helper.cpp
//
// Code generation for function 'eml_mtimes_helper'
//

// Include files
#include "eml_mtimes_helper.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "mtimes.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include <emmintrin.h>

// Function Definitions
void binary_expand_op_17(coder::array<real_T, 2U> &in1, const real_T in2[9],
                         const real_T in3[6],
                         const coder::array<real_T, 2U> &in4)
{
  coder::array<real_T, 2U> b_in3;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in4.size(1) == 1) {
    if (in1.size(1) == 1) {
      loop_ub = 1;
    } else {
      loop_ub = in1.size(1);
    }
  } else {
    loop_ub = in4.size(1);
  }
  b_in3.set_size(3, loop_ub);
  stride_1_1 = (in1.size(1) != 1);
  stride_2_1 = (in4.size(1) != 1);
  aux_1_1 = 0;
  aux_2_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    r = _mm_loadu_pd(&in3[0]);
    r1 = _mm_loadu_pd(&in1[3 * aux_1_1]);
    r2 = _mm_loadu_pd(&in4[3 * aux_2_1]);
    _mm_storeu_pd(&b_in3[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
    b_in3[3 * i + 2] = (in3[2] + in1[3 * aux_1_1 + 2]) + in4[3 * aux_2_1 + 2];
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
  }
  coder::internal::blas::c_mtimes(in2, b_in3, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_19(coder::array<real_T, 2U> &in1, real_T in2, real_T in3,
                         real_T in4, const coder::array<real_T, 2U> &in5,
                         const coder::array<real_T, 2U> &in6, real_T in7)
{
  coder::array<real_T, 2U> b_in2;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T unnamed_idx_1_tmp;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  unnamed_idx_1_tmp = in5.size(0);
  if (in6.size(1) == 1) {
    loop_ub = unnamed_idx_1_tmp;
  } else {
    loop_ub = in6.size(1);
  }
  b_in2.set_size(1, loop_ub);
  stride_1_1 = (in6.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in2[i] = in2 * (in6[i * stride_1_1] * in7);
  }
  in1.set_size(2, unnamed_idx_1_tmp);
  for (int32_T i{0}; i < unnamed_idx_1_tmp; i++) {
    in1[2 * i] = in2 * (in3 * in4);
  }
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[2 * i + 1] = b_in2[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_21(coder::array<real_T, 2U> &in1,
                         const cell_wrap_14 in2[4], int32_T in3,
                         const real_T in4[3],
                         const coder::array<real_T, 2U> &in5,
                         const coder::array<real_T, 2U> &in6)
{
  coder::array<real_T, 2U> b_in4;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in6.size(1) == 1) {
    if (in5.size(1) == 1) {
      loop_ub = 1;
    } else {
      loop_ub = in5.size(1);
    }
  } else {
    loop_ub = in6.size(1);
  }
  b_in4.set_size(3, loop_ub);
  stride_1_1 = (in5.size(1) != 1);
  stride_2_1 = (in6.size(1) != 1);
  aux_1_1 = 0;
  aux_2_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    r = _mm_loadu_pd(&in4[0]);
    r1 = _mm_loadu_pd(&in5[3 * aux_1_1]);
    r2 = _mm_loadu_pd(&in6[3 * aux_2_1]);
    _mm_storeu_pd(&b_in4[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
    b_in4[3 * i + 2] = (in4[2] + in5[3 * aux_1_1 + 2]) + in6[3 * aux_2_1 + 2];
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
  }
  coder::internal::blas::b_mtimes(in2[in3].f1, b_in4, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_26(coder::array<real_T, 2U> &in1, const real_T in2[9],
                         const coder::array<real_T, 2U> &in3,
                         const coder::array<int32_T, 2U> &in4,
                         const uint32_T in5[2],
                         const coder::array<real_T, 2U> &in6,
                         const coder::array<real_T, 2U> &in7,
                         const coder::array<real_T, 2U> &in8)
{
  coder::array<real_T, 2U> b_in3;
  coder::array<real_T, 2U> c_in3;
  coder::array<real_T, 2U> d_in3;
  real_T d;
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T aux_3_1;
  int32_T aux_4_1;
  int32_T aux_5_1_tmp;
  int32_T i;
  int32_T loop_ub;
  int32_T loop_ub_tmp;
  int32_T stride_1_1;
  int32_T stride_4_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  loop_ub = in4.size(1);
  b_in3.set_size(3, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    b_in3[3 * i] = in3[3 * i + 2];
  }
  loop_ub_tmp = static_cast<int32_T>(in5[1]);
  for (i = 0; i < loop_ub_tmp; i++) {
    b_in3[3 * i + 1] = 0.0;
  }
  c_in3.set_size(3, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    d = in3[3 * i];
    b_in3[3 * i + 2] = -d;
    c_in3[3 * i] = d;
  }
  for (i = 0; i < loop_ub_tmp; i++) {
    c_in3[3 * i + 1] = 0.0;
  }
  for (i = 0; i < loop_ub; i++) {
    c_in3[3 * i + 2] = in3[3 * i + 2];
  }
  if (in4.size(1) == 1) {
    i = in8.size(1);
    loop_ub_tmp = in6.size(1);
  } else {
    i = in4.size(1);
    loop_ub_tmp = in4.size(1);
  }
  if (i == 1) {
    i = c_in3.size(1);
  }
  if (i == 1) {
    if (loop_ub_tmp == 1) {
      loop_ub = b_in3.size(1);
    } else {
      loop_ub = loop_ub_tmp;
    }
  } else {
    loop_ub = i;
  }
  d_in3.set_size(3, loop_ub);
  loop_ub_tmp = (b_in3.size(1) != 1);
  stride_1_1 = (in6.size(1) != 1);
  stride_4_1 = (in8.size(1) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  aux_2_1 = 0;
  aux_3_1 = 0;
  aux_4_1 = 0;
  aux_5_1_tmp = 0;
  for (i = 0; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    real_T d1;
    r = _mm_loadu_pd(&b_in3[3 * aux_0_1]);
    r1 = _mm_loadu_pd(&c_in3[3 * aux_3_1]);
    d = in7[in4[aux_2_1]];
    d1 = in6[aux_1_1] / d;
    d = in8[aux_4_1] / d;
    _mm_storeu_pd(&d_in3[3 * i], _mm_sub_pd(_mm_mul_pd(r, _mm_set1_pd(d1)),
                                            _mm_mul_pd(r1, _mm_set1_pd(d))));
    d_in3[3 * i + 2] = b_in3[3 * aux_0_1 + 2] * d1 - c_in3[3 * aux_3_1 + 2] * d;
    aux_5_1_tmp += loop_ub_tmp;
    aux_4_1 += stride_4_1;
    aux_3_1 = aux_5_1_tmp;
    aux_2_1 = aux_5_1_tmp;
    aux_1_1 += stride_1_1;
    aux_0_1 = aux_5_1_tmp;
  }
  coder::internal::blas::c_mtimes(in2, d_in3, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_38(coder::array<real_T, 2U> &in1, const real_T in2[9],
                         const coder::array<real_T, 2U> &in3, real_T in4,
                         real_T in5, const coder::array<real_T, 2U> &in6,
                         const coder::array<real_T, 2U> &in7,
                         const coder::array<boolean_T, 2U> &in8)
{
  coder::array<real_T, 2U> b_in4;
  coder::array<real_T, 2U> r;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  int32_T stride_3_1;
  int32_T unnamed_idx_1_tmp;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  unnamed_idx_1_tmp = in3.size(1);
  if (in8.size(1) == 1) {
    if (in7.size(1) == 1) {
      if (in6.size(1) == 1) {
        loop_ub = in3.size(1);
      } else {
        loop_ub = in6.size(1);
      }
    } else {
      loop_ub = in7.size(1);
    }
  } else {
    loop_ub = in8.size(1);
  }
  b_in4.set_size(1, loop_ub);
  stride_0_1 = (in3.size(1) != 1);
  stride_1_1 = (in6.size(1) != 1);
  stride_2_1 = (in7.size(1) != 1);
  stride_3_1 = (in8.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in4[i] = in4 * in3[i * stride_0_1] * in5 * in6[3 * (i * stride_1_1) + 1] *
               in7[i * stride_2_1] * static_cast<real_T>(in8[i * stride_3_1]);
  }
  r.set_size(3, unnamed_idx_1_tmp);
  for (int32_T i{0}; i < unnamed_idx_1_tmp; i++) {
    r[3 * i] = 0.0;
  }
  for (int32_T i{0}; i < loop_ub; i++) {
    r[3 * i + 1] = b_in4[i];
  }
  for (int32_T i{0}; i < unnamed_idx_1_tmp; i++) {
    r[3 * i + 2] = 0.0;
  }
  coder::internal::blas::c_mtimes(in2, r, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_40(coder::array<real_T, 2U> &in1, const real_T in2[9],
                         const real_T in3[3], const real_T in4[3],
                         const coder::array<real_T, 2U> &in5,
                         const real_T in6[3],
                         const coder::array<real_T, 2U> &in7)
{
  coder::array<real_T, 2U> b_in3;
  coder::array<real_T, 2U> e_in4;
  coder::array<real_T, 2U> r;
  real_T b_in4;
  real_T c_in4;
  real_T d;
  real_T d1;
  real_T d2;
  real_T d_in4;
  int32_T aux_1_1;
  int32_T aux_3_1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_3_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_in4 = in4[1];
  c_in4 = in4[2];
  d_in4 = in4[0];
  loop_ub = in5.size(1);
  e_in4.set_size(3, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    d = in5[3 * i + 2];
    d1 = in5[3 * i + 1];
    e_in4[3 * i] = b_in4 * d - d1 * c_in4;
    d2 = in5[3 * i];
    e_in4[3 * i + 1] = d2 * c_in4 - d_in4 * d;
    e_in4[3 * i + 2] = d_in4 * d1 - d2 * b_in4;
  }
  loop_ub = in7.size(1);
  r.set_size(3, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    d = in7[3 * i + 2];
    d1 = in7[3 * i + 1];
    r[3 * i] = 0.0 * d - 0.0 * d1;
    d2 = in7[3 * i];
    r[3 * i + 1] = 0.0 * d2 - 0.0 * d;
    r[3 * i + 2] = 0.0 * d1 - 0.0 * d2;
  }
  if (r.size(1) == 1) {
    if (e_in4.size(1) == 1) {
      loop_ub = 1;
    } else {
      loop_ub = e_in4.size(1);
    }
  } else {
    loop_ub = r.size(1);
  }
  b_in3.set_size(3, loop_ub);
  stride_1_1 = (e_in4.size(1) != 1);
  stride_3_1 = (r.size(1) != 1);
  aux_1_1 = 0;
  aux_3_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r1;
    __m128d r2;
    __m128d r3;
    __m128d r4;
    r1 = _mm_loadu_pd(&in3[0]);
    r2 = _mm_loadu_pd(&e_in4[3 * aux_1_1]);
    r3 = _mm_loadu_pd(&in6[0]);
    r4 = _mm_loadu_pd(&r[3 * aux_3_1]);
    _mm_storeu_pd(&b_in3[3 * i],
                  _mm_add_pd(_mm_add_pd(_mm_add_pd(r1, r2), r3), r4));
    b_in3[3 * i + 2] =
        ((in3[2] + e_in4[3 * aux_1_1 + 2]) + in6[2]) + r[3 * aux_3_1 + 2];
    aux_3_1 += stride_3_1;
    aux_1_1 += stride_1_1;
  }
  loop_ub = b_in3.size(1);
  e_in4.set_size(3, b_in3.size(1));
  for (int32_T i{0}; i < loop_ub; i++) {
    e_in4[3 * i] = b_in3[3 * i];
    e_in4[3 * i + 1] = b_in3[3 * i + 1];
    e_in4[3 * i + 2] = b_in3[3 * i + 2];
  }
  coder::internal::blas::b_mtimes(in2, e_in4, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (eml_mtimes_helper.cpp)
