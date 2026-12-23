//
// auv_foil_batch_compiled.cpp
//
// Code generation for function 'auv_foil_batch_compiled'
//

// Include files
#include "auv_foil_batch_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "cat.h"
#include "eml_mtimes_helper.h"
#include "interp1.h"
#include "ixfun.h"
#include "mtimes.h"
#include "rt_nonfinite.h"
#include "sort.h"
#include "sum.h"
#include "sumMatrixIncludeNaN.h"
#include "unsafeSxfun.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include <algorithm>
#include <emmintrin.h>

// Function Declarations
static void binary_expand_op_1(coder::array<real_T, 2U> &in1,
                               const coder::array<real_T, 2U> &in2);

static void binary_expand_op_2(coder::array<real_T, 2U> &in1,
                               const coder::array<int32_T, 2U> &in2,
                               const coder::array<real_T, 2U> &in3, real_T in4,
                               const coder::array<real_T, 2U> &in5,
                               const coder::array<real_T, 2U> &in6, real_T in7,
                               real_T in8, real_T in9, real_T in10,
                               const coder::array<real_T, 2U> &in12,
                               const coder::array<real_T, 2U> &in14);

static void binary_expand_op_23(real_T in1[3],
                                const coder::array<real_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3,
                                const coder::array<real_T, 1U> &in4,
                                const coder::array<int32_T, 2U> &in5,
                                const coder::array<real_T, 2U> &in6,
                                real_T in7);

static void binary_expand_op_24(
    coder::array<real_T, 2U> &in1, const coder::array<int32_T, 1U> &in2,
    const coder::array<real_T, 2U> &in3, const coder::array<real_T, 2U> &in4,
    const coder::array<real_T, 2U> &in5, const real_T in6[9],
    const coder::array<real_T, 2U> &in7, const yb_struct_T in8, real_T in9,
    const coder::array<real_T, 2U> &in10);

static void binary_expand_op_25(coder::array<real_T, 2U> &in1,
                                const coder::array<int32_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3,
                                const coder::array<real_T, 2U> &in4);

static void binary_expand_op_27(
    coder::array<real_T, 2U> &in1, const kb_struct_T &in4,
    const coder::array<real_T, 2U> &in5, const coder::array<real_T, 2U> &in6,
    real_T in7, const coder::array<real_T, 2U> &in8,
    const coder::array<int32_T, 2U> &in9, const coder::array<real_T, 2U> &in10,
    const coder::array<real_T, 2U> &in11, const coder::array<real_T, 2U> &in12);

static void binary_expand_op_28(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3,
                                const coder::array<real_T, 2U> &in4,
                                const coder::array<real_T, 2U> &in5);

static void binary_expand_op_29(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2, real_T in3,
                                const coder::array<real_T, 2U> &in4,
                                const coder::array<int32_T, 2U> &in5);

static void binary_expand_op_3(coder::array<real_T, 2U> &in1,
                               const coder::array<real_T, 2U> &in2,
                               const coder::array<real_T, 2U> &in3);

static void binary_expand_op_30(
    coder::array<real_T, 2U> &in1, const coder::array<int32_T, 2U> &in2,
    const kb_struct_T &in3, const coder::array<real_T, 2U> &in4,
    const coder::array<real_T, 2U> &in5, const coder::array<real_T, 2U> &in7,
    const coder::array<real_T, 2U> &in8, const coder::array<real_T, 2U> &in9,
    const coder::array<real_T, 2U> &in10);

static void binary_expand_op_31(coder::array<boolean_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3);

static void binary_expand_op_33(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2,
                                const kb_struct_T &in3,
                                const coder::array<real_T, 2U> &in4);

static void binary_expand_op_34(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2);

static void binary_expand_op_35(const coder::array<real_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3);

static void binary_expand_op_36(const coder::array<real_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3);

static void binary_expand_op_39(coder::array<boolean_T, 2U> &in1,
                                const coder::array<boolean_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3);

static void lookup(
    const coder::array<real_T, 2U> &alpha, real_T h_alpha_stall, real_T h_K,
    real_T h_CD0, real_T h_CL_alpha, real_T h_CL_max,
    boolean_T h_use_common_table, boolean_T P_hydro_foil_table_enable,
    boolean_T c_P_hydro_foil_table_enforce_sy,
    const real_T P_hydro_foil_alpha_deg[29], const real_T P_hydro_foil_CL[29],
    const real_T P_hydro_foil_CD_alpha_deg[7], const real_T P_hydro_foil_CD[7],
    const real_T P_hydro_foil_xcp_alpha_deg[28],
    const real_T P_hydro_foil_xcp_from_mac_m[28], real_T P_hydro_foil_CD90,
    coder::array<real_T, 2U> &CL, coder::array<real_T, 2U> &CD,
    coder::array<real_T, 2U> &xcp, coder::array<boolean_T, 2U> &post);

// Function Definitions
static void binary_expand_op_1(coder::array<real_T, 2U> &in1,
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
    b_in1[i] = (in1[i * stride_0_1] + in2[i * stride_1_1]) / 2.0;
  }
  in1.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = b_in1[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_2(coder::array<real_T, 2U> &in1,
                               const coder::array<int32_T, 2U> &in2,
                               const coder::array<real_T, 2U> &in3, real_T in4,
                               const coder::array<real_T, 2U> &in5,
                               const coder::array<real_T, 2U> &in6, real_T in7,
                               real_T in8, real_T in9, real_T in10,
                               const coder::array<real_T, 2U> &in12,
                               const coder::array<real_T, 2U> &in14)
{
  real_T b_in7;
  int32_T loop_ub_tmp;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  int32_T stride_3_1;
  int32_T stride_4_1;
  b_in7 = in7 * in8 * in9;
  stride_0_1 = (in3.size(1) != 1);
  stride_1_1 = (in5.size(1) != 1);
  stride_2_1 = (in6.size(1) != 1);
  stride_3_1 = (in12.size(1) != 1);
  stride_4_1 = (in14.size(1) != 1);
  if (in14.size(1) == 1) {
    if (in12.size(1) == 1) {
      loop_ub_tmp = in6.size(1);
    } else {
      loop_ub_tmp = in12.size(1);
    }
  } else {
    loop_ub_tmp = in14.size(1);
  }
  if (loop_ub_tmp == 1) {
    loop_ub_tmp = in5.size(1);
  }
  if (loop_ub_tmp == 1) {
    loop_ub_tmp = in3.size(1);
  }
  for (int32_T i{0}; i < loop_ub_tmp; i++) {
    real_T b_varargin_1;
    real_T varargin_1;
    varargin_1 = in12[i * stride_3_1];
    b_varargin_1 = in14[i * stride_4_1];
    in1[in2[i]] =
        in3[i * stride_0_1] * (in4 * in5[i * stride_1_1] +
                               (in6[i * stride_2_1] - b_in7) * in8 / in10 *
                                   (varargin_1 * varargin_1) /
                                   muDoubleScalarMax(b_varargin_1, 1.0E-9));
  }
}

static void binary_expand_op_23(real_T in1[3],
                                const coder::array<real_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3,
                                const coder::array<real_T, 1U> &in4,
                                const coder::array<int32_T, 2U> &in5,
                                const coder::array<real_T, 2U> &in6, real_T in7)
{
  coder::array<real_T, 2U> b_in4;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in6.size(1) == 1) {
    loop_ub = in5.size(1);
  } else {
    loop_ub = in6.size(1);
  }
  b_in4.set_size(1, loop_ub);
  stride_0_1 = (in5.size(1) != 1);
  stride_1_1 = (in6.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in4[i] = in4[in5[i * stride_0_1]] * in6[i * stride_1_1];
  }
  in1[0] = coder::sum(in2);
  in1[1] = coder::sum(in3);
  in1[2] = coder::sum(b_in4) / in7;
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_24(
    coder::array<real_T, 2U> &in1, const coder::array<int32_T, 1U> &in2,
    const coder::array<real_T, 2U> &in3, const coder::array<real_T, 2U> &in4,
    const coder::array<real_T, 2U> &in5, const real_T in6[9],
    const coder::array<real_T, 2U> &in7, const yb_struct_T in8, real_T in9,
    const coder::array<real_T, 2U> &in10)
{
  __m128d r;
  coder::array<real_T, 2U> b_in4;
  coder::array<real_T, 2U> b_in5;
  coder::array<real_T, 2U> b_in6;
  coder::array<real_T, 2U> b_in7;
  coder::array<real_T, 2U> c_in4;
  coder::array<real_T, 2U> d_in4;
  int32_T b_in4_tmp;
  int32_T b_loop_ub;
  int32_T i;
  int32_T in4_tmp;
  int32_T in5_tmp;
  int32_T loop_ub;
  int32_T stride_0_1_tmp;
  int32_T stride_1_1;
  int32_T stride_1_1_tmp;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in4.size(1) == 1) {
    i = in5.size(1);
  } else {
    i = in4.size(1);
  }
  if (in5.size(1) == 1) {
    in5_tmp = in4.size(1);
  } else {
    in5_tmp = in5.size(1);
  }
  if (i == 1) {
    loop_ub = in5_tmp;
  } else {
    loop_ub = i;
  }
  b_in4.set_size(1, loop_ub);
  stride_0_1_tmp = (in4.size(1) != 1);
  stride_1_1_tmp = (in5.size(1) != 1);
  for (stride_1_1 = 0; stride_1_1 < loop_ub; stride_1_1++) {
    in4_tmp = stride_1_1 * stride_1_1_tmp;
    b_in4_tmp = stride_1_1 * stride_0_1_tmp;
    b_in4[stride_1_1] = in4[3 * b_in4_tmp + 1] * in5[3 * in4_tmp + 2] -
                        in5[3 * in4_tmp + 1] * in4[3 * b_in4_tmp + 2];
  }
  if (in5_tmp == 1) {
    b_loop_ub = i;
  } else {
    b_loop_ub = in5_tmp;
  }
  b_in5.set_size(1, b_loop_ub);
  for (i = 0; i < b_loop_ub; i++) {
    in5_tmp = i * stride_0_1_tmp;
    in4_tmp = i * stride_1_1_tmp;
    b_in5[i] = in5[3 * in4_tmp] * in4[3 * in5_tmp + 2] -
               in4[3 * in5_tmp] * in5[3 * in4_tmp + 2];
  }
  c_in4.set_size(1, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    in4_tmp = i * stride_1_1_tmp;
    b_in4_tmp = i * stride_0_1_tmp;
    c_in4[i] = in4[3 * b_in4_tmp] * in5[3 * in4_tmp + 1] -
               in5[3 * in4_tmp] * in4[3 * b_in4_tmp + 1];
  }
  if (in10.size(1) == 1) {
    in5_tmp = in7.size(1);
  } else {
    in5_tmp = in10.size(1);
  }
  b_in7.set_size(1, in5_tmp);
  stride_1_1_tmp = (in7.size(1) != 1);
  stride_1_1 = (in10.size(1) != 1);
  for (i = 0; i < in5_tmp; i++) {
    b_in7[i] = in7[i * stride_1_1_tmp] * in8.chord * in9 * in10[i * stride_1_1];
  }
  d_in4.set_size(3, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    d_in4[3 * i] = b_in4[i];
  }
  for (i = 0; i < b_loop_ub; i++) {
    d_in4[3 * i + 1] = b_in5[i];
  }
  for (i = 0; i < loop_ub; i++) {
    d_in4[3 * i + 2] = c_in4[i];
  }
  b_in6.set_size(3, in5_tmp);
  for (i = 0; i < in5_tmp; i++) {
    r = _mm_loadu_pd(&in6[3]);
    _mm_storeu_pd(&b_in6[3 * i], _mm_mul_pd(r, _mm_set1_pd(b_in7[i])));
    b_in6[3 * i + 2] = in6[5] * b_in7[i];
  }
  stride_1_1_tmp = (in3.size(1) != 1);
  stride_1_1 = (d_in4.size(1) != 1);
  in5_tmp = (b_in6.size(1) != 1);
  in4_tmp = 0;
  b_in4_tmp = 0;
  stride_0_1_tmp = 0;
  loop_ub = in2.size(0);
  for (i = 0; i < loop_ub; i++) {
    __m128d r1;
    __m128d r2;
    r = _mm_loadu_pd(&d_in4[3 * b_in4_tmp]);
    r1 = _mm_loadu_pd(&b_in6[3 * stride_0_1_tmp]);
    r2 = _mm_loadu_pd(&in3[3 * in4_tmp]);
    _mm_storeu_pd(&in1[3 * in2[i]], _mm_add_pd(r2, _mm_add_pd(r, r1)));
    in1[3 * in2[i] + 2] =
        in3[3 * in4_tmp + 2] +
        (d_in4[3 * b_in4_tmp + 2] + b_in6[3 * stride_0_1_tmp + 2]);
    stride_0_1_tmp += in5_tmp;
    b_in4_tmp += stride_1_1;
    in4_tmp += stride_1_1_tmp;
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_25(coder::array<real_T, 2U> &in1,
                                const coder::array<int32_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3,
                                const coder::array<real_T, 2U> &in4)
{
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  stride_0_1 = (in3.size(1) != 1);
  stride_1_1 = (in4.size(1) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  loop_ub = in2.size(0);
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    __m128d r1;
    r = _mm_loadu_pd(&in3[3 * aux_0_1]);
    r1 = _mm_loadu_pd(&in4[3 * aux_1_1]);
    _mm_storeu_pd(&in1[3 * in2[i]], _mm_add_pd(r, r1));
    in1[3 * in2[i] + 2] = in3[3 * aux_0_1 + 2] + in4[3 * aux_1_1 + 2];
    aux_1_1 += stride_1_1;
    aux_0_1 += stride_0_1;
  }
}

static void binary_expand_op_27(
    coder::array<real_T, 2U> &in1, const kb_struct_T &in4,
    const coder::array<real_T, 2U> &in5, const coder::array<real_T, 2U> &in6,
    real_T in7, const coder::array<real_T, 2U> &in8,
    const coder::array<int32_T, 2U> &in9, const coder::array<real_T, 2U> &in10,
    const coder::array<real_T, 2U> &in11, const coder::array<real_T, 2U> &in12)
{
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  int32_T stride_3_1;
  int32_T stride_4_1;
  int32_T stride_5_1;
  in1.set_size(1, in1.size(1));
  if (in12.size(1) == 1) {
    if (in11.size(1) == 1) {
      if (in10.size(1) == 1) {
        if (in9.size(1) == 1) {
          if (in6.size(1) == 1) {
            loop_ub = in5.size(1);
          } else {
            loop_ub = in6.size(1);
          }
        } else {
          loop_ub = in9.size(1);
        }
      } else {
        loop_ub = in10.size(1);
      }
    } else {
      loop_ub = in11.size(1);
    }
  } else {
    loop_ub = in12.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in5.size(1) != 1);
  stride_1_1 = (in6.size(1) != 1);
  stride_2_1 = (in9.size(1) != 1);
  stride_3_1 = (in10.size(1) != 1);
  stride_4_1 = (in11.size(1) != 1);
  stride_5_1 = (in12.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    real_T varargin_1;
    varargin_1 = static_cast<real_T>(in4.hydro.underwater_drag_enable) +
                 (1.0 - static_cast<real_T>(in4.hydro.underwater_drag_enable)) *
                     in5[i * stride_0_1];
    in1[i] = muDoubleScalarMin(muDoubleScalarMax(varargin_1, 0.0), 1.0) *
             in6[i * stride_1_1] * in7 * in8[in9[i * stride_2_1]] *
             in10[i * stride_3_1] * in11[i * stride_4_1] * in12[i * stride_5_1];
  }
}

static void binary_expand_op_28(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3,
                                const coder::array<real_T, 2U> &in4,
                                const coder::array<real_T, 2U> &in5)
{
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  int32_T stride_3_1;
  in1.set_size(1, in1.size(1));
  if (in5.size(1) == 1) {
    if (in4.size(1) == 1) {
      if (in3.size(1) == 1) {
        loop_ub = in2.size(1);
      } else {
        loop_ub = in3.size(1);
      }
    } else {
      loop_ub = in4.size(1);
    }
  } else {
    loop_ub = in5.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  stride_2_1 = (in4.size(1) != 1);
  stride_3_1 = (in5.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = in2[i * stride_0_1] * in3[i * stride_1_1] * in4[i * stride_2_1] *
             in5[i * stride_3_1];
  }
}

static void binary_expand_op_29(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2, real_T in3,
                                const coder::array<real_T, 2U> &in4,
                                const coder::array<int32_T, 2U> &in5)
{
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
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
    in1[i] = in2[i * stride_0_1] * in3 * in4[in5[i * stride_1_1]];
  }
}

static void binary_expand_op_3(coder::array<real_T, 2U> &in1,
                               const coder::array<real_T, 2U> &in2,
                               const coder::array<real_T, 2U> &in3)
{
  coder::array<real_T, 2U> b_in1;
  int32_T i;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in3.size(1);
  }
  if (i == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = i;
  }
  b_in1.set_size(1, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (in2.size(1) != 1);
  stride_2_1 = (in3.size(1) != 1);
  for (i = 0; i < loop_ub; i++) {
    b_in1[i] =
        in1[i * stride_0_1] * (in2[i * stride_1_1] - in3[i * stride_2_1]) / 2.0;
  }
  in1.set_size(1, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    in1[i] = b_in1[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_30(
    coder::array<real_T, 2U> &in1, const coder::array<int32_T, 2U> &in2,
    const kb_struct_T &in3, const coder::array<real_T, 2U> &in4,
    const coder::array<real_T, 2U> &in5, const coder::array<real_T, 2U> &in7,
    const coder::array<real_T, 2U> &in8, const coder::array<real_T, 2U> &in9,
    const coder::array<real_T, 2U> &in10)
{
  coder::array<real_T, 2U> b_in1;
  int32_T i;
  int32_T loop_ub;
  int32_T stride_0_1_tmp;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in10.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in10.size(1);
  }
  if (i == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = i;
  }
  b_in1.set_size(1, loop_ub);
  stride_0_1_tmp = (in2.size(1) != 1);
  stride_2_1 = (in10.size(1) != 1);
  for (i = 0; i < loop_ub; i++) {
    real_T varargin_1;
    int32_T in1_tmp;
    in1_tmp = in2[i * stride_0_1_tmp];
    varargin_1 = in7[in1_tmp] * in8[in1_tmp];
    b_in1[i] = in1[in1_tmp] + in3.surface.foil_wave_drag_scale * in4[in1_tmp] *
                                  in5[in1_tmp] * 0.5 *
                                  (varargin_1 * varargin_1) / in9[in1_tmp] *
                                  in10[i * stride_2_1];
  }
  for (i = 0; i < loop_ub; i++) {
    in1[in2[i]] = b_in1[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_31(coder::array<boolean_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3)
{
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  in1.set_size(1, in1.size(1));
  if (in3.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = ((in2[i * stride_0_1] > 1.0E-14) && (in3[i * stride_1_1] > 0.0));
  }
}

static void binary_expand_op_33(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2,
                                const kb_struct_T &in3,
                                const coder::array<real_T, 2U> &in4)
{
  coder::array<real_T, 2U> b_in2;
  int32_T i;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in4.size(1) == 1) {
    i = in1.size(1);
  } else {
    i = in4.size(1);
  }
  if (i == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = i;
  }
  b_in2.set_size(1, loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in1.size(1) != 1);
  stride_2_1 = (in4.size(1) != 1);
  for (i = 0; i < loop_ub; i++) {
    real_T in2_tmp;
    in2_tmp = in3.surface.foil_depth_coefficient * in1[i * stride_1_1];
    b_in2[i] = in2[i * stride_0_1] * ((in2_tmp + 1.0) / (in2_tmp + 2.0) *
                                          (1.0 - in4[i * stride_2_1]) -
                                      1.0) +
               1.0;
  }
  in1.set_size(1, loop_ub);
  for (i = 0; i < loop_ub; i++) {
    in1[i] = b_in2[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_34(coder::array<real_T, 2U> &in1,
                                const coder::array<real_T, 2U> &in2)
{
  coder::array<real_T, 2U> r;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in2.size(1) == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = in2.size(1);
  }
  r.set_size(1, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (in2.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    r[i] = (-0.298 - 0.433 * in1[i * stride_0_1]) - 0.544 * in2[i * stride_1_1];
  }
  in1.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = r[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_35(const coder::array<real_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3)
{
  coder::array<real_T, 2U> b_in2;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(1) == 1) {
    loop_ub = in2.size(0);
  } else {
    loop_ub = in3.size(1);
  }
  b_in2.set_size(1, loop_ub);
  stride_0_1 = (in2.size(0) != 1);
  stride_1_1 = (in3.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in2[i] = in2[i * stride_0_1] * in3[i * stride_1_1];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_36(const coder::array<real_T, 1U> &in2,
                                const coder::array<real_T, 2U> &in3)
{
  coder::array<real_T, 2U> b_in2;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(1) == 1) {
    loop_ub = in2.size(0);
  } else {
    loop_ub = in3.size(1);
  }
  b_in2.set_size(1, loop_ub);
  stride_0_1 = (in2.size(0) != 1);
  stride_1_1 = (in3.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in2[i] = in2[i * stride_0_1] * in3[i * stride_1_1];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_39(coder::array<boolean_T, 2U> &in1,
                                const coder::array<boolean_T, 2U> &in2,
                                const coder::array<real_T, 2U> &in3)
{
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  in1.set_size(1, in1.size(1));
  if (in3.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3.size(1);
  }
  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = (in2[i * stride_0_1] && (in3[i * stride_1_1] >= 1.0E-9));
  }
}

static void lookup(
    const coder::array<real_T, 2U> &alpha, real_T h_alpha_stall, real_T h_K,
    real_T h_CD0, real_T h_CL_alpha, real_T h_CL_max,
    boolean_T h_use_common_table, boolean_T P_hydro_foil_table_enable,
    boolean_T c_P_hydro_foil_table_enforce_sy,
    const real_T P_hydro_foil_alpha_deg[29], const real_T P_hydro_foil_CL[29],
    const real_T P_hydro_foil_CD_alpha_deg[7], const real_T P_hydro_foil_CD[7],
    const real_T P_hydro_foil_xcp_alpha_deg[28],
    const real_T P_hydro_foil_xcp_from_mac_m[28], real_T P_hydro_foil_CD90,
    coder::array<real_T, 2U> &CL, coder::array<real_T, 2U> &CD,
    coder::array<real_T, 2U> &xcp, coder::array<boolean_T, 2U> &post)
{
  __m128d r3;
  __m128d r4;
  coder::array<real_T, 2U> adeg;
  coder::array<real_T, 2U> ap;
  coder::array<real_T, 2U> b_ap;
  coder::array<real_T, 2U> mask_tmp;
  coder::array<real_T, 2U> query;
  coder::array<real_T, 2U> r1;
  coder::array<real_T, 2U> x;
  coder::array<int32_T, 2U> r;
  coder::array<int32_T, 2U> r2;
  coder::array<boolean_T, 2U> mask;
  real_T b_y[29];
  real_T c_y[29];
  real_T d_ct[28];
  real_T f_y[28];
  real_T a;
  real_T acl;
  real_T ex;
  real_T limit;
  real_T maxval;
  real_T varargin_1;
  int32_T d_iidx[28];
  int32_T b_i;
  int32_T i;
  int32_T i1;
  int32_T idx;
  int32_T k;
  int32_T loop_ub;
  boolean_T exitg1;
  boolean_T use;
  boolean_T y;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  post.set_size(1, alpha.size(1));
  loop_ub = alpha.size(1);
  for (i = 0; i < loop_ub; i++) {
    post[i] = false;
  }
  loop_ub = alpha.size(1);
  adeg.set_size(1, alpha.size(1));
  idx = (alpha.size(1) / 2) << 1;
  b_i = idx - 2;
  for (i = 0; i <= b_i; i += 2) {
    _mm_storeu_pd(&adeg[i], _mm_mul_pd(_mm_set1_pd(57.295779513082323),
                                       _mm_loadu_pd(&alpha[i])));
  }
  for (i = idx; i < loop_ub; i++) {
    adeg[i] = 57.295779513082323 * alpha[i];
  }
  if (P_hydro_foil_table_enable && h_use_common_table) {
    use = true;
    y = !muDoubleScalarIsNaN(P_hydro_foil_alpha_deg[0]);
    if (y) {
      idx = 1;
    } else {
      idx = 0;
      k = 2;
      exitg1 = false;
      while ((!exitg1) && (k < 30)) {
        if (!muDoubleScalarIsNaN(P_hydro_foil_alpha_deg[k - 1])) {
          idx = k;
          exitg1 = true;
        } else {
          k++;
        }
      }
    }
    if (idx == 0) {
      limit = P_hydro_foil_alpha_deg[0];
    } else {
      limit = P_hydro_foil_alpha_deg[idx - 1];
      i = idx + 1;
      for (k = i; k < 30; k++) {
        a = P_hydro_foil_alpha_deg[k - 1];
        if (limit < a) {
          limit = a;
        }
      }
    }
    if (y) {
      idx = 1;
    } else {
      idx = 0;
      k = 2;
      exitg1 = false;
      while ((!exitg1) && (k < 30)) {
        if (!muDoubleScalarIsNaN(P_hydro_foil_alpha_deg[k - 1])) {
          idx = k;
          exitg1 = true;
        } else {
          k++;
        }
      }
    }
    if (idx == 0) {
      ex = P_hydro_foil_alpha_deg[0];
    } else {
      ex = P_hydro_foil_alpha_deg[idx - 1];
      i = idx + 1;
      for (k = i; k < 30; k++) {
        a = P_hydro_foil_alpha_deg[k - 1];
        if (ex > a) {
          ex = a;
        }
      }
    }
    limit = muDoubleScalarMin(limit, -ex);
    i1 = adeg.size(1);
    query.set_size(1, adeg.size(1));
    for (i = 0; i < i1; i++) {
      varargin_1 = adeg[i];
      query[i] =
          muDoubleScalarMin(muDoubleScalarMax(varargin_1, -limit), limit);
    }
    if (c_P_hydro_foil_table_enforce_sy) {
      real_T b_P_hydro_foil_CL[29];
      real_T ct[29];
      int32_T b_iidx[29];
      int32_T iidx[29];
      ap.set_size(1, adeg.size(1));
      for (k = 0; k < i1; k++) {
        ap[k] = muDoubleScalarAbs(query[k]);
      }
      std::copy(&P_hydro_foil_alpha_deg[0], &P_hydro_foil_alpha_deg[29],
                &b_y[0]);
      std::copy(&P_hydro_foil_alpha_deg[0], &P_hydro_foil_alpha_deg[29],
                &c_y[0]);
      coder::internal::sort(b_y, iidx);
      coder::internal::sort(c_y, b_iidx);
      for (b_i = 0; b_i < 29; b_i++) {
        ct[b_i] = P_hydro_foil_CL[b_iidx[b_i] - 1];
      }
      CL.set_size(1, adeg.size(1));
      for (k = 0; k < i1; k++) {
        CL[k] = muDoubleScalarSign(adeg[k]);
      }
      for (i = 0; i < 29; i++) {
        b_P_hydro_foil_CL[i] = P_hydro_foil_CL[iidx[i] - 1];
      }
      coder::interp1(b_y, b_P_hydro_foil_CL, ap, r1);
      b_ap.set_size(1, adeg.size(1));
      idx = (ap.size(1) / 2) << 1;
      b_i = idx - 2;
      for (i = 0; i <= b_i; i += 2) {
        r3 = _mm_loadu_pd(&ap[i]);
        _mm_storeu_pd(&b_ap[i], _mm_mul_pd(r3, _mm_set1_pd(-1.0)));
      }
      for (i = idx; i < i1; i++) {
        b_ap[i] = -ap[i];
      }
      coder::interp1(c_y, ct, b_ap, query);
      if (r1.size(1) == 1) {
        i1 = query.size(1);
      } else {
        i1 = r1.size(1);
      }
      if ((r1.size(1) == query.size(1)) && (CL.size(1) == i1)) {
        i1 = CL.size(1) - 1;
        CL.set_size(1, CL.size(1));
        for (i = 0; i <= b_i; i += 2) {
          __m128d r5;
          r3 = _mm_loadu_pd(&r1[i]);
          r4 = _mm_loadu_pd(&query[i]);
          r5 = _mm_loadu_pd(&CL[i]);
          _mm_storeu_pd(&CL[i], _mm_div_pd(_mm_mul_pd(r5, _mm_sub_pd(r3, r4)),
                                           _mm_set1_pd(2.0)));
        }
        for (i = idx; i <= i1; i++) {
          CL[i] = CL[i] * (r1[i] - query[i]) / 2.0;
        }
      } else {
        binary_expand_op_3(CL, r1, query);
      }
    } else {
      real_T ct[29];
      int32_T iidx[29];
      std::copy(&P_hydro_foil_alpha_deg[0], &P_hydro_foil_alpha_deg[29],
                &b_y[0]);
      coder::internal::sort(b_y, iidx);
      for (b_i = 0; b_i < 29; b_i++) {
        ct[b_i] = P_hydro_foil_CL[iidx[b_i] - 1];
      }
      coder::interp1(b_y, ct, query, CL);
    }
    acl = 0.017453292519943295 * limit;
  } else {
    use = false;
    acl = h_alpha_stall;
    CL.set_size(1, alpha.size(1));
    for (i = 0; i < loop_ub; i++) {
      varargin_1 = alpha[i];
      CL[i] = h_CL_alpha *
              muDoubleScalarMin(muDoubleScalarMax(varargin_1, -h_alpha_stall),
                                h_alpha_stall);
    }
  }
  CL.set_size(1, CL.size(1));
  i1 = CL.size(1) - 1;
  for (i = 0; i <= i1; i++) {
    varargin_1 = CL[i];
    CL[i] =
        muDoubleScalarMin(muDoubleScalarMax(varargin_1, -h_CL_max), h_CL_max);
  }
  mask_tmp.set_size(1, alpha.size(1));
  for (k = 0; k < loop_ub; k++) {
    mask_tmp[k] = muDoubleScalarAbs(alpha[k]);
  }
  mask.set_size(1, alpha.size(1));
  for (i = 0; i < loop_ub; i++) {
    mask[i] = (mask_tmp[i] > acl);
  }
  y = false;
  idx = 1;
  exitg1 = false;
  while ((!exitg1) && (idx <= mask.size(1))) {
    if (mask[idx - 1]) {
      y = true;
      exitg1 = true;
    } else {
      idx++;
    }
  }
  if (y) {
    real_T ss;
    ss = muDoubleScalarSin(acl);
    limit = muDoubleScalarCos(acl);
    idx = 0;
    for (b_i = 0; b_i < loop_ub; b_i++) {
      if (mask[b_i]) {
        idx++;
      }
    }
    r.set_size(1, idx);
    idx = 0;
    for (b_i = 0; b_i < loop_ub; b_i++) {
      if (mask[b_i]) {
        r[idx] = b_i;
        idx++;
      }
    }
    b_i = r.size(1);
    query.set_size(1, r.size(1));
    for (k = 0; k < b_i; k++) {
      query[k] = muDoubleScalarAbs(alpha[r[k]]);
    }
    maxval = muDoubleScalarMax(limit * limit, 1.0E-9);
    x.set_size(1, r.size(1));
    b_ap.set_size(1, r.size(1));
    for (k = 0; k < b_i; k++) {
      a = query[k];
      x[k] = muDoubleScalarCos(a);
      b_ap[k] = 2.0 * a;
    }
    a = 0.5 * P_hydro_foil_CD90;
    r1.set_size(1, r.size(1));
    ap.set_size(1, r.size(1));
    for (k = 0; k < b_i; k++) {
      b_ap[k] = muDoubleScalarSin(b_ap[k]);
      query[k] = muDoubleScalarSin(query[k]);
      i = r[k];
      r1[k] = muDoubleScalarSign(alpha[i]);
      ap[k] = muDoubleScalarAbs(CL[i]);
    }
    if (ap.size(1) == 1) {
      i = x.size(1);
    } else {
      i = ap.size(1);
    }
    if (i == 1) {
      idx = query.size(1);
    } else {
      idx = i;
    }
    if (b_ap.size(1) == 1) {
      i1 = idx;
    } else {
      i1 = b_ap.size(1);
    }
    if ((ap.size(1) == x.size(1)) && (i == query.size(1)) &&
        (b_ap.size(1) == idx) && (r1.size(1) == i1)) {
      limit *= P_hydro_foil_CD90 * ss;
      for (i = 0; i < b_i; i++) {
        varargin_1 = x[i];
        ex = query[i];
        CL[r[i]] = r1[i] * (a * b_ap[i] + (ap[i] - limit) * ss / maxval *
                                              (varargin_1 * varargin_1) /
                                              muDoubleScalarMax(ex, 1.0E-9));
      }
    } else {
      binary_expand_op_2(CL, r, r1, a, b_ap, ap, P_hydro_foil_CD90, ss, limit,
                         maxval, x, query);
    }
    CL.set_size(1, CL.size(1));
    i1 = CL.size(1) - 1;
    for (i = 0; i <= i1; i++) {
      varargin_1 = CL[i];
      CL[i] =
          muDoubleScalarMin(muDoubleScalarMax(varargin_1, -h_CL_max), h_CL_max);
    }
    i1 = r.size(1);
    for (i = 0; i < i1; i++) {
      post[r[i]] = true;
    }
  }
  if (use) {
    y = !muDoubleScalarIsNaN(P_hydro_foil_CD_alpha_deg[0]);
    if (y) {
      idx = 1;
    } else {
      idx = 0;
      k = 2;
      exitg1 = false;
      while ((!exitg1) && (k < 8)) {
        if (!muDoubleScalarIsNaN(P_hydro_foil_CD_alpha_deg[k - 1])) {
          idx = k;
          exitg1 = true;
        } else {
          k++;
        }
      }
    }
    if (idx == 0) {
      limit = P_hydro_foil_CD_alpha_deg[0];
    } else {
      limit = P_hydro_foil_CD_alpha_deg[idx - 1];
      i = idx + 1;
      for (k = i; k < 8; k++) {
        a = P_hydro_foil_CD_alpha_deg[k - 1];
        if (limit < a) {
          limit = a;
        }
      }
    }
    if (y) {
      idx = 1;
    } else {
      idx = 0;
      k = 2;
      exitg1 = false;
      while ((!exitg1) && (k < 8)) {
        if (!muDoubleScalarIsNaN(P_hydro_foil_CD_alpha_deg[k - 1])) {
          idx = k;
          exitg1 = true;
        } else {
          k++;
        }
      }
    }
    if (idx == 0) {
      ex = P_hydro_foil_CD_alpha_deg[0];
    } else {
      ex = P_hydro_foil_CD_alpha_deg[idx - 1];
      i = idx + 1;
      for (k = i; k < 8; k++) {
        a = P_hydro_foil_CD_alpha_deg[k - 1];
        if (ex > a) {
          ex = a;
        }
      }
    }
    limit = muDoubleScalarMin(limit, -ex);
    i1 = adeg.size(1);
    query.set_size(1, adeg.size(1));
    for (i = 0; i < i1; i++) {
      varargin_1 = adeg[i];
      query[i] =
          muDoubleScalarMin(muDoubleScalarMax(varargin_1, -limit), limit);
    }
    if (c_P_hydro_foil_table_enforce_sy) {
      real_T b_ct[7];
      real_T c_ct[7];
      real_T d_y[7];
      real_T e_y[7];
      int32_T c_iidx[7];
      ap.set_size(1, adeg.size(1));
      for (k = 0; k < i1; k++) {
        ap[k] = muDoubleScalarAbs(query[k]);
      }
      for (b_i = 0; b_i < 7; b_i++) {
        d_y[b_i] = P_hydro_foil_CD_alpha_deg[b_i];
      }
      coder::internal::b_sort(d_y, c_iidx);
      for (b_i = 0; b_i < 7; b_i++) {
        c_ct[b_i] = P_hydro_foil_CD[c_iidx[b_i] - 1];
        e_y[b_i] = P_hydro_foil_CD_alpha_deg[b_i];
      }
      coder::internal::b_sort(e_y, c_iidx);
      for (b_i = 0; b_i < 7; b_i++) {
        b_ct[b_i] = P_hydro_foil_CD[c_iidx[b_i] - 1];
      }
      coder::b_interp1(d_y, c_ct, ap, CD);
      b_ap.set_size(1, adeg.size(1));
      idx = (ap.size(1) / 2) << 1;
      b_i = idx - 2;
      for (i = 0; i <= b_i; i += 2) {
        r3 = _mm_loadu_pd(&ap[i]);
        _mm_storeu_pd(&b_ap[i], _mm_mul_pd(r3, _mm_set1_pd(-1.0)));
      }
      for (i = idx; i < i1; i++) {
        b_ap[i] = -ap[i];
      }
      coder::b_interp1(e_y, b_ct, b_ap, r1);
      if (CD.size(1) == r1.size(1)) {
        i1 = CD.size(1) - 1;
        CD.set_size(1, CD.size(1));
        idx = (CD.size(1) / 2) << 1;
        b_i = idx - 2;
        for (i = 0; i <= b_i; i += 2) {
          r3 = _mm_loadu_pd(&CD[i]);
          r4 = _mm_loadu_pd(&r1[i]);
          _mm_storeu_pd(&CD[i],
                        _mm_div_pd(_mm_add_pd(r3, r4), _mm_set1_pd(2.0)));
        }
        for (i = idx; i <= i1; i++) {
          CD[i] = (CD[i] + r1[i]) / 2.0;
        }
      } else {
        binary_expand_op_1(CD, r1);
      }
    } else {
      real_T b_ct[7];
      real_T d_y[7];
      int32_T c_iidx[7];
      for (b_i = 0; b_i < 7; b_i++) {
        d_y[b_i] = P_hydro_foil_CD_alpha_deg[b_i];
      }
      coder::internal::b_sort(d_y, c_iidx);
      for (b_i = 0; b_i < 7; b_i++) {
        b_ct[b_i] = P_hydro_foil_CD[c_iidx[b_i] - 1];
      }
      coder::b_interp1(d_y, b_ct, query, CD);
    }
    CD.set_size(1, CD.size(1));
    i1 = CD.size(1) - 1;
    for (i = 0; i <= i1; i++) {
      varargin_1 = CD[i];
      CD[i] = muDoubleScalarMax(varargin_1, 0.0);
    }
    acl = 0.017453292519943295 * limit;
  } else {
    a = muDoubleScalarMin(muDoubleScalarMax(h_CL_alpha * acl, -h_CL_max),
                          h_CL_max);
    i1 = CL.size(1);
    CD.set_size(1, CL.size(1));
    for (i = 0; i < i1; i++) {
      varargin_1 = CL[i];
      CD[i] = h_CD0 + h_K * (varargin_1 * varargin_1);
    }
    b_ap.set_size(1, alpha.size(1));
    for (k = 0; k < loop_ub; k++) {
      b_ap[k] = muDoubleScalarAbs(alpha[k]);
    }
    limit = a * a;
    for (b_i = 0; b_i < loop_ub; b_i++) {
      if (b_ap[b_i] > acl) {
        CD[b_i] = h_CD0 + h_K * limit;
      }
    }
  }
  mask.set_size(1, alpha.size(1));
  for (i = 0; i < loop_ub; i++) {
    mask[i] = (mask_tmp[i] > acl);
  }
  y = false;
  idx = 1;
  exitg1 = false;
  while ((!exitg1) && (idx <= mask.size(1))) {
    if (mask[idx - 1]) {
      y = true;
      exitg1 = true;
    } else {
      idx++;
    }
  }
  if (y) {
    idx = 0;
    for (b_i = 0; b_i < loop_ub; b_i++) {
      if (mask[b_i]) {
        idx++;
      }
    }
    r2.set_size(1, idx);
    idx = 0;
    for (b_i = 0; b_i < loop_ub; b_i++) {
      if (mask[b_i]) {
        r2[idx] = b_i;
        idx++;
      }
    }
    a = muDoubleScalarSin(acl);
    limit = a * a;
    maxval = muDoubleScalarMax(muDoubleScalarCos(acl), 1.0E-9);
    b_i = r2.size(1);
    r1.set_size(1, r2.size(1));
    for (k = 0; k < b_i; k++) {
      r1[k] = muDoubleScalarAbs(alpha[r2[k]]);
    }
    x.set_size(1, r2.size(1));
    for (k = 0; k < b_i; k++) {
      r1[k] = muDoubleScalarCos(r1[k]);
      x[k] = muDoubleScalarAbs(alpha[r2[k]]);
    }
    for (k = 0; k < b_i; k++) {
      x[k] = muDoubleScalarSin(x[k]);
    }
    if (r2.size(1) == 1) {
      i1 = r1.size(1);
    } else {
      i1 = r2.size(1);
    }
    if ((r2.size(1) == r1.size(1)) && (x.size(1) == i1)) {
      limit *= P_hydro_foil_CD90;
      b_ap.set_size(1, r2.size(1));
      for (i = 0; i < b_i; i++) {
        varargin_1 = x[i];
        varargin_1 = P_hydro_foil_CD90 * (varargin_1 * varargin_1) +
                     (CD[r2[i]] - limit) / maxval * r1[i];
        b_ap[i] = muDoubleScalarMax(varargin_1, 0.0);
      }
      for (i = 0; i < b_i; i++) {
        CD[r2[i]] = b_ap[i];
      }
    } else {
      binary_expand_op(CD, r2, P_hydro_foil_CD90, x, limit, maxval, r1);
    }
    loop_ub = r2.size(1) - 1;
    for (i = 0; i <= loop_ub; i++) {
      post[r2[i]] = true;
    }
  }
  y = !muDoubleScalarIsNaN(P_hydro_foil_xcp_alpha_deg[0]);
  if (y) {
    idx = 1;
  } else {
    idx = 0;
    k = 2;
    exitg1 = false;
    while ((!exitg1) && (k < 29)) {
      if (!muDoubleScalarIsNaN(P_hydro_foil_xcp_alpha_deg[k - 1])) {
        idx = k;
        exitg1 = true;
      } else {
        k++;
      }
    }
  }
  if (idx == 0) {
    limit = P_hydro_foil_xcp_alpha_deg[0];
  } else {
    limit = P_hydro_foil_xcp_alpha_deg[idx - 1];
    i = idx + 1;
    for (k = i; k < 29; k++) {
      a = P_hydro_foil_xcp_alpha_deg[k - 1];
      if (limit > a) {
        limit = a;
      }
    }
  }
  if (y) {
    idx = 1;
  } else {
    idx = 0;
    k = 2;
    exitg1 = false;
    while ((!exitg1) && (k < 29)) {
      if (!muDoubleScalarIsNaN(P_hydro_foil_xcp_alpha_deg[k - 1])) {
        idx = k;
        exitg1 = true;
      } else {
        k++;
      }
    }
  }
  if (idx == 0) {
    ex = P_hydro_foil_xcp_alpha_deg[0];
  } else {
    ex = P_hydro_foil_xcp_alpha_deg[idx - 1];
    i = idx + 1;
    for (k = i; k < 29; k++) {
      a = P_hydro_foil_xcp_alpha_deg[k - 1];
      if (ex < a) {
        ex = a;
      }
    }
  }
  std::copy(&P_hydro_foil_xcp_alpha_deg[0], &P_hydro_foil_xcp_alpha_deg[28],
            &f_y[0]);
  coder::internal::c_sort(f_y, d_iidx);
  for (b_i = 0; b_i < 28; b_i++) {
    d_ct[b_i] = P_hydro_foil_xcp_from_mac_m[d_iidx[b_i] - 1];
  }
  loop_ub = adeg.size(1);
  r1.set_size(1, adeg.size(1));
  for (i = 0; i < loop_ub; i++) {
    varargin_1 = adeg[i];
    r1[i] = muDoubleScalarMin(muDoubleScalarMax(varargin_1, limit), ex);
  }
  coder::c_interp1(f_y, d_ct, r1, xcp);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void auv_foil_batch_compiled(
    const real_T v[3], const real_T omega[3], const real_T r[3],
    const real_T R[9], boolean_T hydro_enable, real_T hydro_incidence,
    real_T hydro_Cy, real_T hydro_alpha_stall, real_T hydro_K, real_T hydro_CD0,
    real_T hydro_CM0, real_T hydro_CL_alpha, real_T hydro_CL_max,
    boolean_T hydro_use_common_table, boolean_T hydro_use_pressure_center_table,
    const yb_struct_T foil, real_T activation, const kb_struct_T &P, real_T H,
    const real_T rdot[3], const real_T normal[3],
    const coder::array<real_T, 2U> &points,
    const coder::array<real_T, 1U> &weights, real_T tau[6], real_T aux[3])
{
  coder::array<real_T, 2U> CD;
  coder::array<real_T, 2U> CDi;
  coder::array<real_T, 2U> CL;
  coder::array<real_T, 2U> Fr2;
  coder::array<real_T, 2U> Fspan;
  coder::array<real_T, 2U> KL;
  coder::array<real_T, 2U> L;
  coder::array<real_T, 2U> V;
  coder::array<real_T, 2U> Vxz;
  coder::array<real_T, 2U> alpha;
  coder::array<real_T, 2U> b_V;
  coder::array<real_T, 2U> b_local;
  coder::array<real_T, 2U> b_mu;
  coder::array<real_T, 2U> b_omega;
  coder::array<real_T, 2U> b_varargin_1;
  coder::array<real_T, 2U> b_vl;
  coder::array<real_T, 2U> depth;
  coder::array<real_T, 2U> gate;
  coder::array<real_T, 2U> local;
  coder::array<real_T, 2U> moment;
  coder::array<real_T, 2U> mu;
  coder::array<real_T, 2U> near;
  coder::array<real_T, 2U> offset;
  coder::array<real_T, 2U> pos;
  coder::array<real_T, 2U> position;
  coder::array<real_T, 2U> q;
  coder::array<real_T, 2U> raw;
  coder::array<real_T, 2U> t;
  coder::array<real_T, 2U> varargin_1;
  coder::array<real_T, 2U> vl;
  coder::array<real_T, 2U> w;
  coder::array<real_T, 2U> x;
  coder::array<real_T, 2U> xcp;
  coder::array<real_T, 1U> b;
  coder::array<int32_T, 2U> r2;
  coder::array<int32_T, 2U> r5;
  coder::array<int32_T, 2U> r7;
  coder::array<int32_T, 2U> r8;
  coder::array<int32_T, 1U> r6;
  coder::array<boolean_T, 2U> active;
  coder::array<boolean_T, 2U> planar;
  coder::array<boolean_T, 2U> use_cp;
  real_T S;
  real_T imm;
  real_T wet;
  int32_T i;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  //  Same quadrature and polar as the scalar reference, evaluated in one batch.
  S = foil.span * foil.chord;
  if (foil.area_each_user_override) {
    S = foil.area_each;
  }
  for (i = 0; i < 6; i++) {
    tau[i] = 0.0;
  }
  aux[0] = 0.0;
  aux[1] = 0.0;
  aux[2] = 0.0;
  wet = coder::sum(weights);
  imm = activation * wet;
  if (hydro_enable && (!(S <= 0.0)) && (!(imm <= 0.0))) {
    __m128d b_r;
    __m128d r1;
    real_T b_dv[3];
    real_T dv1[3];
    real_T c_varargin_1;
    real_T d;
    int32_T b_i;
    int32_T b_loop_ub;
    int32_T i1;
    int32_T input_sizes_idx_0_tmp;
    int32_T k;
    int32_T loop_ub;
    int32_T nx;
    int8_T input_sizes_idx_0;
    int8_T sizes_idx_0;
    boolean_T empty_non_axis_sizes;
    boolean_T exitg1;
    loop_ub = points.size(0);
    varargin_1.set_size(2, points.size(0));
    for (b_i = 0; b_i < loop_ub; b_i++) {
      varargin_1[2 * b_i] = points[b_i];
      varargin_1[2 * b_i + 1] = points[b_i + points.size(0)];
    }
    if (varargin_1.size(1) != 0) {
      nx = points.size(0);
    } else if (points.size(0) != 0) {
      nx = points.size(0);
    } else {
      nx = 0;
    }
    empty_non_axis_sizes = (nx == 0);
    if (empty_non_axis_sizes || (varargin_1.size(1) != 0)) {
      input_sizes_idx_0 = 2;
    } else {
      input_sizes_idx_0 = 0;
    }
    if (empty_non_axis_sizes || (points.size(0) != 0)) {
      sizes_idx_0 = 1;
    } else {
      sizes_idx_0 = 0;
    }
    input_sizes_idx_0_tmp = input_sizes_idx_0;
    b_varargin_1.set_size(input_sizes_idx_0 + sizes_idx_0, nx);
    for (b_i = 0; b_i < nx; b_i++) {
      for (k = 0; k < input_sizes_idx_0_tmp; k++) {
        b_varargin_1[k + b_varargin_1.size(0) * b_i] =
            varargin_1[k + input_sizes_idx_0 * b_i];
      }
      loop_ub = sizes_idx_0;
      for (k = 0; k < loop_ub; k++) {
        b_varargin_1[input_sizes_idx_0 + b_varargin_1.size(0) * b_i] = 0.0;
      }
    }
    coder::internal::blas::mtimes(R, b_varargin_1, offset);
    loop_ub = offset.size(1);
    position.set_size(3, offset.size(1));
    for (b_i = 0; b_i < loop_ub; b_i++) {
      b_r = _mm_loadu_pd(&offset[3 * b_i]);
      _mm_storeu_pd(&position[3 * b_i], _mm_add_pd(_mm_loadu_pd(&r[0]), b_r));
      position[3 * b_i + 2] = r[2] + offset[3 * b_i + 2];
    }
    if (position.size(1) == offset.size(1)) {
      b_loop_ub = position.size(1);
      b_omega.set_size(3, position.size(1));
      vl.set_size(3, offset.size(1));
      for (b_i = 0; b_i < b_loop_ub; b_i++) {
        d = position[3 * b_i + 2];
        imm = position[3 * b_i + 1];
        b_omega[3 * b_i] = omega[1] * d - imm * omega[2];
        c_varargin_1 = position[3 * b_i];
        b_omega[3 * b_i + 1] = c_varargin_1 * omega[2] - omega[0] * d;
        b_omega[3 * b_i + 2] = omega[0] * imm - c_varargin_1 * omega[1];
        d = offset[3 * b_i + 2];
        imm = offset[3 * b_i + 1];
        vl[3 * b_i] = 0.0 * d - 0.0 * imm;
        c_varargin_1 = offset[3 * b_i];
        vl[3 * b_i + 1] = 0.0 * c_varargin_1 - 0.0 * d;
        vl[3 * b_i + 2] = 0.0 * imm - 0.0 * c_varargin_1;
      }
      local.set_size(3, offset.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_r = _mm_loadu_pd(&b_omega[3 * b_i]);
        r1 = _mm_loadu_pd(&vl[3 * b_i]);
        _mm_storeu_pd(
            &local[3 * b_i],
            _mm_add_pd(_mm_add_pd(_mm_add_pd(_mm_loadu_pd(&v[0]), b_r),
                                  _mm_loadu_pd(&rdot[0])),
                       r1));
        local[3 * b_i + 2] =
            ((v[2] + b_omega[3 * b_i + 2]) + rdot[2]) + vl[3 * b_i + 2];
      }
      loop_ub = local.size(1);
      b_omega.set_size(3, local.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_omega[3 * b_i] = local[3 * b_i];
        b_omega[3 * b_i + 1] = local[3 * b_i + 1];
        b_omega[3 * b_i + 2] = local[3 * b_i + 2];
      }
      coder::internal::blas::b_mtimes(R, b_omega, local);
    } else {
      binary_expand_op_40(local, R, v, omega, position, rdot, offset);
    }
    loop_ub = local.size(1);
    vl.set_size(3, local.size(1));
    i1 = 3 * local.size(1);
    for (b_i = 0; b_i < i1; b_i++) {
      c_varargin_1 = local[b_i];
      vl[b_i] = c_varargin_1 * c_varargin_1;
    }
    if (vl.size(1) == 0) {
      V.set_size(1, 0);
    } else {
      b_i = vl.size(1);
      V.set_size(1, vl.size(1));
      for (nx = 0; nx < b_i; nx++) {
        V[nx] = coder::sumColumnB(vl, nx + 1);
      }
    }
    nx = V.size(1);
    input_sizes_idx_0_tmp = (V.size(1) / 2) << 1;
    i = input_sizes_idx_0_tmp - 2;
    for (k = 0; k <= i; k += 2) {
      b_r = _mm_loadu_pd(&V[k]);
      _mm_storeu_pd(&V[k], _mm_sqrt_pd(b_r));
    }
    for (k = input_sizes_idx_0_tmp; k < nx; k++) {
      V[k] = muDoubleScalarSqrt(V[k]);
    }
    b_local.set_size(1, local.size(1));
    mu.set_size(1, local.size(1));
    for (b_i = 0; b_i < loop_ub; b_i++) {
      b_local[b_i] = local[3 * b_i];
      mu[b_i] = local[3 * b_i + 2];
    }
    i1 = b_local.size(1);
    i = mu.size(1);
    b_i = muIntScalarMin_sint32(i1, i);
    Vxz.set_size(1, b_i);
    for (k = 0; k < b_i; k++) {
      Vxz[k] = muDoubleScalarHypot(b_local[k], mu[k]);
    }
    b_loop_ub = weights.size(0);
    w.set_size(1, weights.size(0));
    input_sizes_idx_0_tmp = (weights.size(0) / 2) << 1;
    i = input_sizes_idx_0_tmp - 2;
    for (b_i = 0; b_i <= i; b_i += 2) {
      _mm_storeu_pd(&w[b_i], _mm_mul_pd(_mm_set1_pd(activation),
                                        _mm_loadu_pd(&weights[b_i])));
    }
    for (b_i = input_sizes_idx_0_tmp; b_i < b_loop_ub; b_i++) {
      w[b_i] = activation * weights[b_i];
    }
    k = V.size(1);
    active.set_size(1, V.size(1));
    for (b_i = 0; b_i < k; b_i++) {
      active[b_i] = (V[b_i] >= 1.0E-9);
    }
    if (active.size(1) == Vxz.size(1)) {
      planar.set_size(1, V.size(1));
      for (b_i = 0; b_i < k; b_i++) {
        planar[b_i] = (active[b_i] && (Vxz[b_i] >= 1.0E-9));
      }
    } else {
      binary_expand_op_39(planar, active, Vxz);
    }
    imm = -0.5 * P.env.rho * S;
    raw.set_size(1, local.size(1));
    for (k = 0; k < loop_ub; k++) {
      raw[k] = muDoubleScalarAbs(local[3 * k + 1]);
    }
    if (w.size(1) == 1) {
      b_i = local.size(1);
    } else {
      b_i = w.size(1);
    }
    if (b_i == 1) {
      i1 = raw.size(1);
    } else {
      i1 = b_i;
    }
    if ((w.size(1) == local.size(1)) && (b_i == raw.size(1)) &&
        (i1 == active.size(1))) {
      loop_ub = w.size(1);
      vl.set_size(3, w.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        vl[3 * b_i] = 0.0;
        vl[3 * b_i + 1] = imm * w[b_i] * hydro_Cy * local[3 * b_i + 1] *
                          raw[b_i] * static_cast<real_T>(active[b_i]);
        vl[3 * b_i + 2] = 0.0;
      }
      coder::internal::blas::c_mtimes(R, vl, Fspan);
    } else {
      binary_expand_op_38(Fspan, R, w, imm, hydro_Cy, local, raw, active);
    }
    if (Fspan.size(1) == 1) {
      b_i = position.size(1);
    } else {
      b_i = Fspan.size(1);
    }
    if (position.size(1) == 1) {
      k = Fspan.size(1);
    } else {
      k = position.size(1);
    }
    if ((position.size(1) == Fspan.size(1)) &&
        (Fspan.size(1) == position.size(1)) && (k == b_i) &&
        (Fspan.size(1) == position.size(1)) &&
        (position.size(1) == Fspan.size(1)) && (b_i == k) &&
        (position.size(1) == Fspan.size(1)) &&
        (Fspan.size(1) == position.size(1)) && (k == b_i)) {
      loop_ub = position.size(1);
      moment.set_size(3, position.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        moment[3 * b_i] = position[3 * b_i + 1] * Fspan[3 * b_i + 2] -
                          Fspan[3 * b_i + 1] * position[3 * b_i + 2];
      }
      k = Fspan.size(1);
      for (b_i = 0; b_i < k; b_i++) {
        moment[3 * b_i + 1] = Fspan[3 * b_i] * position[3 * b_i + 2] -
                              position[3 * b_i] * Fspan[3 * b_i + 2];
      }
      for (b_i = 0; b_i < loop_ub; b_i++) {
        moment[3 * b_i + 2] = position[3 * b_i] * Fspan[3 * b_i + 1] -
                              Fspan[3 * b_i] * position[3 * b_i + 1];
      }
    } else {
      binary_expand_op_37(moment, position, Fspan);
    }
    empty_non_axis_sizes = false;
    nx = 1;
    exitg1 = false;
    while ((!exitg1) && (nx <= planar.size(1))) {
      if (planar[nx - 1]) {
        empty_non_axis_sizes = true;
        exitg1 = true;
      } else {
        nx++;
      }
    }
    if (empty_non_axis_sizes) {
      __m128d r3;
      __m128d r4;
      int32_T end_tmp;
      uint32_T uv[2];
      end_tmp = planar.size(1);
      nx = 0;
      for (i = 0; i < end_tmp; i++) {
        if (planar[i]) {
          nx++;
        }
      }
      r2.set_size(1, nx);
      nx = 0;
      for (i = 0; i < end_tmp; i++) {
        if (planar[i]) {
          r2[nx] = i;
          nx++;
        }
      }
      loop_ub = r2.size(1);
      b_vl.set_size(3, r2.size(1));
      pos.set_size(3, r2.size(1));
      b_local.set_size(1, r2.size(1));
      mu.set_size(1, r2.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        k = r2[b_i];
        b_vl[3 * b_i] = local[3 * k];
        pos[3 * b_i] = position[3 * k];
        b_vl[3 * b_i + 1] = local[3 * k + 1];
        pos[3 * b_i + 1] = position[3 * k + 1];
        b_vl[3 * b_i + 2] = local[3 * k + 2];
        pos[3 * b_i + 2] = position[3 * k + 2];
        b_local[b_i] = b_vl[3 * b_i + 2];
        mu[b_i] = b_vl[3 * b_i];
      }
      i = b_local.size(1);
      i1 = mu.size(1);
      b_i = muIntScalarMin_sint32(i, i1);
      raw.set_size(1, b_i);
      for (k = 0; k < b_i; k++) {
        raw[k] = muDoubleScalarAtan2(b_local[k], mu[k]);
      }
      raw.set_size(1, raw.size(1));
      b_loop_ub = raw.size(1) - 1;
      input_sizes_idx_0_tmp = (raw.size(1) / 2) << 1;
      i = input_sizes_idx_0_tmp - 2;
      for (b_i = 0; b_i <= i; b_i += 2) {
        b_r = _mm_loadu_pd(&raw[b_i]);
        _mm_storeu_pd(&raw[b_i], _mm_add_pd(_mm_set1_pd(hydro_incidence), b_r));
      }
      for (b_i = input_sizes_idx_0_tmp; b_i <= b_loop_ub; b_i++) {
        raw[b_i] = hydro_incidence + raw[b_i];
      }
      b_loop_ub = raw.size(1);
      b_local.set_size(1, raw.size(1));
      for (k = 0; k < b_loop_ub; k++) {
        d = raw[k];
        b_local[k] = muDoubleScalarSin(d);
        d = muDoubleScalarCos(d);
        raw[k] = d;
      }
      x.set_size(1, raw.size(1));
      for (k = 0; k < b_loop_ub; k++) {
        x[k] = muDoubleScalarAbs(raw[k]);
      }
      if (b_local.size(1) == x.size(1)) {
        alpha.set_size(1, raw.size(1));
        for (b_i = 0; b_i < b_loop_ub; b_i++) {
          c_varargin_1 = b_local[b_i];
          imm = x[b_i];
          alpha[b_i] = muDoubleScalarAtan2(c_varargin_1, imm);
        }
      } else {
        coder::internal::expand_atan2(b_local, x, alpha);
      }
      lookup(alpha, hydro_alpha_stall, hydro_K, hydro_CD0, hydro_CL_alpha,
             hydro_CL_max, hydro_use_common_table, P.hydro.foil_table_enable,
             P.hydro.foil_table_enforce_symmetry, P.hydro.foil_alpha_deg,
             P.hydro.foil_CL, P.hydro.foil_CD_alpha_deg, P.hydro.foil_CD,
             P.hydro.foil_xcp_alpha_deg, P.hydro.foil_xcp_from_mac_m,
             P.hydro.foil_CD90, CL, CD, xcp, active);
      imm = muDoubleScalarMax(P.hydro.foil_speed_blend_width, 1.0E-6);
      gate.set_size(1, r2.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        c_varargin_1 = (Vxz[r2[b_i]] - P.hydro.min_speed) / imm;
        gate[b_i] =
            muDoubleScalarMin(muDoubleScalarMax(c_varargin_1, 0.0), 1.0);
      }
      gate.set_size(1, gate.size(1));
      b_loop_ub = gate.size(1) - 1;
      for (b_i = 0; b_i <= b_loop_ub; b_i++) {
        c_varargin_1 = gate[b_i];
        c_varargin_1 = c_varargin_1 * c_varargin_1 * (3.0 - 2.0 * c_varargin_1);
        gate[b_i] = c_varargin_1;
      }
      imm = 0.5 * P.env.rho;
      q.set_size(1, r2.size(1));
      position.set_size(3, r2.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        c_varargin_1 = Vxz[r2[b_i]];
        q[b_i] = imm * (c_varargin_1 * c_varargin_1);
        position[3 * b_i] = offset[3 * r2[b_i]];
        position[3 * b_i + 1] = offset[3 * r2[b_i] + 1];
        position[3 * b_i + 2] = offset[3 * r2[b_i] + 2];
      }
      coder::internal::blas::d_mtimes(normal, position, depth);
      depth.set_size(1, depth.size(1));
      b_loop_ub = depth.size(1) - 1;
      input_sizes_idx_0_tmp = (depth.size(1) / 2) << 1;
      i = input_sizes_idx_0_tmp - 2;
      for (b_i = 0; b_i <= i; b_i += 2) {
        b_r = _mm_loadu_pd(&depth[b_i]);
        _mm_storeu_pd(&depth[b_i], _mm_add_pd(_mm_set1_pd(H), b_r));
      }
      for (b_i = input_sizes_idx_0_tmp; b_i <= b_loop_ub; b_i++) {
        depth[b_i] = H + depth[b_i];
      }
      if (P.surface.enable) {
        imm = muDoubleScalarMax(foil.chord, 1.0E-6);
        b_loop_ub = depth.size(1);
        b_mu.set_size(1, depth.size(1));
        for (b_i = 0; b_i < b_loop_ub; b_i++) {
          c_varargin_1 = depth[b_i];
          b_mu[b_i] = muDoubleScalarMax(c_varargin_1, 0.0) / imm;
        }
        imm = muDoubleScalarMax(P.hydro.glide_KL_depth, 1.0E-6);
        b_local.set_size(1, depth.size(1));
        input_sizes_idx_0_tmp = (b_mu.size(1) / 2) << 1;
        i = input_sizes_idx_0_tmp - 2;
        for (b_i = 0; b_i <= i; b_i += 2) {
          b_r = _mm_loadu_pd(&b_mu[b_i]);
          _mm_storeu_pd(
              &b_local[b_i],
              _mm_div_pd(_mm_mul_pd(b_r, _mm_set1_pd(-1.0)), _mm_set1_pd(imm)));
        }
        for (b_i = input_sizes_idx_0_tmp; b_i < b_loop_ub; b_i++) {
          b_local[b_i] = -b_mu[b_i] / imm;
        }
        nx = b_local.size(1);
        for (k = 0; k < nx; k++) {
          b_local[k] = muDoubleScalarExp(b_local[k]);
        }
        KL.set_size(1, b_local.size(1));
        imm = muDoubleScalarMax(P.hydro.glide_KD_depth, 1.0E-6);
        raw.set_size(1, depth.size(1));
        for (b_i = 0; b_i < nx; b_i++) {
          c_varargin_1 = 1.0 - (1.0 - P.hydro.glide_KL_min) * b_local[b_i];
          KL[b_i] = muDoubleScalarMin(
              muDoubleScalarMax(c_varargin_1, P.hydro.glide_KL_min), 1.0);
          raw[b_i] = -b_mu[b_i] / imm;
        }
        for (k = 0; k < b_loop_ub; k++) {
          raw[k] = muDoubleScalarExp(raw[k]);
        }
        raw.set_size(1, raw.size(1));
        imm = P.hydro.glide_KD_surface - 1.0;
        i1 = raw.size(1) - 1;
        for (b_i = 0; b_i <= i; b_i += 2) {
          b_r = _mm_loadu_pd(&raw[b_i]);
          _mm_storeu_pd(&raw[b_i], _mm_add_pd(_mm_mul_pd(_mm_set1_pd(imm), b_r),
                                              _mm_set1_pd(1.0)));
        }
        for (b_i = input_sizes_idx_0_tmp; b_i <= i1; b_i++) {
          raw[b_i] = imm * raw[b_i] + 1.0;
        }
        imm = muDoubleScalarMax(P.unified.near_surface_drag_depth, 1.0E-6);
        near.set_size(1, depth.size(1));
        for (b_i = 0; b_i <= i; b_i += 2) {
          b_r = _mm_loadu_pd(&b_mu[b_i]);
          _mm_storeu_pd(
              &near[b_i],
              _mm_div_pd(_mm_mul_pd(b_r, _mm_set1_pd(-1.0)), _mm_set1_pd(imm)));
        }
        for (b_i = input_sizes_idx_0_tmp; b_i < b_loop_ub; b_i++) {
          near[b_i] = -b_mu[b_i] / imm;
        }
        nx = near.size(1);
        for (k = 0; k < nx; k++) {
          near[k] = muDoubleScalarExp(near[k]);
        }
        if (P.surface.foil_empirical_enable) {
          L.set_size(1, depth.size(1));
          for (b_i = 0; b_i < b_loop_ub; b_i++) {
            c_varargin_1 = depth[b_i];
            L[b_i] = muDoubleScalarMax(c_varargin_1, 0.0);
          }
          mu.set_size(1, depth.size(1));
          for (b_i = 0; b_i <= i; b_i += 2) {
            b_r = _mm_loadu_pd(&L[b_i]);
            _mm_storeu_pd(&mu[b_i], _mm_div_pd(b_r, _mm_set1_pd(foil.chord)));
          }
          for (b_i = input_sizes_idx_0_tmp; b_i < b_loop_ub; b_i++) {
            mu[b_i] = L[b_i] / foil.chord;
          }
          Fr2.set_size(1, r2.size(1));
          imm = P.env.g * foil.chord;
          for (b_i = 0; b_i < loop_ub; b_i++) {
            c_varargin_1 = Vxz[r2[b_i]];
            Fr2[b_i] = c_varargin_1 * c_varargin_1 / imm;
          }
          k = mu.size(1);
          KL.set_size(1, mu.size(1));
          for (b_i = 0; b_i < k; b_i++) {
            c_varargin_1 = mu[b_i];
            KL[b_i] = c_varargin_1 * c_varargin_1;
          }
          b_local.set_size(1, r2.size(1));
          input_sizes_idx_0_tmp = (Fr2.size(1) / 2) << 1;
          i = input_sizes_idx_0_tmp - 2;
          for (k = 0; k <= i; k += 2) {
            b_r = _mm_loadu_pd(&Fr2[k]);
            _mm_storeu_pd(&b_local[k], _mm_sqrt_pd(b_r));
          }
          for (k = input_sizes_idx_0_tmp; k < loop_ub; k++) {
            b_local[k] = muDoubleScalarSqrt(Fr2[k]);
          }
          if (b_local.size(1) == mu.size(1)) {
            k = b_local.size(1) - 1;
            b_local.set_size(1, b_local.size(1));
            input_sizes_idx_0_tmp = (b_local.size(1) / 2) << 1;
            i = input_sizes_idx_0_tmp - 2;
            for (b_i = 0; b_i <= i; b_i += 2) {
              b_r = _mm_loadu_pd(&b_local[b_i]);
              r1 = _mm_loadu_pd(&mu[b_i]);
              _mm_storeu_pd(
                  &b_local[b_i],
                  _mm_sub_pd(_mm_sub_pd(_mm_set1_pd(-0.298),
                                        _mm_mul_pd(_mm_set1_pd(0.433), b_r)),
                             _mm_mul_pd(_mm_set1_pd(0.544), r1)));
            }
            for (b_i = input_sizes_idx_0_tmp; b_i <= k; b_i++) {
              b_local[b_i] = (-0.298 - 0.433 * b_local[b_i]) - 0.544 * mu[b_i];
            }
          } else {
            binary_expand_op_34(b_local, mu);
          }
          nx = b_local.size(1);
          for (k = 0; k < nx; k++) {
            b_local[k] = muDoubleScalarExp(b_local[k]);
          }
          imm = muDoubleScalarMax(hydro_K, 0.0);
          k = CL.size(1);
          raw.set_size(1, CL.size(1));
          for (b_i = 0; b_i < k; b_i++) {
            c_varargin_1 = CL[b_i];
            raw[b_i] = imm * (c_varargin_1 * c_varargin_1);
          }
          imm = muDoubleScalarMax(hydro_CD0, 0.0);
          nx = CD.size(1);
          x.set_size(1, CD.size(1));
          for (b_i = 0; b_i < nx; b_i++) {
            c_varargin_1 = CD[b_i] - imm;
            x[b_i] = muDoubleScalarMax(c_varargin_1, 0.0);
          }
          if (raw.size(1) == x.size(1)) {
            CDi.set_size(1, CL.size(1));
            for (b_i = 0; b_i < k; b_i++) {
              c_varargin_1 = raw[b_i];
              imm = x[b_i];
              CDi[b_i] = muDoubleScalarMin(c_varargin_1, imm);
            }
          } else {
            coder::internal::expand_min(raw, x, CDi);
          }
          imm =
              muDoubleScalarMax(1.5707963267948966 - hydro_alpha_stall, 1.0E-6);
          nx = alpha.size(1);
          raw.set_size(1, alpha.size(1));
          for (k = 0; k < nx; k++) {
            raw[k] = muDoubleScalarAbs(alpha[k]);
          }
          t.set_size(1, alpha.size(1));
          for (b_i = 0; b_i < nx; b_i++) {
            c_varargin_1 = (raw[b_i] - hydro_alpha_stall) / imm;
            t[b_i] =
                muDoubleScalarMin(muDoubleScalarMax(c_varargin_1, 0.0), 1.0);
          }
          t.set_size(1, t.size(1));
          nx = t.size(1) - 1;
          for (b_i = 0; b_i <= nx; b_i++) {
            c_varargin_1 = t[b_i];
            c_varargin_1 =
                1.0 - c_varargin_1 * c_varargin_1 * (3.0 - 2.0 * c_varargin_1);
            t[b_i] = c_varargin_1;
          }
          if (KL.size(1) == 1) {
            i = b_local.size(1);
          } else {
            i = KL.size(1);
          }
          if ((KL.size(1) == b_local.size(1)) && (t.size(1) == i)) {
            KL.set_size(1, alpha.size(1));
            input_sizes_idx_0_tmp = (t.size(1) / 2) << 1;
            i = input_sizes_idx_0_tmp - 2;
            for (b_i = 0; b_i <= i; b_i += 2) {
              b_r = _mm_loadu_pd(&KL[b_i]);
              r1 = _mm_loadu_pd(&b_local[b_i]);
              r3 = _mm_loadu_pd(&t[b_i]);
              b_r = _mm_mul_pd(_mm_set1_pd(P.surface.foil_depth_coefficient),
                               b_r);
              r4 = _mm_set1_pd(1.0);
              _mm_storeu_pd(
                  &KL[b_i],
                  _mm_add_pd(
                      _mm_mul_pd(
                          r3,
                          _mm_sub_pd(
                              _mm_mul_pd(
                                  _mm_div_pd(_mm_add_pd(b_r, r4),
                                             _mm_add_pd(b_r, _mm_set1_pd(2.0))),
                                  _mm_sub_pd(r4, r1)),
                              r4)),
                      r4));
            }
            for (b_i = input_sizes_idx_0_tmp; b_i <= nx; b_i++) {
              d = P.surface.foil_depth_coefficient * KL[b_i];
              KL[b_i] = t[b_i] * ((d + 1.0) / (d + 2.0) * (1.0 - b_local[b_i]) -
                                  1.0) +
                        1.0;
            }
          } else {
            binary_expand_op_33(KL, t, P, b_local);
          }
          if (t.size(1) == 1) {
            b_i = CDi.size(1);
          } else {
            b_i = t.size(1);
          }
          if (KL.size(1) == 1) {
            k = mu.size(1);
          } else {
            k = KL.size(1);
          }
          if (b_i == 1) {
            i = k;
          } else {
            i = b_i;
          }
          if ((t.size(1) == CDi.size(1)) && (KL.size(1) == mu.size(1)) &&
              (b_i == k) && (CD.size(1) == i)) {
            d = 0.14 * foil.span / foil.chord + 0.2;
            k = CD.size(1) - 1;
            CD.set_size(1, CD.size(1));
            for (b_i = 0; b_i <= k; b_i++) {
              c_varargin_1 = KL[b_i];
              imm = mu[b_i] / d + 1.0;
              c_varargin_1 =
                  CD[b_i] + t[b_i] * CDi[b_i] *
                                (c_varargin_1 * c_varargin_1 *
                                     (muDoubleScalarPower(imm, -2.0) + 1.0) -
                                 1.0);
              CD[b_i] = muDoubleScalarMax(c_varargin_1, 0.0);
            }
          } else {
            binary_expand_op_32(CD, t, CDi, KL, mu, foil);
          }
          imm = muDoubleScalarMax(foil.thickness / 2.0, 1.0E-8 * foil.chord);
          raw.set_size(1, depth.size(1));
          for (b_i = 0; b_i < b_loop_ub; b_i++) {
            c_varargin_1 = (L[b_i] - imm) / imm;
            raw[b_i] =
                muDoubleScalarMin(muDoubleScalarMax(c_varargin_1, 0.0), 1.0);
          }
          raw.set_size(1, raw.size(1));
          for (b_i = 0; b_i <= i1; b_i++) {
            c_varargin_1 = raw[b_i];
            c_varargin_1 =
                c_varargin_1 * c_varargin_1 * (3.0 - 2.0 * c_varargin_1);
            raw[b_i] = c_varargin_1;
          }
          if (Fr2.size(1) == raw.size(1)) {
            use_cp.set_size(1, r2.size(1));
            for (b_i = 0; b_i < loop_ub; b_i++) {
              use_cp[b_i] = ((Fr2[b_i] > 1.0E-14) && (raw[b_i] > 0.0));
            }
          } else {
            binary_expand_op_31(use_cp, Fr2, raw);
          }
          input_sizes_idx_0_tmp = use_cp.size(1);
          nx = 0;
          for (i = 0; i < input_sizes_idx_0_tmp; i++) {
            if (use_cp[i]) {
              nx++;
            }
          }
          r7.set_size(1, nx);
          nx = 0;
          for (i = 0; i < input_sizes_idx_0_tmp; i++) {
            if (use_cp[i]) {
              r7[nx] = i;
              nx++;
            }
          }
          b_loop_ub = r7.size(1);
          x.set_size(1, r7.size(1));
          for (b_i = 0; b_i < b_loop_ub; b_i++) {
            k = r7[b_i];
            x[b_i] = -2.0 * mu[k] / Fr2[k];
          }
          for (k = 0; k < b_loop_ub; k++) {
            x[k] = muDoubleScalarExp(x[k]);
          }
          if (r7.size(1) == 1) {
            i1 = x.size(1);
          } else {
            i1 = r7.size(1);
          }
          if ((r7.size(1) == x.size(1)) && (r7.size(1) == i1)) {
            b_local.set_size(1, r7.size(1));
            for (b_i = 0; b_i < b_loop_ub; b_i++) {
              k = r7[b_i];
              c_varargin_1 = CL[k] * KL[k];
              b_local[b_i] =
                  CD[k] + P.surface.foil_wave_drag_scale * t[k] * raw[k] * 0.5 *
                              (c_varargin_1 * c_varargin_1) / Fr2[k] * x[b_i];
            }
            for (b_i = 0; b_i < b_loop_ub; b_i++) {
              CD[r7[b_i]] = b_local[b_i];
            }
          } else {
            binary_expand_op_30(CD, r7, P, t, raw, CL, KL, Fr2, x);
          }
          raw.set_size(1, KL.size(1));
          b_loop_ub = KL.size(1);
          for (b_i = 0; b_i < b_loop_ub; b_i++) {
            raw[b_i] = 1.0;
          }
        }
      } else {
        KL.set_size(1, r2.size(1));
        i1 = r2.size(1);
        raw.set_size(1, r2.size(1));
        near.set_size(1, r2.size(1));
        b_mu.set_size(1, r2.size(1));
        depth.set_size(1, r2.size(1));
        for (b_i = 0; b_i < i1; b_i++) {
          KL[b_i] = 1.0;
          raw[b_i] = 1.0;
          near[b_i] = 0.0;
          b_mu[b_i] = rtNaN;
          depth[b_i] = rtNaN;
        }
      }
      if (q.size(1) == r2.size(1)) {
        x.set_size(1, r2.size(1));
        for (b_i = 0; b_i < loop_ub; b_i++) {
          x[b_i] = q[b_i] * S * w[r2[b_i]];
        }
      } else {
        binary_expand_op_29(x, q, S, w, r2);
      }
      if (x.size(1) == 1) {
        b_i = CL.size(1);
      } else {
        b_i = x.size(1);
      }
      if (b_i == 1) {
        i1 = KL.size(1);
      } else {
        i1 = b_i;
      }
      if ((x.size(1) == CL.size(1)) && (b_i == KL.size(1)) &&
          (i1 == gate.size(1))) {
        loop_ub = x.size(1);
        L.set_size(1, x.size(1));
        input_sizes_idx_0_tmp = (x.size(1) / 2) << 1;
        i = input_sizes_idx_0_tmp - 2;
        for (b_i = 0; b_i <= i; b_i += 2) {
          b_r = _mm_loadu_pd(&x[b_i]);
          r1 = _mm_loadu_pd(&CL[b_i]);
          r3 = _mm_loadu_pd(&KL[b_i]);
          r4 = _mm_loadu_pd(&gate[b_i]);
          _mm_storeu_pd(&L[b_i],
                        _mm_mul_pd(_mm_mul_pd(_mm_mul_pd(b_r, r1), r3), r4));
        }
        for (b_i = input_sizes_idx_0_tmp; b_i < loop_ub; b_i++) {
          L[b_i] = x[b_i] * CL[b_i] * KL[b_i] * gate[b_i];
        }
      } else {
        binary_expand_op_28(L, x, CL, KL, gate);
      }
      if (near.size(1) == 1) {
        b_i = q.size(1);
      } else {
        b_i = near.size(1);
      }
      if (b_i == 1) {
        k = r2.size(1);
      } else {
        k = b_i;
      }
      if (k == 1) {
        nx = CD.size(1);
      } else {
        nx = k;
      }
      if (nx == 1) {
        i1 = raw.size(1);
      } else {
        i1 = nx;
      }
      if ((near.size(1) == q.size(1)) && (b_i == r2.size(1)) &&
          (k == CD.size(1)) && (nx == raw.size(1)) && (i1 == gate.size(1))) {
        loop_ub = near.size(1);
        CDi.set_size(1, near.size(1));
        for (b_i = 0; b_i < loop_ub; b_i++) {
          c_varargin_1 =
              static_cast<real_T>(P.hydro.underwater_drag_enable) +
              (1.0 - static_cast<real_T>(P.hydro.underwater_drag_enable)) *
                  near[b_i];
          CDi[b_i] =
              muDoubleScalarMin(muDoubleScalarMax(c_varargin_1, 0.0), 1.0) *
              q[b_i] * S * w[r2[b_i]] * CD[b_i] * raw[b_i] * gate[b_i];
        }
      } else {
        binary_expand_op_27(CDi, P, near, q, S, w, r2, CD, raw, gate);
      }
      uv[0] = 1U;
      uv[1] = static_cast<uint32_T>(r2.size(1));
      if (L.size(1) == 1) {
        b_i = r2.size(1);
      } else {
        b_i = L.size(1);
      }
      if (CDi.size(1) == 1) {
        k = r2.size(1);
      } else {
        k = CDi.size(1);
      }
      if (r2.size(1) == 1) {
        i = b_i;
      } else {
        i = r2.size(1);
      }
      if (r2.size(1) == 1) {
        i1 = k;
      } else {
        i1 = r2.size(1);
      }
      if ((L.size(1) == r2.size(1)) && (r2.size(1) == b_i) &&
          (CDi.size(1) == r2.size(1)) && (r2.size(1) == k) && (i == i1)) {
        loop_ub = r2.size(1);
        b_omega.set_size(3, r2.size(1));
        for (b_i = 0; b_i < loop_ub; b_i++) {
          b_omega[3 * b_i] = b_vl[3 * b_i + 2];
        }
        i1 = r2.size(1);
        for (b_i = 0; b_i < i1; b_i++) {
          b_omega[3 * b_i + 1] = 0.0;
        }
        vl.set_size(3, r2.size(1));
        for (b_i = 0; b_i < loop_ub; b_i++) {
          d = b_vl[3 * b_i];
          b_omega[3 * b_i + 2] = -d;
          vl[3 * b_i] = d;
        }
        for (b_i = 0; b_i < i1; b_i++) {
          vl[3 * b_i + 1] = 0.0;
        }
        for (b_i = 0; b_i < loop_ub; b_i++) {
          vl[3 * b_i + 2] = b_vl[3 * b_i + 2];
        }
        b_vl.set_size(3, r2.size(1));
        for (b_i = 0; b_i < loop_ub; b_i++) {
          k = r2[b_i];
          b_r = _mm_loadu_pd(&b_omega[3 * b_i]);
          r1 = _mm_loadu_pd(&vl[3 * b_i]);
          d = L[b_i] / Vxz[k];
          imm = CDi[b_i] / Vxz[k];
          _mm_storeu_pd(&b_vl[3 * b_i],
                        _mm_sub_pd(_mm_mul_pd(b_r, _mm_set1_pd(d)),
                                   _mm_mul_pd(r1, _mm_set1_pd(imm))));
          b_vl[3 * b_i + 2] = b_omega[3 * b_i + 2] * d - vl[3 * b_i + 2] * imm;
        }
        coder::internal::blas::c_mtimes(R, b_vl, local);
      } else {
        binary_expand_op_26(local, R, b_vl, r2, uv, L, Vxz, CDi);
      }
      loop_ub = xcp.size(1);
      use_cp.set_size(1, xcp.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        d = xcp[b_i];
        use_cp[b_i] = ((!muDoubleScalarIsInf(d)) && (!muDoubleScalarIsNaN(d)));
      }
      if (!hydro_use_pressure_center_table) {
        use_cp.set_size(1, xcp.size(1));
        b_loop_ub = xcp.size(1);
        for (b_i = 0; b_i < b_loop_ub; b_i++) {
          use_cp[b_i] = false;
        }
      }
      nx = 0;
      for (i = 0; i < loop_ub; i++) {
        if (use_cp[i]) {
          nx++;
        }
      }
      r5.set_size(1, nx);
      nx = 0;
      for (i = 0; i < loop_ub; i++) {
        if (use_cp[i]) {
          r5[nx] = i;
          nx++;
        }
      }
      loop_ub = r5.size(1);
      position.set_size(3, r5.size(1));
      r6.set_size(r5.size(1));
      b_local.set_size(1, r5.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        position[3 * b_i] = pos[3 * r5[b_i]];
        position[3 * b_i + 1] = pos[3 * r5[b_i] + 1];
        position[3 * b_i + 2] = pos[3 * r5[b_i] + 2];
        k = r5[b_i];
        r6[b_i] = k;
        b_local[b_i] = P.hydro.foil.mac_le_offset + xcp[k];
      }
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_r = _mm_loadu_pd(&position[3 * b_i]);
        _mm_storeu_pd(
            &pos[3 * r6[b_i]],
            _mm_add_pd(b_r, _mm_add_pd(_mm_set1_pd(0.0),
                                       _mm_mul_pd(_mm_loadu_pd(&R[0]),
                                                  _mm_set1_pd(b_local[b_i])))));
        pos[3 * r6[b_i] + 2] = position[3 * b_i + 2] + R[2] * b_local[b_i];
      }
      loop_ub = r2.size(1);
      position.set_size(3, r2.size(1));
      r6.set_size(r2.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        position[3 * b_i] = Fspan[3 * r2[b_i]];
        position[3 * b_i + 1] = Fspan[3 * r2[b_i] + 1];
        position[3 * b_i + 2] = Fspan[3 * r2[b_i] + 2];
        r6[b_i] = r2[b_i];
      }
      if (position.size(1) == local.size(1)) {
        for (b_i = 0; b_i < loop_ub; b_i++) {
          b_r = _mm_loadu_pd(&position[3 * b_i]);
          r1 = _mm_loadu_pd(&local[3 * b_i]);
          _mm_storeu_pd(&Fspan[3 * r6[b_i]], _mm_add_pd(b_r, r1));
          Fspan[3 * r6[b_i] + 2] = position[3 * b_i + 2] + local[3 * b_i + 2];
        }
      } else {
        binary_expand_op_25(Fspan, r6, position, local);
      }
      position.set_size(3, r2.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        position[3 * b_i] = moment[3 * r2[b_i]];
        position[3 * b_i + 1] = moment[3 * r2[b_i] + 1];
        position[3 * b_i + 2] = moment[3 * r2[b_i] + 2];
      }
      if (local.size(1) == 1) {
        b_i = pos.size(1);
      } else {
        b_i = local.size(1);
      }
      if (pos.size(1) == 1) {
        k = local.size(1);
      } else {
        k = pos.size(1);
      }
      if (k == 1) {
        nx = b_i;
      } else {
        nx = k;
      }
      if (x.size(1) == 1) {
        input_sizes_idx_0_tmp = gate.size(1);
      } else {
        input_sizes_idx_0_tmp = x.size(1);
      }
      if (nx == 1) {
        i = input_sizes_idx_0_tmp;
      } else {
        i = nx;
      }
      if ((pos.size(1) == local.size(1)) && (local.size(1) == pos.size(1)) &&
          (k == b_i) && (local.size(1) == pos.size(1)) &&
          (pos.size(1) == local.size(1)) && (b_i == k) &&
          (pos.size(1) == local.size(1)) && (local.size(1) == pos.size(1)) &&
          (k == b_i) && (x.size(1) == gate.size(1)) &&
          (nx == input_sizes_idx_0_tmp) && (position.size(1) == i)) {
        b_loop_ub = x.size(1);
        b_local.set_size(1, x.size(1));
        input_sizes_idx_0_tmp = (x.size(1) / 2) << 1;
        i = input_sizes_idx_0_tmp - 2;
        for (b_i = 0; b_i <= i; b_i += 2) {
          b_r = _mm_loadu_pd(&x[b_i]);
          r1 = _mm_loadu_pd(&gate[b_i]);
          _mm_storeu_pd(
              &b_local[b_i],
              _mm_mul_pd(_mm_mul_pd(_mm_mul_pd(b_r, _mm_set1_pd(foil.chord)),
                                    _mm_set1_pd(hydro_CM0)),
                         r1));
        }
        for (b_i = input_sizes_idx_0_tmp; b_i < b_loop_ub; b_i++) {
          b_local[b_i] = x[b_i] * foil.chord * hydro_CM0 * gate[b_i];
        }
        b_loop_ub = pos.size(1);
        vl.set_size(3, pos.size(1));
        for (b_i = 0; b_i < b_loop_ub; b_i++) {
          vl[3 * b_i] = pos[3 * b_i + 1] * local[3 * b_i + 2] -
                        local[3 * b_i + 1] * pos[3 * b_i + 2];
        }
        k = local.size(1);
        for (b_i = 0; b_i < k; b_i++) {
          vl[3 * b_i + 1] = local[3 * b_i] * pos[3 * b_i + 2] -
                            pos[3 * b_i] * local[3 * b_i + 2];
        }
        for (b_i = 0; b_i < b_loop_ub; b_i++) {
          vl[3 * b_i + 2] = pos[3 * b_i] * local[3 * b_i + 1] -
                            local[3 * b_i] * pos[3 * b_i + 1];
        }
        b_loop_ub = b_local.size(1);
        b_omega.set_size(3, b_local.size(1));
        for (b_i = 0; b_i < b_loop_ub; b_i++) {
          _mm_storeu_pd(
              &b_omega[3 * b_i],
              _mm_mul_pd(_mm_loadu_pd(&R[3]), _mm_set1_pd(b_local[b_i])));
          b_omega[3 * b_i + 2] = R[5] * b_local[b_i];
        }
        b_loop_ub = r6.size(0);
        for (b_i = 0; b_i < b_loop_ub; b_i++) {
          b_r = _mm_loadu_pd(&vl[3 * b_i]);
          r1 = _mm_loadu_pd(&b_omega[3 * b_i]);
          r3 = _mm_loadu_pd(&position[3 * b_i]);
          _mm_storeu_pd(&moment[3 * r6[b_i]],
                        _mm_add_pd(r3, _mm_add_pd(b_r, r1)));
          moment[3 * r6[b_i] + 2] =
              position[3 * b_i + 2] + (vl[3 * b_i + 2] + b_omega[3 * b_i + 2]);
        }
      } else {
        binary_expand_op_24(moment, r6, position, pos, local, R, x, foil,
                            hydro_CM0, gate);
      }
      if (r2.size(1) == alpha.size(1)) {
        b_local.set_size(1, r2.size(1));
        for (b_i = 0; b_i < loop_ub; b_i++) {
          b_local[b_i] = weights[r2[b_i]] * alpha[b_i];
        }
        aux[0] = coder::sum(L);
        aux[1] = coder::sum(CDi);
        aux[2] = coder::sum(b_local) / wet;
      } else {
        binary_expand_op_23(aux, L, CDi, weights, r2, alpha, wet);
      }
      loop_ub = r2.size(1);
      b.set_size(r2.size(1));
      b_V.set_size(11, r2.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        k = r2[b_i];
        b[b_i] = weights[k] / wet;
        b_V[11 * b_i] = V[k];
        b_V[11 * b_i + 1] = Vxz[k];
      }
      loop_ub = q.size(1);
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_V[11 * b_i + 2] = q[b_i];
      }
      loop_ub = alpha.size(1);
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_V[11 * b_i + 3] = alpha[b_i];
      }
      loop_ub = CL.size(1);
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_V[11 * b_i + 4] = CL[b_i];
      }
      loop_ub = CD.size(1);
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_V[11 * b_i + 5] = CD[b_i];
      }
      loop_ub = KL.size(1);
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_V[11 * b_i + 6] = KL[b_i];
      }
      loop_ub = raw.size(1);
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_V[11 * b_i + 7] = raw[b_i];
      }
      loop_ub = gate.size(1);
      for (b_i = 0; b_i < loop_ub; b_i++) {
        b_V[11 * b_i + 8] = gate[b_i];
      }
      i1 = depth.size(1);
      for (b_i = 0; b_i < i1; b_i++) {
        b_V[11 * b_i + 9] = depth[b_i];
      }
      for (b_i = 0; b_i < i1; b_i++) {
        b_V[11 * b_i + 10] = b_mu[b_i];
      }
      real_T means[11];
      coder::internal::blas::mtimes(b_V, b, means);
      //  Scalar diagnostics use V/Vxz before returning from a span-only point.
      nx = 0;
      for (i = 0; i < end_tmp; i++) {
        if (!planar[i]) {
          nx++;
        }
      }
      r8.set_size(1, nx);
      nx = 0;
      for (i = 0; i < end_tmp; i++) {
        if (!planar[i]) {
          r8[nx] = i;
          nx++;
        }
      }
      loop_ub = r8.size(1);
      b_local.set_size(1, r8.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        k = r8[b_i];
        b_local[b_i] = weights[k] * V[k];
      }
      b_local.set_size(1, r8.size(1));
      for (b_i = 0; b_i < loop_ub; b_i++) {
        k = r8[b_i];
        b_local[b_i] = weights[k] * Vxz[k];
      }
    } else {
      if (weights.size(0) == V.size(1)) {
        b_local.set_size(1, weights.size(0));
        for (b_i = 0; b_i <= i; b_i += 2) {
          b_r = _mm_loadu_pd(&V[b_i]);
          _mm_storeu_pd(&b_local[b_i],
                        _mm_mul_pd(_mm_loadu_pd(&weights[b_i]), b_r));
        }
        for (b_i = input_sizes_idx_0_tmp; b_i < b_loop_ub; b_i++) {
          b_local[b_i] = weights[b_i] * V[b_i];
        }
      } else {
        binary_expand_op_36(weights, V);
      }
      if (weights.size(0) == Vxz.size(1)) {
        b_local.set_size(1, weights.size(0));
        for (b_i = 0; b_i <= i; b_i += 2) {
          b_r = _mm_loadu_pd(&Vxz[b_i]);
          _mm_storeu_pd(&b_local[b_i],
                        _mm_mul_pd(_mm_loadu_pd(&weights[b_i]), b_r));
        }
        for (b_i = input_sizes_idx_0_tmp; b_i < b_loop_ub; b_i++) {
          b_local[b_i] = weights[b_i] * Vxz[b_i];
        }
      } else {
        binary_expand_op_35(weights, Vxz);
      }
    }
    coder::sum(Fspan, b_dv);
    coder::sum(moment, dv1);
    tau[0] = b_dv[0];
    tau[3] = dv1[0];
    tau[1] = b_dv[1];
    tau[4] = dv1[1];
    tau[2] = b_dv[2];
    tau[5] = dv1[2];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (auv_foil_batch_compiled.cpp)
