//
// eml_mtimes_helper.cpp
//
// Code generation for function 'eml_mtimes_helper'
//

// Include files
#include "eml_mtimes_helper.h"
#include "auv_main_detail_compiled_data.h"
#include "auv_main_detail_compiled_internal_types.h"
#include "auv_main_detail_compiled_types.h"
#include "mtimes.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include <emmintrin.h>

// Function Definitions
void binary_expand_op_107(coder::array<real_T, 2U> &in1,
                          const cell_wrap_0 in2[4], const real_T in3[3],
                          const coder::array<real_T, 2U> &in4,
                          const coder::array<real_T, 2U> &in5)
{
  coder::array<real_T, 2U> b_in3;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in5.size(1) == 1) {
    if (in4.size(1) == 1) {
      loop_ub = 1;
    } else {
      loop_ub = in4.size(1);
    }
  } else {
    loop_ub = in5.size(1);
  }
  b_in3.set_size(3, loop_ub);
  stride_1_1 = (in4.size(1) != 1);
  stride_2_1 = (in5.size(1) != 1);
  aux_1_1 = 0;
  aux_2_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    r = _mm_loadu_pd(&in3[0]);
    r1 = _mm_loadu_pd(&in4[3 * aux_1_1]);
    r2 = _mm_loadu_pd(&in5[3 * aux_2_1]);
    _mm_storeu_pd(&b_in3[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
    b_in3[3 * i + 2] = (in3[2] + in4[3 * aux_1_1 + 2]) + in5[3 * aux_2_1 + 2];
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
  }
  coder::internal::blas::b_mtimes(in2[0].f1, b_in3, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_22(coder::array<real_T, 2U> &in1, const struct16_T *in2,
                         const coder::array<real_T, 2U> &in3)
{
  coder::array<real_T, 2U> b_in2;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(1) == 1) {
    if (in1.size(1) == 1) {
      loop_ub = 1;
    } else {
      loop_ub = in1.size(1);
    }
  } else {
    loop_ub = in3.size(1);
  }
  b_in2.set_size(3, loop_ub);
  stride_1_1 = (in1.size(1) != 1);
  stride_2_1 = (in3.size(1) != 1);
  aux_1_1 = 0;
  aux_2_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    r = _mm_loadu_pd(&in1[3 * aux_1_1]);
    r1 = _mm_loadu_pd(&in3[3 * aux_2_1]);
    _mm_storeu_pd(&b_in2[3 * i],
                  _mm_add_pd(_mm_add_pd(_mm_loadu_pd(&in2->nu[0]), r), r1));
    b_in2[3 * i + 2] =
        (in2->nu[2] + in1[3 * aux_1_1 + 2]) + in3[3 * aux_2_1 + 2];
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
  }
  coder::internal::blas::c_mtimes(in2->R, b_in2, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_24(coder::array<real_T, 2U> &in1, real_T in2, real_T in3,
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

void binary_expand_op_26(coder::array<real_T, 2U> &in1,
                         const cell_wrap_0 in2[4], const real_T in3[3],
                         const coder::array<real_T, 2U> &in4,
                         const coder::array<real_T, 2U> &in5)
{
  coder::array<real_T, 2U> b_in3;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in5.size(1) == 1) {
    if (in4.size(1) == 1) {
      loop_ub = 1;
    } else {
      loop_ub = in4.size(1);
    }
  } else {
    loop_ub = in5.size(1);
  }
  b_in3.set_size(3, loop_ub);
  stride_1_1 = (in4.size(1) != 1);
  stride_2_1 = (in5.size(1) != 1);
  aux_1_1 = 0;
  aux_2_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    r = _mm_loadu_pd(&in3[0]);
    r1 = _mm_loadu_pd(&in4[3 * aux_1_1]);
    r2 = _mm_loadu_pd(&in5[3 * aux_2_1]);
    _mm_storeu_pd(&b_in3[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
    b_in3[3 * i + 2] = (in3[2] + in4[3 * aux_1_1 + 2]) + in5[3 * aux_2_1 + 2];
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
  }
  coder::internal::blas::b_mtimes(in2[3].f1, b_in3, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_53(coder::array<real_T, 2U> &in1,
                         const cell_wrap_0 in2[4], const real_T in3[3],
                         const coder::array<real_T, 2U> &in4,
                         const coder::array<real_T, 2U> &in5)
{
  coder::array<real_T, 2U> b_in3;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in5.size(1) == 1) {
    if (in4.size(1) == 1) {
      loop_ub = 1;
    } else {
      loop_ub = in4.size(1);
    }
  } else {
    loop_ub = in5.size(1);
  }
  b_in3.set_size(3, loop_ub);
  stride_1_1 = (in4.size(1) != 1);
  stride_2_1 = (in5.size(1) != 1);
  aux_1_1 = 0;
  aux_2_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    r = _mm_loadu_pd(&in3[0]);
    r1 = _mm_loadu_pd(&in4[3 * aux_1_1]);
    r2 = _mm_loadu_pd(&in5[3 * aux_2_1]);
    _mm_storeu_pd(&b_in3[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
    b_in3[3 * i + 2] = (in3[2] + in4[3 * aux_1_1 + 2]) + in5[3 * aux_2_1 + 2];
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
  }
  coder::internal::blas::b_mtimes(in2[2].f1, b_in3, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void binary_expand_op_80(coder::array<real_T, 2U> &in1,
                         const cell_wrap_0 in2[4], const real_T in3[3],
                         const coder::array<real_T, 2U> &in4,
                         const coder::array<real_T, 2U> &in5)
{
  coder::array<real_T, 2U> b_in3;
  int32_T aux_1_1;
  int32_T aux_2_1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in5.size(1) == 1) {
    if (in4.size(1) == 1) {
      loop_ub = 1;
    } else {
      loop_ub = in4.size(1);
    }
  } else {
    loop_ub = in5.size(1);
  }
  b_in3.set_size(3, loop_ub);
  stride_1_1 = (in4.size(1) != 1);
  stride_2_1 = (in5.size(1) != 1);
  aux_1_1 = 0;
  aux_2_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    r = _mm_loadu_pd(&in3[0]);
    r1 = _mm_loadu_pd(&in4[3 * aux_1_1]);
    r2 = _mm_loadu_pd(&in5[3 * aux_2_1]);
    _mm_storeu_pd(&b_in3[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
    b_in3[3 * i + 2] = (in3[2] + in4[3 * aux_1_1 + 2]) + in5[3 * aux_2_1 + 2];
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
  }
  coder::internal::blas::b_mtimes(in2[1].f1, b_in3, in1);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (eml_mtimes_helper.cpp)
