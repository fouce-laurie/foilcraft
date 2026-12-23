//
// auv_main_detail_compiled.cpp
//
// Code generation for function 'auv_main_detail_compiled'
//

// Include files
#include "auv_main_detail_compiled.h"
#include "all.h"
#include "auv_main_detail_compiled_data.h"
#include "auv_main_detail_compiled_internal_types.h"
#include "auv_main_detail_compiled_mexutil.h"
#include "auv_main_detail_compiled_types.h"
#include "auv_main_quadrature_compiled.h"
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
#include "blas.h"
#include "coder_array.h"
#include "coder_bounded_array.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstddef>
#include <emmintrin.h>

// Variable Definitions
static emlrtMCInfo emlrtMCI{ 56,       // lineNo
  5,                                   // colNo
  "auv_main_detail_compiled",          // fName
  "C:\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7\x9b\xae\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
  "ized\\auv_model_v14\\accelerators\\generated_v14_diagnostics\\auv_main_detail_compiled.m"// pName
};

static emlrtMCInfo b_emlrtMCI{ 87,     // lineNo
  13,                                  // colNo
  "auv_main_detail_compiled",          // fName
  "C:\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7\x9b\xae\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
  "ized\\auv_model_v14\\accelerators\\generated_v14_diagnostics\\auv_main_detail_compiled.m"// pName
};

// Function Declarations
static real_T average(const coder::array<real_T, 2U> &values, const coder::array<
                      real_T, 2U> &weights);
static void average(const coder::array<real_T, 2U> &values, const coder::array<
                    real_T, 2U> &weights, real_T b_value[2]);
static const mxArray *b_emlrt_marshallOut(const char_T u[30]);
static void b_error(const mxArray *m, const mxArray *m1, const mxArray *m2,
                    emlrtMCInfo &location);
static boolean_T binary_expand_op(const struct18_T *in1, const struct1_T *in2,
  const coder::array<boolean_T, 2U> &in3);
static boolean_T binary_expand_op_1(const coder::array<boolean_T, 2U> &in1,
  const coder::array<boolean_T, 2U> &in2);
static void binary_expand_op_10(struct18_T *in1, const coder::array<int32_T, 1U>
  &in2, const coder::array<real_T, 1U> &in3, const coder::array<int32_T, 2U>
  &in4, const coder::array<real_T, 2U> &in5, const coder::array<real_T, 2U> &in6);
static void binary_expand_op_104(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const struct1_T *in4);
static void binary_expand_op_106(coder::array<boolean_T, 2U> &in1, const coder::
  array<real_T, 2U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4);
static void binary_expand_op_11(coder::array<real_T, 2U> &in1, const coder::
  array<int32_T, 1U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4, const coder::array<int32_T, 2U> &in5, const coder::array<real_T, 2U>
  &in6, const struct18_T *in7, const coder::array<real_T, 2U> &in8);
static void binary_expand_op_12(coder::array<real_T, 2U> &in1, const coder::
  array<int32_T, 1U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4, const coder::array<int32_T, 2U> &in5, const struct16_T *in6, const
  struct18_T *in7, const coder::array<real_T, 2U> &in8);
static void binary_expand_op_14(coder::array<real_T, 2U> &in1, const struct16_T *
  in2, const coder::array<real_T, 2U> &in3);
static void binary_expand_op_15(struct18_T *in1);
static void binary_expand_op_16(struct18_T *in1);
static void binary_expand_op_17(struct18_T *in1, const coder::array<real_T, 2U>
  &in2, const coder::array<real_T, 2U> &in3);
static void binary_expand_op_18(struct18_T *in1, const coder::array<real_T, 2U>
  &in2, const coder::array<real_T, 2U> &in3);
static void binary_expand_op_19(struct18_T *in1, const coder::array<int32_T, 1U>
  &in2, const coder::array<real_T, 2U> &in3, real_T in4, const coder::array<
  int32_T, 2U> &in5);
static void binary_expand_op_2(struct18_T *in1, const coder::array<real_T, 2U>
  &in2, const coder::array<real_T, 1U> &in3);
static void binary_expand_op_20(coder::array<real_T, 2U> &in1, real_T in2, const
  struct18_T *in3, const coder::array<int32_T, 2U> &in4, const coder::array<
  real_T, 2U> &in5, const coder::array<real_T, 2U> &in6);
static void binary_expand_op_21(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const coder::array<boolean_T,
  2U> &in4);
static void binary_expand_op_23(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const struct1_T *in4);
static void binary_expand_op_25(coder::array<boolean_T, 2U> &in1, const coder::
  array<real_T, 2U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4);
static void binary_expand_op_3(struct18_T *in1, const coder::array<real_T, 2U>
  &in2, const coder::array<real_T, 1U> &in3);
static void binary_expand_op_36(struct18_T *in1, const cell_wrap_0 in2[4], const
  coder::array<real_T, 1U> &in3, const struct1_T *in4, const coder::array<real_T,
  2U> &in5, const coder::array<real_T, 2U> &in6);
static void binary_expand_op_4(coder::array<real_T, 2U> &in1, const coder::array<
  real_T, 1U> &in2, const struct18_T *in3, const coder::array<real_T, 2U> &in4);
static void binary_expand_op_5(coder::array<real_T, 2U> &in1, const coder::array<
  real_T, 1U> &in2, const struct18_T *in3, const coder::array<real_T, 2U> &in4);
static void binary_expand_op_50(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const struct1_T *in4);
static void binary_expand_op_52(coder::array<boolean_T, 2U> &in1, const coder::
  array<real_T, 2U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4);
static void binary_expand_op_6(coder::array<real_T, 2U> &in1, const struct18_T
  *in2, const struct1_T *in3);
static void binary_expand_op_60(coder::array<real_T, 2U> &in1, const struct18_T *
  in2, const struct1_T *in3);
static void binary_expand_op_63(struct18_T *in1, const cell_wrap_0 in2[4], const
  coder::array<real_T, 1U> &in3, const struct1_T *in4, const coder::array<real_T,
  2U> &in5, const coder::array<real_T, 2U> &in6);
static void binary_expand_op_65(coder::array<real_T, 2U> &in1, const coder::
  array<int32_T, 1U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4, const coder::array<int32_T, 2U> &in5, const coder::array<real_T, 2U>
  &in6, const struct18_T *in7, const coder::array<real_T, 2U> &in8);
static void binary_expand_op_66(coder::array<real_T, 2U> &in1, const coder::
  array<int32_T, 1U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4, const coder::array<int32_T, 2U> &in5, const struct16_T *in6, const
  struct18_T *in7, const coder::array<real_T, 2U> &in8);
static void binary_expand_op_7(coder::array<real_T, 2U> &in1, const struct18_T
  *in2);
static void binary_expand_op_77(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const struct1_T *in4);
static void binary_expand_op_79(coder::array<boolean_T, 2U> &in1, const coder::
  array<real_T, 2U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4);
static void binary_expand_op_8(coder::array<real_T, 2U> &in1, const coder::array<
  real_T, 2U> &in2, const struct18_T *in3);
static void binary_expand_op_9(struct18_T *in1, const cell_wrap_0 in2[4], const
  coder::array<real_T, 1U> &in3, const struct1_T *in4, const coder::array<real_T,
  2U> &in5, const coder::array<real_T, 2U> &in6);
static void binary_expand_op_90(struct18_T *in1, const cell_wrap_0 in2[4], const
  coder::array<real_T, 1U> &in3, const struct1_T *in4, const coder::array<real_T,
  2U> &in5, const coder::array<real_T, 2U> &in6);
static const mxArray *c_emlrt_marshallOut(const char_T u[27]);
static void cast(const char_T t1_status[23], const char_T t1_integration[20],
                 char_T t2_status[23], char_T t2_integration[20], struct20_T
                 &t2_wings_front_port, struct20_T &t2_wings_front_starboard,
                 struct20_T &t2_wings_rear_port, struct20_T
                 &t2_wings_rear_starboard);
static const mxArray *emlrt_marshallOut(const real_T u);
static const mxArray *emlrt_marshallOut(const char_T u[17]);
static void plus(coder::array<real_T, 2U> &in1, const coder::array<real_T, 2U>
                 &in2);

// Function Definitions
static void average(const coder::array<real_T, 2U> &values, const coder::array<
                    real_T, 2U> &weights, real_T b_value[2])
{
  ptrdiff_t k_t;
  ptrdiff_t lda_t;
  ptrdiff_t ldb_t;
  ptrdiff_t ldc_t;
  ptrdiff_t m_t;
  ptrdiff_t n_t;
  coder::array<boolean_T, 2U> x;
  coder::array<boolean_T, 2U> y;
  real_T alpha1;
  real_T beta1;
  int32_T a;
  int32_T i2;
  int32_T ix;
  int32_T loop_ub;
  char_T TRANSA1;
  char_T TRANSB1;
  boolean_T b_y;
  boolean_T exitg1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  loop_ub = values.size(1);
  x.set_size(2, values.size(1));
  for (a = 0; a < loop_ub; a++) {
    x[2 * a] = (values[2 * a] == values[0]);
    x[2 * a + 1] = (values[2 * a + 1] == values[1]);
  }

  y.set_size(1, x.size(1));
  i2 = x.size(1);
  for (a = 0; a < i2; a++) {
    y[a] = true;
  }

  i2 = 2;
  for (int32_T i{0}; i < loop_ub; i++) {
    a = i2;
    ix = i2 - 1;
    i2 += 2;
    exitg1 = false;
    while ((!exitg1) && (ix <= a)) {
      if (!x[ix - 1]) {
        y[i] = false;
        exitg1 = true;
      } else {
        ix++;
      }
    }
  }

  b_y = true;
  ix = 1;
  exitg1 = false;
  while ((!exitg1) && (ix <= y.size(1))) {
    if (!y[ix - 1]) {
      b_y = false;
      exitg1 = true;
    } else {
      ix++;
    }
  }

  if (b_y) {
    b_value[0] = values[0];
    b_value[1] = values[1];
  } else {
    real_T d;
    d = coder::sum(weights);
    if (d > 0.0) {
      __m128d r;
      if ((values.size(1) == 0) || (weights.size(1) == 0)) {
        b_value[0] = 0.0;
        b_value[1] = 0.0;
      } else {
        TRANSB1 = 'N';
        TRANSA1 = 'N';
        alpha1 = 1.0;
        beta1 = 0.0;
        m_t = (ptrdiff_t)2;
        n_t = (ptrdiff_t)1;
        k_t = (ptrdiff_t)values.size(1);
        lda_t = (ptrdiff_t)2;
        ldb_t = (ptrdiff_t)weights.size(1);
        ldc_t = (ptrdiff_t)2;
        dgemm(&TRANSA1, &TRANSB1, &m_t, &n_t, &k_t, &alpha1, &(values.data())[0],
              &lda_t, (real_T *)&weights[0], &ldb_t, &beta1, &b_value[0], &ldc_t);
      }

      r = _mm_loadu_pd(&b_value[0]);
      _mm_storeu_pd(&b_value[0], _mm_div_pd(r, _mm_set1_pd(d)));
    } else {
      b_value[0] = values[0];
      b_value[1] = values[1];
    }
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static real_T average(const coder::array<real_T, 2U> &values, const coder::array<
                      real_T, 2U> &weights)
{
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  coder::array<boolean_T, 2U> x;
  real_T b_value;
  int32_T loop_ub;
  boolean_T exitg1;
  boolean_T y;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  loop_ub = values.size(1);
  x.set_size(1, values.size(1));
  b_value = values[0];
  for (int32_T i{0}; i < loop_ub; i++) {
    x[i] = (values[i] == b_value);
  }

  y = true;
  loop_ub = 1;
  exitg1 = false;
  while ((!exitg1) && (loop_ub <= x.size(1))) {
    if (!x[loop_ub - 1]) {
      y = false;
      exitg1 = true;
    } else {
      loop_ub++;
    }
  }

  if (y) {
    b_value = values[0];
  } else {
    b_value = coder::sum(weights);
    if (b_value > 0.0) {
      real_T b_y;
      if (values.size(1) < 1) {
        b_y = 0.0;
      } else {
        n_t = (ptrdiff_t)values.size(1);
        incx_t = (ptrdiff_t)1;
        incy_t = (ptrdiff_t)1;
        b_y = ddot(&n_t, (real_T *)&values[0], &incx_t, (real_T *)&weights[0],
                   &incy_t);
      }

      b_value = b_y / b_value;
    } else {
      b_value = values[0];
    }
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
  return b_value;
}

static const mxArray *b_emlrt_marshallOut(const char_T u[30])
{
  static const int32_T iv[2]{ 1, 30 };

  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateCharArray(2, &iv[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 30, m, &u[0]);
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

static boolean_T binary_expand_op(const struct18_T *in1, const struct1_T *in2,
  const coder::array<boolean_T, 2U> &in3)
{
  coder::array<boolean_T, 2U> b_in1;
  real_T b_in2;
  real_T c_in2;
  int32_T i;
  int32_T loop_ub;
  int32_T stride_1_1;
  boolean_T exitg1;
  boolean_T out1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_in2 = in2->main_wings.report_hc_range[0];
  c_in2 = in2->main_wings.report_hc_range[1];
  if (in3.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.h_over_c.size(1);
  } else {
    i = in3.size(1);
  }

  b_in1.set_size(1, i);
  i = (in1->wings.rear_starboard.quadrature.h_over_c.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  if (in3.size(1) == 1) {
    loop_ub = in1->wings.rear_starboard.quadrature.h_over_c.size(1);
  } else {
    loop_ub = in3.size(1);
  }

  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    real_T in1_tmp;
    in1_tmp = in1->wings.rear_starboard.quadrature.h_over_c[i1 * i];
    b_in1[i1] = (((in1_tmp < b_in2) || (in1_tmp > c_in2)) && in3[i1 * stride_1_1]);
  }

  out1 = false;
  i = 1;
  exitg1 = false;
  while ((!exitg1) && (i <= b_in1.size(1))) {
    if (b_in1[i - 1]) {
      out1 = true;
      exitg1 = true;
    } else {
      i++;
    }
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
  return out1;
}

static boolean_T binary_expand_op_1(const coder::array<boolean_T, 2U> &in1,
  const coder::array<boolean_T, 2U> &in2)
{
  coder::array<boolean_T, 2U> b_in1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  boolean_T exitg1;
  boolean_T out1;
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
    b_in1[i] = (in1[i * stride_0_1] && in2[i * stride_1_1]);
  }

  out1 = false;
  loop_ub = 1;
  exitg1 = false;
  while ((!exitg1) && (loop_ub <= b_in1.size(1))) {
    if (b_in1[loop_ub - 1]) {
      out1 = true;
      exitg1 = true;
    } else {
      loop_ub++;
    }
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
  return out1;
}

static void binary_expand_op_10(struct18_T *in1, const coder::array<int32_T, 1U>
  &in2, const coder::array<real_T, 1U> &in3, const coder::array<int32_T, 2U>
  &in4, const coder::array<real_T, 2U> &in5, const coder::array<real_T, 2U> &in6)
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
    _mm_storeu_pd(&in1->wings.rear_starboard.quadrature.forces_b[3 * in2[i]],
                  _mm_mul_pd(_mm_set1_pd(in3[in4[aux_0_1]]), _mm_add_pd(r, r1)));
    in1->wings.rear_starboard.quadrature.forces_b[3 * in2[i] + 2] =
      in3[in4[aux_0_1]] * (in5[3 * aux_1_1 + 2] + in6[3 * aux_1_1 + 2]);
    aux_1_1 += stride_1_1;
    aux_0_1 += stride_0_1;
  }
}

static void binary_expand_op_104(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const struct1_T *in4)
{
  int32_T i;
  int32_T loop_ub;
  int32_T stride_1_1;
  boolean_T b_in4;
  b_in4 = in4->main_wings.enable[0];
  if (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.speed_m_s.size(1);
  }

  in1.set_size(1, i);
  i = (in2.size(1) != 1);
  stride_1_1 = (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) != 1);
  if (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3->wings.rear_starboard.quadrature.speed_m_s.size(1);
  }

  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    in1[i1] = (in2[i1 * i] && (in3->wings.rear_starboard.quadrature.speed_m_s[i1
                * stride_1_1] > in4->main_wings.min_speed_m_s) && b_in4);
  }
}

static void binary_expand_op_106(coder::array<boolean_T, 2U> &in1, const coder::
  array<real_T, 2U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4)
{
  real_T b_in3;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  b_in3 = in3->main_wings.alpha_limit_rad[0];
  in1.set_size(1, in1.size(1));
  if (in4.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in4.size(1);
  }

  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in4.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = ((in2[i * stride_0_1] > b_in3) || (in4[3 * (i * stride_1_1)] <= 0.0));
  }
}

static void binary_expand_op_11(coder::array<real_T, 2U> &in1, const coder::
  array<int32_T, 1U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4, const coder::array<int32_T, 2U> &in5, const coder::array<real_T, 2U>
  &in6, const struct18_T *in7, const coder::array<real_T, 2U> &in8)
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
  stride_4_1 = (in8.size(1) != 1);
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
    r1 = _mm_loadu_pd(&in8[3 * aux_4_1]);
    d = in3->geom.rear.wing.area_each * in4[in5[aux_0_1]];
    _mm_storeu_pd(&in1[3 * in2[i]], _mm_mul_pd(_mm_set1_pd(d), _mm_add_pd
      (_mm_mul_pd(_mm_div_pd(r, _mm_set1_pd
      (in7->wings.rear_starboard.quadrature.speed_m_s[in5[aux_2_1]])),
                  _mm_set1_pd(in7->
      wings.rear_starboard.quadrature.CL_deep[in5[aux_3_1]])), _mm_mul_pd
       (_mm_div_pd(r1, _mm_set1_pd
                   (in7->wings.rear_starboard.quadrature.speed_m_s[in5[aux_5_1]])),
        _mm_set1_pd(in7->wings.rear_starboard.quadrature.CD_deep[in5[aux_6_1_tmp]])))));
    d1 = in7->wings.rear_starboard.quadrature.speed_m_s[in5[aux_2_1]];
    in1[3 * in2[i] + 2] = d * (in6[3 * aux_1_1 + 2] / d1 *
      in7->wings.rear_starboard.quadrature.CL_deep[in5[aux_3_1]] + in8[3 *
      aux_4_1 + 2] / d1 * in7->
      wings.rear_starboard.quadrature.CD_deep[in5[aux_6_1_tmp]]);
    aux_6_1_tmp += stride_0_1_tmp;
    aux_5_1 = aux_6_1_tmp;
    aux_4_1 += stride_4_1;
    aux_3_1 = aux_6_1_tmp;
    aux_2_1 = aux_6_1_tmp;
    aux_1_1 += stride_1_1;
    aux_0_1 = aux_6_1_tmp;
  }
}

static void binary_expand_op_12(coder::array<real_T, 2U> &in1, const coder::
  array<int32_T, 1U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4, const coder::array<int32_T, 2U> &in5, const struct16_T *in6, const
  struct18_T *in7, const coder::array<real_T, 2U> &in8)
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
  _mm_storeu_pd(&b_in6[0], _mm_mul_pd(_mm_loadu_pd(&in6->normal[0]), _mm_set1_pd
    (-1.0)));
  b_in6[2] = -in6->normal[2];
  loop_ub = in5.size(1);
  c_in6.set_size(3, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    r = _mm_loadu_pd(&b_in6[0]);
    _mm_storeu_pd(&c_in6[3 * i], _mm_mul_pd(r, _mm_set1_pd
      (in7->wings.rear_starboard.quadrature.CL_near[in5[i]])));
    c_in6[3 * i + 2] = b_in6[2] * in7->
      wings.rear_starboard.quadrature.CL_near[in5[i]];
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
    d = in3->geom.rear.wing.area_each * in4[in5[aux_0_1]];
    _mm_storeu_pd(&in1[3 * in2[i]], _mm_mul_pd(_mm_set1_pd(d), _mm_sub_pd(r1,
      _mm_mul_pd(r, _mm_set1_pd(in7->
      wings.rear_starboard.quadrature.CD_near[in5[aux_3_1_tmp]])))));
    in1[3 * in2[i] + 2] = d * (c_in6[3 * aux_1_1 + 2] -
      in7->wings.rear_starboard.quadrature.CD_near[in5[aux_3_1_tmp]] * in8[3 *
      aux_2_1 + 2]);
    aux_3_1_tmp += stride_0_1_tmp;
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
    aux_0_1 = aux_3_1_tmp;
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_14(coder::array<real_T, 2U> &in1, const struct16_T *
  in2, const coder::array<real_T, 2U> &in3)
{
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
    _mm_storeu_pd(&b_in2[3 * i], _mm_mul_pd(_mm_loadu_pd(&in2->normal[0]),
      _mm_set1_pd(in3[i])));
    b_in2[3 * i + 2] = in2->normal[2] * in3[i];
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
    __m128d r;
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

static void binary_expand_op_15(struct18_T *in1)
{
  coder::array<real_T, 2U> b_in1;
  int32_T b_loop_ub;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in1->wings.rear_starboard.quadrature.deep_wave_response.size(1) == 1) {
    loop_ub = in1->wings.rear_starboard.quadrature.CD_deep.size(1);
  } else {
    loop_ub = in1->wings.rear_starboard.quadrature.deep_wave_response.size(1);
  }

  b_in1.set_size(1, loop_ub);
  stride_0_1 = (in1->wings.rear_starboard.quadrature.CD_deep.size(1) != 1);
  stride_1_1 = (in1->wings.rear_starboard.quadrature.deep_wave_response.size(1)
                != 1);
  if (in1->wings.rear_starboard.quadrature.deep_wave_response.size(1) == 1) {
    b_loop_ub = in1->wings.rear_starboard.quadrature.CD_deep.size(1);
  } else {
    b_loop_ub = in1->wings.rear_starboard.quadrature.deep_wave_response.size(1);
  }

  for (int32_T i{0}; i < b_loop_ub; i++) {
    b_in1[i] = in1->wings.rear_starboard.quadrature.CD_deep[i * stride_0_1] +
      in1->wings.rear_starboard.quadrature.deep_wave_response[2 * (i *
      stride_1_1) + 1];
  }

  in1->wings.rear_starboard.quadrature.CD_deep.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1->wings.rear_starboard.quadrature.CD_deep[i] = b_in1[i];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_16(struct18_T *in1)
{
  coder::array<real_T, 2U> b_in1;
  int32_T b_loop_ub;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in1->wings.rear_starboard.quadrature.deep_wave_response.size(1) == 1) {
    loop_ub = in1->wings.rear_starboard.quadrature.CL_deep.size(1);
  } else {
    loop_ub = in1->wings.rear_starboard.quadrature.deep_wave_response.size(1);
  }

  b_in1.set_size(1, loop_ub);
  stride_0_1 = (in1->wings.rear_starboard.quadrature.CL_deep.size(1) != 1);
  stride_1_1 = (in1->wings.rear_starboard.quadrature.deep_wave_response.size(1)
                != 1);
  if (in1->wings.rear_starboard.quadrature.deep_wave_response.size(1) == 1) {
    b_loop_ub = in1->wings.rear_starboard.quadrature.CL_deep.size(1);
  } else {
    b_loop_ub = in1->wings.rear_starboard.quadrature.deep_wave_response.size(1);
  }

  for (int32_T i{0}; i < b_loop_ub; i++) {
    b_in1[i] = in1->wings.rear_starboard.quadrature.CL_deep[i * stride_0_1] +
      in1->wings.rear_starboard.quadrature.deep_wave_response[2 * (i *
      stride_1_1)];
  }

  in1->wings.rear_starboard.quadrature.CL_deep.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1->wings.rear_starboard.quadrature.CL_deep[i] = b_in1[i];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_17(struct18_T *in1, const coder::array<real_T, 2U>
  &in2, const coder::array<real_T, 2U> &in3)
{
  int32_T i;
  int32_T i1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  in1->wings.rear_starboard.quadrature.CD_near.set_size(1,
    in1->wings.rear_starboard.quadrature.CD_near.size(1));
  if (in3.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in3.size(1);
  }

  if (in1->wings.rear_starboard.quadrature.near_wave_response.size(1) == 1) {
    i1 = i;
  } else {
    i1 = in1->wings.rear_starboard.quadrature.near_wave_response.size(1);
  }

  in1->wings.rear_starboard.quadrature.CD_near.set_size
    (in1->wings.rear_starboard.quadrature.CD_near.size(0), i1);
  i1 = (in2.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  stride_2_1 = (in1->wings.rear_starboard.quadrature.near_wave_response.size(1)
                != 1);
  if (in1->wings.rear_starboard.quadrature.near_wave_response.size(1) == 1) {
    loop_ub = i;
  } else {
    loop_ub = in1->wings.rear_starboard.quadrature.near_wave_response.size(1);
  }

  for (i = 0; i < loop_ub; i++) {
    in1->wings.rear_starboard.quadrature.CD_near[i] = (in2[i * i1] + in3[2 * (i *
      stride_1_1) + 1]) +
      in1->wings.rear_starboard.quadrature.near_wave_response[2 * (i *
      stride_2_1) + 1];
  }
}

static void binary_expand_op_18(struct18_T *in1, const coder::array<real_T, 2U>
  &in2, const coder::array<real_T, 2U> &in3)
{
  int32_T i;
  int32_T i1;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  in1->wings.rear_starboard.quadrature.CL_near.set_size(1,
    in1->wings.rear_starboard.quadrature.CL_near.size(1));
  if (in3.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in3.size(1);
  }

  if (in1->wings.rear_starboard.quadrature.near_wave_response.size(1) == 1) {
    i1 = i;
  } else {
    i1 = in1->wings.rear_starboard.quadrature.near_wave_response.size(1);
  }

  in1->wings.rear_starboard.quadrature.CL_near.set_size
    (in1->wings.rear_starboard.quadrature.CL_near.size(0), i1);
  i1 = (in2.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  stride_2_1 = (in1->wings.rear_starboard.quadrature.near_wave_response.size(1)
                != 1);
  if (in1->wings.rear_starboard.quadrature.near_wave_response.size(1) == 1) {
    loop_ub = i;
  } else {
    loop_ub = in1->wings.rear_starboard.quadrature.near_wave_response.size(1);
  }

  for (i = 0; i < loop_ub; i++) {
    in1->wings.rear_starboard.quadrature.CL_near[i] = (in2[i * i1] + in3[2 * (i *
      stride_1_1)]) + in1->wings.rear_starboard.quadrature.near_wave_response[2 *
      (i * stride_2_1)];
  }
}

static void binary_expand_op_19(struct18_T *in1, const coder::array<int32_T, 1U>
  &in2, const coder::array<real_T, 2U> &in3, real_T in4, const coder::array<
  int32_T, 2U> &in5)
{
  coder::array<real_T, 2U> b_in4;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(1) == 1) {
    loop_ub = in5.size(1);
  } else {
    loop_ub = in3.size(1);
  }

  b_in4.set_size(1, loop_ub);
  stride_0_1 = (in5.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    b_in4[i] = in4 * in1->wings.rear_starboard.quadrature.CL_near[in5[i *
      stride_0_1]] * in3[i * stride_1_1];
  }

  stride_0_1 = in3.size(1);
  for (int32_T i{0}; i < stride_0_1; i++) {
    in1->wings.rear_starboard.quadrature.deep_wave_response[2 * in2[i]] = in3[i];
  }

  for (int32_T i{0}; i < loop_ub; i++) {
    in1->wings.rear_starboard.quadrature.deep_wave_response[2 * in2[i] + 1] =
      b_in4[i];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_2(struct18_T *in1, const coder::array<real_T, 2U>
  &in2, const coder::array<real_T, 1U> &in3)
{
  coder::array<real_T, 2U> b_in2;
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(0) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3.size(0);
  }

  b_in2.set_size(3, loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in3.size(0) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    r = _mm_loadu_pd(&in2[3 * aux_0_1]);
    _mm_storeu_pd(&b_in2[3 * i], _mm_mul_pd(r, _mm_set1_pd(in3[aux_1_1])));
    b_in2[3 * i + 2] = in2[3 * aux_0_1 + 2] * in3[aux_1_1];
    aux_1_1 += stride_1_1;
    aux_0_1 += stride_0_1;
  }

  coder::sum(b_in2, in1->wings.rear_starboard.deep_force_b);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_20(coder::array<real_T, 2U> &in1, real_T in2, const
  struct18_T *in3, const coder::array<int32_T, 2U> &in4, const coder::array<
  real_T, 2U> &in5, const coder::array<real_T, 2U> &in6)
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
    in1[i] = in2 / in3->wings.rear_starboard.quadrature.speed_m_s[in4[i1]] *
      in5[i1] * in6[i * stride_1_1];
  }
}

static void binary_expand_op_21(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const coder::array<boolean_T,
  2U> &in4)
{
  int32_T i;
  int32_T loop_ub;
  int32_T stride_1_1;
  int32_T stride_2_1;
  if (in4.size(1) == 1) {
    if (in3->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
      i = in2.size(1);
    } else {
      i = in3->wings.rear_starboard.quadrature.near_weight.size(1);
    }
  } else {
    i = in4.size(1);
  }

  in1.set_size(1, i);
  i = (in2.size(1) != 1);
  stride_1_1 = (in3->wings.rear_starboard.quadrature.near_weight.size(1) != 1);
  stride_2_1 = (in4.size(1) != 1);
  if (in4.size(1) == 1) {
    if (in3->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
      loop_ub = in2.size(1);
    } else {
      loop_ub = in3->wings.rear_starboard.quadrature.near_weight.size(1);
    }
  } else {
    loop_ub = in4.size(1);
  }

  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    in1[i1] = (in2[i1 * i] && (in3->
                wings.rear_starboard.quadrature.near_weight[i1 * stride_1_1] >
                0.0) && (!in4[i1 * stride_2_1]));
  }
}

static void binary_expand_op_23(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const struct1_T *in4)
{
  int32_T i;
  int32_T loop_ub;
  int32_T stride_1_1;
  boolean_T b_in4;
  b_in4 = in4->main_wings.enable[3];
  if (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.speed_m_s.size(1);
  }

  in1.set_size(1, i);
  i = (in2.size(1) != 1);
  stride_1_1 = (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) != 1);
  if (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3->wings.rear_starboard.quadrature.speed_m_s.size(1);
  }

  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    in1[i1] = (in2[i1 * i] && (in3->wings.rear_starboard.quadrature.speed_m_s[i1
                * stride_1_1] > in4->main_wings.min_speed_m_s) && b_in4);
  }
}

static void binary_expand_op_25(coder::array<boolean_T, 2U> &in1, const coder::
  array<real_T, 2U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4)
{
  real_T b_in3;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  b_in3 = in3->main_wings.alpha_limit_rad[3];
  in1.set_size(1, in1.size(1));
  if (in4.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in4.size(1);
  }

  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in4.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = ((in2[i * stride_0_1] > b_in3) || (in4[3 * (i * stride_1_1)] <= 0.0));
  }
}

static void binary_expand_op_3(struct18_T *in1, const coder::array<real_T, 2U>
  &in2, const coder::array<real_T, 1U> &in3)
{
  coder::array<real_T, 2U> b_in2;
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(0) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3.size(0);
  }

  b_in2.set_size(3, loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in3.size(0) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    r = _mm_loadu_pd(&in2[3 * aux_0_1]);
    _mm_storeu_pd(&b_in2[3 * i], _mm_mul_pd(r, _mm_set1_pd(in3[aux_1_1])));
    b_in2[3 * i + 2] = in2[3 * aux_0_1 + 2] * in3[aux_1_1];
    aux_1_1 += stride_1_1;
    aux_0_1 += stride_0_1;
  }

  coder::sum(b_in2, in1->wings.rear_starboard.near_force_b);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_36(struct18_T *in1, const cell_wrap_0 in2[4], const
  coder::array<real_T, 1U> &in3, const struct1_T *in4, const coder::array<real_T,
  2U> &in5, const coder::array<real_T, 2U> &in6)
{
  __m128d r;
  coder::array<real_T, 2U> b_in1;
  coder::array<real_T, 2U> b_in2;
  coder::array<real_T, 2U> b_in3;
  real_T b_in4;
  int32_T aux_1_1;
  int32_T i;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_in4 = in4->main_wings.span_drag_coefficient[2];
  if (in6.size(1) == 1) {
    if (in5.size(1) == 1) {
      i = in3.size(0);
    } else {
      i = in5.size(1);
    }
  } else {
    i = in6.size(1);
  }

  b_in3.set_size(1, i);
  stride_0_1 = (in3.size(0) != 1);
  stride_1_1 = (in5.size(1) != 1);
  stride_2_1 = (in6.size(1) != 1);
  for (int32_T i1{0}; i1 < i; i1++) {
    b_in3[i1] = in3[i1 * stride_0_1] * 0.5 * in4->env.rho * b_in4 *
      in4->geom.rear.wing.chord * in4->geom.rear.wing.thickness * in5[3 * (i1 *
      stride_1_1) + 1] * in6[i1 * stride_2_1];
  }

  b_in2.set_size(3, i);
  for (int32_T i1{0}; i1 < i; i1++) {
    r = _mm_loadu_pd(&in2[2].f1[3]);
    _mm_storeu_pd(&b_in2[3 * i1], _mm_mul_pd(r, _mm_set1_pd(b_in3[i1])));
    b_in2[3 * i1 + 2] = in2[2].f1[5] * b_in3[i1];
  }

  if (b_in2.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.forces_b.size(1);
  } else {
    i = b_in2.size(1);
  }

  b_in1.set_size(3, i);
  stride_0_1 = (in1->wings.rear_starboard.quadrature.forces_b.size(1) != 1);
  stride_1_1 = (b_in2.size(1) != 1);
  stride_2_1 = 0;
  aux_1_1 = 0;
  if (b_in2.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.forces_b.size(1);
  } else {
    i = b_in2.size(1);
  }

  for (int32_T i1{0}; i1 < i; i1++) {
    __m128d r1;
    r = _mm_loadu_pd(&in1->wings.rear_starboard.quadrature.forces_b[3 *
                     stride_2_1]);
    r1 = _mm_loadu_pd(&b_in2[3 * aux_1_1]);
    _mm_storeu_pd(&b_in1[3 * i1], _mm_sub_pd(r, r1));
    b_in1[3 * i1 + 2] = in1->wings.rear_starboard.quadrature.forces_b[3 *
      stride_2_1 + 2] - b_in2[3 * aux_1_1 + 2];
    aux_1_1 += stride_1_1;
    stride_2_1 += stride_0_1;
  }

  i = b_in1.size(1);
  b_in2.set_size(3, b_in1.size(1));
  for (int32_T i1{0}; i1 < i; i1++) {
    b_in2[3 * i1] = b_in1[3 * i1];
    b_in2[3 * i1 + 1] = b_in1[3 * i1 + 1];
    b_in2[3 * i1 + 2] = b_in1[3 * i1 + 2];
  }

  in1->wings.rear_starboard.quadrature.forces_b.set_size(3, b_in1.size(1));
  stride_2_1 = 3 * b_in2.size(1);
  for (int32_T i1{0}; i1 < stride_2_1; i1++) {
    in1->wings.rear_starboard.quadrature.forces_b[i1] = b_in2[i1];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_4(coder::array<real_T, 2U> &in1, const coder::array<
  real_T, 1U> &in2, const struct18_T *in3, const coder::array<real_T, 2U> &in4)
{
  coder::array<real_T, 2U> b_in2;
  int32_T i;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  int32_T stride_3_1;
  int32_T stride_4_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3->wings.rear_starboard.quadrature.CD_deep.size(1) == 1) {
    i = in4.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CD_deep.size(1);
  }

  if (i == 1) {
    if (in1.size(1) == 1) {
      i = in3->wings.rear_starboard.quadrature.near_weight.size(1);
    } else {
      i = in1.size(1);
    }
  } else if (in3->wings.rear_starboard.quadrature.CD_deep.size(1) == 1) {
    i = in4.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CD_deep.size(1);
  }

  if (i == 1) {
    loop_ub = in2.size(0);
  } else {
    if (in3->wings.rear_starboard.quadrature.CD_deep.size(1) == 1) {
      i = in4.size(1);
    } else {
      i = in3->wings.rear_starboard.quadrature.CD_deep.size(1);
    }

    if (i == 1) {
      if (in1.size(1) == 1) {
        loop_ub = in3->wings.rear_starboard.quadrature.near_weight.size(1);
      } else {
        loop_ub = in1.size(1);
      }
    } else if (in3->wings.rear_starboard.quadrature.CD_deep.size(1) == 1) {
      loop_ub = in4.size(1);
    } else {
      loop_ub = in3->wings.rear_starboard.quadrature.CD_deep.size(1);
    }
  }

  b_in2.set_size(1, loop_ub);
  stride_0_1 = (in2.size(0) != 1);
  stride_1_1 = (in3->wings.rear_starboard.quadrature.near_weight.size(1) != 1);
  stride_2_1 = (in1.size(1) != 1);
  stride_3_1 = (in4.size(1) != 1);
  stride_4_1 = (in3->wings.rear_starboard.quadrature.CD_deep.size(1) != 1);
  if (in3->wings.rear_starboard.quadrature.CD_deep.size(1) == 1) {
    i = in4.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CD_deep.size(1);
  }

  if (i == 1) {
    if (in1.size(1) == 1) {
      i = in3->wings.rear_starboard.quadrature.near_weight.size(1);
    } else {
      i = in1.size(1);
    }
  } else if (in3->wings.rear_starboard.quadrature.CD_deep.size(1) == 1) {
    i = in4.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CD_deep.size(1);
  }

  if (i == 1) {
    i = in2.size(0);
  } else {
    if (in3->wings.rear_starboard.quadrature.CD_deep.size(1) == 1) {
      i = in4.size(1);
    } else {
      i = in3->wings.rear_starboard.quadrature.CD_deep.size(1);
    }

    if (i == 1) {
      if (in1.size(1) == 1) {
        i = in3->wings.rear_starboard.quadrature.near_weight.size(1);
      } else {
        i = in1.size(1);
      }
    } else if (in3->wings.rear_starboard.quadrature.CD_deep.size(1) == 1) {
      i = in4.size(1);
    } else {
      i = in3->wings.rear_starboard.quadrature.CD_deep.size(1);
    }
  }

  for (int32_T i1{0}; i1 < i; i1++) {
    b_in2[i1] = in2[i1 * stride_0_1] *
      (in3->wings.rear_starboard.quadrature.near_weight[i1 * stride_1_1] *
       in1[i1 * stride_2_1] + in4[i1 * stride_3_1] *
       in3->wings.rear_starboard.quadrature.CD_deep[i1 * stride_4_1]);
  }

  in1.set_size(1, loop_ub);
  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    in1[i1] = b_in2[i1];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_5(coder::array<real_T, 2U> &in1, const coder::array<
  real_T, 1U> &in2, const struct18_T *in3, const coder::array<real_T, 2U> &in4)
{
  coder::array<real_T, 2U> b_in2;
  int32_T i;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  int32_T stride_3_1;
  int32_T stride_4_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3->wings.rear_starboard.quadrature.CL_deep.size(1) == 1) {
    i = in4.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CL_deep.size(1);
  }

  if (i == 1) {
    if (in1.size(1) == 1) {
      i = in3->wings.rear_starboard.quadrature.near_weight.size(1);
    } else {
      i = in1.size(1);
    }
  } else if (in3->wings.rear_starboard.quadrature.CL_deep.size(1) == 1) {
    i = in4.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CL_deep.size(1);
  }

  if (i == 1) {
    loop_ub = in2.size(0);
  } else {
    if (in3->wings.rear_starboard.quadrature.CL_deep.size(1) == 1) {
      i = in4.size(1);
    } else {
      i = in3->wings.rear_starboard.quadrature.CL_deep.size(1);
    }

    if (i == 1) {
      if (in1.size(1) == 1) {
        loop_ub = in3->wings.rear_starboard.quadrature.near_weight.size(1);
      } else {
        loop_ub = in1.size(1);
      }
    } else if (in3->wings.rear_starboard.quadrature.CL_deep.size(1) == 1) {
      loop_ub = in4.size(1);
    } else {
      loop_ub = in3->wings.rear_starboard.quadrature.CL_deep.size(1);
    }
  }

  b_in2.set_size(1, loop_ub);
  stride_0_1 = (in2.size(0) != 1);
  stride_1_1 = (in3->wings.rear_starboard.quadrature.near_weight.size(1) != 1);
  stride_2_1 = (in1.size(1) != 1);
  stride_3_1 = (in4.size(1) != 1);
  stride_4_1 = (in3->wings.rear_starboard.quadrature.CL_deep.size(1) != 1);
  if (in3->wings.rear_starboard.quadrature.CL_deep.size(1) == 1) {
    i = in4.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CL_deep.size(1);
  }

  if (i == 1) {
    if (in1.size(1) == 1) {
      i = in3->wings.rear_starboard.quadrature.near_weight.size(1);
    } else {
      i = in1.size(1);
    }
  } else if (in3->wings.rear_starboard.quadrature.CL_deep.size(1) == 1) {
    i = in4.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CL_deep.size(1);
  }

  if (i == 1) {
    i = in2.size(0);
  } else {
    if (in3->wings.rear_starboard.quadrature.CL_deep.size(1) == 1) {
      i = in4.size(1);
    } else {
      i = in3->wings.rear_starboard.quadrature.CL_deep.size(1);
    }

    if (i == 1) {
      if (in1.size(1) == 1) {
        i = in3->wings.rear_starboard.quadrature.near_weight.size(1);
      } else {
        i = in1.size(1);
      }
    } else if (in3->wings.rear_starboard.quadrature.CL_deep.size(1) == 1) {
      i = in4.size(1);
    } else {
      i = in3->wings.rear_starboard.quadrature.CL_deep.size(1);
    }
  }

  for (int32_T i1{0}; i1 < i; i1++) {
    b_in2[i1] = in2[i1 * stride_0_1] *
      (in3->wings.rear_starboard.quadrature.near_weight[i1 * stride_1_1] *
       in1[i1 * stride_2_1] + in4[i1 * stride_3_1] *
       in3->wings.rear_starboard.quadrature.CL_deep[i1 * stride_4_1]);
  }

  in1.set_size(1, loop_ub);
  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    in1[i1] = b_in2[i1];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_50(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const struct1_T *in4)
{
  int32_T i;
  int32_T loop_ub;
  int32_T stride_1_1;
  boolean_T b_in4;
  b_in4 = in4->main_wings.enable[2];
  if (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.speed_m_s.size(1);
  }

  in1.set_size(1, i);
  i = (in2.size(1) != 1);
  stride_1_1 = (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) != 1);
  if (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3->wings.rear_starboard.quadrature.speed_m_s.size(1);
  }

  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    in1[i1] = (in2[i1 * i] && (in3->wings.rear_starboard.quadrature.speed_m_s[i1
                * stride_1_1] > in4->main_wings.min_speed_m_s) && b_in4);
  }
}

static void binary_expand_op_52(coder::array<boolean_T, 2U> &in1, const coder::
  array<real_T, 2U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4)
{
  real_T b_in3;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  b_in3 = in3->main_wings.alpha_limit_rad[2];
  in1.set_size(1, in1.size(1));
  if (in4.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in4.size(1);
  }

  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in4.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = ((in2[i * stride_0_1] > b_in3) || (in4[3 * (i * stride_1_1)] <= 0.0));
  }
}

static void binary_expand_op_6(coder::array<real_T, 2U> &in1, const struct18_T
  *in2, const struct1_T *in3)
{
  coder::array<real_T, 2U> b_in2;
  int32_T b_loop_ub;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in1.size(1) == 1) {
    loop_ub = in2->wings.rear_starboard.quadrature.deep_weight.size(1);
  } else {
    loop_ub = in1.size(1);
  }

  b_in2.set_size(1, loop_ub);
  stride_0_1 = (in2->wings.rear_starboard.quadrature.deep_weight.size(1) != 1);
  stride_1_1 = (in1.size(1) != 1);
  if (in1.size(1) == 1) {
    b_loop_ub = in2->wings.rear_starboard.quadrature.deep_weight.size(1);
  } else {
    b_loop_ub = in1.size(1);
  }

  for (int32_T i{0}; i < b_loop_ub; i++) {
    b_in2[i] = in2->wings.rear_starboard.quadrature.deep_weight[i * stride_0_1] *
      in3->geom.rear.wing.area_each * in1[i * stride_1_1];
  }

  in1.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = b_in2[i];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_60(coder::array<real_T, 2U> &in1, const struct18_T *
  in2, const struct1_T *in3)
{
  coder::array<real_T, 2U> b_in2;
  int32_T b_loop_ub;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in1.size(1) == 1) {
    loop_ub = in2->wings.rear_starboard.quadrature.deep_weight.size(1);
  } else {
    loop_ub = in1.size(1);
  }

  b_in2.set_size(1, loop_ub);
  stride_0_1 = (in2->wings.rear_starboard.quadrature.deep_weight.size(1) != 1);
  stride_1_1 = (in1.size(1) != 1);
  if (in1.size(1) == 1) {
    b_loop_ub = in2->wings.rear_starboard.quadrature.deep_weight.size(1);
  } else {
    b_loop_ub = in1.size(1);
  }

  for (int32_T i{0}; i < b_loop_ub; i++) {
    b_in2[i] = in2->wings.rear_starboard.quadrature.deep_weight[i * stride_0_1] *
      in3->geom.front.wing.area_each * in1[i * stride_1_1];
  }

  in1.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = b_in2[i];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_63(struct18_T *in1, const cell_wrap_0 in2[4], const
  coder::array<real_T, 1U> &in3, const struct1_T *in4, const coder::array<real_T,
  2U> &in5, const coder::array<real_T, 2U> &in6)
{
  __m128d r;
  coder::array<real_T, 2U> b_in1;
  coder::array<real_T, 2U> b_in2;
  coder::array<real_T, 2U> b_in3;
  real_T b_in4;
  int32_T aux_1_1;
  int32_T i;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_in4 = in4->main_wings.span_drag_coefficient[1];
  if (in6.size(1) == 1) {
    if (in5.size(1) == 1) {
      i = in3.size(0);
    } else {
      i = in5.size(1);
    }
  } else {
    i = in6.size(1);
  }

  b_in3.set_size(1, i);
  stride_0_1 = (in3.size(0) != 1);
  stride_1_1 = (in5.size(1) != 1);
  stride_2_1 = (in6.size(1) != 1);
  for (int32_T i1{0}; i1 < i; i1++) {
    b_in3[i1] = in3[i1 * stride_0_1] * 0.5 * in4->env.rho * b_in4 *
      in4->geom.front.wing.chord * in4->geom.front.wing.thickness * in5[3 * (i1 *
      stride_1_1) + 1] * in6[i1 * stride_2_1];
  }

  b_in2.set_size(3, i);
  for (int32_T i1{0}; i1 < i; i1++) {
    r = _mm_loadu_pd(&in2[1].f1[3]);
    _mm_storeu_pd(&b_in2[3 * i1], _mm_mul_pd(r, _mm_set1_pd(b_in3[i1])));
    b_in2[3 * i1 + 2] = in2[1].f1[5] * b_in3[i1];
  }

  if (b_in2.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.forces_b.size(1);
  } else {
    i = b_in2.size(1);
  }

  b_in1.set_size(3, i);
  stride_0_1 = (in1->wings.rear_starboard.quadrature.forces_b.size(1) != 1);
  stride_1_1 = (b_in2.size(1) != 1);
  stride_2_1 = 0;
  aux_1_1 = 0;
  if (b_in2.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.forces_b.size(1);
  } else {
    i = b_in2.size(1);
  }

  for (int32_T i1{0}; i1 < i; i1++) {
    __m128d r1;
    r = _mm_loadu_pd(&in1->wings.rear_starboard.quadrature.forces_b[3 *
                     stride_2_1]);
    r1 = _mm_loadu_pd(&b_in2[3 * aux_1_1]);
    _mm_storeu_pd(&b_in1[3 * i1], _mm_sub_pd(r, r1));
    b_in1[3 * i1 + 2] = in1->wings.rear_starboard.quadrature.forces_b[3 *
      stride_2_1 + 2] - b_in2[3 * aux_1_1 + 2];
    aux_1_1 += stride_1_1;
    stride_2_1 += stride_0_1;
  }

  i = b_in1.size(1);
  b_in2.set_size(3, b_in1.size(1));
  for (int32_T i1{0}; i1 < i; i1++) {
    b_in2[3 * i1] = b_in1[3 * i1];
    b_in2[3 * i1 + 1] = b_in1[3 * i1 + 1];
    b_in2[3 * i1 + 2] = b_in1[3 * i1 + 2];
  }

  in1->wings.rear_starboard.quadrature.forces_b.set_size(3, b_in1.size(1));
  stride_2_1 = 3 * b_in2.size(1);
  for (int32_T i1{0}; i1 < stride_2_1; i1++) {
    in1->wings.rear_starboard.quadrature.forces_b[i1] = b_in2[i1];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_65(coder::array<real_T, 2U> &in1, const coder::
  array<int32_T, 1U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4, const coder::array<int32_T, 2U> &in5, const coder::array<real_T, 2U>
  &in6, const struct18_T *in7, const coder::array<real_T, 2U> &in8)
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
  stride_4_1 = (in8.size(1) != 1);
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
    r1 = _mm_loadu_pd(&in8[3 * aux_4_1]);
    d = in3->geom.front.wing.area_each * in4[in5[aux_0_1]];
    _mm_storeu_pd(&in1[3 * in2[i]], _mm_mul_pd(_mm_set1_pd(d), _mm_add_pd
      (_mm_mul_pd(_mm_div_pd(r, _mm_set1_pd
      (in7->wings.rear_starboard.quadrature.speed_m_s[in5[aux_2_1]])),
                  _mm_set1_pd(in7->
      wings.rear_starboard.quadrature.CL_deep[in5[aux_3_1]])), _mm_mul_pd
       (_mm_div_pd(r1, _mm_set1_pd
                   (in7->wings.rear_starboard.quadrature.speed_m_s[in5[aux_5_1]])),
        _mm_set1_pd(in7->wings.rear_starboard.quadrature.CD_deep[in5[aux_6_1_tmp]])))));
    d1 = in7->wings.rear_starboard.quadrature.speed_m_s[in5[aux_2_1]];
    in1[3 * in2[i] + 2] = d * (in6[3 * aux_1_1 + 2] / d1 *
      in7->wings.rear_starboard.quadrature.CL_deep[in5[aux_3_1]] + in8[3 *
      aux_4_1 + 2] / d1 * in7->
      wings.rear_starboard.quadrature.CD_deep[in5[aux_6_1_tmp]]);
    aux_6_1_tmp += stride_0_1_tmp;
    aux_5_1 = aux_6_1_tmp;
    aux_4_1 += stride_4_1;
    aux_3_1 = aux_6_1_tmp;
    aux_2_1 = aux_6_1_tmp;
    aux_1_1 += stride_1_1;
    aux_0_1 = aux_6_1_tmp;
  }
}

static void binary_expand_op_66(coder::array<real_T, 2U> &in1, const coder::
  array<int32_T, 1U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4, const coder::array<int32_T, 2U> &in5, const struct16_T *in6, const
  struct18_T *in7, const coder::array<real_T, 2U> &in8)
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
  _mm_storeu_pd(&b_in6[0], _mm_mul_pd(_mm_loadu_pd(&in6->normal[0]), _mm_set1_pd
    (-1.0)));
  b_in6[2] = -in6->normal[2];
  loop_ub = in5.size(1);
  c_in6.set_size(3, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    r = _mm_loadu_pd(&b_in6[0]);
    _mm_storeu_pd(&c_in6[3 * i], _mm_mul_pd(r, _mm_set1_pd
      (in7->wings.rear_starboard.quadrature.CL_near[in5[i]])));
    c_in6[3 * i + 2] = b_in6[2] * in7->
      wings.rear_starboard.quadrature.CL_near[in5[i]];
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
    d = in3->geom.front.wing.area_each * in4[in5[aux_0_1]];
    _mm_storeu_pd(&in1[3 * in2[i]], _mm_mul_pd(_mm_set1_pd(d), _mm_sub_pd(r1,
      _mm_mul_pd(r, _mm_set1_pd(in7->
      wings.rear_starboard.quadrature.CD_near[in5[aux_3_1_tmp]])))));
    in1[3 * in2[i] + 2] = d * (c_in6[3 * aux_1_1 + 2] -
      in7->wings.rear_starboard.quadrature.CD_near[in5[aux_3_1_tmp]] * in8[3 *
      aux_2_1 + 2]);
    aux_3_1_tmp += stride_0_1_tmp;
    aux_2_1 += stride_2_1;
    aux_1_1 += stride_1_1;
    aux_0_1 = aux_3_1_tmp;
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_7(coder::array<real_T, 2U> &in1, const struct18_T
  *in2)
{
  coder::array<real_T, 2U> b_in1;
  int32_T b_loop_ub;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in2->wings.rear_starboard.quadrature.CD_near.size(1) == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = in2->wings.rear_starboard.quadrature.CD_near.size(1);
  }

  b_in1.set_size(1, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (in2->wings.rear_starboard.quadrature.CD_near.size(1) != 1);
  if (in2->wings.rear_starboard.quadrature.CD_near.size(1) == 1) {
    b_loop_ub = in1.size(1);
  } else {
    b_loop_ub = in2->wings.rear_starboard.quadrature.CD_near.size(1);
  }

  for (int32_T i{0}; i < b_loop_ub; i++) {
    b_in1[i] = in1[i * stride_0_1] *
      in2->wings.rear_starboard.quadrature.CD_near[i * stride_1_1];
  }

  in1.set_size(1, loop_ub);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = b_in1[i];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_77(coder::array<boolean_T, 2U> &in1, const coder::
  array<boolean_T, 2U> &in2, const struct18_T *in3, const struct1_T *in4)
{
  int32_T i;
  int32_T loop_ub;
  int32_T stride_1_1;
  boolean_T b_in4;
  b_in4 = in4->main_wings.enable[1];
  if (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.speed_m_s.size(1);
  }

  in1.set_size(1, i);
  i = (in2.size(1) != 1);
  stride_1_1 = (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) != 1);
  if (in3->wings.rear_starboard.quadrature.speed_m_s.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3->wings.rear_starboard.quadrature.speed_m_s.size(1);
  }

  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    in1[i1] = (in2[i1 * i] && (in3->wings.rear_starboard.quadrature.speed_m_s[i1
                * stride_1_1] > in4->main_wings.min_speed_m_s) && b_in4);
  }
}

static void binary_expand_op_79(coder::array<boolean_T, 2U> &in1, const coder::
  array<real_T, 2U> &in2, const struct1_T *in3, const coder::array<real_T, 2U>
  &in4)
{
  real_T b_in3;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  b_in3 = in3->main_wings.alpha_limit_rad[1];
  in1.set_size(1, in1.size(1));
  if (in4.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in4.size(1);
  }

  in1.set_size(in1.size(0), loop_ub);
  stride_0_1 = (in2.size(1) != 1);
  stride_1_1 = (in4.size(1) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    in1[i] = ((in2[i * stride_0_1] > b_in3) || (in4[3 * (i * stride_1_1)] <= 0.0));
  }
}

static void binary_expand_op_8(coder::array<real_T, 2U> &in1, const coder::array<
  real_T, 2U> &in2, const struct18_T *in3)
{
  int32_T i;
  int32_T loop_ub;
  int32_T stride_1_1;
  if (in3->wings.rear_starboard.quadrature.CL_near.size(1) == 1) {
    i = in2.size(1);
  } else {
    i = in3->wings.rear_starboard.quadrature.CL_near.size(1);
  }

  in1.set_size(1, i);
  i = (in2.size(1) != 1);
  stride_1_1 = (in3->wings.rear_starboard.quadrature.CL_near.size(1) != 1);
  if (in3->wings.rear_starboard.quadrature.CL_near.size(1) == 1) {
    loop_ub = in2.size(1);
  } else {
    loop_ub = in3->wings.rear_starboard.quadrature.CL_near.size(1);
  }

  for (int32_T i1{0}; i1 < loop_ub; i1++) {
    in1[i1] = in2[i1 * i] * in3->wings.rear_starboard.quadrature.CL_near[i1 *
      stride_1_1];
  }
}

static void binary_expand_op_9(struct18_T *in1, const cell_wrap_0 in2[4], const
  coder::array<real_T, 1U> &in3, const struct1_T *in4, const coder::array<real_T,
  2U> &in5, const coder::array<real_T, 2U> &in6)
{
  __m128d r;
  coder::array<real_T, 2U> b_in1;
  coder::array<real_T, 2U> b_in2;
  coder::array<real_T, 2U> b_in3;
  real_T b_in4;
  int32_T aux_1_1;
  int32_T i;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_in4 = in4->main_wings.span_drag_coefficient[3];
  if (in6.size(1) == 1) {
    if (in5.size(1) == 1) {
      i = in3.size(0);
    } else {
      i = in5.size(1);
    }
  } else {
    i = in6.size(1);
  }

  b_in3.set_size(1, i);
  stride_0_1 = (in3.size(0) != 1);
  stride_1_1 = (in5.size(1) != 1);
  stride_2_1 = (in6.size(1) != 1);
  for (int32_T i1{0}; i1 < i; i1++) {
    b_in3[i1] = in3[i1 * stride_0_1] * 0.5 * in4->env.rho * b_in4 *
      in4->geom.rear.wing.chord * in4->geom.rear.wing.thickness * in5[3 * (i1 *
      stride_1_1) + 1] * in6[i1 * stride_2_1];
  }

  b_in2.set_size(3, i);
  for (int32_T i1{0}; i1 < i; i1++) {
    r = _mm_loadu_pd(&in2[3].f1[3]);
    _mm_storeu_pd(&b_in2[3 * i1], _mm_mul_pd(r, _mm_set1_pd(b_in3[i1])));
    b_in2[3 * i1 + 2] = in2[3].f1[5] * b_in3[i1];
  }

  if (b_in2.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.forces_b.size(1);
  } else {
    i = b_in2.size(1);
  }

  b_in1.set_size(3, i);
  stride_0_1 = (in1->wings.rear_starboard.quadrature.forces_b.size(1) != 1);
  stride_1_1 = (b_in2.size(1) != 1);
  stride_2_1 = 0;
  aux_1_1 = 0;
  if (b_in2.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.forces_b.size(1);
  } else {
    i = b_in2.size(1);
  }

  for (int32_T i1{0}; i1 < i; i1++) {
    __m128d r1;
    r = _mm_loadu_pd(&in1->wings.rear_starboard.quadrature.forces_b[3 *
                     stride_2_1]);
    r1 = _mm_loadu_pd(&b_in2[3 * aux_1_1]);
    _mm_storeu_pd(&b_in1[3 * i1], _mm_sub_pd(r, r1));
    b_in1[3 * i1 + 2] = in1->wings.rear_starboard.quadrature.forces_b[3 *
      stride_2_1 + 2] - b_in2[3 * aux_1_1 + 2];
    aux_1_1 += stride_1_1;
    stride_2_1 += stride_0_1;
  }

  i = b_in1.size(1);
  b_in2.set_size(3, b_in1.size(1));
  for (int32_T i1{0}; i1 < i; i1++) {
    b_in2[3 * i1] = b_in1[3 * i1];
    b_in2[3 * i1 + 1] = b_in1[3 * i1 + 1];
    b_in2[3 * i1 + 2] = b_in1[3 * i1 + 2];
  }

  in1->wings.rear_starboard.quadrature.forces_b.set_size(3, b_in1.size(1));
  stride_2_1 = 3 * b_in2.size(1);
  for (int32_T i1{0}; i1 < stride_2_1; i1++) {
    in1->wings.rear_starboard.quadrature.forces_b[i1] = b_in2[i1];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void binary_expand_op_90(struct18_T *in1, const cell_wrap_0 in2[4], const
  coder::array<real_T, 1U> &in3, const struct1_T *in4, const coder::array<real_T,
  2U> &in5, const coder::array<real_T, 2U> &in6)
{
  __m128d r;
  coder::array<real_T, 2U> b_in1;
  coder::array<real_T, 2U> b_in2;
  coder::array<real_T, 2U> b_in3;
  real_T b_in4;
  int32_T aux_1_1;
  int32_T i;
  int32_T stride_0_1;
  int32_T stride_1_1;
  int32_T stride_2_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_in4 = in4->main_wings.span_drag_coefficient[0];
  if (in6.size(1) == 1) {
    if (in5.size(1) == 1) {
      i = in3.size(0);
    } else {
      i = in5.size(1);
    }
  } else {
    i = in6.size(1);
  }

  b_in3.set_size(1, i);
  stride_0_1 = (in3.size(0) != 1);
  stride_1_1 = (in5.size(1) != 1);
  stride_2_1 = (in6.size(1) != 1);
  for (int32_T i1{0}; i1 < i; i1++) {
    b_in3[i1] = in3[i1 * stride_0_1] * 0.5 * in4->env.rho * b_in4 *
      in4->geom.front.wing.chord * in4->geom.front.wing.thickness * in5[3 * (i1 *
      stride_1_1) + 1] * in6[i1 * stride_2_1];
  }

  b_in2.set_size(3, i);
  for (int32_T i1{0}; i1 < i; i1++) {
    r = _mm_loadu_pd(&in2[0].f1[3]);
    _mm_storeu_pd(&b_in2[3 * i1], _mm_mul_pd(r, _mm_set1_pd(b_in3[i1])));
    b_in2[3 * i1 + 2] = in2[0].f1[5] * b_in3[i1];
  }

  if (b_in2.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.forces_b.size(1);
  } else {
    i = b_in2.size(1);
  }

  b_in1.set_size(3, i);
  stride_0_1 = (in1->wings.rear_starboard.quadrature.forces_b.size(1) != 1);
  stride_1_1 = (b_in2.size(1) != 1);
  stride_2_1 = 0;
  aux_1_1 = 0;
  if (b_in2.size(1) == 1) {
    i = in1->wings.rear_starboard.quadrature.forces_b.size(1);
  } else {
    i = b_in2.size(1);
  }

  for (int32_T i1{0}; i1 < i; i1++) {
    __m128d r1;
    r = _mm_loadu_pd(&in1->wings.rear_starboard.quadrature.forces_b[3 *
                     stride_2_1]);
    r1 = _mm_loadu_pd(&b_in2[3 * aux_1_1]);
    _mm_storeu_pd(&b_in1[3 * i1], _mm_sub_pd(r, r1));
    b_in1[3 * i1 + 2] = in1->wings.rear_starboard.quadrature.forces_b[3 *
      stride_2_1 + 2] - b_in2[3 * aux_1_1 + 2];
    aux_1_1 += stride_1_1;
    stride_2_1 += stride_0_1;
  }

  i = b_in1.size(1);
  b_in2.set_size(3, b_in1.size(1));
  for (int32_T i1{0}; i1 < i; i1++) {
    b_in2[3 * i1] = b_in1[3 * i1];
    b_in2[3 * i1 + 1] = b_in1[3 * i1 + 1];
    b_in2[3 * i1 + 2] = b_in1[3 * i1 + 2];
  }

  in1->wings.rear_starboard.quadrature.forces_b.set_size(3, b_in1.size(1));
  stride_2_1 = 3 * b_in2.size(1);
  for (int32_T i1{0}; i1 < stride_2_1; i1++) {
    in1->wings.rear_starboard.quadrature.forces_b[i1] = b_in2[i1];
  }

  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static const mxArray *c_emlrt_marshallOut(const char_T u[27])
{
  static const int32_T iv[2]{ 1, 27 };

  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateCharArray(2, &iv[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 27, m, &u[0]);
  emlrtAssign(&y, m);
  return y;
}

static void cast(const char_T t1_status[23], const char_T t1_integration[20],
                 char_T t2_status[23], char_T t2_integration[20], struct20_T
                 &t2_wings_front_port, struct20_T &t2_wings_front_starboard,
                 struct20_T &t2_wings_rear_port, struct20_T
                 &t2_wings_rear_starboard)
{
  for (int32_T i{0}; i < 23; i++) {
    t2_status[i] = t1_status[i];
  }

  for (int32_T i{0}; i < 20; i++) {
    t2_integration[i] = t1_integration[i];
  }

  t2_wings_front_port.quadrature.positions_b.set_size(0, 0);
  t2_wings_front_port.quadrature.area_weights.set_size(0, 0);
  t2_wings_front_port.quadrature.near_wave_response.set_size(0, 0);
  t2_wings_front_port.quadrature.load_weights.set_size(1, 0);
  t2_wings_front_port.quadrature.forces_b.set_size(3, 0);
  t2_wings_front_port.quadrature.intrinsic_moments_b.set_size(3, 0);
  t2_wings_front_port.quadrature.depth_m.set_size(1, 0);
  t2_wings_front_port.quadrature.h_over_c.set_size(1, 0);
  t2_wings_front_port.quadrature.near_weight.set_size(1, 0);
  t2_wings_front_port.quadrature.deep_weight.set_size(1, 0);
  t2_wings_front_port.quadrature.speed_m_s.set_size(1, 0);
  t2_wings_front_port.quadrature.alpha_rad.set_size(1, 0);
  t2_wings_front_port.quadrature.wave_phase_rad.set_size(1, 0);
  t2_wings_front_port.quadrature.CL_near.set_size(1, 0);
  t2_wings_front_port.quadrature.CD_near.set_size(1, 0);
  t2_wings_front_port.quadrature.CL_deep.set_size(1, 0);
  t2_wings_front_port.quadrature.CD_deep.set_size(1, 0);
  t2_wings_front_port.quadrature.deep_wave_response.set_size(2, 0);
  t2_wings_front_starboard.quadrature.positions_b.set_size(3, 0);
  t2_wings_front_starboard.quadrature.area_weights.set_size(1, 0);
  t2_wings_front_starboard.quadrature.load_weights.set_size(1, 0);
  t2_wings_front_starboard.quadrature.forces_b.set_size(3, 0);
  t2_wings_front_starboard.quadrature.intrinsic_moments_b.set_size(3, 0);
  t2_wings_front_starboard.quadrature.depth_m.set_size(1, 0);
  t2_wings_front_starboard.quadrature.h_over_c.set_size(1, 0);
  t2_wings_front_starboard.quadrature.near_weight.set_size(1, 0);
  t2_wings_front_starboard.quadrature.deep_weight.set_size(1, 0);
  t2_wings_front_starboard.quadrature.speed_m_s.set_size(1, 0);
  t2_wings_front_starboard.quadrature.alpha_rad.set_size(1, 0);
  t2_wings_front_starboard.quadrature.wave_phase_rad.set_size(1, 0);
  t2_wings_front_starboard.quadrature.CL_near.set_size(1, 0);
  t2_wings_front_starboard.quadrature.CD_near.set_size(1, 0);
  t2_wings_front_starboard.quadrature.CL_deep.set_size(1, 0);
  t2_wings_front_starboard.quadrature.CD_deep.set_size(1, 0);
  t2_wings_front_starboard.quadrature.near_wave_response.set_size(2, 0);
  t2_wings_front_starboard.quadrature.deep_wave_response.set_size(2, 0);
  t2_wings_rear_port.quadrature.positions_b.set_size(3, 0);
  t2_wings_rear_port.quadrature.area_weights.set_size(1, 0);
  t2_wings_rear_port.quadrature.load_weights.set_size(1, 0);
  t2_wings_rear_port.quadrature.forces_b.set_size(3, 0);
  t2_wings_rear_port.quadrature.intrinsic_moments_b.set_size(3, 0);
  t2_wings_rear_port.quadrature.depth_m.set_size(1, 0);
  t2_wings_rear_port.quadrature.h_over_c.set_size(1, 0);
  t2_wings_rear_port.quadrature.near_weight.set_size(1, 0);
  t2_wings_rear_port.quadrature.deep_weight.set_size(1, 0);
  t2_wings_rear_port.quadrature.speed_m_s.set_size(1, 0);
  t2_wings_rear_port.quadrature.alpha_rad.set_size(1, 0);
  t2_wings_rear_port.quadrature.wave_phase_rad.set_size(1, 0);
  t2_wings_rear_port.quadrature.CL_near.set_size(1, 0);
  t2_wings_rear_port.quadrature.CD_near.set_size(1, 0);
  t2_wings_rear_port.quadrature.CL_deep.set_size(1, 0);
  t2_wings_rear_port.quadrature.CD_deep.set_size(1, 0);
  t2_wings_rear_port.quadrature.near_wave_response.set_size(2, 0);
  t2_wings_rear_port.quadrature.deep_wave_response.set_size(2, 0);
  t2_wings_rear_starboard.quadrature.positions_b.set_size(3, 0);
  t2_wings_rear_starboard.quadrature.area_weights.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.load_weights.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.forces_b.set_size(3, 0);
  t2_wings_rear_starboard.quadrature.intrinsic_moments_b.set_size(3, 0);
  t2_wings_rear_starboard.quadrature.depth_m.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.h_over_c.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.near_weight.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.deep_weight.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.speed_m_s.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.alpha_rad.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.wave_phase_rad.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.CL_near.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.CD_near.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.CL_deep.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.CD_deep.set_size(1, 0);
  t2_wings_rear_starboard.quadrature.near_wave_response.set_size(2, 0);
  t2_wings_rear_starboard.quadrature.deep_wave_response.set_size(2, 0);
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

static const mxArray *emlrt_marshallOut(const char_T u[17])
{
  static const int32_T iv[2]{ 1, 17 };

  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateCharArray(2, &iv[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 17, m, &u[0]);
  emlrtAssign(&y, m);
  return y;
}

static void plus(coder::array<real_T, 2U> &in1, const coder::array<real_T, 2U>
                 &in2)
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

void auv_main_detail_compiled(const real_T state[12], const struct0_T *command,
  const struct1_T *P, real_T b_time, const struct16_T *a, real_T tau[6],
  struct18_T *detail)
{
  static const char_T cv1[30]{ 'V', '1', '4', ' ', 'n', 'u', 'm', 'e', 'r', 'i',
    'c', ' ', 'v', 'a', 'l', 'i', 'd', 'a', 't', 'i', 'o', 'n', ' ', 'f', 'a',
    'i', 'l', 'e', 'd', '.' };

  static const char_T cv2[27]{ 'V', '1', '4', ':', 'M', 'a', 'i', 'n', 'W', 'i',
    'n', 'g', 'W', 'a', 'v', 'e', 'C', 'a', 'l', 'i', 'b', 'r', 'a', 't', 'i',
    'o', 'n' };

  static const char_T t3_status[23]{ 'p', 'r', 'o', 'v', 'i', 's', 'i', 'o', 'n',
    'a', 'l', '_', 'u', 'n', 'v', 'a', 'l', 'i', 'd', 'a', 't', 'e', 'd' };

  static const char_T t3_integration[20]{ 'd', 'i', 's', 't', 'r', 'i', 'b', 'u',
    't', 'e', 'd', '_', 'w', 'e', 't', '_', 'a', 'r', 'e', 'a' };

  static const char_T cv[17]{ 'V', '1', '4', ':', 'M', 'a', 'i', 'n', 'F', 'l',
    'a', 'p', 'R', 'a', 'n', 'g', 'e' };

  __m128d r;
  __m128d r1;
  __m128d r2;
  __m128d r3;
  __m128d r9;
  coder::array<real_T, 2U> CDmean;
  coder::array<real_T, 2U> CLmean;
  coder::array<real_T, 2U> GDf;
  coder::array<real_T, 2U> Uref;
  coder::array<real_T, 2U> alpha0;
  coder::array<real_T, 2U> b_a;
  coder::array<real_T, 2U> b_flap_response;
  coder::array<real_T, 2U> b_vl;
  coder::array<real_T, 2U> deep_force;
  coder::array<real_T, 2U> encounter;
  coder::array<real_T, 2U> flap_response;
  coder::array<real_T, 2U> local;
  coder::array<real_T, 2U> near_force;
  coder::array<real_T, 2U> offsets;
  coder::array<real_T, 2U> points_n_tmp;
  coder::array<real_T, 2U> qdeep;
  coder::array<real_T, 2U> qnear;
  coder::array<real_T, 2U> rdot;
  coder::array<real_T, 2U> vl;
  coder::array<real_T, 1U> area_weights;
  coder::array<real_T, 1U> load_weights;
  coder::array<int32_T, 2U> r10;
  coder::array<int32_T, 2U> r12;
  coder::array<int32_T, 2U> r13;
  coder::array<int32_T, 2U> r14;
  coder::array<int32_T, 2U> r15;
  coder::array<int32_T, 2U> r16;
  coder::array<int32_T, 2U> r17;
  coder::array<int32_T, 2U> r18;
  coder::array<int32_T, 2U> r19;
  coder::array<int32_T, 2U> r20;
  coder::array<int32_T, 2U> r21;
  coder::array<int32_T, 2U> r22;
  coder::array<int32_T, 2U> r23;
  coder::array<int32_T, 2U> r4;
  coder::array<int32_T, 2U> r6;
  coder::array<int32_T, 2U> r8;
  coder::array<int32_T, 1U> r11;
  coder::array<int32_T, 1U> r7;
  coder::array<boolean_T, 2U> active;
  coder::array<boolean_T, 2U> b_outside;
  coder::array<boolean_T, 2U> near_active;
  coder::array<boolean_T, 2U> outside;
  coder::array<boolean_T, 2U> r5;
  cell_wrap_0 rotations[4];
  real_T b_state[12];
  real_T positions[12];
  real_T rates[12];
  real_T dv[9];
  real_T b_P[3];
  real_T b_points_n_tmp[3];
  real_T c_P[3];
  real_T center_velocity_tmp[3];
  real_T d_P[3];
  real_T AR_tmp;
  real_T K;
  real_T Ldelta;
  real_T P_tmp;
  real_T a_tmp;
  real_T d;
  real_T delta;
  real_T delta0;
  real_T delta_a;
  real_T effectiveness;
  real_T flap_bound;
  real_T info_CD_deep;
  real_T info_encounter_omega_rad_s;
  real_T plane_speed;
  real_T reference_depth;
  real_T slope;
  real_T slope_tmp;
  real_T theta_f;
  real_T variation;
  real_T variation_tmp;
  real_T wave_absolute_omega_rad_s;
  real_T wave_amplitude_m;
  real_T wave_height_m;
  real_T wave_phase_rad;
  int32_T b_i;
  int32_T b_loop_ub;
  int32_T c_loop_ub;
  int32_T i;
  int32_T i1;
  int32_T iStart;
  int32_T info_integration_points;
  int32_T loop_ub;
  int32_T loop_ub_tmp;
  int32_T nHigh;
  boolean_T bv[2];
  boolean_T b;
  boolean_T b1;
  boolean_T c_quadratureP_main_wings_integr;
  boolean_T crosses_branch;
  boolean_T exitg1;
  boolean_T info_outside_report_depth;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  positions[0] = a->geometry.r_fwl[0];
  positions[3] = a->geometry.r_fwr[0];
  positions[6] = a->geometry.r_rwl[0];
  positions[9] = a->geometry.r_rwr[0];
  rates[0] = a->geometry.rdot_fwl[0];
  rates[3] = a->geometry.rdot_fwr[0];
  rates[6] = a->geometry.rdot_rwl[0];
  rates[9] = a->geometry.rdot_rwr[0];
  positions[1] = a->geometry.r_fwl[1];
  positions[4] = a->geometry.r_fwr[1];
  positions[7] = a->geometry.r_rwl[1];
  positions[10] = a->geometry.r_rwr[1];
  rates[1] = a->geometry.rdot_fwl[1];
  rates[4] = a->geometry.rdot_fwr[1];
  rates[7] = a->geometry.rdot_rwl[1];
  rates[10] = a->geometry.rdot_rwr[1];
  positions[2] = a->geometry.r_fwl[2];
  positions[5] = a->geometry.r_fwr[2];
  positions[8] = a->geometry.r_rwl[2];
  positions[11] = a->geometry.r_rwr[2];
  rates[2] = a->geometry.rdot_fwl[2];
  rates[5] = a->geometry.rdot_fwr[2];
  rates[8] = a->geometry.rdot_rwl[2];
  rates[11] = a->geometry.rdot_rwr[2];
  std::copy(&a->geometry.R_wfl[0], &a->geometry.R_wfl[9], &rotations[0].f1[0]);
  std::copy(&a->geometry.R_wfr[0], &a->geometry.R_wfr[9], &rotations[1].f1[0]);
  std::copy(&a->geometry.R_wrl[0], &a->geometry.R_wrl[9], &rotations[2].f1[0]);
  std::copy(&a->geometry.R_wrr[0], &a->geometry.R_wrr[9], &rotations[3].f1[0]);
  cast(t3_status, t3_integration, detail->status, detail->integration,
       detail->wings.front_port, detail->wings.front_starboard,
       detail->wings.rear_port, detail->wings.rear_starboard);
  Ldelta = P->geom.front.wing.span / 2.0;
  b_P[0] = P->main_wings.quarter_chord_offset_c[0] * P->geom.front.wing.chord;

  //  Resolve strong local-flow gradients with the original dense rule.
  c_quadratureP_main_wings_integr = P->main_wings.integration.strip_enable;
  detail->wings.rear_starboard.force_moment_b[0] = (a->nu_r[0] +
    (a->geometry.r_fwl[2] * a->nu[4] - a->geometry.r_fwl[1] * a->nu[5])) +
    a->geometry.rdot_fwl[0];
  detail->wings.rear_starboard.force_moment_b[1] = (a->nu_r[1] +
    (a->geometry.r_fwl[0] * a->nu[5] - a->geometry.r_fwl[2] * a->nu[3])) +
    a->geometry.rdot_fwl[1];
  detail->wings.rear_starboard.force_moment_b[2] = (a->nu_r[2] +
    (a->geometry.r_fwl[1] * a->nu[3] - a->geometry.r_fwl[0] * a->nu[4])) +
    a->geometry.rdot_fwl[2];
  for (i = 0; i < 3; i++) {
    d = positions[i];
    detail->wings.rear_starboard.intrinsic_moment_b[i] = d;
    detail->wings.rear_starboard.position_b[i] = d + ((rotations[0].f1[i] * b_P
      [0] + rotations[0].f1[i + 3] * 0.0) + rotations[0].f1[i + 6] * 0.0);
    center_velocity_tmp[i] = a->nu_r[i];
    detail->wings.rear_starboard.force_b[i] = a->nu[i + 3];
  }

  if (P->geom.front.wing.chord_follows_arm) {
    detail->wings.rear_starboard.force_b[0] = a->nu[3];
    detail->wings.rear_starboard.force_b[1] = a->nu[4] - a->fold_rates[0];
    detail->wings.rear_starboard.force_b[2] = a->nu[5];
  }

  variation_tmp = muDoubleScalarHypot(P->geom.front.wing.chord, Ldelta);
  variation = coder::b_norm(detail->wings.rear_starboard.force_b) *
    variation_tmp / 2.0;
  for (i = 0; i < 3; i++) {
    detail->wings.rear_starboard.force_b[i] = 0.0;
    detail->wings.rear_starboard.force_b[i] += rotations[0].f1[3 * i] *
      detail->wings.rear_starboard.force_moment_b[0];
    detail->wings.rear_starboard.force_b[i] += rotations[0].f1[3 * i + 1] *
      detail->wings.rear_starboard.force_moment_b[1];
    detail->wings.rear_starboard.force_b[i] += rotations[0].f1[3 * i + 2] *
      detail->wings.rear_starboard.force_moment_b[2];
  }

  plane_speed = muDoubleScalarHypot(detail->wings.rear_starboard.force_b[0],
    detail->wings.rear_starboard.force_b[2]);
  flap_bound = 0.017453292519943295 * muDoubleScalarAbs(command->main_flap_deg[0]);
  b = coder::internal::b_strcmp(P->main_wings.flap.input_mode.data,
    P->main_wings.flap.input_mode.size);
  if (b) {
    flap_bound += 0.017453292519943295 * P->main_wings.flap.amplitude_deg[0];
  }

  if ((variation > 0.0) && ((muDoubleScalarAbs(muDoubleScalarAbs
         (muDoubleScalarAtan2(detail->wings.rear_starboard.force_b[2],
           detail->wings.rear_starboard.force_b[0]) -
          P->main_wings.alpha_zero_rad[0]) - P->main_wings.alpha_limit_rad[0]) <=
        muDoubleScalarAsin(muDoubleScalarMin(variation / muDoubleScalarMax
          (plane_speed, 2.2204460492503131E-16), 1.0)) + flap_bound) ||
       (detail->wings.rear_starboard.force_b[0] <= variation) ||
       (muDoubleScalarAbs(plane_speed - P->main_wings.min_speed_m_s) <=
        variation))) {
    crosses_branch = true;
  } else {
    crosses_branch = false;
  }

  if ((variation > P->main_wings.integration.velocity_variation_limit *
       muDoubleScalarMax(coder::b_norm
                         (detail->wings.rear_starboard.force_moment_b),
                         P->main_wings.min_speed_m_s)) || crosses_branch) {
    c_quadratureP_main_wings_integr = false;
  }

  std::copy(&rotations[0].f1[0], &rotations[0].f1[9], &dv[0]);
  b_P[0] = positions[0];
  b_P[1] = positions[1];
  b_P[2] = positions[2];
  std::copy(&state[0], &state[12], &b_state[0]);
  c_P[0] = P->wave.direction_n[0];
  c_P[1] = P->wave.direction_n[1];
  c_P[2] = P->wave.direction_n[2];
  d_P[0] = P->wave.reference_position_n[0];
  d_P[1] = P->wave.reference_position_n[1];
  d_P[2] = P->wave.reference_position_n[2];
  auv_main_quadrature_compiled(P->geom.front.wing.span, P->geom.front.wing.chord,
    P->geom.front.wing.thickness, dv, b_P, b_state,
    c_quadratureP_main_wings_integr,
    P->main_wings.integration.chord_subdivisions,
    P->main_wings.integration.span_subdivisions, P->buoy.waterline_depth,
    P->surface.enable, P->wave.height_m, P->wave.period_s, P->wave.wavelength_m,
    c_P, P->wave.phase0_rad, d_P, P->wave.reference_time_s, b_time,
    P->main_wings.quarter_chord_offset_c[0], local, area_weights, load_weights,
    detail->wings.rear_starboard.wet_geometry);
  info_integration_points = local.size(0);
  if (local.size(0) == 0) {
    local.set_size(1, 2);
    local[0] = 0.0;
    local[1] = 0.0;
    area_weights.set_size(1);
    area_weights[0] = 0.0;
    load_weights.set_size(1);
    load_weights[0] = 0.0;

    //  仅供离水诊断，不产生载荷。
  }

  loop_ub = local.size(0);
  flap_response.set_size(2, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    flap_response[2 * i] = local[i];
    flap_response[2 * i + 1] = local[i + local.size(0)];
  }

  b_flap_response.set_size(3, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    for (i1 = 0; i1 < 2; i1++) {
      b_flap_response[i1 + b_flap_response.size(0) * i] = flap_response[i1 + 2 *
        i];
    }

    b_flap_response[b_flap_response.size(0) * i + 2] = 0.0;
  }

  coder::internal::blas::mtimes(rotations[0].f1, b_flap_response, offsets);
  b_loop_ub = offsets.size(1);
  detail->wings.rear_starboard.quadrature.positions_b.set_size(3, offsets.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.intrinsic_moment_b[0]);
    r1 = _mm_loadu_pd(&offsets[3 * i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.positions_b[3 * i],
                  _mm_add_pd(r, r1));
    detail->wings.rear_starboard.quadrature.positions_b[3 * i + 2] =
      detail->wings.rear_starboard.intrinsic_moment_b[2] + offsets[3 * i + 2];
  }

  coder::repmat(&rates[0], static_cast<real_T>(local.size(0)), rdot);
  if (P->geom.front.wing.chord_follows_arm) {
    b_P[0] = 0.0;
    b_P[1] = -a->fold_rates[0];
    b_P[2] = 0.0;
    coder::repmat(b_P, static_cast<real_T>(local.size(0)), b_a);
    points_n_tmp.set_size(3, b_a.size(1));
    if (b_a.size(1) != 0) {
      nHigh = 3 * (b_a.size(1) - 1) + 1;
      for (iStart = 1; iStart <= nHigh; iStart += 3) {
        b_i = iStart - 2;
        for (i1 = iStart; i1 <= b_i; i1 += 2) {
          r = _mm_loadu_pd(&b_a[i1]);
          r1 = _mm_loadu_pd(&offsets[i1 + 1]);
          r2 = _mm_loadu_pd(&b_a[i1 + 1]);
          r3 = _mm_loadu_pd(&offsets[i1]);
          _mm_storeu_pd(&points_n_tmp[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&b_a[i1 + 1]);
          r1 = _mm_loadu_pd(&offsets[i1 - 1]);
          r2 = _mm_loadu_pd(&b_a[i1 - 1]);
          r3 = _mm_loadu_pd(&offsets[i1 + 1]);
          _mm_storeu_pd(&points_n_tmp[i1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&b_a[i1 - 1]);
          r1 = _mm_loadu_pd(&offsets[i1]);
          r2 = _mm_loadu_pd(&b_a[i1]);
          r3 = _mm_loadu_pd(&offsets[i1 - 1]);
          _mm_storeu_pd(&points_n_tmp[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
        }

        for (i1 = iStart; i1 <= iStart; i1++) {
          d = b_a[i1 + 1];
          variation = offsets[i1 + 1];
          points_n_tmp[i1 - 1] = b_a[i1] * variation - d * offsets[i1];
          plane_speed = b_a[i1 - 1];
          flap_bound = offsets[i1 - 1];
          points_n_tmp[i1] = d * flap_bound - plane_speed * variation;
          points_n_tmp[i1 + 1] = plane_speed * offsets[i1] - b_a[i1] *
            flap_bound;
        }
      }
    }

    if (rdot.size(1) == points_n_tmp.size(1)) {
      b_loop_ub = 3 * rdot.size(1);
      rdot.set_size(3, rdot.size(1));
      iStart = (b_loop_ub / 2) << 1;
      b_i = iStart - 2;
      for (i = 0; i <= b_i; i += 2) {
        r = _mm_loadu_pd(&rdot[i]);
        r1 = _mm_loadu_pd(&points_n_tmp[i]);
        _mm_storeu_pd(&rdot[i], _mm_add_pd(r, r1));
      }

      for (i = iStart; i < b_loop_ub; i++) {
        rdot[i] = rdot[i] + points_n_tmp[i];
      }
    } else {
      plus(rdot, points_n_tmp);
    }
  }

  coder::repmat(&a->nu[3], static_cast<real_T>(local.size(0)), b_a);
  offsets.set_size(3, b_a.size(1));
  if (b_a.size(1) != 0) {
    nHigh = 3 * (b_a.size(1) - 1) + 1;
    for (iStart = 1; iStart <= nHigh; iStart += 3) {
      b_i = iStart - 2;
      for (i1 = iStart; i1 <= b_i; i1 += 2) {
        r = _mm_loadu_pd(&b_a[i1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        r2 = _mm_loadu_pd(&b_a[i1 + 1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
        r = _mm_loadu_pd(&b_a[i1 + 1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        r2 = _mm_loadu_pd(&b_a[i1 - 1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2,
          r3)));
        r = _mm_loadu_pd(&b_a[i1 - 1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        r2 = _mm_loadu_pd(&b_a[i1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
      }

      for (i1 = iStart; i1 <= iStart; i1++) {
        d = b_a[i1 + 1];
        variation = detail->wings.rear_starboard.quadrature.positions_b[i1 + 1];
        offsets[i1 - 1] = b_a[i1] * variation - d *
          detail->wings.rear_starboard.quadrature.positions_b[i1];
        plane_speed = b_a[i1 - 1];
        flap_bound = detail->wings.rear_starboard.quadrature.positions_b[i1 - 1];
        offsets[i1] = d * flap_bound - plane_speed * variation;
        offsets[i1 + 1] = plane_speed *
          detail->wings.rear_starboard.quadrature.positions_b[i1] - b_a[i1] *
          flap_bound;
      }
    }
  }

  if (offsets.size(1) == rdot.size(1)) {
    b_loop_ub = rdot.size(1);
    b_a.set_size(3, rdot.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      r = _mm_loadu_pd(&center_velocity_tmp[0]);
      r1 = _mm_loadu_pd(&offsets[3 * i]);
      r2 = _mm_loadu_pd(&rdot[3 * i]);
      _mm_storeu_pd(&b_a[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
      b_a[3 * i + 2] = (center_velocity_tmp[2] + offsets[3 * i + 2]) + rdot[3 *
        i + 2];
    }

    b_loop_ub = b_a.size(1);
    offsets.set_size(3, b_a.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      offsets[3 * i] = b_a[3 * i];
      offsets[3 * i + 1] = b_a[3 * i + 1];
      offsets[3 * i + 2] = b_a[3 * i + 2];
    }

    coder::internal::blas::b_mtimes(rotations[0].f1, offsets, vl);
  } else {
    binary_expand_op_107(vl, rotations, center_velocity_tmp, offsets, rdot);
  }

  b_loop_ub = vl.size(1);
  b_vl.set_size(1, vl.size(1));
  alpha0.set_size(1, vl.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    b_vl[i] = vl[3 * i];
    alpha0[i] = vl[3 * i + 2];
  }

  b_i = b_vl.size(1);
  nHigh = alpha0.size(1);
  i = muIntScalarMin_sint32(b_i, nHigh);
  detail->wings.rear_starboard.quadrature.speed_m_s.set_size(1, i);
  for (iStart = 0; iStart < i; iStart++) {
    detail->wings.rear_starboard.quadrature.speed_m_s[iStart] =
      muDoubleScalarHypot(b_vl[iStart], alpha0[iStart]);
  }

  b_vl.set_size(1, vl.size(1));
  alpha0.set_size(1, vl.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    b_vl[i] = vl[3 * i + 2];
    alpha0[i] = vl[3 * i];
  }

  b_i = b_vl.size(1);
  nHigh = alpha0.size(1);
  i = muIntScalarMin_sint32(b_i, nHigh);
  detail->wings.rear_starboard.quadrature.alpha_rad.set_size(1, i);
  for (iStart = 0; iStart < i; iStart++) {
    detail->wings.rear_starboard.quadrature.alpha_rad[iStart] =
      muDoubleScalarAtan2(b_vl[iStart], alpha0[iStart]);
  }

  b_points_n_tmp[0] = state[0];
  b_points_n_tmp[1] = state[1];
  b_points_n_tmp[2] = state[2];
  coder::internal::blas::c_mtimes(a->R,
    detail->wings.rear_starboard.quadrature.positions_b, offsets);
  b_loop_ub = offsets.size(1);
  points_n_tmp.set_size(3, offsets.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    r = _mm_loadu_pd(&b_points_n_tmp[0]);
    r1 = _mm_loadu_pd(&offsets[3 * i]);
    _mm_storeu_pd(&points_n_tmp[3 * i], _mm_add_pd(r, r1));
    points_n_tmp[3 * i + 2] = b_points_n_tmp[2] + offsets[3 * i + 2];
  }

  b_loop_ub = points_n_tmp.size(1);
  offsets.set_size(3, points_n_tmp.size(1));
  loop_ub_tmp = 3 * points_n_tmp.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    offsets[i] = points_n_tmp[i];
  }

  for (i = 0; i < 3; i++) {
    detail->wings.rear_starboard.force_b[i] = state[i] + ((a->R[i] *
      detail->wings.rear_starboard.position_b[0] + a->R[i + 3] *
      detail->wings.rear_starboard.position_b[1]) + a->R[i + 6] *
      detail->wings.rear_starboard.position_b[2]);
  }

  c_quadratureP_main_wings_integr = auv_wave_compiled
    (detail->wings.rear_starboard.force_b, b_time, P->buoy.waterline_depth,
     P->wave.height_m, P->wave.period_s, P->wave.wavelength_m,
     P->wave.direction_n, P->wave.phase0_rad, P->wave.reference_position_n,
     P->wave.reference_time_s, wave_height_m, wave_amplitude_m, variation,
     plane_speed, wave_phase_rad, wave_absolute_omega_rad_s, b_P);
  detail->wings.rear_starboard.quadrature.depth_m.set_size(1, points_n_tmp.size
    (1));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.depth_m[i] = offsets[3 * i + 2] -
      P->buoy.waterline_depth;
  }

  detail->wings.rear_starboard.quadrature.h_over_c.set_size(1,
    detail->wings.rear_starboard.quadrature.depth_m.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.depth_m.size(1);
  reference_depth = detail->wings.rear_starboard.force_b[2] -
    P->buoy.waterline_depth;
  b_a.set_size(3, points_n_tmp.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.h_over_c[i] =
      detail->wings.rear_starboard.quadrature.depth_m[i] /
      P->geom.front.wing.chord;
    r = _mm_loadu_pd(&offsets[3 * i]);
    r1 = _mm_loadu_pd(&detail->wings.rear_starboard.force_b[0]);
    _mm_storeu_pd(&b_a[3 * i], _mm_sub_pd(r, r1));
    b_a[3 * i + 2] = offsets[3 * i + 2] - detail->wings.rear_starboard.force_b[2];
  }

  b_loop_ub = b_a.size(1);
  offsets.set_size(3, b_a.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    offsets[3 * i] = b_a[3 * i];
    offsets[3 * i + 1] = b_a[3 * i + 1];
    offsets[3 * i + 2] = b_a[3 * i + 2];
  }

  coder::internal::blas::d_mtimes(b_P, offsets,
    detail->wings.rear_starboard.quadrature.wave_phase_rad);
  detail->wings.rear_starboard.quadrature.wave_phase_rad.set_size(1,
    detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1) - 1;
  iStart = (detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.wave_phase_rad[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.wave_phase_rad[i],
                  _mm_sub_pd(_mm_set1_pd(wave_phase_rad), r));
  }

  for (i = iStart; i <= b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.wave_phase_rad[i] = wave_phase_rad -
      detail->wings.rear_starboard.quadrature.wave_phase_rad[i];
  }

  detail->wings.rear_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.h_over_c.size(1));
  P_tmp = P->main_wings.deep_full_hc - P->main_wings.near_full_hc;
  b_loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
  for (i = 0; i < b_loop_ub; i++) {
    flap_bound = (detail->wings.rear_starboard.quadrature.h_over_c[i] -
                  P->main_wings.near_full_hc) / P_tmp;
    detail->wings.rear_starboard.quadrature.deep_weight[i] = muDoubleScalarMin
      (muDoubleScalarMax(flap_bound, 0.0), 1.0);
  }

  detail->wings.rear_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1) - 1;
  iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i],
                  _mm_mul_pd(_mm_mul_pd(r, r), _mm_sub_pd(_mm_set1_pd(3.0),
      _mm_mul_pd(_mm_set1_pd(2.0), r))));
  }

  for (i = iStart; i <= b_loop_ub; i++) {
    d = detail->wings.rear_starboard.quadrature.deep_weight[i];
    d = d * d * (3.0 - 2.0 * d);
    detail->wings.rear_starboard.quadrature.deep_weight[i] = d;
  }

  detail->wings.rear_starboard.quadrature.near_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1);
  iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i],
                  _mm_sub_pd(_mm_set1_pd(1.0), r));
  }

  for (i = iStart; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.near_weight[i] = 1.0 -
      detail->wings.rear_starboard.quadrature.deep_weight[i];
  }

  delta0 = 0.017453292519943295 * command->main_flap_deg[0];
  delta_a = 0.0;
  theta_f = 0.0;
  if (b) {
    delta_a = 0.017453292519943295 * P->main_wings.flap.amplitude_deg[0];
    theta_f = 6.2831853071795862 * P->main_wings.flap.frequency_hz[0] * (b_time
      - P->main_wings.flap.time_origin_s) + 0.017453292519943295 *
      P->main_wings.flap.phase_deg[0];
  }

  if (!(muDoubleScalarAbs(57.295779513082323 * delta0) + 57.295779513082323 *
        delta_a <= P->main_wings.flap.limit_deg[0])) {
    b_error(emlrt_marshallOut(cv), b_emlrt_marshallOut(cv1), emlrt_marshallOut
            (1.0), emlrtMCI);
  }

  delta = delta0 + delta_a * muDoubleScalarSin(theta_f);

  //  每片翼只计算一次整翼AR及襟翼效率；面元不作为独立有限翼。
  AR_tmp = Ldelta * Ldelta / P->geom.front.wing.area_each;
  slope_tmp = muDoubleScalarSqrt(AR_tmp * AR_tmp + 4.0) + 2.0;
  slope = P->main_wings.lift_slope_scale[0] * 2.0 * 3.1415926535897931 * AR_tmp /
    slope_tmp;
  variation = muDoubleScalarAcos(2.0 * P->main_wings.flap_chord_ratio[0] - 1.0);
  effectiveness = (1.0 - (variation - muDoubleScalarSin(variation)) /
                   3.1415926535897931) * P->main_wings.flap_span_ratio[0] *
    P->main_wings.flap_efficiency[0];
  Ldelta = slope * effectiveness;
  K = 1.0 / (3.1415926535897931 * P->main_wings.oswald_efficiency[0] * AR_tmp);
  b_loop_ub = detail->wings.rear_starboard.quadrature.alpha_rad.size(1);
  alpha0.set_size(1, detail->wings.rear_starboard.quadrature.alpha_rad.size(1));
  variation = P->main_wings.alpha_zero_rad[0];
  iStart = (detail->wings.rear_starboard.quadrature.alpha_rad.size(1) / 2) << 1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.alpha_rad[i]);
    _mm_storeu_pd(&alpha0[i], _mm_sub_pd(r, _mm_set1_pd(variation)));
  }

  for (i = iStart; i < b_loop_ub; i++) {
    alpha0[i] = detail->wings.rear_starboard.quadrature.alpha_rad[i] - variation;
  }

  b_loop_ub = alpha0.size(1);
  GDf.set_size(1, alpha0.size(1));
  nHigh = (alpha0.size(1) / 2) << 1;
  iStart = nHigh - 2;
  for (i = 0; i <= iStart; i += 2) {
    r = _mm_loadu_pd(&alpha0[i]);
    _mm_storeu_pd(&GDf[i], _mm_mul_pd(_mm_set1_pd(slope), r));
  }

  for (i = nHigh; i < b_loop_ub; i++) {
    GDf[i] = slope * alpha0[i];
  }

  b_loop_ub = GDf.size(1);
  detail->wings.rear_starboard.quadrature.CL_near.set_size(1, GDf.size(1));
  variation = Ldelta * delta0;
  detail->wings.rear_starboard.quadrature.CL_deep.set_size(1, GDf.size(1));
  plane_speed = Ldelta * delta;
  for (i = 0; i < b_loop_ub; i++) {
    d = GDf[i];
    detail->wings.rear_starboard.quadrature.CL_near[i] = muDoubleScalarMin
      (muDoubleScalarMax(d + variation, -P->main_wings.CL_limit[0]),
       P->main_wings.CL_limit[0]);
    detail->wings.rear_starboard.quadrature.CL_deep[i] = muDoubleScalarMin
      (muDoubleScalarMax(d + plane_speed, -P->main_wings.CL_limit[0]),
       P->main_wings.CL_limit[0]);
  }

  detail->wings.rear_starboard.quadrature.CD_deep.set_size(1,
    detail->wings.rear_starboard.quadrature.CL_deep.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  for (i = 0; i < b_loop_ub; i++) {
    flap_bound = detail->wings.rear_starboard.quadrature.CL_deep[i];
    detail->wings.rear_starboard.quadrature.CD_deep[i] = P->main_wings.CD0[0] +
      K * muDoubleScalarPower(flap_bound, 2.0);
  }

  alpha0.set_size(1, alpha0.size(1));
  variation = effectiveness * delta;
  b_loop_ub = alpha0.size(1) - 1;
  for (i = 0; i <= iStart; i += 2) {
    r = _mm_loadu_pd(&alpha0[i]);
    _mm_storeu_pd(&alpha0[i], _mm_add_pd(r, _mm_set1_pd(variation)));
  }

  for (i = nHigh; i <= b_loop_ub; i++) {
    alpha0[i] = alpha0[i] + variation;
  }

  i1 = alpha0.size(1);
  GDf.set_size(1, alpha0.size(1));
  for (iStart = 0; iStart < i1; iStart++) {
    GDf[iStart] = muDoubleScalarAbs(alpha0[iStart]);
  }

  if (GDf.size(1) == vl.size(1)) {
    outside.set_size(1, alpha0.size(1));
    for (i = 0; i < i1; i++) {
      outside[i] = ((GDf[i] > P->main_wings.alpha_limit_rad[0]) || (vl[3 * i] <=
        0.0));
    }
  } else {
    binary_expand_op_106(outside, GDf, P, vl);
  }

  nHigh = outside.size(1);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (outside[i]) {
      iStart++;
    }
  }

  r4.set_size(1, iStart);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (outside[i]) {
      r4[iStart] = i;
      iStart++;
    }
  }

  b_loop_ub = r4.size(1);
  GDf.set_size(1, r4.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    GDf[i] = 2.0 * detail->wings.rear_starboard.quadrature.alpha_rad[r4[i]];
  }

  plane_speed = 0.5 * P->main_wings.CD90[0];
  for (iStart = 0; iStart < b_loop_ub; iStart++) {
    GDf[iStart] = muDoubleScalarSin(GDf[iStart]);
  }

  loop_ub_tmp = GDf.size(1) - 1;
  for (i = 0; i <= loop_ub_tmp; i++) {
    detail->wings.rear_starboard.quadrature.CL_deep[r4[i]] = plane_speed * GDf[i];
  }

  alpha0.set_size(1, r4.size(1));
  for (iStart = 0; iStart < b_loop_ub; iStart++) {
    alpha0[iStart] = muDoubleScalarSin
      (detail->wings.rear_starboard.quadrature.alpha_rad[r4[iStart]]);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    flap_bound = alpha0[i];
    detail->wings.rear_starboard.quadrature.CD_deep[r4[i]] = P->main_wings.CD0[0]
      + P->main_wings.CD90[0] * muDoubleScalarPower(flap_bound, 2.0);
  }

  c_loop_ub = detail->wings.rear_starboard.quadrature.CL_near.size(1);
  CLmean.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
  CDmean.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    d = detail->wings.rear_starboard.quadrature.CL_near[i];
    CLmean[i] = P->main_wings.near.lift_scale[0] * d +
      P->main_wings.near.mean_CL_offset[0];
    CDmean[i] = P->main_wings.near.drag_scale[0] * (P->main_wings.CD0[0] + K *
      muDoubleScalarPower(d, 2.0)) + P->main_wings.near.mean_CD_offset[0];
  }

  flap_bound = P->main_wings.near.gain_Lf[0];
  GDf.set_size(1, 1);
  GDf[0] = P->main_wings.near.gain_Df[0];
  if (muDoubleScalarIsNaN(P->main_wings.near.gain_Lf[0])) {
    flap_bound = P->main_wings.near.lift_scale[0] * Ldelta;
  }

  crosses_branch = muDoubleScalarIsNaN(P->main_wings.near.gain_Df[0]);
  if (coder::internal::ifWhileCond((const boolean_T *)&crosses_branch)) {
    plane_speed = P->main_wings.near.drag_scale[0] * 2.0 * K;
    GDf.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
    iStart = (detail->wings.rear_starboard.quadrature.CL_near.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_near[i]);
      _mm_storeu_pd(&GDf[i], _mm_mul_pd(_mm_mul_pd(_mm_set1_pd(plane_speed), r),
        _mm_set1_pd(Ldelta)));
    }

    for (i = iStart; i < c_loop_ub; i++) {
      GDf[i] = plane_speed * detail->wings.rear_starboard.quadrature.CL_near[i] *
        Ldelta;
    }
  }

  plane_speed = muDoubleScalarSin(theta_f + P->main_wings.near.phase_Lf_rad[0]);
  variation = muDoubleScalarSin(theta_f + P->main_wings.near.phase_Df_rad[0]);
  if (local.size(0) == GDf.size(1)) {
    flap_response.set_size(2, local.size(0));
    for (i = 0; i < loop_ub; i++) {
      flap_response[2 * i] = delta_a * (flap_bound * plane_speed);
    }

    loop_ub = GDf.size(1);
    for (i = 0; i < loop_ub; i++) {
      flap_response[2 * i + 1] = delta_a * (GDf[i] * variation);
    }
  } else {
    binary_expand_op_24(flap_response, delta_a, flap_bound, plane_speed, local,
                        GDf, variation);
  }

  loop_ub = local.size(0);
  detail->wings.rear_starboard.quadrature.near_wave_response.set_size(2,
    local.size(0));
  nHigh = local.size(0) << 1;
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.near_wave_response[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.deep_wave_response.set_size(2,
    local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.deep_wave_response[i] = 0.0;
  }

  encounter.set_size(1, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    encounter[i] = 0.0;
  }

  i1 = load_weights.size(0);
  r5.set_size(1, load_weights.size(0));
  for (i = 0; i < i1; i++) {
    r5[i] = (load_weights[i] > 0.0);
  }

  if (r5.size(1) == detail->wings.rear_starboard.quadrature.speed_m_s.size(1)) {
    active.set_size(1, load_weights.size(0));
    for (i = 0; i < i1; i++) {
      active[i] = (r5[i] && (detail->wings.rear_starboard.quadrature.speed_m_s[i]
        > P->main_wings.min_speed_m_s) && P->main_wings.enable[0]);
    }
  } else {
    binary_expand_op_104(active, r5, detail, P);
  }

  if (c_quadratureP_main_wings_integr) {
    c_quadratureP_main_wings_integr = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= active.size(1))) {
      if (active[nHigh - 1]) {
        c_quadratureP_main_wings_integr = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }

    if (c_quadratureP_main_wings_integr) {
      //  将整翼标量增益作为局部系数密度近似，按各点波相位分配；仍需CFD校核空间分布。
      coder::repmat(&a->nu[3], static_cast<real_T>(local.size(0)), b_a);
      offsets.set_size(3, b_a.size(1));
      if (b_a.size(1) != 0) {
        nHigh = 3 * (b_a.size(1) - 1) + 1;
        for (iStart = 1; iStart <= nHigh; iStart += 3) {
          b_i = iStart - 2;
          for (i1 = iStart; i1 <= b_i; i1 += 2) {
            r = _mm_loadu_pd(&b_a[i1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 + 1]);
            r2 = _mm_loadu_pd(&b_a[i1 + 1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1]);
            _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1),
              _mm_mul_pd(r2, r3)));
            r = _mm_loadu_pd(&b_a[i1 + 1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 - 1]);
            r2 = _mm_loadu_pd(&b_a[i1 - 1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 + 1]);
            _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
              (r2, r3)));
            r = _mm_loadu_pd(&b_a[i1 - 1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1]);
            r2 = _mm_loadu_pd(&b_a[i1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 - 1]);
            _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1),
              _mm_mul_pd(r2, r3)));
          }

          for (i1 = iStart; i1 <= iStart; i1++) {
            d = b_a[i1 + 1];
            variation = detail->wings.rear_starboard.quadrature.positions_b[i1 +
              1];
            offsets[i1 - 1] = b_a[i1] * variation - d *
              detail->wings.rear_starboard.quadrature.positions_b[i1];
            plane_speed = b_a[i1 - 1];
            flap_bound = detail->wings.rear_starboard.quadrature.positions_b[i1
              - 1];
            offsets[i1] = d * flap_bound - plane_speed * variation;
            offsets[i1 + 1] = plane_speed *
              detail->wings.rear_starboard.quadrature.positions_b[i1] - b_a[i1] *
              flap_bound;
          }
        }
      }

      if (offsets.size(1) == rdot.size(1)) {
        i1 = rdot.size(1);
        b_a.set_size(3, rdot.size(1));
        for (i = 0; i < i1; i++) {
          r = _mm_loadu_pd(&offsets[3 * i]);
          r1 = _mm_loadu_pd(&rdot[3 * i]);
          _mm_storeu_pd(&b_a[3 * i], _mm_add_pd(_mm_add_pd(_mm_loadu_pd(&a->nu[0]),
            r), r1));
          b_a[3 * i + 2] = (a->nu[2] + offsets[3 * i + 2]) + rdot[3 * i + 2];
        }

        i1 = b_a.size(1);
        rdot.set_size(3, b_a.size(1));
        for (i = 0; i < i1; i++) {
          rdot[3 * i] = b_a[3 * i];
          rdot[3 * i + 1] = b_a[3 * i + 1];
          rdot[3 * i + 2] = b_a[3 * i + 2];
        }

        coder::internal::blas::c_mtimes(a->R, rdot, offsets);
      } else {
        binary_expand_op_22(offsets, a, rdot);
      }

      coder::internal::blas::d_mtimes(b_P, offsets, encounter);
      encounter.set_size(1, encounter.size(1));
      i1 = encounter.size(1) - 1;
      iStart = (encounter.size(1) / 2) << 1;
      b_i = iStart - 2;
      for (i = 0; i <= b_i; i += 2) {
        r = _mm_loadu_pd(&encounter[i]);
        _mm_storeu_pd(&encounter[i], _mm_sub_pd(_mm_set1_pd
          (wave_absolute_omega_rad_s), r));
      }

      for (i = iStart; i <= i1; i++) {
        encounter[i] = wave_absolute_omega_rad_s - encounter[i];
      }

      if (active.size(1) == 1) {
        b_i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
      } else {
        b_i = active.size(1);
      }

      if ((active.size(1) ==
           detail->wings.rear_starboard.quadrature.near_weight.size(1)) && (b_i ==
           outside.size(1))) {
        i1 = active.size(1);
        near_active.set_size(1, active.size(1));
        for (i = 0; i < i1; i++) {
          near_active[i] = (active[i] &&
                            (detail->
                             wings.rear_starboard.quadrature.near_weight[i] >
                             0.0) && (!outside[i]));
        }
      } else {
        binary_expand_op_21(near_active, active, detail, outside);
      }

      c_quadratureP_main_wings_integr = false;
      nHigh = 1;
      exitg1 = false;
      while ((!exitg1) && (nHigh <= near_active.size(1))) {
        if (near_active[nHigh - 1]) {
          c_quadratureP_main_wings_integr = true;
          exitg1 = true;
        } else {
          nHigh++;
        }
      }

      if (c_quadratureP_main_wings_integr) {
        bv[0] = ((!muDoubleScalarIsInf(P->main_wings.near.gain_Lw[0])) &&
                 (!muDoubleScalarIsNaN(P->main_wings.near.gain_Lw[0])));
        bv[1] = ((!muDoubleScalarIsInf(P->main_wings.near.gain_Dw[0])) &&
                 (!muDoubleScalarIsNaN(P->main_wings.near.gain_Dw[0])));
        if (!coder::all(bv)) {
          b_error(c_emlrt_marshallOut(cv2), b_emlrt_marshallOut(cv1), b_emlrtMCI);
        }

        b_i = near_active.size(1);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            iStart++;
          }
        }

        r7.set_size(iStart);
        iStart = 0;
        nHigh = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            r7[iStart] = i;
            nHigh = iStart + 1;
            iStart++;
          }
        }

        alpha0.set_size(1, nHigh);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            alpha0[iStart] =
              detail->wings.rear_starboard.quadrature.wave_phase_rad[i] +
              P->main_wings.near.phase_Lw_rad[0];
            iStart++;
          }
        }

        i1 = alpha0.size(1);
        for (iStart = 0; iStart < i1; iStart++) {
          alpha0[iStart] = muDoubleScalarSin(alpha0[iStart]);
        }

        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            iStart++;
          }
        }

        GDf.set_size(1, iStart);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            GDf[iStart] = detail->
              wings.rear_starboard.quadrature.wave_phase_rad[i] +
              P->main_wings.near.phase_Dw_rad[0];
            iStart++;
          }
        }

        nHigh = GDf.size(1);
        for (iStart = 0; iStart < nHigh; iStart++) {
          GDf[iStart] = muDoubleScalarSin(GDf[iStart]);
        }

        plane_speed = wave_height_m / P->geom.front.wing.chord;
        for (i = 0; i < i1; i++) {
          detail->wings.rear_starboard.quadrature.near_wave_response[2 * r7[i]] =
            plane_speed * (P->main_wings.near.gain_Lw[0] * alpha0[i]);
        }

        for (i = 0; i < nHigh; i++) {
          detail->wings.rear_starboard.quadrature.near_wave_response[2 * r7[i] +
            1] = plane_speed * (P->main_wings.near.gain_Dw[0] * GDf[i]);
        }
      }

      nHigh = active.size(1);
      iStart = 0;
      for (i = 0; i < nHigh; i++) {
        if (active[i]) {
          iStart++;
        }
      }

      r6.set_size(1, iStart);
      iStart = 0;
      for (i = 0; i < nHigh; i++) {
        if (active[i]) {
          r6[iStart] = i;
          iStart++;
        }
      }

      variation = slope * wave_amplitude_m * wave_absolute_omega_rad_s;
      plane_speed = -coder::b_norm(b_P);
      i1 = r6.size(1);
      b_vl.set_size(1, r6.size(1));
      for (i = 0; i < i1; i++) {
        flap_bound = detail->wings.rear_starboard.quadrature.depth_m[r6[i]];
        b_vl[i] = plane_speed * muDoubleScalarMax(flap_bound, 0.0);
      }

      alpha0.set_size(1, r6.size(1));
      for (iStart = 0; iStart < i1; iStart++) {
        b_vl[iStart] = muDoubleScalarExp(b_vl[iStart]);
        alpha0[iStart] = muDoubleScalarCos
          (detail->wings.rear_starboard.quadrature.wave_phase_rad[r6[iStart]]);
      }

      if (r6.size(1) == alpha0.size(1)) {
        GDf.set_size(1, r6.size(1));
        for (i = 0; i < i1; i++) {
          GDf[i] = variation / detail->
            wings.rear_starboard.quadrature.speed_m_s[r6[i]] * b_vl[i] *
            alpha0[i];
        }
      } else {
        binary_expand_op_20(GDf, variation, detail, r6, b_vl, alpha0);
      }

      plane_speed = 2.0 * K;
      i1 = r6.size(1);
      r7.set_size(r6.size(1));
      for (i = 0; i < i1; i++) {
        r7[i] = r6[i];
      }

      if (r6.size(1) == GDf.size(1)) {
        nHigh = GDf.size(1);
        for (i = 0; i < nHigh; i++) {
          detail->wings.rear_starboard.quadrature.deep_wave_response[2 * r7[i]] =
            GDf[i];
        }

        for (i = 0; i < i1; i++) {
          detail->wings.rear_starboard.quadrature.deep_wave_response[2 * r7[i] +
            1] = plane_speed * detail->
            wings.rear_starboard.quadrature.CL_near[r6[i]] * GDf[i];
        }
      } else {
        binary_expand_op_19(detail, r7, GDf, plane_speed, r6);
      }
    }
  }

  if (CLmean.size(1) == 1) {
    b_i = flap_response.size(1);
  } else {
    b_i = CLmean.size(1);
  }

  if ((CLmean.size(1) == flap_response.size(1)) && (b_i ==
       detail->wings.rear_starboard.quadrature.near_wave_response.size(1))) {
    detail->wings.rear_starboard.quadrature.CL_near.set_size(1,
      detail->wings.rear_starboard.quadrature.CL_near.size(1));
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CL_near[i] = (CLmean[i] +
        flap_response[2 * i]) +
        detail->wings.rear_starboard.quadrature.near_wave_response[2 * i];
    }
  } else {
    binary_expand_op_18(detail, CLmean, flap_response);
  }

  if (CDmean.size(1) == 1) {
    b_i = flap_response.size(1);
  } else {
    b_i = CDmean.size(1);
  }

  if ((CDmean.size(1) == flap_response.size(1)) && (b_i ==
       detail->wings.rear_starboard.quadrature.near_wave_response.size(1))) {
    detail->wings.rear_starboard.quadrature.CD_near.set_size(1, c_loop_ub);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CD_near[i] = (CDmean[i] +
        flap_response[2 * i + 1]) +
        detail->wings.rear_starboard.quadrature.near_wave_response[2 * i + 1];
    }
  } else {
    binary_expand_op_17(detail, CDmean, flap_response);
  }

  if (detail->wings.rear_starboard.quadrature.CL_deep.size(1) ==
      detail->wings.rear_starboard.quadrature.deep_wave_response.size(1)) {
    detail->wings.rear_starboard.quadrature.CL_deep.set_size(1,
      detail->wings.rear_starboard.quadrature.CL_deep.size(1));
    c_loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CL_deep[i] =
        detail->wings.rear_starboard.quadrature.CL_deep[i] +
        detail->wings.rear_starboard.quadrature.deep_wave_response[2 * i];
    }
  } else {
    binary_expand_op_16(detail);
  }

  if (detail->wings.rear_starboard.quadrature.CD_deep.size(1) ==
      detail->wings.rear_starboard.quadrature.deep_wave_response.size(1)) {
    detail->wings.rear_starboard.quadrature.CD_deep.set_size(1,
      detail->wings.rear_starboard.quadrature.CD_deep.size(1));
    c_loop_ub = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CD_deep[i] =
        detail->wings.rear_starboard.quadrature.CD_deep[i] +
        detail->wings.rear_starboard.quadrature.deep_wave_response[2 * i + 1];
    }
  } else {
    binary_expand_op_15(detail);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r4[i];
    detail->wings.rear_starboard.quadrature.CL_near[i1] =
      detail->wings.rear_starboard.quadrature.CL_deep[i1];
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r4[i];
    detail->wings.rear_starboard.quadrature.CD_near[i1] =
      detail->wings.rear_starboard.quadrature.CD_deep[i1];
  }

  c_loop_ub = detail->wings.rear_starboard.quadrature.speed_m_s.size(1);
  Uref.set_size(1, detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    Uref[i] = detail->wings.rear_starboard.quadrature.speed_m_s[i];
  }

  b1 = !muDoubleScalarIsNaN(P->main_wings.reference_speed_m_s);
  if (b1) {
    Uref.set_size(1, local.size(0));
    for (i = 0; i < loop_ub; i++) {
      Uref[i] = P->main_wings.reference_speed_m_s;
    }
  }

  a_tmp = 0.5 * P->env.rho;
  loop_ub = Uref.size(1);
  qnear.set_size(1, Uref.size(1));
  for (i = 0; i < loop_ub; i++) {
    flap_bound = Uref[i];
    qnear[i] = a_tmp * muDoubleScalarPower(flap_bound, 2.0);
  }

  qdeep.set_size(1, detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    flap_bound = detail->wings.rear_starboard.quadrature.speed_m_s[i];
    qdeep[i] = a_tmp * muDoubleScalarPower(flap_bound, 2.0);
  }

  variation = P->main_wings.CM0[0] + P->main_wings.CM_delta_per_rad[0] * delta;
  near_force.set_size(3, local.size(0));
  nHigh = 3 * local.size(0);
  deep_force.set_size(3, local.size(0));
  for (i = 0; i < nHigh; i++) {
    near_force[i] = 0.0;
    deep_force[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.forces_b.set_size(3, local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.forces_b[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.intrinsic_moments_b.set_size(3,
    local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b[i] = 0.0;
  }

  c_quadratureP_main_wings_integr = false;
  nHigh = 1;
  exitg1 = false;
  while ((!exitg1) && (nHigh <= active.size(1))) {
    if (active[nHigh - 1]) {
      c_quadratureP_main_wings_integr = true;
      exitg1 = true;
    } else {
      nHigh++;
    }
  }

  if (c_quadratureP_main_wings_integr) {
    b_i = active.size(1);
    iStart = 0;
    for (i = 0; i < b_i; i++) {
      if (active[i]) {
        iStart++;
      }
    }

    r8.set_size(1, iStart);
    iStart = 0;
    for (i = 0; i < b_i; i++) {
      if (active[i]) {
        r8[iStart] = i;
        iStart++;
      }
    }

    if (active.size(1) == 0) {
      nHigh = 0;
    } else {
      nHigh = active[0];
      for (iStart = 2; iStart <= b_i; iStart++) {
        nHigh += active[iStart - 1];
      }
    }

    loop_ub = r8.size(1);
    alpha0.set_size(1, r8.size(1));
    GDf.set_size(1, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r8[i];
      alpha0[i] = vl[3 * i1];
      GDf[i] = vl[3 * i1 + 2];
    }

    r = _mm_loadu_pd(&rotations[0].f1[0]);
    r1 = _mm_set1_pd(-1.0);
    _mm_storeu_pd(&dv[0], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[0].f1[2]);
    _mm_storeu_pd(&dv[2], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[0].f1[4]);
    _mm_storeu_pd(&dv[4], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[0].f1[6]);
    _mm_storeu_pd(&dv[6], _mm_mul_pd(r, r1));
    dv[8] = -rotations[0].f1[8];
    points_n_tmp.set_size(3, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(dv, points_n_tmp, offsets);
    alpha0.set_size(1, r8.size(1));
    GDf.set_size(1, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r8[i];
      alpha0[i] = vl[3 * i1 + 2];
      GDf[i] = -vl[3 * i1];
    }

    points_n_tmp.set_size(3, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(rotations[0].f1, points_n_tmp, b_a);
    alpha0.set_size(1, r8.size(1));
    GDf.set_size(1, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r8[i];
      alpha0[i] = vl[3 * i1];
      GDf[i] = vl[3 * i1 + 2];
    }

    points_n_tmp.set_size(3, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(rotations[0].f1, points_n_tmp, rdot);
    coder::internal::blas::d_mtimes(a->normal, rdot, GDf);
    if (rdot.size(1) == GDf.size(1)) {
      c_loop_ub = GDf.size(1);
      rdot.set_size(3, GDf.size(1));
      for (i = 0; i < c_loop_ub; i++) {
        r = _mm_loadu_pd(&rdot[3 * i]);
        _mm_storeu_pd(&rdot[3 * i], _mm_sub_pd(r, _mm_add_pd(_mm_set1_pd(0.0),
          _mm_mul_pd(_mm_loadu_pd(&a->normal[0]), _mm_set1_pd(GDf[i])))));
        rdot[3 * i + 2] = rdot[3 * i + 2] - a->normal[2] * GDf[i];
      }
    } else {
      binary_expand_op_14(rdot, a, GDf);
    }

    coder::vecnorm(rdot, b_vl);
    if (rdot.size(1) == b_vl.size(1)) {
      c_loop_ub = rdot.size(1);
      points_n_tmp.set_size(3, rdot.size(1));
      for (i = 0; i < c_loop_ub; i++) {
        r = _mm_loadu_pd(&rdot[3 * i]);
        flap_bound = b_vl[i];
        d = muDoubleScalarMax(flap_bound, 2.2204460492503131E-16);
        _mm_storeu_pd(&points_n_tmp[3 * i], _mm_div_pd(r, _mm_set1_pd(d)));
        points_n_tmp[3 * i + 2] = rdot[3 * i + 2] / d;
      }

      rdot.set_size(3, points_n_tmp.size(1));
      nHigh = 3 * points_n_tmp.size(1);
      for (i = 0; i < nHigh; i++) {
        rdot[i] = points_n_tmp[i];
      }
    } else {
      binary_expand_op_13(rdot, b_vl);
    }

    r7.set_size(r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      r7[i] = r8[i];
    }

    if (rdot.size(1) == 1) {
      i = r8.size(1);
    } else {
      i = rdot.size(1);
    }

    if (r8.size(1) == 1) {
      b_i = i;
    } else {
      b_i = r8.size(1);
    }

    if ((rdot.size(1) == r8.size(1)) && (r8.size(1) == i) && (r8.size(1) == b_i))
    {
      _mm_storeu_pd(&b_P[0], _mm_mul_pd(_mm_loadu_pd(&a->normal[0]), r1));
      b_P[2] = -a->normal[2];
      for (i = 0; i < loop_ub; i++) {
        i1 = r8[i];
        r = _mm_loadu_pd(&b_P[0]);
        r1 = _mm_loadu_pd(&rdot[3 * i]);
        d = P->geom.front.wing.area_each * qnear[i1];
        _mm_storeu_pd(&near_force[3 * r7[i]], _mm_mul_pd(_mm_set1_pd(d),
          _mm_sub_pd(_mm_mul_pd(r, _mm_set1_pd
          (detail->wings.rear_starboard.quadrature.CL_near[i1])), _mm_mul_pd(r1,
          _mm_set1_pd(detail->wings.rear_starboard.quadrature.CD_near[i1])))));
        near_force[3 * r7[i] + 2] = d * (b_P[2] *
          detail->wings.rear_starboard.quadrature.CL_near[i1] -
          detail->wings.rear_starboard.quadrature.CD_near[i1] * rdot[3 * i + 2]);
      }
    } else {
      binary_expand_op_66(near_force, r7, P, qnear, r8, a, detail, rdot);
    }

    if (b_a.size(1) == 1) {
      i = r8.size(1);
    } else {
      i = b_a.size(1);
    }

    if (offsets.size(1) == 1) {
      i1 = r8.size(1);
    } else {
      i1 = offsets.size(1);
    }

    if (i == 1) {
      nHigh = r8.size(1);
    } else {
      nHigh = i;
    }

    if (i1 == 1) {
      iStart = r8.size(1);
    } else {
      iStart = i1;
    }

    if (nHigh == 1) {
      b_i = iStart;
    } else {
      b_i = nHigh;
    }

    if ((b_a.size(1) == r8.size(1)) && (i == r8.size(1)) && (offsets.size(1) ==
         r8.size(1)) && (i1 == r8.size(1)) && (nHigh == iStart) && (r8.size(1) ==
         b_i)) {
      loop_ub = r7.size(0);
      for (i = 0; i < loop_ub; i++) {
        i1 = r8[i];
        r = _mm_loadu_pd(&b_a[3 * i]);
        r1 = _mm_loadu_pd(&offsets[3 * i]);
        r2 = _mm_set1_pd(detail->wings.rear_starboard.quadrature.speed_m_s[i1]);
        d = P->geom.front.wing.area_each * qdeep[i1];
        _mm_storeu_pd(&deep_force[3 * r7[i]], _mm_mul_pd(_mm_set1_pd(d),
          _mm_add_pd(_mm_mul_pd(_mm_div_pd(r, r2), _mm_set1_pd
          (detail->wings.rear_starboard.quadrature.CL_deep[i1])), _mm_mul_pd
                     (_mm_div_pd(r1, r2), _mm_set1_pd
                      (detail->wings.rear_starboard.quadrature.CD_deep[i1])))));
        deep_force[3 * r7[i] + 2] = d * (b_a[3 * i + 2] /
          detail->wings.rear_starboard.quadrature.speed_m_s[i1] *
          detail->wings.rear_starboard.quadrature.CL_deep[i1] + offsets[3 * i +
          2] / detail->wings.rear_starboard.quadrature.speed_m_s[i1] *
          detail->wings.rear_starboard.quadrature.CD_deep[i1]);
      }
    } else {
      binary_expand_op_65(deep_force, r7, P, qdeep, r8, b_a, detail, offsets);
    }

    r11.set_size(r4.size(1));
    points_n_tmp.set_size(3, r4.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      r11[i] = r4[i];
      points_n_tmp[3 * i] = deep_force[3 * r4[i]];
      points_n_tmp[3 * i + 1] = deep_force[3 * r4[i] + 1];
      points_n_tmp[3 * i + 2] = deep_force[3 * r4[i] + 2];
    }

    for (i = 0; i < b_loop_ub; i++) {
      near_force[3 * r11[i]] = points_n_tmp[3 * i];
      near_force[3 * r11[i] + 1] = points_n_tmp[3 * i + 1];
      near_force[3 * r11[i] + 2] = points_n_tmp[3 * i + 2];
    }

    loop_ub = r8.size(1);
    points_n_tmp.set_size(3, r8.size(1));
    offsets.set_size(3, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r8[i];
      r = _mm_loadu_pd(&near_force[3 * i1]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(_mm_set1_pd
        (detail->wings.rear_starboard.quadrature.near_weight[i1]), r));
      r = _mm_loadu_pd(&deep_force[3 * i1]);
      _mm_storeu_pd(&offsets[3 * i], _mm_mul_pd(_mm_set1_pd
        (detail->wings.rear_starboard.quadrature.deep_weight[i1]), r));
      points_n_tmp[3 * i + 2] =
        detail->wings.rear_starboard.quadrature.near_weight[i1] * near_force[3 *
        i1 + 2];
      offsets[3 * i + 2] = detail->
        wings.rear_starboard.quadrature.deep_weight[i1] * deep_force[3 * i1 + 2];
    }

    if (r8.size(1) == points_n_tmp.size(1)) {
      loop_ub = r7.size(0);
      for (i = 0; i < loop_ub; i++) {
        r = _mm_loadu_pd(&points_n_tmp[3 * i]);
        r1 = _mm_loadu_pd(&offsets[3 * i]);
        d = load_weights[r8[i]];
        _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 * r7[i]],
                      _mm_mul_pd(_mm_set1_pd(d), _mm_add_pd(r, r1)));
        detail->wings.rear_starboard.quadrature.forces_b[3 * r7[i] + 2] = d *
          (points_n_tmp[3 * i + 2] + offsets[3 * i + 2]);
      }
    } else {
      binary_expand_op_10(detail, r7, load_weights, r8, points_n_tmp, offsets);
    }

    loop_ub = r8.size(1);
    b_vl.set_size(1, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r8[i];
      b_vl[i] = load_weights[i1] *
        (detail->wings.rear_starboard.quadrature.near_weight[i1] * qnear[i1] +
         detail->wings.rear_starboard.quadrature.deep_weight[i1] * qdeep[i1]) *
        P->geom.front.wing.area_each * P->geom.front.wing.chord * variation;
    }

    points_n_tmp.set_size(3, r8.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&rotations[0].f1[3]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd(b_vl[i])));
      points_n_tmp[3 * i + 2] = rotations[0].f1[5] * b_vl[i];
    }

    loop_ub = r7.size(0);
    for (i = 0; i < loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i]] =
        points_n_tmp[3 * i];
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i] + 1]
        = points_n_tmp[3 * i + 1];
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i] + 2]
        = points_n_tmp[3 * i + 2];
    }
  }

  if (P->main_wings.enable[0]) {
    i1 = vl.size(1);
    GDf.set_size(1, vl.size(1));
    for (iStart = 0; iStart < i1; iStart++) {
      GDf[iStart] = muDoubleScalarAbs(vl[3 * iStart + 1]);
    }

    if (load_weights.size(0) == 1) {
      i = vl.size(1);
    } else {
      i = load_weights.size(0);
    }

    if (i == 1) {
      b_i = GDf.size(1);
    } else {
      b_i = i;
    }

    if ((load_weights.size(0) == vl.size(1)) && (i == GDf.size(1)) &&
        (detail->wings.rear_starboard.quadrature.forces_b.size(1) == b_i)) {
      loop_ub = load_weights.size(0);
      b_vl.set_size(1, load_weights.size(0));
      for (i = 0; i < loop_ub; i++) {
        b_vl[i] = load_weights[i] * 0.5 * P->env.rho *
          P->main_wings.span_drag_coefficient[0] * P->geom.front.wing.chord *
          P->geom.front.wing.thickness * vl[3 * i + 1] * GDf[i];
      }

      detail->wings.rear_starboard.quadrature.forces_b.set_size(3,
        load_weights.size(0));
      for (i = 0; i < loop_ub; i++) {
        r = _mm_loadu_pd(&rotations[0].f1[3]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 *
                          i]);
        _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 * i],
                      _mm_sub_pd(r1, _mm_add_pd(_mm_set1_pd(0.0), _mm_mul_pd(r,
          _mm_set1_pd(b_vl[i])))));
        detail->wings.rear_starboard.quadrature.forces_b[3 * i + 2] =
          detail->wings.rear_starboard.quadrature.forces_b[3 * i + 2] -
          rotations[0].f1[5] * b_vl[i];
      }
    } else {
      binary_expand_op_90(detail, rotations, load_weights, P, vl, GDf);
    }
  }

  coder::sum(detail->wings.rear_starboard.quadrature.forces_b,
             detail->wings.rear_starboard.force_b);
  coder::sum(detail->wings.rear_starboard.quadrature.intrinsic_moments_b,
             detail->wings.rear_starboard.intrinsic_moment_b);
  offsets.set_size(3, detail->wings.rear_starboard.quadrature.positions_b.size(1));
  if (detail->wings.rear_starboard.quadrature.positions_b.size(1) != 0) {
    nHigh = 3 * (detail->wings.rear_starboard.quadrature.positions_b.size(1) - 1)
      + 1;
    for (iStart = 1; iStart <= nHigh; iStart += 3) {
      b_i = iStart - 2;
      for (i1 = iStart; i1 <= b_i; i1 += 2) {
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 +
                          1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1]);
        _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1
                         + 1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 -
                          1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 +
                          1]);
        _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2,
          r3)));
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1
                         - 1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 -
                          1]);
        _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
      }

      for (i1 = iStart; i1 <= iStart; i1++) {
        d = detail->wings.rear_starboard.quadrature.positions_b[i1 + 1];
        variation = detail->wings.rear_starboard.quadrature.forces_b[i1 + 1];
        offsets[i1 - 1] = detail->wings.rear_starboard.quadrature.positions_b[i1]
          * variation - d * detail->wings.rear_starboard.quadrature.forces_b[i1];
        plane_speed = detail->wings.rear_starboard.quadrature.positions_b[i1 - 1];
        flap_bound = detail->wings.rear_starboard.quadrature.forces_b[i1 - 1];
        offsets[i1] = d * flap_bound - plane_speed * variation;
        offsets[i1 + 1] = plane_speed *
          detail->wings.rear_starboard.quadrature.forces_b[i1] -
          detail->wings.rear_starboard.quadrature.positions_b[i1] * flap_bound;
      }
    }
  }

  coder::sum(offsets, detail->wings.rear_starboard.force_moment_b);
  detail->wings.rear_starboard.distributed_moment_b[0] =
    detail->wings.rear_starboard.force_moment_b[0] -
    (detail->wings.rear_starboard.position_b[1] *
     detail->wings.rear_starboard.force_b[2] -
     detail->wings.rear_starboard.force_b[1] *
     detail->wings.rear_starboard.position_b[2]);
  detail->wings.rear_starboard.distributed_moment_b[1] =
    detail->wings.rear_starboard.force_moment_b[1] -
    (detail->wings.rear_starboard.force_b[0] *
     detail->wings.rear_starboard.position_b[2] -
     detail->wings.rear_starboard.position_b[0] *
     detail->wings.rear_starboard.force_b[2]);
  detail->wings.rear_starboard.distributed_moment_b[2] =
    detail->wings.rear_starboard.force_moment_b[2] -
    (detail->wings.rear_starboard.position_b[0] *
     detail->wings.rear_starboard.force_b[1] -
     detail->wings.rear_starboard.force_b[0] *
     detail->wings.rear_starboard.position_b[1]);
  r = _mm_loadu_pd(&detail->wings.rear_starboard.force_b[0]);
  _mm_storeu_pd(&detail->wings.rear_starboard.wrench_b[0], r);
  r = _mm_loadu_pd(&detail->wings.rear_starboard.force_moment_b[0]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.intrinsic_moment_b[0]);
  _mm_storeu_pd(&detail->wings.rear_starboard.wrench_b[3], _mm_add_pd(r, r1));
  detail->wings.rear_starboard.wrench_b[2] =
    detail->wings.rear_starboard.force_b[2];
  detail->wings.rear_starboard.wrench_b[5] =
    detail->wings.rear_starboard.force_moment_b[2] +
    detail->wings.rear_starboard.intrinsic_moment_b[2];
  for (i = 0; i < 6; i++) {
    tau[i] = detail->wings.rear_starboard.wrench_b[i];
  }

  //  中间RK4级仍逐面元算力，仅不构建未请求的诊断数组。
  //  显示诊断沿用同一面元载荷权重和近/深水分支，不用合力模长冒充升阻力。
  qnear.set_size(1, qnear.size(1));
  loop_ub = qnear.size(1) - 1;
  iStart = (qnear.size(1) / 2) << 1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&qnear[i]);
    _mm_storeu_pd(&qnear[i], _mm_mul_pd(_mm_set1_pd(P->geom.front.wing.area_each),
      r));
  }

  for (i = iStart; i <= loop_ub; i++) {
    qnear[i] = P->geom.front.wing.area_each * qnear[i];
  }

  if (qnear.size(1) == detail->wings.rear_starboard.quadrature.CL_near.size(1))
  {
    loop_ub = qnear.size(1);
    alpha0.set_size(1, qnear.size(1));
    iStart = (qnear.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&qnear[i]);
      r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_near[i]);
      _mm_storeu_pd(&alpha0[i], _mm_mul_pd(r, r1));
    }

    for (i = iStart; i < loop_ub; i++) {
      alpha0[i] = qnear[i] * detail->wings.rear_starboard.quadrature.CL_near[i];
    }
  } else {
    binary_expand_op_8(alpha0, qnear, detail);
  }

  if (qnear.size(1) == detail->wings.rear_starboard.quadrature.CD_near.size(1))
  {
    loop_ub = qnear.size(1) - 1;
    qnear.set_size(1, qnear.size(1));
    iStart = (qnear.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&qnear[i]);
      r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CD_near[i]);
      _mm_storeu_pd(&qnear[i], _mm_mul_pd(r, r1));
    }

    for (i = iStart; i <= loop_ub; i++) {
      qnear[i] = qnear[i] * detail->wings.rear_starboard.quadrature.CD_near[i];
    }
  } else {
    binary_expand_op_7(qnear, detail);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r4[i];
    alpha0[i1] = P->geom.front.wing.area_each * qdeep[i1] *
      detail->wings.rear_starboard.quadrature.CL_deep[i1];
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r4[i];
    qnear[i1] = P->geom.front.wing.area_each * qdeep[i1] *
      detail->wings.rear_starboard.quadrature.CD_deep[i1];
  }

  if (detail->wings.rear_starboard.quadrature.deep_weight.size(1) == qdeep.size
      (1)) {
    loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1) - 1;
    qdeep.set_size(1, detail->wings.rear_starboard.quadrature.deep_weight.size(1));
    iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
      1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
      r1 = _mm_loadu_pd(&qdeep[i]);
      _mm_storeu_pd(&qdeep[i], _mm_mul_pd(_mm_mul_pd(r, _mm_set1_pd
        (P->geom.front.wing.area_each)), r1));
    }

    for (i = iStart; i <= loop_ub; i++) {
      qdeep[i] = detail->wings.rear_starboard.quadrature.deep_weight[i] *
        P->geom.front.wing.area_each * qdeep[i];
    }
  } else {
    binary_expand_op_60(qdeep, detail, P);
  }

  if (detail->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
    i = alpha0.size(1);
  } else {
    i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  }

  if (qdeep.size(1) == 1) {
    i1 = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  } else {
    i1 = qdeep.size(1);
  }

  if (i == 1) {
    nHigh = i1;
  } else {
    nHigh = i;
  }

  if ((detail->wings.rear_starboard.quadrature.near_weight.size(1) ==
       alpha0.size(1)) && (qdeep.size(1) ==
       detail->wings.rear_starboard.quadrature.CL_deep.size(1)) && (i == i1) &&
      (load_weights.size(0) == nHigh)) {
    loop_ub = load_weights.size(0);
    alpha0.set_size(1, load_weights.size(0));
    iStart = (load_weights.size(0) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i]);
      r1 = _mm_loadu_pd(&alpha0[i]);
      r2 = _mm_loadu_pd(&qdeep[i]);
      r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_deep[i]);
      r9 = _mm_loadu_pd(&load_weights[i]);
      _mm_storeu_pd(&alpha0[i], _mm_mul_pd(r9, _mm_add_pd(_mm_mul_pd(r, r1),
        _mm_mul_pd(r2, r3))));
    }

    for (i = iStart; i < loop_ub; i++) {
      alpha0[i] = load_weights[i] *
        (detail->wings.rear_starboard.quadrature.near_weight[i] * alpha0[i] +
         qdeep[i] * detail->wings.rear_starboard.quadrature.CL_deep[i]);
    }
  } else {
    binary_expand_op_5(alpha0, load_weights, detail, qdeep);
  }

  if (detail->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
    i = qnear.size(1);
  } else {
    i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  }

  if (qdeep.size(1) == 1) {
    i1 = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
  } else {
    i1 = qdeep.size(1);
  }

  if (i == 1) {
    b_i = i1;
  } else {
    b_i = i;
  }

  if ((detail->wings.rear_starboard.quadrature.near_weight.size(1) == qnear.size
       (1)) && (qdeep.size(1) ==
                detail->wings.rear_starboard.quadrature.CD_deep.size(1)) && (i ==
       i1) && (load_weights.size(0) == b_i)) {
    loop_ub = load_weights.size(0);
    qnear.set_size(1, load_weights.size(0));
    iStart = (load_weights.size(0) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i]);
      r1 = _mm_loadu_pd(&qnear[i]);
      r2 = _mm_loadu_pd(&qdeep[i]);
      r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CD_deep[i]);
      r9 = _mm_loadu_pd(&load_weights[i]);
      _mm_storeu_pd(&qnear[i], _mm_mul_pd(r9, _mm_add_pd(_mm_mul_pd(r, r1),
        _mm_mul_pd(r2, r3))));
    }

    for (i = iStart; i < loop_ub; i++) {
      qnear[i] = load_weights[i] *
        (detail->wings.rear_starboard.quadrature.near_weight[i] * qnear[i] +
         qdeep[i] * detail->wings.rear_starboard.quadrature.CD_deep[i]);
    }
  } else {
    binary_expand_op_4(qnear, load_weights, detail, qdeep);
  }

  nHigh = active.size(1);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (!active[i]) {
      iStart++;
    }
  }

  r10.set_size(1, iStart);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (!active[i]) {
      r10[iStart] = i;
      iStart++;
    }
  }

  loop_ub_tmp = r10.size(1) - 1;
  for (i = 0; i <= loop_ub_tmp; i++) {
    alpha0[r10[i]] = 0.0;
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    qnear[r10[i]] = 0.0;
  }

  if ((detail->wings.rear_starboard.wet_geometry.wet_fraction > 0.0) &&
      (detail->wings.rear_starboard.wet_geometry.wet_fraction < 1.0)) {
    c_quadratureP_main_wings_integr = true;
  } else {
    c_quadratureP_main_wings_integr = false;
  }

  loop_ub = load_weights.size(0);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  variation = average(detail->wings.rear_starboard.quadrature.near_weight, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  plane_speed = average(detail->wings.rear_starboard.quadrature.deep_weight,
                        b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  flap_bound = average(detail->wings.rear_starboard.quadrature.speed_m_s, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  Ldelta = average(detail->wings.rear_starboard.quadrature.alpha_rad, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  theta_f = average(CLmean, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  K = average(CDmean, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(flap_response, b_vl, detail->wings.rear_starboard.near_flap_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(detail->wings.rear_starboard.quadrature.near_wave_response, b_vl,
          detail->wings.rear_starboard.near_wave_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(detail->wings.rear_starboard.quadrature.deep_wave_response, b_vl,
          detail->wings.rear_starboard.deep_wave_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_height_m = average(detail->wings.rear_starboard.quadrature.CL_near, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_amplitude_m = average(detail->wings.rear_starboard.quadrature.CD_near,
    b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_absolute_omega_rad_s = average
    (detail->wings.rear_starboard.quadrature.CL_deep, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  info_CD_deep = average(detail->wings.rear_starboard.quadrature.CD_deep, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  info_encounter_omega_rad_s = average(encounter, b_vl);
  if (load_weights.size(0) == near_force.size(1)) {
    loop_ub = near_force.size(1);
    points_n_tmp.set_size(3, near_force.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&near_force[3 * i]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd
        (load_weights[i])));
      points_n_tmp[3 * i + 2] = near_force[3 * i + 2] * load_weights[i];
    }

    coder::sum(points_n_tmp, detail->wings.rear_starboard.near_force_b);
  } else {
    binary_expand_op_3(detail, near_force, load_weights);
  }

  if (load_weights.size(0) == deep_force.size(1)) {
    loop_ub = deep_force.size(1);
    points_n_tmp.set_size(3, deep_force.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&deep_force[3 * i]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd
        (load_weights[i])));
      points_n_tmp[3 * i + 2] = deep_force[3 * i + 2] * load_weights[i];
    }

    coder::sum(points_n_tmp, detail->wings.rear_starboard.deep_force_b);
  } else {
    binary_expand_op_2(detail, deep_force, load_weights);
  }

  if (outside.size(1) == r5.size(1)) {
    loop_ub = outside.size(1);
    b_outside.set_size(1, outside.size(1));
    for (i = 0; i < loop_ub; i++) {
      b_outside[i] = (outside[i] && r5[i]);
    }

    crosses_branch = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= b_outside.size(1))) {
      if (b_outside[nHigh - 1]) {
        crosses_branch = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
  } else {
    crosses_branch = binary_expand_op_1(outside, r5);
  }

  if (detail->wings.rear_starboard.quadrature.h_over_c.size(1) == r5.size(1)) {
    loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
    b_outside.set_size(1, detail->wings.rear_starboard.quadrature.h_over_c.size
                       (1));
    for (i = 0; i < loop_ub; i++) {
      d = detail->wings.rear_starboard.quadrature.h_over_c[i];
      b_outside[i] = (((d < P->main_wings.report_hc_range[0]) || (d >
        P->main_wings.report_hc_range[1])) && r5[i]);
    }

    info_outside_report_depth = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= b_outside.size(1))) {
      if (b_outside[nHigh - 1]) {
        info_outside_report_depth = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
  } else {
    info_outside_report_depth = binary_expand_op(detail, P, r5);
  }

  loop_ub = load_weights.size(0);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  nHigh = 0;
  i = r5.size(1);
  for (iStart = 0; iStart < i; iStart++) {
    if (r5[iStart]) {
      nHigh++;
    }
  }

  b_loop_ub = area_weights.size(0);
  detail->wings.rear_starboard.quadrature.area_weights.set_size(1,
    area_weights.size(0));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.area_weights[i] = area_weights[i];
  }

  detail->wings.rear_starboard.quadrature.load_weights.set_size(1,
    load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.load_weights[i] = load_weights[i];
  }

  for (i = 0; i < 6; i++) {
    detail->wings.front_port.wrench_b[i] = detail->
      wings.rear_starboard.wrench_b[i];
  }

  detail->wings.front_port.lift_N = coder::sum(alpha0);
  detail->wings.front_port.drag_N = coder::sum(qnear);
  detail->wings.front_port.force_b[0] = detail->wings.rear_starboard.force_b[0];
  detail->wings.front_port.intrinsic_moment_b[0] =
    detail->wings.rear_starboard.intrinsic_moment_b[0];
  detail->wings.front_port.position_b[0] =
    detail->wings.rear_starboard.position_b[0];
  detail->wings.front_port.force_moment_b[0] =
    detail->wings.rear_starboard.force_moment_b[0];
  detail->wings.front_port.distributed_moment_b[0] =
    detail->wings.rear_starboard.distributed_moment_b[0];
  detail->wings.front_port.force_b[1] = detail->wings.rear_starboard.force_b[1];
  detail->wings.front_port.intrinsic_moment_b[1] =
    detail->wings.rear_starboard.intrinsic_moment_b[1];
  detail->wings.front_port.position_b[1] =
    detail->wings.rear_starboard.position_b[1];
  detail->wings.front_port.force_moment_b[1] =
    detail->wings.rear_starboard.force_moment_b[1];
  detail->wings.front_port.distributed_moment_b[1] =
    detail->wings.rear_starboard.distributed_moment_b[1];
  detail->wings.front_port.force_b[2] = detail->wings.rear_starboard.force_b[2];
  detail->wings.front_port.intrinsic_moment_b[2] =
    detail->wings.rear_starboard.intrinsic_moment_b[2];
  detail->wings.front_port.position_b[2] =
    detail->wings.rear_starboard.position_b[2];
  detail->wings.front_port.force_moment_b[2] =
    detail->wings.rear_starboard.force_moment_b[2];
  detail->wings.front_port.distributed_moment_b[2] =
    detail->wings.rear_starboard.distributed_moment_b[2];
  detail->wings.front_port.depth_m = reference_depth;
  detail->wings.front_port.h_over_c = reference_depth / P->geom.front.wing.chord;
  detail->wings.front_port.wet_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.front_port.wet_area_m2 = P->geom.front.wing.area_each *
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.front_port.wet_load_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_load_fraction;
  detail->wings.front_port.near_weight = variation;
  detail->wings.front_port.deep_weight = plane_speed;
  detail->wings.front_port.speed_m_s = flap_bound;
  detail->wings.front_port.alpha_rad = Ldelta;
  detail->wings.front_port.delta_rad = delta;
  detail->wings.front_port.delta_mean_rad = delta0;
  detail->wings.front_port.delta_amplitude_rad = delta_a;
  detail->wings.front_port.aspect_ratio = AR_tmp;
  detail->wings.front_port.lift_slope_per_rad = slope;
  detail->wings.front_port.flap_effectiveness = effectiveness;
  detail->wings.front_port.CL_mean_near = theta_f;
  detail->wings.front_port.CD_mean_near = K;
  detail->wings.front_port.near_flap_response[0] =
    detail->wings.rear_starboard.near_flap_response[0];
  detail->wings.front_port.near_wave_response[0] =
    detail->wings.rear_starboard.near_wave_response[0];
  detail->wings.front_port.deep_wave_response[0] =
    detail->wings.rear_starboard.deep_wave_response[0];
  detail->wings.front_port.near_flap_response[1] =
    detail->wings.rear_starboard.near_flap_response[1];
  detail->wings.front_port.near_wave_response[1] =
    detail->wings.rear_starboard.near_wave_response[1];
  detail->wings.front_port.deep_wave_response[1] =
    detail->wings.rear_starboard.deep_wave_response[1];
  detail->wings.front_port.CL_near = wave_height_m;
  detail->wings.front_port.CD_near = wave_amplitude_m;
  detail->wings.front_port.CL_deep = wave_absolute_omega_rad_s;
  detail->wings.front_port.CD_deep = info_CD_deep;
  detail->wings.front_port.wave_phase_rad = wave_phase_rad;
  detail->wings.front_port.encounter_omega_rad_s = info_encounter_omega_rad_s;
  detail->wings.front_port.near_force_b[0] =
    detail->wings.rear_starboard.near_force_b[0];
  detail->wings.front_port.deep_force_b[0] =
    detail->wings.rear_starboard.deep_force_b[0];
  detail->wings.front_port.near_force_b[1] =
    detail->wings.rear_starboard.near_force_b[1];
  detail->wings.front_port.deep_force_b[1] =
    detail->wings.rear_starboard.deep_force_b[1];
  detail->wings.front_port.near_force_b[2] =
    detail->wings.rear_starboard.near_force_b[2];
  detail->wings.front_port.deep_force_b[2] =
    detail->wings.rear_starboard.deep_force_b[2];
  detail->wings.front_port.empirical_fallback = crosses_branch;
  detail->wings.front_port.partial_immersion_unvalidated =
    c_quadratureP_main_wings_integr;
  detail->wings.front_port.outside_report_depth = info_outside_report_depth;
  detail->wings.front_port.provisional_parameters = true;
  detail->wings.front_port.near_data_marked_calibrated =
    P->main_wings.near.calibrated;
  detail->wings.front_port.reference_speed_m_s = average(Uref, b_vl);
  detail->wings.front_port.integration_points = info_integration_points;
  detail->wings.front_port.load_evaluation_points = nHigh;
  detail->wings.front_port.wet_geometry.wet_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.front_port.wet_geometry.wet_load_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_load_fraction;
  detail->wings.front_port.wet_geometry.wet_centroid_local_m[0] =
    detail->wings.rear_starboard.wet_geometry.wet_centroid_local_m[0];
  detail->wings.front_port.wet_geometry.load_centroid_local_m[0] =
    detail->wings.rear_starboard.wet_geometry.load_centroid_local_m[0];
  detail->wings.front_port.wet_geometry.wet_centroid_local_m[1] =
    detail->wings.rear_starboard.wet_geometry.wet_centroid_local_m[1];
  detail->wings.front_port.wet_geometry.load_centroid_local_m[1] =
    detail->wings.rear_starboard.wet_geometry.load_centroid_local_m[1];
  detail->wings.front_port.wet_geometry.shallowest_depth_m =
    detail->wings.rear_starboard.wet_geometry.shallowest_depth_m;
  detail->wings.front_port.wet_geometry.deepest_depth_m =
    detail->wings.rear_starboard.wet_geometry.deepest_depth_m;
  detail->wings.front_port.wet_geometry.chord_load_power =
    detail->wings.rear_starboard.wet_geometry.chord_load_power;
  detail->wings.front_port.wet_geometry.c_wave_surface_linearized_per_c =
    detail->wings.rear_starboard.wet_geometry.c_wave_surface_linearized_per_c;
  detail->wings.front_port.quadrature.positions_b.set_size(3,
    detail->wings.rear_starboard.quadrature.positions_b.size(1));
  loop_ub_tmp = 3 * detail->wings.rear_starboard.quadrature.positions_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_port.quadrature.positions_b[i] =
      detail->wings.rear_starboard.quadrature.positions_b[i];
  }

  detail->wings.front_port.quadrature.area_weights.set_size(1,
    detail->wings.front_port.quadrature.area_weights.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.area_weights.size(1);
  detail->wings.front_port.quadrature.area_weights.set_size
    (detail->wings.front_port.quadrature.area_weights.size(0),
     detail->wings.rear_starboard.quadrature.area_weights.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.area_weights[i] =
      detail->wings.rear_starboard.quadrature.area_weights[i];
  }

  detail->wings.front_port.quadrature.load_weights.set_size(1,
    detail->wings.front_port.quadrature.load_weights.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.load_weights.size(1);
  detail->wings.front_port.quadrature.load_weights.set_size
    (detail->wings.front_port.quadrature.load_weights.size(0),
     detail->wings.rear_starboard.quadrature.load_weights.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.load_weights[i] =
      detail->wings.rear_starboard.quadrature.load_weights[i];
  }

  detail->wings.front_port.quadrature.forces_b.set_size(3,
    detail->wings.rear_starboard.quadrature.forces_b.size(1));
  loop_ub_tmp = 3 * detail->wings.rear_starboard.quadrature.forces_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_port.quadrature.forces_b[i] =
      detail->wings.rear_starboard.quadrature.forces_b[i];
  }

  detail->wings.front_port.quadrature.intrinsic_moments_b.set_size(3,
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b.size(1));
  loop_ub_tmp = 3 *
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_port.quadrature.intrinsic_moments_b[i] =
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[i];
  }

  detail->wings.front_port.quadrature.depth_m.set_size(1,
    detail->wings.front_port.quadrature.depth_m.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.depth_m.size(1);
  detail->wings.front_port.quadrature.depth_m.set_size
    (detail->wings.front_port.quadrature.depth_m.size(0),
     detail->wings.rear_starboard.quadrature.depth_m.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.depth_m[i] =
      detail->wings.rear_starboard.quadrature.depth_m[i];
  }

  detail->wings.front_port.quadrature.h_over_c.set_size(1,
    detail->wings.front_port.quadrature.h_over_c.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
  detail->wings.front_port.quadrature.h_over_c.set_size
    (detail->wings.front_port.quadrature.h_over_c.size(0),
     detail->wings.rear_starboard.quadrature.h_over_c.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.h_over_c[i] =
      detail->wings.rear_starboard.quadrature.h_over_c[i];
  }

  detail->wings.front_port.quadrature.near_weight.set_size(1,
    detail->wings.front_port.quadrature.near_weight.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  detail->wings.front_port.quadrature.near_weight.set_size
    (detail->wings.front_port.quadrature.near_weight.size(0),
     detail->wings.rear_starboard.quadrature.near_weight.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.near_weight[i] =
      detail->wings.rear_starboard.quadrature.near_weight[i];
  }

  detail->wings.front_port.quadrature.deep_weight.set_size(1,
    detail->wings.front_port.quadrature.deep_weight.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1);
  detail->wings.front_port.quadrature.deep_weight.set_size
    (detail->wings.front_port.quadrature.deep_weight.size(0),
     detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.deep_weight[i] =
      detail->wings.rear_starboard.quadrature.deep_weight[i];
  }

  detail->wings.front_port.quadrature.speed_m_s.set_size(1,
    detail->wings.front_port.quadrature.speed_m_s.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.speed_m_s.size(1);
  detail->wings.front_port.quadrature.speed_m_s.set_size
    (detail->wings.front_port.quadrature.speed_m_s.size(0),
     detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.speed_m_s[i] =
      detail->wings.rear_starboard.quadrature.speed_m_s[i];
  }

  detail->wings.front_port.quadrature.alpha_rad.set_size(1,
    detail->wings.front_port.quadrature.alpha_rad.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.alpha_rad.size(1);
  detail->wings.front_port.quadrature.alpha_rad.set_size
    (detail->wings.front_port.quadrature.alpha_rad.size(0),
     detail->wings.rear_starboard.quadrature.alpha_rad.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.alpha_rad[i] =
      detail->wings.rear_starboard.quadrature.alpha_rad[i];
  }

  detail->wings.front_port.quadrature.wave_phase_rad.set_size(1,
    detail->wings.front_port.quadrature.wave_phase_rad.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1);
  detail->wings.front_port.quadrature.wave_phase_rad.set_size
    (detail->wings.front_port.quadrature.wave_phase_rad.size(0),
     detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.wave_phase_rad[i] =
      detail->wings.rear_starboard.quadrature.wave_phase_rad[i];
  }

  detail->wings.front_port.quadrature.CL_near.set_size(1,
    detail->wings.front_port.quadrature.CL_near.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CL_near.size(1);
  detail->wings.front_port.quadrature.CL_near.set_size
    (detail->wings.front_port.quadrature.CL_near.size(0),
     detail->wings.rear_starboard.quadrature.CL_near.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.CL_near[i] =
      detail->wings.rear_starboard.quadrature.CL_near[i];
  }

  detail->wings.front_port.quadrature.CD_near.set_size(1,
    detail->wings.front_port.quadrature.CD_near.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CD_near.size(1);
  detail->wings.front_port.quadrature.CD_near.set_size
    (detail->wings.front_port.quadrature.CD_near.size(0),
     detail->wings.rear_starboard.quadrature.CD_near.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.CD_near[i] =
      detail->wings.rear_starboard.quadrature.CD_near[i];
  }

  detail->wings.front_port.quadrature.CL_deep.set_size(1,
    detail->wings.front_port.quadrature.CL_deep.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  detail->wings.front_port.quadrature.CL_deep.set_size
    (detail->wings.front_port.quadrature.CL_deep.size(0),
     detail->wings.rear_starboard.quadrature.CL_deep.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.CL_deep[i] =
      detail->wings.rear_starboard.quadrature.CL_deep[i];
  }

  detail->wings.front_port.quadrature.CD_deep.set_size(1,
    detail->wings.front_port.quadrature.CD_deep.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
  detail->wings.front_port.quadrature.CD_deep.set_size
    (detail->wings.front_port.quadrature.CD_deep.size(0),
     detail->wings.rear_starboard.quadrature.CD_deep.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_port.quadrature.CD_deep[i] =
      detail->wings.rear_starboard.quadrature.CD_deep[i];
  }

  detail->wings.front_port.quadrature.near_wave_response.set_size(2,
    detail->wings.rear_starboard.quadrature.near_wave_response.size(1));
  loop_ub_tmp = detail->wings.rear_starboard.quadrature.near_wave_response.size
    (1) << 1;
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_port.quadrature.near_wave_response[i] =
      detail->wings.rear_starboard.quadrature.near_wave_response[i];
  }

  detail->wings.front_port.quadrature.deep_wave_response.set_size(2,
    detail->wings.rear_starboard.quadrature.deep_wave_response.size(1));
  loop_ub_tmp = detail->wings.rear_starboard.quadrature.deep_wave_response.size
    (1) << 1;
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_port.quadrature.deep_wave_response[i] =
      detail->wings.rear_starboard.quadrature.deep_wave_response[i];
  }

  b_P[0] = P->main_wings.quarter_chord_offset_c[1] * P->geom.front.wing.chord;

  //  Resolve strong local-flow gradients with the original dense rule.
  c_quadratureP_main_wings_integr = P->main_wings.integration.strip_enable;
  detail->wings.rear_starboard.force_moment_b[0] = (a->nu_r[0] +
    (a->geometry.r_fwr[2] * a->nu[4] - a->geometry.r_fwr[1] * a->nu[5])) +
    a->geometry.rdot_fwr[0];
  detail->wings.rear_starboard.force_moment_b[1] = (a->nu_r[1] +
    (a->geometry.r_fwr[0] * a->nu[5] - a->geometry.r_fwr[2] * a->nu[3])) +
    a->geometry.rdot_fwr[1];
  detail->wings.rear_starboard.force_moment_b[2] = (a->nu_r[2] +
    (a->geometry.r_fwr[1] * a->nu[3] - a->geometry.r_fwr[0] * a->nu[4])) +
    a->geometry.rdot_fwr[2];
  for (i = 0; i < 3; i++) {
    d = positions[i + 3];
    detail->wings.rear_starboard.intrinsic_moment_b[i] = d;
    detail->wings.rear_starboard.position_b[i] = d + ((rotations[1].f1[i] * b_P
      [0] + rotations[1].f1[i + 3] * 0.0) + rotations[1].f1[i + 6] * 0.0);
    detail->wings.rear_starboard.force_b[i] = a->nu[i + 3];
  }

  if (P->geom.front.wing.chord_follows_arm) {
    detail->wings.rear_starboard.force_b[0] = a->nu[3];
    detail->wings.rear_starboard.force_b[1] = a->nu[4] - a->fold_rates[0];
    detail->wings.rear_starboard.force_b[2] = a->nu[5];
  }

  variation = coder::b_norm(detail->wings.rear_starboard.force_b) *
    variation_tmp / 2.0;
  for (i = 0; i < 3; i++) {
    detail->wings.rear_starboard.force_b[i] = 0.0;
    detail->wings.rear_starboard.force_b[i] += rotations[1].f1[3 * i] *
      detail->wings.rear_starboard.force_moment_b[0];
    detail->wings.rear_starboard.force_b[i] += rotations[1].f1[3 * i + 1] *
      detail->wings.rear_starboard.force_moment_b[1];
    detail->wings.rear_starboard.force_b[i] += rotations[1].f1[3 * i + 2] *
      detail->wings.rear_starboard.force_moment_b[2];
  }

  plane_speed = muDoubleScalarHypot(detail->wings.rear_starboard.force_b[0],
    detail->wings.rear_starboard.force_b[2]);
  flap_bound = 0.017453292519943295 * muDoubleScalarAbs(command->main_flap_deg[1]);
  if (b) {
    flap_bound += 0.017453292519943295 * P->main_wings.flap.amplitude_deg[1];
  }

  if ((variation > 0.0) && ((muDoubleScalarAbs(muDoubleScalarAbs
         (muDoubleScalarAtan2(detail->wings.rear_starboard.force_b[2],
           detail->wings.rear_starboard.force_b[0]) -
          P->main_wings.alpha_zero_rad[1]) - P->main_wings.alpha_limit_rad[1]) <=
        muDoubleScalarAsin(muDoubleScalarMin(variation / muDoubleScalarMax
          (plane_speed, 2.2204460492503131E-16), 1.0)) + flap_bound) ||
       (detail->wings.rear_starboard.force_b[0] <= variation) ||
       (muDoubleScalarAbs(plane_speed - P->main_wings.min_speed_m_s) <=
        variation))) {
    crosses_branch = true;
  } else {
    crosses_branch = false;
  }

  if ((variation > P->main_wings.integration.velocity_variation_limit *
       muDoubleScalarMax(coder::b_norm
                         (detail->wings.rear_starboard.force_moment_b),
                         P->main_wings.min_speed_m_s)) || crosses_branch) {
    c_quadratureP_main_wings_integr = false;
  }

  std::copy(&rotations[1].f1[0], &rotations[1].f1[9], &dv[0]);
  d_P[0] = positions[3];
  d_P[1] = positions[4];
  d_P[2] = positions[5];
  std::copy(&state[0], &state[12], &b_state[0]);
  b_P[0] = P->wave.direction_n[0];
  b_P[1] = P->wave.direction_n[1];
  b_P[2] = P->wave.direction_n[2];
  c_P[0] = P->wave.reference_position_n[0];
  c_P[1] = P->wave.reference_position_n[1];
  c_P[2] = P->wave.reference_position_n[2];
  auv_main_quadrature_compiled(P->geom.front.wing.span, P->geom.front.wing.chord,
    P->geom.front.wing.thickness, dv, d_P, b_state,
    c_quadratureP_main_wings_integr,
    P->main_wings.integration.chord_subdivisions,
    P->main_wings.integration.span_subdivisions, P->buoy.waterline_depth,
    P->surface.enable, P->wave.height_m, P->wave.period_s, P->wave.wavelength_m,
    b_P, P->wave.phase0_rad, c_P, P->wave.reference_time_s, b_time,
    P->main_wings.quarter_chord_offset_c[1], local, area_weights, load_weights,
    detail->wings.rear_starboard.wet_geometry);
  info_integration_points = local.size(0);
  if (local.size(0) == 0) {
    local.set_size(1, 2);
    local[0] = 0.0;
    local[1] = 0.0;
    area_weights.set_size(1);
    area_weights[0] = 0.0;
    load_weights.set_size(1);
    load_weights[0] = 0.0;

    //  仅供离水诊断，不产生载荷。
  }

  loop_ub = local.size(0);
  flap_response.set_size(2, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    flap_response[2 * i] = local[i];
    flap_response[2 * i + 1] = local[i + local.size(0)];
  }

  b_flap_response.set_size(3, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    for (i1 = 0; i1 < 2; i1++) {
      b_flap_response[i1 + b_flap_response.size(0) * i] = flap_response[i1 + 2 *
        i];
    }

    b_flap_response[b_flap_response.size(0) * i + 2] = 0.0;
  }

  coder::internal::blas::mtimes(rotations[1].f1, b_flap_response, offsets);
  b_loop_ub = offsets.size(1);
  detail->wings.rear_starboard.quadrature.positions_b.set_size(3, offsets.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.intrinsic_moment_b[0]);
    r1 = _mm_loadu_pd(&offsets[3 * i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.positions_b[3 * i],
                  _mm_add_pd(r, r1));
    detail->wings.rear_starboard.quadrature.positions_b[3 * i + 2] =
      detail->wings.rear_starboard.intrinsic_moment_b[2] + offsets[3 * i + 2];
  }

  coder::repmat(&rates[3], static_cast<real_T>(local.size(0)), rdot);
  if (P->geom.front.wing.chord_follows_arm) {
    b_P[0] = 0.0;
    b_P[1] = -a->fold_rates[0];
    b_P[2] = 0.0;
    coder::repmat(b_P, static_cast<real_T>(local.size(0)), b_a);
    points_n_tmp.set_size(3, b_a.size(1));
    if (b_a.size(1) != 0) {
      nHigh = 3 * (b_a.size(1) - 1) + 1;
      for (iStart = 1; iStart <= nHigh; iStart += 3) {
        b_i = iStart - 2;
        for (i1 = iStart; i1 <= b_i; i1 += 2) {
          r = _mm_loadu_pd(&b_a[i1]);
          r1 = _mm_loadu_pd(&offsets[i1 + 1]);
          r2 = _mm_loadu_pd(&b_a[i1 + 1]);
          r3 = _mm_loadu_pd(&offsets[i1]);
          _mm_storeu_pd(&points_n_tmp[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&b_a[i1 + 1]);
          r1 = _mm_loadu_pd(&offsets[i1 - 1]);
          r2 = _mm_loadu_pd(&b_a[i1 - 1]);
          r3 = _mm_loadu_pd(&offsets[i1 + 1]);
          _mm_storeu_pd(&points_n_tmp[i1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&b_a[i1 - 1]);
          r1 = _mm_loadu_pd(&offsets[i1]);
          r2 = _mm_loadu_pd(&b_a[i1]);
          r3 = _mm_loadu_pd(&offsets[i1 - 1]);
          _mm_storeu_pd(&points_n_tmp[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
        }

        for (i1 = iStart; i1 <= iStart; i1++) {
          d = b_a[i1 + 1];
          variation = offsets[i1 + 1];
          points_n_tmp[i1 - 1] = b_a[i1] * variation - d * offsets[i1];
          plane_speed = b_a[i1 - 1];
          flap_bound = offsets[i1 - 1];
          points_n_tmp[i1] = d * flap_bound - plane_speed * variation;
          points_n_tmp[i1 + 1] = plane_speed * offsets[i1] - b_a[i1] *
            flap_bound;
        }
      }
    }

    if (rdot.size(1) == points_n_tmp.size(1)) {
      b_loop_ub = 3 * rdot.size(1);
      rdot.set_size(3, rdot.size(1));
      iStart = (b_loop_ub / 2) << 1;
      b_i = iStart - 2;
      for (i = 0; i <= b_i; i += 2) {
        r = _mm_loadu_pd(&rdot[i]);
        r1 = _mm_loadu_pd(&points_n_tmp[i]);
        _mm_storeu_pd(&rdot[i], _mm_add_pd(r, r1));
      }

      for (i = iStart; i < b_loop_ub; i++) {
        rdot[i] = rdot[i] + points_n_tmp[i];
      }
    } else {
      plus(rdot, points_n_tmp);
    }
  }

  coder::repmat(&a->nu[3], static_cast<real_T>(local.size(0)), b_a);
  offsets.set_size(3, b_a.size(1));
  if (b_a.size(1) != 0) {
    nHigh = 3 * (b_a.size(1) - 1) + 1;
    for (iStart = 1; iStart <= nHigh; iStart += 3) {
      b_i = iStart - 2;
      for (i1 = iStart; i1 <= b_i; i1 += 2) {
        r = _mm_loadu_pd(&b_a[i1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        r2 = _mm_loadu_pd(&b_a[i1 + 1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
        r = _mm_loadu_pd(&b_a[i1 + 1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        r2 = _mm_loadu_pd(&b_a[i1 - 1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2,
          r3)));
        r = _mm_loadu_pd(&b_a[i1 - 1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        r2 = _mm_loadu_pd(&b_a[i1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
      }

      for (i1 = iStart; i1 <= iStart; i1++) {
        d = b_a[i1 + 1];
        variation = detail->wings.rear_starboard.quadrature.positions_b[i1 + 1];
        offsets[i1 - 1] = b_a[i1] * variation - d *
          detail->wings.rear_starboard.quadrature.positions_b[i1];
        plane_speed = b_a[i1 - 1];
        flap_bound = detail->wings.rear_starboard.quadrature.positions_b[i1 - 1];
        offsets[i1] = d * flap_bound - plane_speed * variation;
        offsets[i1 + 1] = plane_speed *
          detail->wings.rear_starboard.quadrature.positions_b[i1] - b_a[i1] *
          flap_bound;
      }
    }
  }

  if (offsets.size(1) == rdot.size(1)) {
    b_loop_ub = rdot.size(1);
    b_a.set_size(3, rdot.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      r = _mm_loadu_pd(&center_velocity_tmp[0]);
      r1 = _mm_loadu_pd(&offsets[3 * i]);
      r2 = _mm_loadu_pd(&rdot[3 * i]);
      _mm_storeu_pd(&b_a[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
      b_a[3 * i + 2] = (center_velocity_tmp[2] + offsets[3 * i + 2]) + rdot[3 *
        i + 2];
    }

    b_loop_ub = b_a.size(1);
    offsets.set_size(3, b_a.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      offsets[3 * i] = b_a[3 * i];
      offsets[3 * i + 1] = b_a[3 * i + 1];
      offsets[3 * i + 2] = b_a[3 * i + 2];
    }

    coder::internal::blas::b_mtimes(rotations[1].f1, offsets, vl);
  } else {
    binary_expand_op_80(vl, rotations, center_velocity_tmp, offsets, rdot);
  }

  b_loop_ub = vl.size(1);
  b_vl.set_size(1, vl.size(1));
  alpha0.set_size(1, vl.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    b_vl[i] = vl[3 * i];
    alpha0[i] = vl[3 * i + 2];
  }

  b_i = b_vl.size(1);
  nHigh = alpha0.size(1);
  i = muIntScalarMin_sint32(b_i, nHigh);
  detail->wings.rear_starboard.quadrature.speed_m_s.set_size(1, i);
  for (iStart = 0; iStart < i; iStart++) {
    detail->wings.rear_starboard.quadrature.speed_m_s[iStart] =
      muDoubleScalarHypot(b_vl[iStart], alpha0[iStart]);
  }

  b_vl.set_size(1, vl.size(1));
  alpha0.set_size(1, vl.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    b_vl[i] = vl[3 * i + 2];
    alpha0[i] = vl[3 * i];
  }

  nHigh = b_vl.size(1);
  b_i = alpha0.size(1);
  i = muIntScalarMin_sint32(nHigh, b_i);
  detail->wings.rear_starboard.quadrature.alpha_rad.set_size(1, i);
  for (iStart = 0; iStart < i; iStart++) {
    detail->wings.rear_starboard.quadrature.alpha_rad[iStart] =
      muDoubleScalarAtan2(b_vl[iStart], alpha0[iStart]);
  }

  coder::internal::blas::c_mtimes(a->R,
    detail->wings.rear_starboard.quadrature.positions_b, offsets);
  b_loop_ub = offsets.size(1);
  points_n_tmp.set_size(3, offsets.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    r = _mm_loadu_pd(&b_points_n_tmp[0]);
    r1 = _mm_loadu_pd(&offsets[3 * i]);
    _mm_storeu_pd(&points_n_tmp[3 * i], _mm_add_pd(r, r1));
    points_n_tmp[3 * i + 2] = b_points_n_tmp[2] + offsets[3 * i + 2];
  }

  b_loop_ub = points_n_tmp.size(1);
  offsets.set_size(3, points_n_tmp.size(1));
  loop_ub_tmp = 3 * points_n_tmp.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    offsets[i] = points_n_tmp[i];
  }

  for (i = 0; i < 3; i++) {
    detail->wings.rear_starboard.force_b[i] = state[i] + ((a->R[i] *
      detail->wings.rear_starboard.position_b[0] + a->R[i + 3] *
      detail->wings.rear_starboard.position_b[1]) + a->R[i + 6] *
      detail->wings.rear_starboard.position_b[2]);
  }

  c_quadratureP_main_wings_integr = auv_wave_compiled
    (detail->wings.rear_starboard.force_b, b_time, P->buoy.waterline_depth,
     P->wave.height_m, P->wave.period_s, P->wave.wavelength_m,
     P->wave.direction_n, P->wave.phase0_rad, P->wave.reference_position_n,
     P->wave.reference_time_s, wave_height_m, wave_amplitude_m, variation,
     plane_speed, wave_phase_rad, wave_absolute_omega_rad_s, b_P);
  detail->wings.rear_starboard.quadrature.depth_m.set_size(1, points_n_tmp.size
    (1));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.depth_m[i] = offsets[3 * i + 2] -
      P->buoy.waterline_depth;
  }

  detail->wings.rear_starboard.quadrature.h_over_c.set_size(1,
    detail->wings.rear_starboard.quadrature.depth_m.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.depth_m.size(1);
  reference_depth = detail->wings.rear_starboard.force_b[2] -
    P->buoy.waterline_depth;
  b_a.set_size(3, points_n_tmp.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.h_over_c[i] =
      detail->wings.rear_starboard.quadrature.depth_m[i] /
      P->geom.front.wing.chord;
    r = _mm_loadu_pd(&offsets[3 * i]);
    r1 = _mm_loadu_pd(&detail->wings.rear_starboard.force_b[0]);
    _mm_storeu_pd(&b_a[3 * i], _mm_sub_pd(r, r1));
    b_a[3 * i + 2] = offsets[3 * i + 2] - detail->wings.rear_starboard.force_b[2];
  }

  b_loop_ub = b_a.size(1);
  offsets.set_size(3, b_a.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    offsets[3 * i] = b_a[3 * i];
    offsets[3 * i + 1] = b_a[3 * i + 1];
    offsets[3 * i + 2] = b_a[3 * i + 2];
  }

  coder::internal::blas::d_mtimes(b_P, offsets,
    detail->wings.rear_starboard.quadrature.wave_phase_rad);
  detail->wings.rear_starboard.quadrature.wave_phase_rad.set_size(1,
    detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1) - 1;
  iStart = (detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.wave_phase_rad[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.wave_phase_rad[i],
                  _mm_sub_pd(_mm_set1_pd(wave_phase_rad), r));
  }

  for (i = iStart; i <= b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.wave_phase_rad[i] = wave_phase_rad -
      detail->wings.rear_starboard.quadrature.wave_phase_rad[i];
  }

  detail->wings.rear_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.h_over_c.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
  for (i = 0; i < b_loop_ub; i++) {
    flap_bound = (detail->wings.rear_starboard.quadrature.h_over_c[i] -
                  P->main_wings.near_full_hc) / P_tmp;
    detail->wings.rear_starboard.quadrature.deep_weight[i] = muDoubleScalarMin
      (muDoubleScalarMax(flap_bound, 0.0), 1.0);
  }

  detail->wings.rear_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1) - 1;
  iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i],
                  _mm_mul_pd(_mm_mul_pd(r, r), _mm_sub_pd(_mm_set1_pd(3.0),
      _mm_mul_pd(_mm_set1_pd(2.0), r))));
  }

  for (i = iStart; i <= b_loop_ub; i++) {
    d = detail->wings.rear_starboard.quadrature.deep_weight[i];
    d = d * d * (3.0 - 2.0 * d);
    detail->wings.rear_starboard.quadrature.deep_weight[i] = d;
  }

  detail->wings.rear_starboard.quadrature.near_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1);
  iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i],
                  _mm_sub_pd(_mm_set1_pd(1.0), r));
  }

  for (i = iStart; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.near_weight[i] = 1.0 -
      detail->wings.rear_starboard.quadrature.deep_weight[i];
  }

  delta0 = 0.017453292519943295 * command->main_flap_deg[1];
  delta_a = 0.0;
  theta_f = 0.0;
  if (b) {
    delta_a = 0.017453292519943295 * P->main_wings.flap.amplitude_deg[1];
    theta_f = 6.2831853071795862 * P->main_wings.flap.frequency_hz[1] * (b_time
      - P->main_wings.flap.time_origin_s) + 0.017453292519943295 *
      P->main_wings.flap.phase_deg[1];
  }

  if (!(muDoubleScalarAbs(57.295779513082323 * delta0) + 57.295779513082323 *
        delta_a <= P->main_wings.flap.limit_deg[1])) {
    b_error(emlrt_marshallOut(cv), b_emlrt_marshallOut(cv1), emlrt_marshallOut
            (2.0), emlrtMCI);
  }

  delta = delta0 + delta_a * muDoubleScalarSin(theta_f);

  //  每片翼只计算一次整翼AR及襟翼效率；面元不作为独立有限翼。
  slope = P->main_wings.lift_slope_scale[1] * 2.0 * 3.1415926535897931 * AR_tmp /
    slope_tmp;
  variation = muDoubleScalarAcos(2.0 * P->main_wings.flap_chord_ratio[1] - 1.0);
  effectiveness = (1.0 - (variation - muDoubleScalarSin(variation)) /
                   3.1415926535897931) * P->main_wings.flap_span_ratio[1] *
    P->main_wings.flap_efficiency[1];
  Ldelta = slope * effectiveness;
  K = 1.0 / (3.1415926535897931 * P->main_wings.oswald_efficiency[1] * AR_tmp);
  b_loop_ub = detail->wings.rear_starboard.quadrature.alpha_rad.size(1);
  alpha0.set_size(1, detail->wings.rear_starboard.quadrature.alpha_rad.size(1));
  variation = P->main_wings.alpha_zero_rad[1];
  iStart = (detail->wings.rear_starboard.quadrature.alpha_rad.size(1) / 2) << 1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.alpha_rad[i]);
    _mm_storeu_pd(&alpha0[i], _mm_sub_pd(r, _mm_set1_pd(variation)));
  }

  for (i = iStart; i < b_loop_ub; i++) {
    alpha0[i] = detail->wings.rear_starboard.quadrature.alpha_rad[i] - variation;
  }

  b_loop_ub = alpha0.size(1);
  GDf.set_size(1, alpha0.size(1));
  nHigh = (alpha0.size(1) / 2) << 1;
  iStart = nHigh - 2;
  for (i = 0; i <= iStart; i += 2) {
    r = _mm_loadu_pd(&alpha0[i]);
    _mm_storeu_pd(&GDf[i], _mm_mul_pd(_mm_set1_pd(slope), r));
  }

  for (i = nHigh; i < b_loop_ub; i++) {
    GDf[i] = slope * alpha0[i];
  }

  b_loop_ub = GDf.size(1);
  detail->wings.rear_starboard.quadrature.CL_near.set_size(1, GDf.size(1));
  variation = Ldelta * delta0;
  detail->wings.rear_starboard.quadrature.CL_deep.set_size(1, GDf.size(1));
  plane_speed = Ldelta * delta;
  for (i = 0; i < b_loop_ub; i++) {
    d = GDf[i];
    detail->wings.rear_starboard.quadrature.CL_near[i] = muDoubleScalarMin
      (muDoubleScalarMax(d + variation, -P->main_wings.CL_limit[1]),
       P->main_wings.CL_limit[1]);
    detail->wings.rear_starboard.quadrature.CL_deep[i] = muDoubleScalarMin
      (muDoubleScalarMax(d + plane_speed, -P->main_wings.CL_limit[1]),
       P->main_wings.CL_limit[1]);
  }

  detail->wings.rear_starboard.quadrature.CD_deep.set_size(1,
    detail->wings.rear_starboard.quadrature.CL_deep.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  for (i = 0; i < b_loop_ub; i++) {
    flap_bound = detail->wings.rear_starboard.quadrature.CL_deep[i];
    detail->wings.rear_starboard.quadrature.CD_deep[i] = P->main_wings.CD0[1] +
      K * muDoubleScalarPower(flap_bound, 2.0);
  }

  alpha0.set_size(1, alpha0.size(1));
  variation = effectiveness * delta;
  b_loop_ub = alpha0.size(1) - 1;
  for (i = 0; i <= iStart; i += 2) {
    r = _mm_loadu_pd(&alpha0[i]);
    _mm_storeu_pd(&alpha0[i], _mm_add_pd(r, _mm_set1_pd(variation)));
  }

  for (i = nHigh; i <= b_loop_ub; i++) {
    alpha0[i] = alpha0[i] + variation;
  }

  i1 = alpha0.size(1);
  GDf.set_size(1, alpha0.size(1));
  for (iStart = 0; iStart < i1; iStart++) {
    GDf[iStart] = muDoubleScalarAbs(alpha0[iStart]);
  }

  if (GDf.size(1) == vl.size(1)) {
    outside.set_size(1, alpha0.size(1));
    for (i = 0; i < i1; i++) {
      outside[i] = ((GDf[i] > P->main_wings.alpha_limit_rad[1]) || (vl[3 * i] <=
        0.0));
    }
  } else {
    binary_expand_op_79(outside, GDf, P, vl);
  }

  nHigh = outside.size(1);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (outside[i]) {
      iStart++;
    }
  }

  r12.set_size(1, iStart);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (outside[i]) {
      r12[iStart] = i;
      iStart++;
    }
  }

  b_loop_ub = r12.size(1);
  GDf.set_size(1, r12.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    GDf[i] = 2.0 * detail->wings.rear_starboard.quadrature.alpha_rad[r12[i]];
  }

  plane_speed = 0.5 * P->main_wings.CD90[1];
  for (iStart = 0; iStart < b_loop_ub; iStart++) {
    GDf[iStart] = muDoubleScalarSin(GDf[iStart]);
  }

  loop_ub_tmp = GDf.size(1) - 1;
  for (i = 0; i <= loop_ub_tmp; i++) {
    detail->wings.rear_starboard.quadrature.CL_deep[r12[i]] = plane_speed *
      GDf[i];
  }

  alpha0.set_size(1, r12.size(1));
  for (iStart = 0; iStart < b_loop_ub; iStart++) {
    alpha0[iStart] = muDoubleScalarSin
      (detail->wings.rear_starboard.quadrature.alpha_rad[r12[iStart]]);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    flap_bound = alpha0[i];
    detail->wings.rear_starboard.quadrature.CD_deep[r12[i]] = P->main_wings.CD0
      [1] + P->main_wings.CD90[1] * muDoubleScalarPower(flap_bound, 2.0);
  }

  c_loop_ub = detail->wings.rear_starboard.quadrature.CL_near.size(1);
  CLmean.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
  CDmean.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    d = detail->wings.rear_starboard.quadrature.CL_near[i];
    CLmean[i] = P->main_wings.near.lift_scale[1] * d +
      P->main_wings.near.mean_CL_offset[1];
    CDmean[i] = P->main_wings.near.drag_scale[1] * (P->main_wings.CD0[1] + K *
      muDoubleScalarPower(d, 2.0)) + P->main_wings.near.mean_CD_offset[1];
  }

  flap_bound = P->main_wings.near.gain_Lf[1];
  GDf.set_size(1, 1);
  GDf[0] = P->main_wings.near.gain_Df[1];
  if (muDoubleScalarIsNaN(P->main_wings.near.gain_Lf[1])) {
    flap_bound = P->main_wings.near.lift_scale[1] * Ldelta;
  }

  crosses_branch = muDoubleScalarIsNaN(P->main_wings.near.gain_Df[1]);
  if (coder::internal::ifWhileCond((const boolean_T *)&crosses_branch)) {
    plane_speed = P->main_wings.near.drag_scale[1] * 2.0 * K;
    GDf.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
    iStart = (detail->wings.rear_starboard.quadrature.CL_near.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_near[i]);
      _mm_storeu_pd(&GDf[i], _mm_mul_pd(_mm_mul_pd(_mm_set1_pd(plane_speed), r),
        _mm_set1_pd(Ldelta)));
    }

    for (i = iStart; i < c_loop_ub; i++) {
      GDf[i] = plane_speed * detail->wings.rear_starboard.quadrature.CL_near[i] *
        Ldelta;
    }
  }

  plane_speed = muDoubleScalarSin(theta_f + P->main_wings.near.phase_Lf_rad[1]);
  variation = muDoubleScalarSin(theta_f + P->main_wings.near.phase_Df_rad[1]);
  if (local.size(0) == GDf.size(1)) {
    flap_response.set_size(2, local.size(0));
    for (i = 0; i < loop_ub; i++) {
      flap_response[2 * i] = delta_a * (flap_bound * plane_speed);
    }

    loop_ub = GDf.size(1);
    for (i = 0; i < loop_ub; i++) {
      flap_response[2 * i + 1] = delta_a * (GDf[i] * variation);
    }
  } else {
    binary_expand_op_24(flap_response, delta_a, flap_bound, plane_speed, local,
                        GDf, variation);
  }

  loop_ub = local.size(0);
  detail->wings.rear_starboard.quadrature.near_wave_response.set_size(2,
    local.size(0));
  nHigh = local.size(0) << 1;
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.near_wave_response[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.deep_wave_response.set_size(2,
    local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.deep_wave_response[i] = 0.0;
  }

  encounter.set_size(1, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    encounter[i] = 0.0;
  }

  i1 = load_weights.size(0);
  r5.set_size(1, load_weights.size(0));
  for (i = 0; i < i1; i++) {
    r5[i] = (load_weights[i] > 0.0);
  }

  if (r5.size(1) == detail->wings.rear_starboard.quadrature.speed_m_s.size(1)) {
    active.set_size(1, load_weights.size(0));
    for (i = 0; i < i1; i++) {
      active[i] = (r5[i] && (detail->wings.rear_starboard.quadrature.speed_m_s[i]
        > P->main_wings.min_speed_m_s) && P->main_wings.enable[1]);
    }
  } else {
    binary_expand_op_77(active, r5, detail, P);
  }

  if (c_quadratureP_main_wings_integr) {
    c_quadratureP_main_wings_integr = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= active.size(1))) {
      if (active[nHigh - 1]) {
        c_quadratureP_main_wings_integr = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }

    if (c_quadratureP_main_wings_integr) {
      //  将整翼标量增益作为局部系数密度近似，按各点波相位分配；仍需CFD校核空间分布。
      coder::repmat(&a->nu[3], static_cast<real_T>(local.size(0)), b_a);
      offsets.set_size(3, b_a.size(1));
      if (b_a.size(1) != 0) {
        nHigh = 3 * (b_a.size(1) - 1) + 1;
        for (iStart = 1; iStart <= nHigh; iStart += 3) {
          b_i = iStart - 2;
          for (i1 = iStart; i1 <= b_i; i1 += 2) {
            r = _mm_loadu_pd(&b_a[i1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 + 1]);
            r2 = _mm_loadu_pd(&b_a[i1 + 1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1]);
            _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1),
              _mm_mul_pd(r2, r3)));
            r = _mm_loadu_pd(&b_a[i1 + 1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 - 1]);
            r2 = _mm_loadu_pd(&b_a[i1 - 1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 + 1]);
            _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
              (r2, r3)));
            r = _mm_loadu_pd(&b_a[i1 - 1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1]);
            r2 = _mm_loadu_pd(&b_a[i1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 - 1]);
            _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1),
              _mm_mul_pd(r2, r3)));
          }

          for (i1 = iStart; i1 <= iStart; i1++) {
            d = b_a[i1 + 1];
            variation = detail->wings.rear_starboard.quadrature.positions_b[i1 +
              1];
            offsets[i1 - 1] = b_a[i1] * variation - d *
              detail->wings.rear_starboard.quadrature.positions_b[i1];
            plane_speed = b_a[i1 - 1];
            flap_bound = detail->wings.rear_starboard.quadrature.positions_b[i1
              - 1];
            offsets[i1] = d * flap_bound - plane_speed * variation;
            offsets[i1 + 1] = plane_speed *
              detail->wings.rear_starboard.quadrature.positions_b[i1] - b_a[i1] *
              flap_bound;
          }
        }
      }

      if (offsets.size(1) == rdot.size(1)) {
        i1 = rdot.size(1);
        b_a.set_size(3, rdot.size(1));
        for (i = 0; i < i1; i++) {
          r = _mm_loadu_pd(&offsets[3 * i]);
          r1 = _mm_loadu_pd(&rdot[3 * i]);
          _mm_storeu_pd(&b_a[3 * i], _mm_add_pd(_mm_add_pd(_mm_loadu_pd(&a->nu[0]),
            r), r1));
          b_a[3 * i + 2] = (a->nu[2] + offsets[3 * i + 2]) + rdot[3 * i + 2];
        }

        i1 = b_a.size(1);
        rdot.set_size(3, b_a.size(1));
        for (i = 0; i < i1; i++) {
          rdot[3 * i] = b_a[3 * i];
          rdot[3 * i + 1] = b_a[3 * i + 1];
          rdot[3 * i + 2] = b_a[3 * i + 2];
        }

        coder::internal::blas::c_mtimes(a->R, rdot, offsets);
      } else {
        binary_expand_op_22(offsets, a, rdot);
      }

      coder::internal::blas::d_mtimes(b_P, offsets, encounter);
      encounter.set_size(1, encounter.size(1));
      i1 = encounter.size(1) - 1;
      iStart = (encounter.size(1) / 2) << 1;
      b_i = iStart - 2;
      for (i = 0; i <= b_i; i += 2) {
        r = _mm_loadu_pd(&encounter[i]);
        _mm_storeu_pd(&encounter[i], _mm_sub_pd(_mm_set1_pd
          (wave_absolute_omega_rad_s), r));
      }

      for (i = iStart; i <= i1; i++) {
        encounter[i] = wave_absolute_omega_rad_s - encounter[i];
      }

      if (active.size(1) == 1) {
        b_i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
      } else {
        b_i = active.size(1);
      }

      if ((active.size(1) ==
           detail->wings.rear_starboard.quadrature.near_weight.size(1)) && (b_i ==
           outside.size(1))) {
        i1 = active.size(1);
        near_active.set_size(1, active.size(1));
        for (i = 0; i < i1; i++) {
          near_active[i] = (active[i] &&
                            (detail->
                             wings.rear_starboard.quadrature.near_weight[i] >
                             0.0) && (!outside[i]));
        }
      } else {
        binary_expand_op_21(near_active, active, detail, outside);
      }

      c_quadratureP_main_wings_integr = false;
      nHigh = 1;
      exitg1 = false;
      while ((!exitg1) && (nHigh <= near_active.size(1))) {
        if (near_active[nHigh - 1]) {
          c_quadratureP_main_wings_integr = true;
          exitg1 = true;
        } else {
          nHigh++;
        }
      }

      if (c_quadratureP_main_wings_integr) {
        bv[0] = ((!muDoubleScalarIsInf(P->main_wings.near.gain_Lw[1])) &&
                 (!muDoubleScalarIsNaN(P->main_wings.near.gain_Lw[1])));
        bv[1] = ((!muDoubleScalarIsInf(P->main_wings.near.gain_Dw[1])) &&
                 (!muDoubleScalarIsNaN(P->main_wings.near.gain_Dw[1])));
        if (!coder::all(bv)) {
          b_error(c_emlrt_marshallOut(cv2), b_emlrt_marshallOut(cv1), b_emlrtMCI);
        }

        b_i = near_active.size(1);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            iStart++;
          }
        }

        r7.set_size(iStart);
        iStart = 0;
        nHigh = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            r7[iStart] = i;
            nHigh = iStart + 1;
            iStart++;
          }
        }

        alpha0.set_size(1, nHigh);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            alpha0[iStart] =
              detail->wings.rear_starboard.quadrature.wave_phase_rad[i] +
              P->main_wings.near.phase_Lw_rad[1];
            iStart++;
          }
        }

        i1 = alpha0.size(1);
        for (iStart = 0; iStart < i1; iStart++) {
          alpha0[iStart] = muDoubleScalarSin(alpha0[iStart]);
        }

        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            iStart++;
          }
        }

        GDf.set_size(1, iStart);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            GDf[iStart] = detail->
              wings.rear_starboard.quadrature.wave_phase_rad[i] +
              P->main_wings.near.phase_Dw_rad[1];
            iStart++;
          }
        }

        nHigh = GDf.size(1);
        for (iStart = 0; iStart < nHigh; iStart++) {
          GDf[iStart] = muDoubleScalarSin(GDf[iStart]);
        }

        plane_speed = wave_height_m / P->geom.front.wing.chord;
        for (i = 0; i < i1; i++) {
          detail->wings.rear_starboard.quadrature.near_wave_response[2 * r7[i]] =
            plane_speed * (P->main_wings.near.gain_Lw[1] * alpha0[i]);
        }

        for (i = 0; i < nHigh; i++) {
          detail->wings.rear_starboard.quadrature.near_wave_response[2 * r7[i] +
            1] = plane_speed * (P->main_wings.near.gain_Dw[1] * GDf[i]);
        }
      }

      nHigh = active.size(1);
      iStart = 0;
      for (i = 0; i < nHigh; i++) {
        if (active[i]) {
          iStart++;
        }
      }

      r13.set_size(1, iStart);
      iStart = 0;
      for (i = 0; i < nHigh; i++) {
        if (active[i]) {
          r13[iStart] = i;
          iStart++;
        }
      }

      variation = slope * wave_amplitude_m * wave_absolute_omega_rad_s;
      plane_speed = -coder::b_norm(b_P);
      i1 = r13.size(1);
      b_vl.set_size(1, r13.size(1));
      for (i = 0; i < i1; i++) {
        flap_bound = detail->wings.rear_starboard.quadrature.depth_m[r13[i]];
        b_vl[i] = plane_speed * muDoubleScalarMax(flap_bound, 0.0);
      }

      alpha0.set_size(1, r13.size(1));
      for (iStart = 0; iStart < i1; iStart++) {
        b_vl[iStart] = muDoubleScalarExp(b_vl[iStart]);
        alpha0[iStart] = muDoubleScalarCos
          (detail->wings.rear_starboard.quadrature.wave_phase_rad[r13[iStart]]);
      }

      if (r13.size(1) == alpha0.size(1)) {
        GDf.set_size(1, r13.size(1));
        for (i = 0; i < i1; i++) {
          GDf[i] = variation / detail->
            wings.rear_starboard.quadrature.speed_m_s[r13[i]] * b_vl[i] *
            alpha0[i];
        }
      } else {
        binary_expand_op_20(GDf, variation, detail, r13, b_vl, alpha0);
      }

      plane_speed = 2.0 * K;
      i1 = r13.size(1);
      r7.set_size(r13.size(1));
      for (i = 0; i < i1; i++) {
        r7[i] = r13[i];
      }

      if (r13.size(1) == GDf.size(1)) {
        nHigh = GDf.size(1);
        for (i = 0; i < nHigh; i++) {
          detail->wings.rear_starboard.quadrature.deep_wave_response[2 * r7[i]] =
            GDf[i];
        }

        for (i = 0; i < i1; i++) {
          detail->wings.rear_starboard.quadrature.deep_wave_response[2 * r7[i] +
            1] = plane_speed * detail->
            wings.rear_starboard.quadrature.CL_near[r13[i]] * GDf[i];
        }
      } else {
        binary_expand_op_19(detail, r7, GDf, plane_speed, r13);
      }
    }
  }

  if (CLmean.size(1) == 1) {
    b_i = flap_response.size(1);
  } else {
    b_i = CLmean.size(1);
  }

  if ((CLmean.size(1) == flap_response.size(1)) && (b_i ==
       detail->wings.rear_starboard.quadrature.near_wave_response.size(1))) {
    detail->wings.rear_starboard.quadrature.CL_near.set_size(1,
      detail->wings.rear_starboard.quadrature.CL_near.size(1));
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CL_near[i] = (CLmean[i] +
        flap_response[2 * i]) +
        detail->wings.rear_starboard.quadrature.near_wave_response[2 * i];
    }
  } else {
    binary_expand_op_18(detail, CLmean, flap_response);
  }

  if (CDmean.size(1) == 1) {
    b_i = flap_response.size(1);
  } else {
    b_i = CDmean.size(1);
  }

  if ((CDmean.size(1) == flap_response.size(1)) && (b_i ==
       detail->wings.rear_starboard.quadrature.near_wave_response.size(1))) {
    detail->wings.rear_starboard.quadrature.CD_near.set_size(1, c_loop_ub);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CD_near[i] = (CDmean[i] +
        flap_response[2 * i + 1]) +
        detail->wings.rear_starboard.quadrature.near_wave_response[2 * i + 1];
    }
  } else {
    binary_expand_op_17(detail, CDmean, flap_response);
  }

  if (detail->wings.rear_starboard.quadrature.CL_deep.size(1) ==
      detail->wings.rear_starboard.quadrature.deep_wave_response.size(1)) {
    detail->wings.rear_starboard.quadrature.CL_deep.set_size(1,
      detail->wings.rear_starboard.quadrature.CL_deep.size(1));
    c_loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CL_deep[i] =
        detail->wings.rear_starboard.quadrature.CL_deep[i] +
        detail->wings.rear_starboard.quadrature.deep_wave_response[2 * i];
    }
  } else {
    binary_expand_op_16(detail);
  }

  if (detail->wings.rear_starboard.quadrature.CD_deep.size(1) ==
      detail->wings.rear_starboard.quadrature.deep_wave_response.size(1)) {
    detail->wings.rear_starboard.quadrature.CD_deep.set_size(1,
      detail->wings.rear_starboard.quadrature.CD_deep.size(1));
    c_loop_ub = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CD_deep[i] =
        detail->wings.rear_starboard.quadrature.CD_deep[i] +
        detail->wings.rear_starboard.quadrature.deep_wave_response[2 * i + 1];
    }
  } else {
    binary_expand_op_15(detail);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r12[i];
    detail->wings.rear_starboard.quadrature.CL_near[i1] =
      detail->wings.rear_starboard.quadrature.CL_deep[i1];
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r12[i];
    detail->wings.rear_starboard.quadrature.CD_near[i1] =
      detail->wings.rear_starboard.quadrature.CD_deep[i1];
  }

  c_loop_ub = detail->wings.rear_starboard.quadrature.speed_m_s.size(1);
  Uref.set_size(1, detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    Uref[i] = detail->wings.rear_starboard.quadrature.speed_m_s[i];
  }

  if (b1) {
    Uref.set_size(1, local.size(0));
    for (i = 0; i < loop_ub; i++) {
      Uref[i] = P->main_wings.reference_speed_m_s;
    }
  }

  loop_ub = Uref.size(1);
  qnear.set_size(1, Uref.size(1));
  for (i = 0; i < loop_ub; i++) {
    flap_bound = Uref[i];
    qnear[i] = a_tmp * muDoubleScalarPower(flap_bound, 2.0);
  }

  qdeep.set_size(1, detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    flap_bound = detail->wings.rear_starboard.quadrature.speed_m_s[i];
    qdeep[i] = a_tmp * muDoubleScalarPower(flap_bound, 2.0);
  }

  variation = P->main_wings.CM0[1] + P->main_wings.CM_delta_per_rad[1] * delta;
  near_force.set_size(3, local.size(0));
  nHigh = 3 * local.size(0);
  deep_force.set_size(3, local.size(0));
  for (i = 0; i < nHigh; i++) {
    near_force[i] = 0.0;
    deep_force[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.forces_b.set_size(3, local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.forces_b[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.intrinsic_moments_b.set_size(3,
    local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b[i] = 0.0;
  }

  c_quadratureP_main_wings_integr = false;
  nHigh = 1;
  exitg1 = false;
  while ((!exitg1) && (nHigh <= active.size(1))) {
    if (active[nHigh - 1]) {
      c_quadratureP_main_wings_integr = true;
      exitg1 = true;
    } else {
      nHigh++;
    }
  }

  if (c_quadratureP_main_wings_integr) {
    b_i = active.size(1);
    iStart = 0;
    for (i = 0; i < b_i; i++) {
      if (active[i]) {
        iStart++;
      }
    }

    r14.set_size(1, iStart);
    iStart = 0;
    for (i = 0; i < b_i; i++) {
      if (active[i]) {
        r14[iStart] = i;
        iStart++;
      }
    }

    if (active.size(1) == 0) {
      nHigh = 0;
    } else {
      nHigh = active[0];
      for (iStart = 2; iStart <= b_i; iStart++) {
        nHigh += active[iStart - 1];
      }
    }

    loop_ub = r14.size(1);
    alpha0.set_size(1, r14.size(1));
    GDf.set_size(1, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r14[i];
      alpha0[i] = vl[3 * i1];
      GDf[i] = vl[3 * i1 + 2];
    }

    r = _mm_loadu_pd(&rotations[1].f1[0]);
    r1 = _mm_set1_pd(-1.0);
    _mm_storeu_pd(&dv[0], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[1].f1[2]);
    _mm_storeu_pd(&dv[2], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[1].f1[4]);
    _mm_storeu_pd(&dv[4], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[1].f1[6]);
    _mm_storeu_pd(&dv[6], _mm_mul_pd(r, r1));
    dv[8] = -rotations[1].f1[8];
    points_n_tmp.set_size(3, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(dv, points_n_tmp, offsets);
    alpha0.set_size(1, r14.size(1));
    GDf.set_size(1, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r14[i];
      alpha0[i] = vl[3 * i1 + 2];
      GDf[i] = -vl[3 * i1];
    }

    points_n_tmp.set_size(3, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(rotations[1].f1, points_n_tmp, b_a);
    alpha0.set_size(1, r14.size(1));
    GDf.set_size(1, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r14[i];
      alpha0[i] = vl[3 * i1];
      GDf[i] = vl[3 * i1 + 2];
    }

    points_n_tmp.set_size(3, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(rotations[1].f1, points_n_tmp, rdot);
    coder::internal::blas::d_mtimes(a->normal, rdot, GDf);
    if (rdot.size(1) == GDf.size(1)) {
      c_loop_ub = GDf.size(1);
      rdot.set_size(3, GDf.size(1));
      for (i = 0; i < c_loop_ub; i++) {
        r = _mm_loadu_pd(&rdot[3 * i]);
        _mm_storeu_pd(&rdot[3 * i], _mm_sub_pd(r, _mm_add_pd(_mm_set1_pd(0.0),
          _mm_mul_pd(_mm_loadu_pd(&a->normal[0]), _mm_set1_pd(GDf[i])))));
        rdot[3 * i + 2] = rdot[3 * i + 2] - a->normal[2] * GDf[i];
      }
    } else {
      binary_expand_op_14(rdot, a, GDf);
    }

    coder::vecnorm(rdot, b_vl);
    if (rdot.size(1) == b_vl.size(1)) {
      c_loop_ub = rdot.size(1);
      points_n_tmp.set_size(3, rdot.size(1));
      for (i = 0; i < c_loop_ub; i++) {
        r = _mm_loadu_pd(&rdot[3 * i]);
        flap_bound = b_vl[i];
        d = muDoubleScalarMax(flap_bound, 2.2204460492503131E-16);
        _mm_storeu_pd(&points_n_tmp[3 * i], _mm_div_pd(r, _mm_set1_pd(d)));
        points_n_tmp[3 * i + 2] = rdot[3 * i + 2] / d;
      }

      rdot.set_size(3, points_n_tmp.size(1));
      nHigh = 3 * points_n_tmp.size(1);
      for (i = 0; i < nHigh; i++) {
        rdot[i] = points_n_tmp[i];
      }
    } else {
      binary_expand_op_13(rdot, b_vl);
    }

    r7.set_size(r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      r7[i] = r14[i];
    }

    if (rdot.size(1) == 1) {
      i = r14.size(1);
    } else {
      i = rdot.size(1);
    }

    if (r14.size(1) == 1) {
      b_i = i;
    } else {
      b_i = r14.size(1);
    }

    if ((rdot.size(1) == r14.size(1)) && (r14.size(1) == i) && (r14.size(1) ==
         b_i)) {
      _mm_storeu_pd(&b_P[0], _mm_mul_pd(_mm_loadu_pd(&a->normal[0]), r1));
      b_P[2] = -a->normal[2];
      for (i = 0; i < loop_ub; i++) {
        i1 = r14[i];
        r = _mm_loadu_pd(&b_P[0]);
        r1 = _mm_loadu_pd(&rdot[3 * i]);
        d = P->geom.front.wing.area_each * qnear[i1];
        _mm_storeu_pd(&near_force[3 * r7[i]], _mm_mul_pd(_mm_set1_pd(d),
          _mm_sub_pd(_mm_mul_pd(r, _mm_set1_pd
          (detail->wings.rear_starboard.quadrature.CL_near[i1])), _mm_mul_pd(r1,
          _mm_set1_pd(detail->wings.rear_starboard.quadrature.CD_near[i1])))));
        near_force[3 * r7[i] + 2] = d * (b_P[2] *
          detail->wings.rear_starboard.quadrature.CL_near[i1] -
          detail->wings.rear_starboard.quadrature.CD_near[i1] * rdot[3 * i + 2]);
      }
    } else {
      binary_expand_op_66(near_force, r7, P, qnear, r14, a, detail, rdot);
    }

    if (b_a.size(1) == 1) {
      i = r14.size(1);
    } else {
      i = b_a.size(1);
    }

    if (offsets.size(1) == 1) {
      i1 = r14.size(1);
    } else {
      i1 = offsets.size(1);
    }

    if (i == 1) {
      nHigh = r14.size(1);
    } else {
      nHigh = i;
    }

    if (i1 == 1) {
      iStart = r14.size(1);
    } else {
      iStart = i1;
    }

    if (nHigh == 1) {
      b_i = iStart;
    } else {
      b_i = nHigh;
    }

    if ((b_a.size(1) == r14.size(1)) && (i == r14.size(1)) && (offsets.size(1) ==
         r14.size(1)) && (i1 == r14.size(1)) && (nHigh == iStart) && (r14.size(1)
         == b_i)) {
      loop_ub = r7.size(0);
      for (i = 0; i < loop_ub; i++) {
        i1 = r14[i];
        r = _mm_loadu_pd(&b_a[3 * i]);
        r1 = _mm_loadu_pd(&offsets[3 * i]);
        r2 = _mm_set1_pd(detail->wings.rear_starboard.quadrature.speed_m_s[i1]);
        d = P->geom.front.wing.area_each * qdeep[i1];
        _mm_storeu_pd(&deep_force[3 * r7[i]], _mm_mul_pd(_mm_set1_pd(d),
          _mm_add_pd(_mm_mul_pd(_mm_div_pd(r, r2), _mm_set1_pd
          (detail->wings.rear_starboard.quadrature.CL_deep[i1])), _mm_mul_pd
                     (_mm_div_pd(r1, r2), _mm_set1_pd
                      (detail->wings.rear_starboard.quadrature.CD_deep[i1])))));
        deep_force[3 * r7[i] + 2] = d * (b_a[3 * i + 2] /
          detail->wings.rear_starboard.quadrature.speed_m_s[i1] *
          detail->wings.rear_starboard.quadrature.CL_deep[i1] + offsets[3 * i +
          2] / detail->wings.rear_starboard.quadrature.speed_m_s[i1] *
          detail->wings.rear_starboard.quadrature.CD_deep[i1]);
      }
    } else {
      binary_expand_op_65(deep_force, r7, P, qdeep, r14, b_a, detail, offsets);
    }

    r11.set_size(r12.size(1));
    points_n_tmp.set_size(3, r12.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      r11[i] = r12[i];
      points_n_tmp[3 * i] = deep_force[3 * r12[i]];
      points_n_tmp[3 * i + 1] = deep_force[3 * r12[i] + 1];
      points_n_tmp[3 * i + 2] = deep_force[3 * r12[i] + 2];
    }

    for (i = 0; i < b_loop_ub; i++) {
      near_force[3 * r11[i]] = points_n_tmp[3 * i];
      near_force[3 * r11[i] + 1] = points_n_tmp[3 * i + 1];
      near_force[3 * r11[i] + 2] = points_n_tmp[3 * i + 2];
    }

    loop_ub = r14.size(1);
    points_n_tmp.set_size(3, r14.size(1));
    offsets.set_size(3, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r14[i];
      r = _mm_loadu_pd(&near_force[3 * i1]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(_mm_set1_pd
        (detail->wings.rear_starboard.quadrature.near_weight[i1]), r));
      r = _mm_loadu_pd(&deep_force[3 * i1]);
      _mm_storeu_pd(&offsets[3 * i], _mm_mul_pd(_mm_set1_pd
        (detail->wings.rear_starboard.quadrature.deep_weight[i1]), r));
      points_n_tmp[3 * i + 2] =
        detail->wings.rear_starboard.quadrature.near_weight[i1] * near_force[3 *
        i1 + 2];
      offsets[3 * i + 2] = detail->
        wings.rear_starboard.quadrature.deep_weight[i1] * deep_force[3 * i1 + 2];
    }

    if (r14.size(1) == points_n_tmp.size(1)) {
      loop_ub = r7.size(0);
      for (i = 0; i < loop_ub; i++) {
        r = _mm_loadu_pd(&points_n_tmp[3 * i]);
        r1 = _mm_loadu_pd(&offsets[3 * i]);
        d = load_weights[r14[i]];
        _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 * r7[i]],
                      _mm_mul_pd(_mm_set1_pd(d), _mm_add_pd(r, r1)));
        detail->wings.rear_starboard.quadrature.forces_b[3 * r7[i] + 2] = d *
          (points_n_tmp[3 * i + 2] + offsets[3 * i + 2]);
      }
    } else {
      binary_expand_op_10(detail, r7, load_weights, r14, points_n_tmp, offsets);
    }

    loop_ub = r14.size(1);
    b_vl.set_size(1, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r14[i];
      b_vl[i] = load_weights[i1] *
        (detail->wings.rear_starboard.quadrature.near_weight[i1] * qnear[i1] +
         detail->wings.rear_starboard.quadrature.deep_weight[i1] * qdeep[i1]) *
        P->geom.front.wing.area_each * P->geom.front.wing.chord * variation;
    }

    points_n_tmp.set_size(3, r14.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&rotations[1].f1[3]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd(b_vl[i])));
      points_n_tmp[3 * i + 2] = rotations[1].f1[5] * b_vl[i];
    }

    loop_ub = r7.size(0);
    for (i = 0; i < loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i]] =
        points_n_tmp[3 * i];
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i] + 1]
        = points_n_tmp[3 * i + 1];
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i] + 2]
        = points_n_tmp[3 * i + 2];
    }
  }

  if (P->main_wings.enable[1]) {
    i1 = vl.size(1);
    GDf.set_size(1, vl.size(1));
    for (iStart = 0; iStart < i1; iStart++) {
      GDf[iStart] = muDoubleScalarAbs(vl[3 * iStart + 1]);
    }

    if (load_weights.size(0) == 1) {
      i = vl.size(1);
    } else {
      i = load_weights.size(0);
    }

    if (i == 1) {
      nHigh = GDf.size(1);
    } else {
      nHigh = i;
    }

    if ((load_weights.size(0) == vl.size(1)) && (i == GDf.size(1)) &&
        (detail->wings.rear_starboard.quadrature.forces_b.size(1) == nHigh)) {
      loop_ub = load_weights.size(0);
      b_vl.set_size(1, load_weights.size(0));
      for (i = 0; i < loop_ub; i++) {
        b_vl[i] = load_weights[i] * 0.5 * P->env.rho *
          P->main_wings.span_drag_coefficient[1] * P->geom.front.wing.chord *
          P->geom.front.wing.thickness * vl[3 * i + 1] * GDf[i];
      }

      detail->wings.rear_starboard.quadrature.forces_b.set_size(3,
        load_weights.size(0));
      for (i = 0; i < loop_ub; i++) {
        r = _mm_loadu_pd(&rotations[1].f1[3]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 *
                          i]);
        _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 * i],
                      _mm_sub_pd(r1, _mm_add_pd(_mm_set1_pd(0.0), _mm_mul_pd(r,
          _mm_set1_pd(b_vl[i])))));
        detail->wings.rear_starboard.quadrature.forces_b[3 * i + 2] =
          detail->wings.rear_starboard.quadrature.forces_b[3 * i + 2] -
          rotations[1].f1[5] * b_vl[i];
      }
    } else {
      binary_expand_op_63(detail, rotations, load_weights, P, vl, GDf);
    }
  }

  coder::sum(detail->wings.rear_starboard.quadrature.forces_b,
             detail->wings.rear_starboard.force_b);
  coder::sum(detail->wings.rear_starboard.quadrature.intrinsic_moments_b,
             detail->wings.rear_starboard.intrinsic_moment_b);
  offsets.set_size(3, detail->wings.rear_starboard.quadrature.positions_b.size(1));
  if (detail->wings.rear_starboard.quadrature.positions_b.size(1) != 0) {
    nHigh = 3 * (detail->wings.rear_starboard.quadrature.positions_b.size(1) - 1)
      + 1;
    for (iStart = 1; iStart <= nHigh; iStart += 3) {
      b_i = iStart - 2;
      for (i1 = iStart; i1 <= b_i; i1 += 2) {
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 +
                          1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1]);
        _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1
                         + 1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 -
                          1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 +
                          1]);
        _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2,
          r3)));
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1
                         - 1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 -
                          1]);
        _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
      }

      for (i1 = iStart; i1 <= iStart; i1++) {
        d = detail->wings.rear_starboard.quadrature.positions_b[i1 + 1];
        variation = detail->wings.rear_starboard.quadrature.forces_b[i1 + 1];
        offsets[i1 - 1] = detail->wings.rear_starboard.quadrature.positions_b[i1]
          * variation - d * detail->wings.rear_starboard.quadrature.forces_b[i1];
        plane_speed = detail->wings.rear_starboard.quadrature.positions_b[i1 - 1];
        flap_bound = detail->wings.rear_starboard.quadrature.forces_b[i1 - 1];
        offsets[i1] = d * flap_bound - plane_speed * variation;
        offsets[i1 + 1] = plane_speed *
          detail->wings.rear_starboard.quadrature.forces_b[i1] -
          detail->wings.rear_starboard.quadrature.positions_b[i1] * flap_bound;
      }
    }
  }

  coder::sum(offsets, detail->wings.rear_starboard.force_moment_b);
  detail->wings.rear_starboard.distributed_moment_b[0] =
    detail->wings.rear_starboard.force_moment_b[0] -
    (detail->wings.rear_starboard.position_b[1] *
     detail->wings.rear_starboard.force_b[2] -
     detail->wings.rear_starboard.force_b[1] *
     detail->wings.rear_starboard.position_b[2]);
  detail->wings.rear_starboard.distributed_moment_b[1] =
    detail->wings.rear_starboard.force_moment_b[1] -
    (detail->wings.rear_starboard.force_b[0] *
     detail->wings.rear_starboard.position_b[2] -
     detail->wings.rear_starboard.position_b[0] *
     detail->wings.rear_starboard.force_b[2]);
  detail->wings.rear_starboard.distributed_moment_b[2] =
    detail->wings.rear_starboard.force_moment_b[2] -
    (detail->wings.rear_starboard.position_b[0] *
     detail->wings.rear_starboard.force_b[1] -
     detail->wings.rear_starboard.force_b[0] *
     detail->wings.rear_starboard.position_b[1]);
  r = _mm_loadu_pd(&detail->wings.rear_starboard.force_b[0]);
  _mm_storeu_pd(&detail->wings.rear_starboard.wrench_b[0], r);
  r = _mm_loadu_pd(&detail->wings.rear_starboard.force_moment_b[0]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.intrinsic_moment_b[0]);
  _mm_storeu_pd(&detail->wings.rear_starboard.wrench_b[3], _mm_add_pd(r, r1));
  detail->wings.rear_starboard.wrench_b[2] =
    detail->wings.rear_starboard.force_b[2];
  detail->wings.rear_starboard.wrench_b[5] =
    detail->wings.rear_starboard.force_moment_b[2] +
    detail->wings.rear_starboard.intrinsic_moment_b[2];
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));

  //  中间RK4级仍逐面元算力，仅不构建未请求的诊断数组。
  //  显示诊断沿用同一面元载荷权重和近/深水分支，不用合力模长冒充升阻力。
  qnear.set_size(1, qnear.size(1));
  loop_ub = qnear.size(1) - 1;
  iStart = (qnear.size(1) / 2) << 1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&qnear[i]);
    _mm_storeu_pd(&qnear[i], _mm_mul_pd(_mm_set1_pd(P->geom.front.wing.area_each),
      r));
  }

  for (i = iStart; i <= loop_ub; i++) {
    qnear[i] = P->geom.front.wing.area_each * qnear[i];
  }

  if (qnear.size(1) == detail->wings.rear_starboard.quadrature.CL_near.size(1))
  {
    loop_ub = qnear.size(1);
    alpha0.set_size(1, qnear.size(1));
    iStart = (qnear.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&qnear[i]);
      r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_near[i]);
      _mm_storeu_pd(&alpha0[i], _mm_mul_pd(r, r1));
    }

    for (i = iStart; i < loop_ub; i++) {
      alpha0[i] = qnear[i] * detail->wings.rear_starboard.quadrature.CL_near[i];
    }
  } else {
    binary_expand_op_8(alpha0, qnear, detail);
  }

  if (qnear.size(1) == detail->wings.rear_starboard.quadrature.CD_near.size(1))
  {
    loop_ub = qnear.size(1) - 1;
    qnear.set_size(1, qnear.size(1));
    iStart = (qnear.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&qnear[i]);
      r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CD_near[i]);
      _mm_storeu_pd(&qnear[i], _mm_mul_pd(r, r1));
    }

    for (i = iStart; i <= loop_ub; i++) {
      qnear[i] = qnear[i] * detail->wings.rear_starboard.quadrature.CD_near[i];
    }
  } else {
    binary_expand_op_7(qnear, detail);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r12[i];
    alpha0[i1] = P->geom.front.wing.area_each * qdeep[i1] *
      detail->wings.rear_starboard.quadrature.CL_deep[i1];
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r12[i];
    qnear[i1] = P->geom.front.wing.area_each * qdeep[i1] *
      detail->wings.rear_starboard.quadrature.CD_deep[i1];
  }

  if (detail->wings.rear_starboard.quadrature.deep_weight.size(1) == qdeep.size
      (1)) {
    loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1) - 1;
    qdeep.set_size(1, detail->wings.rear_starboard.quadrature.deep_weight.size(1));
    iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
      1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
      r1 = _mm_loadu_pd(&qdeep[i]);
      _mm_storeu_pd(&qdeep[i], _mm_mul_pd(_mm_mul_pd(r, _mm_set1_pd
        (P->geom.front.wing.area_each)), r1));
    }

    for (i = iStart; i <= loop_ub; i++) {
      qdeep[i] = detail->wings.rear_starboard.quadrature.deep_weight[i] *
        P->geom.front.wing.area_each * qdeep[i];
    }
  } else {
    binary_expand_op_60(qdeep, detail, P);
  }

  if (detail->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
    i = alpha0.size(1);
  } else {
    i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  }

  if (qdeep.size(1) == 1) {
    i1 = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  } else {
    i1 = qdeep.size(1);
  }

  if (i == 1) {
    b_i = i1;
  } else {
    b_i = i;
  }

  if ((detail->wings.rear_starboard.quadrature.near_weight.size(1) ==
       alpha0.size(1)) && (qdeep.size(1) ==
       detail->wings.rear_starboard.quadrature.CL_deep.size(1)) && (i == i1) &&
      (load_weights.size(0) == b_i)) {
    loop_ub = load_weights.size(0);
    alpha0.set_size(1, load_weights.size(0));
    iStart = (load_weights.size(0) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i]);
      r1 = _mm_loadu_pd(&alpha0[i]);
      r2 = _mm_loadu_pd(&qdeep[i]);
      r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_deep[i]);
      r9 = _mm_loadu_pd(&load_weights[i]);
      _mm_storeu_pd(&alpha0[i], _mm_mul_pd(r9, _mm_add_pd(_mm_mul_pd(r, r1),
        _mm_mul_pd(r2, r3))));
    }

    for (i = iStart; i < loop_ub; i++) {
      alpha0[i] = load_weights[i] *
        (detail->wings.rear_starboard.quadrature.near_weight[i] * alpha0[i] +
         qdeep[i] * detail->wings.rear_starboard.quadrature.CL_deep[i]);
    }
  } else {
    binary_expand_op_5(alpha0, load_weights, detail, qdeep);
  }

  if (detail->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
    i = qnear.size(1);
  } else {
    i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  }

  if (qdeep.size(1) == 1) {
    i1 = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
  } else {
    i1 = qdeep.size(1);
  }

  if (i == 1) {
    nHigh = i1;
  } else {
    nHigh = i;
  }

  if ((detail->wings.rear_starboard.quadrature.near_weight.size(1) == qnear.size
       (1)) && (qdeep.size(1) ==
                detail->wings.rear_starboard.quadrature.CD_deep.size(1)) && (i ==
       i1) && (load_weights.size(0) == nHigh)) {
    loop_ub = load_weights.size(0);
    qnear.set_size(1, load_weights.size(0));
    iStart = (load_weights.size(0) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i]);
      r1 = _mm_loadu_pd(&qnear[i]);
      r2 = _mm_loadu_pd(&qdeep[i]);
      r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CD_deep[i]);
      r9 = _mm_loadu_pd(&load_weights[i]);
      _mm_storeu_pd(&qnear[i], _mm_mul_pd(r9, _mm_add_pd(_mm_mul_pd(r, r1),
        _mm_mul_pd(r2, r3))));
    }

    for (i = iStart; i < loop_ub; i++) {
      qnear[i] = load_weights[i] *
        (detail->wings.rear_starboard.quadrature.near_weight[i] * qnear[i] +
         qdeep[i] * detail->wings.rear_starboard.quadrature.CD_deep[i]);
    }
  } else {
    binary_expand_op_4(qnear, load_weights, detail, qdeep);
  }

  nHigh = active.size(1);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (!active[i]) {
      iStart++;
    }
  }

  r15.set_size(1, iStart);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (!active[i]) {
      r15[iStart] = i;
      iStart++;
    }
  }

  loop_ub_tmp = r15.size(1) - 1;
  for (i = 0; i <= loop_ub_tmp; i++) {
    alpha0[r15[i]] = 0.0;
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    qnear[r15[i]] = 0.0;
  }

  if ((detail->wings.rear_starboard.wet_geometry.wet_fraction > 0.0) &&
      (detail->wings.rear_starboard.wet_geometry.wet_fraction < 1.0)) {
    c_quadratureP_main_wings_integr = true;
  } else {
    c_quadratureP_main_wings_integr = false;
  }

  loop_ub = load_weights.size(0);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  variation = average(detail->wings.rear_starboard.quadrature.near_weight, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  plane_speed = average(detail->wings.rear_starboard.quadrature.deep_weight,
                        b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  flap_bound = average(detail->wings.rear_starboard.quadrature.speed_m_s, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  Ldelta = average(detail->wings.rear_starboard.quadrature.alpha_rad, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  theta_f = average(CLmean, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  K = average(CDmean, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(flap_response, b_vl, detail->wings.rear_starboard.near_flap_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(detail->wings.rear_starboard.quadrature.near_wave_response, b_vl,
          detail->wings.rear_starboard.near_wave_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(detail->wings.rear_starboard.quadrature.deep_wave_response, b_vl,
          detail->wings.rear_starboard.deep_wave_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_height_m = average(detail->wings.rear_starboard.quadrature.CL_near, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_amplitude_m = average(detail->wings.rear_starboard.quadrature.CD_near,
    b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_absolute_omega_rad_s = average
    (detail->wings.rear_starboard.quadrature.CL_deep, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  info_CD_deep = average(detail->wings.rear_starboard.quadrature.CD_deep, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  info_encounter_omega_rad_s = average(encounter, b_vl);
  if (load_weights.size(0) == near_force.size(1)) {
    loop_ub = near_force.size(1);
    points_n_tmp.set_size(3, near_force.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&near_force[3 * i]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd
        (load_weights[i])));
      points_n_tmp[3 * i + 2] = near_force[3 * i + 2] * load_weights[i];
    }

    coder::sum(points_n_tmp, detail->wings.rear_starboard.near_force_b);
  } else {
    binary_expand_op_3(detail, near_force, load_weights);
  }

  if (load_weights.size(0) == deep_force.size(1)) {
    loop_ub = deep_force.size(1);
    points_n_tmp.set_size(3, deep_force.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&deep_force[3 * i]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd
        (load_weights[i])));
      points_n_tmp[3 * i + 2] = deep_force[3 * i + 2] * load_weights[i];
    }

    coder::sum(points_n_tmp, detail->wings.rear_starboard.deep_force_b);
  } else {
    binary_expand_op_2(detail, deep_force, load_weights);
  }

  if (outside.size(1) == r5.size(1)) {
    loop_ub = outside.size(1);
    b_outside.set_size(1, outside.size(1));
    for (i = 0; i < loop_ub; i++) {
      b_outside[i] = (outside[i] && r5[i]);
    }

    crosses_branch = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= b_outside.size(1))) {
      if (b_outside[nHigh - 1]) {
        crosses_branch = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
  } else {
    crosses_branch = binary_expand_op_1(outside, r5);
  }

  if (detail->wings.rear_starboard.quadrature.h_over_c.size(1) == r5.size(1)) {
    loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
    b_outside.set_size(1, detail->wings.rear_starboard.quadrature.h_over_c.size
                       (1));
    for (i = 0; i < loop_ub; i++) {
      d = detail->wings.rear_starboard.quadrature.h_over_c[i];
      b_outside[i] = (((d < P->main_wings.report_hc_range[0]) || (d >
        P->main_wings.report_hc_range[1])) && r5[i]);
    }

    info_outside_report_depth = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= b_outside.size(1))) {
      if (b_outside[nHigh - 1]) {
        info_outside_report_depth = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
  } else {
    info_outside_report_depth = binary_expand_op(detail, P, r5);
  }

  loop_ub = load_weights.size(0);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  nHigh = 0;
  i = r5.size(1);
  for (iStart = 0; iStart < i; iStart++) {
    if (r5[iStart]) {
      nHigh++;
    }
  }

  b_loop_ub = area_weights.size(0);
  detail->wings.rear_starboard.quadrature.area_weights.set_size(1,
    area_weights.size(0));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.area_weights[i] = area_weights[i];
  }

  detail->wings.rear_starboard.quadrature.load_weights.set_size(1,
    load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.load_weights[i] = load_weights[i];
  }

  for (i = 0; i < 6; i++) {
    detail->wings.front_starboard.wrench_b[i] =
      detail->wings.rear_starboard.wrench_b[i];
  }

  detail->wings.front_starboard.lift_N = coder::sum(alpha0);
  detail->wings.front_starboard.drag_N = coder::sum(qnear);
  detail->wings.front_starboard.force_b[0] =
    detail->wings.rear_starboard.force_b[0];
  detail->wings.front_starboard.intrinsic_moment_b[0] =
    detail->wings.rear_starboard.intrinsic_moment_b[0];
  detail->wings.front_starboard.position_b[0] =
    detail->wings.rear_starboard.position_b[0];
  detail->wings.front_starboard.force_moment_b[0] =
    detail->wings.rear_starboard.force_moment_b[0];
  detail->wings.front_starboard.distributed_moment_b[0] =
    detail->wings.rear_starboard.distributed_moment_b[0];
  detail->wings.front_starboard.force_b[1] =
    detail->wings.rear_starboard.force_b[1];
  detail->wings.front_starboard.intrinsic_moment_b[1] =
    detail->wings.rear_starboard.intrinsic_moment_b[1];
  detail->wings.front_starboard.position_b[1] =
    detail->wings.rear_starboard.position_b[1];
  detail->wings.front_starboard.force_moment_b[1] =
    detail->wings.rear_starboard.force_moment_b[1];
  detail->wings.front_starboard.distributed_moment_b[1] =
    detail->wings.rear_starboard.distributed_moment_b[1];
  detail->wings.front_starboard.force_b[2] =
    detail->wings.rear_starboard.force_b[2];
  detail->wings.front_starboard.intrinsic_moment_b[2] =
    detail->wings.rear_starboard.intrinsic_moment_b[2];
  detail->wings.front_starboard.position_b[2] =
    detail->wings.rear_starboard.position_b[2];
  detail->wings.front_starboard.force_moment_b[2] =
    detail->wings.rear_starboard.force_moment_b[2];
  detail->wings.front_starboard.distributed_moment_b[2] =
    detail->wings.rear_starboard.distributed_moment_b[2];
  detail->wings.front_starboard.depth_m = reference_depth;
  detail->wings.front_starboard.h_over_c = reference_depth /
    P->geom.front.wing.chord;
  detail->wings.front_starboard.wet_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.front_starboard.wet_area_m2 = P->geom.front.wing.area_each *
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.front_starboard.wet_load_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_load_fraction;
  detail->wings.front_starboard.near_weight = variation;
  detail->wings.front_starboard.deep_weight = plane_speed;
  detail->wings.front_starboard.speed_m_s = flap_bound;
  detail->wings.front_starboard.alpha_rad = Ldelta;
  detail->wings.front_starboard.delta_rad = delta;
  detail->wings.front_starboard.delta_mean_rad = delta0;
  detail->wings.front_starboard.delta_amplitude_rad = delta_a;
  detail->wings.front_starboard.aspect_ratio = AR_tmp;
  detail->wings.front_starboard.lift_slope_per_rad = slope;
  detail->wings.front_starboard.flap_effectiveness = effectiveness;
  detail->wings.front_starboard.CL_mean_near = theta_f;
  detail->wings.front_starboard.CD_mean_near = K;
  detail->wings.front_starboard.near_flap_response[0] =
    detail->wings.rear_starboard.near_flap_response[0];
  detail->wings.front_starboard.near_wave_response[0] =
    detail->wings.rear_starboard.near_wave_response[0];
  detail->wings.front_starboard.deep_wave_response[0] =
    detail->wings.rear_starboard.deep_wave_response[0];
  detail->wings.front_starboard.near_flap_response[1] =
    detail->wings.rear_starboard.near_flap_response[1];
  detail->wings.front_starboard.near_wave_response[1] =
    detail->wings.rear_starboard.near_wave_response[1];
  detail->wings.front_starboard.deep_wave_response[1] =
    detail->wings.rear_starboard.deep_wave_response[1];
  detail->wings.front_starboard.CL_near = wave_height_m;
  detail->wings.front_starboard.CD_near = wave_amplitude_m;
  detail->wings.front_starboard.CL_deep = wave_absolute_omega_rad_s;
  detail->wings.front_starboard.CD_deep = info_CD_deep;
  detail->wings.front_starboard.wave_phase_rad = wave_phase_rad;
  detail->wings.front_starboard.encounter_omega_rad_s =
    info_encounter_omega_rad_s;
  detail->wings.front_starboard.near_force_b[0] =
    detail->wings.rear_starboard.near_force_b[0];
  detail->wings.front_starboard.deep_force_b[0] =
    detail->wings.rear_starboard.deep_force_b[0];
  detail->wings.front_starboard.near_force_b[1] =
    detail->wings.rear_starboard.near_force_b[1];
  detail->wings.front_starboard.deep_force_b[1] =
    detail->wings.rear_starboard.deep_force_b[1];
  detail->wings.front_starboard.near_force_b[2] =
    detail->wings.rear_starboard.near_force_b[2];
  detail->wings.front_starboard.deep_force_b[2] =
    detail->wings.rear_starboard.deep_force_b[2];
  detail->wings.front_starboard.empirical_fallback = crosses_branch;
  detail->wings.front_starboard.partial_immersion_unvalidated =
    c_quadratureP_main_wings_integr;
  detail->wings.front_starboard.outside_report_depth = info_outside_report_depth;
  detail->wings.front_starboard.provisional_parameters = true;
  detail->wings.front_starboard.near_data_marked_calibrated =
    P->main_wings.near.calibrated;
  detail->wings.front_starboard.reference_speed_m_s = average(Uref, b_vl);
  detail->wings.front_starboard.integration_points = info_integration_points;
  detail->wings.front_starboard.load_evaluation_points = nHigh;
  detail->wings.front_starboard.wet_geometry.wet_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.front_starboard.wet_geometry.wet_load_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_load_fraction;
  detail->wings.front_starboard.wet_geometry.wet_centroid_local_m[0] =
    detail->wings.rear_starboard.wet_geometry.wet_centroid_local_m[0];
  detail->wings.front_starboard.wet_geometry.load_centroid_local_m[0] =
    detail->wings.rear_starboard.wet_geometry.load_centroid_local_m[0];
  detail->wings.front_starboard.wet_geometry.wet_centroid_local_m[1] =
    detail->wings.rear_starboard.wet_geometry.wet_centroid_local_m[1];
  detail->wings.front_starboard.wet_geometry.load_centroid_local_m[1] =
    detail->wings.rear_starboard.wet_geometry.load_centroid_local_m[1];
  detail->wings.front_starboard.wet_geometry.shallowest_depth_m =
    detail->wings.rear_starboard.wet_geometry.shallowest_depth_m;
  detail->wings.front_starboard.wet_geometry.deepest_depth_m =
    detail->wings.rear_starboard.wet_geometry.deepest_depth_m;
  detail->wings.front_starboard.wet_geometry.chord_load_power =
    detail->wings.rear_starboard.wet_geometry.chord_load_power;
  detail->wings.front_starboard.wet_geometry.c_wave_surface_linearized_per_c =
    detail->wings.rear_starboard.wet_geometry.c_wave_surface_linearized_per_c;
  detail->wings.front_starboard.quadrature.positions_b.set_size(3,
    detail->wings.rear_starboard.quadrature.positions_b.size(1));
  loop_ub_tmp = 3 * detail->wings.rear_starboard.quadrature.positions_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_starboard.quadrature.positions_b[i] =
      detail->wings.rear_starboard.quadrature.positions_b[i];
  }

  detail->wings.front_starboard.quadrature.area_weights.set_size(1,
    detail->wings.front_starboard.quadrature.area_weights.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.area_weights.size(1);
  detail->wings.front_starboard.quadrature.area_weights.set_size
    (detail->wings.front_starboard.quadrature.area_weights.size(0),
     detail->wings.rear_starboard.quadrature.area_weights.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.area_weights[i] =
      detail->wings.rear_starboard.quadrature.area_weights[i];
  }

  detail->wings.front_starboard.quadrature.load_weights.set_size(1,
    detail->wings.front_starboard.quadrature.load_weights.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.load_weights.size(1);
  detail->wings.front_starboard.quadrature.load_weights.set_size
    (detail->wings.front_starboard.quadrature.load_weights.size(0),
     detail->wings.rear_starboard.quadrature.load_weights.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.load_weights[i] =
      detail->wings.rear_starboard.quadrature.load_weights[i];
  }

  detail->wings.front_starboard.quadrature.forces_b.set_size(3,
    detail->wings.rear_starboard.quadrature.forces_b.size(1));
  loop_ub_tmp = 3 * detail->wings.rear_starboard.quadrature.forces_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_starboard.quadrature.forces_b[i] =
      detail->wings.rear_starboard.quadrature.forces_b[i];
  }

  detail->wings.front_starboard.quadrature.intrinsic_moments_b.set_size(3,
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b.size(1));
  loop_ub_tmp = 3 *
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_starboard.quadrature.intrinsic_moments_b[i] =
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[i];
  }

  detail->wings.front_starboard.quadrature.depth_m.set_size(1,
    detail->wings.front_starboard.quadrature.depth_m.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.depth_m.size(1);
  detail->wings.front_starboard.quadrature.depth_m.set_size
    (detail->wings.front_starboard.quadrature.depth_m.size(0),
     detail->wings.rear_starboard.quadrature.depth_m.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.depth_m[i] =
      detail->wings.rear_starboard.quadrature.depth_m[i];
  }

  detail->wings.front_starboard.quadrature.h_over_c.set_size(1,
    detail->wings.front_starboard.quadrature.h_over_c.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
  detail->wings.front_starboard.quadrature.h_over_c.set_size
    (detail->wings.front_starboard.quadrature.h_over_c.size(0),
     detail->wings.rear_starboard.quadrature.h_over_c.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.h_over_c[i] =
      detail->wings.rear_starboard.quadrature.h_over_c[i];
  }

  detail->wings.front_starboard.quadrature.near_weight.set_size(1,
    detail->wings.front_starboard.quadrature.near_weight.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  detail->wings.front_starboard.quadrature.near_weight.set_size
    (detail->wings.front_starboard.quadrature.near_weight.size(0),
     detail->wings.rear_starboard.quadrature.near_weight.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.near_weight[i] =
      detail->wings.rear_starboard.quadrature.near_weight[i];
  }

  detail->wings.front_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.front_starboard.quadrature.deep_weight.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1);
  detail->wings.front_starboard.quadrature.deep_weight.set_size
    (detail->wings.front_starboard.quadrature.deep_weight.size(0),
     detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.deep_weight[i] =
      detail->wings.rear_starboard.quadrature.deep_weight[i];
  }

  detail->wings.front_starboard.quadrature.speed_m_s.set_size(1,
    detail->wings.front_starboard.quadrature.speed_m_s.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.speed_m_s.size(1);
  detail->wings.front_starboard.quadrature.speed_m_s.set_size
    (detail->wings.front_starboard.quadrature.speed_m_s.size(0),
     detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.speed_m_s[i] =
      detail->wings.rear_starboard.quadrature.speed_m_s[i];
  }

  detail->wings.front_starboard.quadrature.alpha_rad.set_size(1,
    detail->wings.front_starboard.quadrature.alpha_rad.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.alpha_rad.size(1);
  detail->wings.front_starboard.quadrature.alpha_rad.set_size
    (detail->wings.front_starboard.quadrature.alpha_rad.size(0),
     detail->wings.rear_starboard.quadrature.alpha_rad.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.alpha_rad[i] =
      detail->wings.rear_starboard.quadrature.alpha_rad[i];
  }

  detail->wings.front_starboard.quadrature.wave_phase_rad.set_size(1,
    detail->wings.front_starboard.quadrature.wave_phase_rad.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1);
  detail->wings.front_starboard.quadrature.wave_phase_rad.set_size
    (detail->wings.front_starboard.quadrature.wave_phase_rad.size(0),
     detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.wave_phase_rad[i] =
      detail->wings.rear_starboard.quadrature.wave_phase_rad[i];
  }

  detail->wings.front_starboard.quadrature.CL_near.set_size(1,
    detail->wings.front_starboard.quadrature.CL_near.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CL_near.size(1);
  detail->wings.front_starboard.quadrature.CL_near.set_size
    (detail->wings.front_starboard.quadrature.CL_near.size(0),
     detail->wings.rear_starboard.quadrature.CL_near.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.CL_near[i] =
      detail->wings.rear_starboard.quadrature.CL_near[i];
  }

  detail->wings.front_starboard.quadrature.CD_near.set_size(1,
    detail->wings.front_starboard.quadrature.CD_near.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CD_near.size(1);
  detail->wings.front_starboard.quadrature.CD_near.set_size
    (detail->wings.front_starboard.quadrature.CD_near.size(0),
     detail->wings.rear_starboard.quadrature.CD_near.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.CD_near[i] =
      detail->wings.rear_starboard.quadrature.CD_near[i];
  }

  detail->wings.front_starboard.quadrature.CL_deep.set_size(1,
    detail->wings.front_starboard.quadrature.CL_deep.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  detail->wings.front_starboard.quadrature.CL_deep.set_size
    (detail->wings.front_starboard.quadrature.CL_deep.size(0),
     detail->wings.rear_starboard.quadrature.CL_deep.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.CL_deep[i] =
      detail->wings.rear_starboard.quadrature.CL_deep[i];
  }

  detail->wings.front_starboard.quadrature.CD_deep.set_size(1,
    detail->wings.front_starboard.quadrature.CD_deep.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
  detail->wings.front_starboard.quadrature.CD_deep.set_size
    (detail->wings.front_starboard.quadrature.CD_deep.size(0),
     detail->wings.rear_starboard.quadrature.CD_deep.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.front_starboard.quadrature.CD_deep[i] =
      detail->wings.rear_starboard.quadrature.CD_deep[i];
  }

  detail->wings.front_starboard.quadrature.near_wave_response.set_size(2,
    detail->wings.rear_starboard.quadrature.near_wave_response.size(1));
  loop_ub_tmp = detail->wings.rear_starboard.quadrature.near_wave_response.size
    (1) << 1;
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_starboard.quadrature.near_wave_response[i] =
      detail->wings.rear_starboard.quadrature.near_wave_response[i];
  }

  detail->wings.front_starboard.quadrature.deep_wave_response.set_size(2,
    detail->wings.rear_starboard.quadrature.deep_wave_response.size(1));
  loop_ub_tmp = detail->wings.rear_starboard.quadrature.deep_wave_response.size
    (1) << 1;
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.front_starboard.quadrature.deep_wave_response[i] =
      detail->wings.rear_starboard.quadrature.deep_wave_response[i];
  }

  Ldelta = P->geom.rear.wing.span / 2.0;
  b_P[0] = P->main_wings.quarter_chord_offset_c[2] * P->geom.rear.wing.chord;

  //  Resolve strong local-flow gradients with the original dense rule.
  c_quadratureP_main_wings_integr = P->main_wings.integration.strip_enable;
  detail->wings.rear_starboard.force_moment_b[0] = (a->nu_r[0] +
    (a->geometry.r_rwl[2] * a->nu[4] - a->geometry.r_rwl[1] * a->nu[5])) +
    a->geometry.rdot_rwl[0];
  detail->wings.rear_starboard.force_moment_b[1] = (a->nu_r[1] +
    (a->geometry.r_rwl[0] * a->nu[5] - a->geometry.r_rwl[2] * a->nu[3])) +
    a->geometry.rdot_rwl[1];
  detail->wings.rear_starboard.force_moment_b[2] = (a->nu_r[2] +
    (a->geometry.r_rwl[1] * a->nu[3] - a->geometry.r_rwl[0] * a->nu[4])) +
    a->geometry.rdot_rwl[2];
  for (i = 0; i < 3; i++) {
    d = positions[i + 6];
    detail->wings.rear_starboard.intrinsic_moment_b[i] = d;
    detail->wings.rear_starboard.position_b[i] = d + ((rotations[2].f1[i] * b_P
      [0] + rotations[2].f1[i + 3] * 0.0) + rotations[2].f1[i + 6] * 0.0);
    detail->wings.rear_starboard.force_b[i] = a->nu[i + 3];
  }

  if (P->geom.rear.wing.chord_follows_arm) {
    detail->wings.rear_starboard.force_b[0] = a->nu[3];
    detail->wings.rear_starboard.force_b[1] = a->fold_rates[1] + a->nu[4];
    detail->wings.rear_starboard.force_b[2] = a->nu[5];
  }

  variation_tmp = muDoubleScalarHypot(P->geom.rear.wing.chord, Ldelta);
  variation = coder::b_norm(detail->wings.rear_starboard.force_b) *
    variation_tmp / 2.0;
  for (i = 0; i < 3; i++) {
    detail->wings.rear_starboard.force_b[i] = 0.0;
    detail->wings.rear_starboard.force_b[i] += rotations[2].f1[3 * i] *
      detail->wings.rear_starboard.force_moment_b[0];
    detail->wings.rear_starboard.force_b[i] += rotations[2].f1[3 * i + 1] *
      detail->wings.rear_starboard.force_moment_b[1];
    detail->wings.rear_starboard.force_b[i] += rotations[2].f1[3 * i + 2] *
      detail->wings.rear_starboard.force_moment_b[2];
  }

  plane_speed = muDoubleScalarHypot(detail->wings.rear_starboard.force_b[0],
    detail->wings.rear_starboard.force_b[2]);
  flap_bound = 0.017453292519943295 * muDoubleScalarAbs(command->main_flap_deg[2]);
  if (b) {
    flap_bound += 0.017453292519943295 * P->main_wings.flap.amplitude_deg[2];
  }

  if ((variation > 0.0) && ((muDoubleScalarAbs(muDoubleScalarAbs
         (muDoubleScalarAtan2(detail->wings.rear_starboard.force_b[2],
           detail->wings.rear_starboard.force_b[0]) -
          P->main_wings.alpha_zero_rad[2]) - P->main_wings.alpha_limit_rad[2]) <=
        muDoubleScalarAsin(muDoubleScalarMin(variation / muDoubleScalarMax
          (plane_speed, 2.2204460492503131E-16), 1.0)) + flap_bound) ||
       (detail->wings.rear_starboard.force_b[0] <= variation) ||
       (muDoubleScalarAbs(plane_speed - P->main_wings.min_speed_m_s) <=
        variation))) {
    crosses_branch = true;
  } else {
    crosses_branch = false;
  }

  if ((variation > P->main_wings.integration.velocity_variation_limit *
       muDoubleScalarMax(coder::b_norm
                         (detail->wings.rear_starboard.force_moment_b),
                         P->main_wings.min_speed_m_s)) || crosses_branch) {
    c_quadratureP_main_wings_integr = false;
  }

  std::copy(&rotations[2].f1[0], &rotations[2].f1[9], &dv[0]);
  b_P[0] = positions[6];
  b_P[1] = positions[7];
  b_P[2] = positions[8];
  std::copy(&state[0], &state[12], &b_state[0]);
  c_P[0] = P->wave.direction_n[0];
  c_P[1] = P->wave.direction_n[1];
  c_P[2] = P->wave.direction_n[2];
  d_P[0] = P->wave.reference_position_n[0];
  d_P[1] = P->wave.reference_position_n[1];
  d_P[2] = P->wave.reference_position_n[2];
  auv_main_quadrature_compiled(P->geom.rear.wing.span, P->geom.rear.wing.chord,
    P->geom.rear.wing.thickness, dv, b_P, b_state,
    c_quadratureP_main_wings_integr,
    P->main_wings.integration.chord_subdivisions,
    P->main_wings.integration.span_subdivisions, P->buoy.waterline_depth,
    P->surface.enable, P->wave.height_m, P->wave.period_s, P->wave.wavelength_m,
    c_P, P->wave.phase0_rad, d_P, P->wave.reference_time_s, b_time,
    P->main_wings.quarter_chord_offset_c[2], local, area_weights, load_weights,
    detail->wings.rear_starboard.wet_geometry);
  info_integration_points = local.size(0);
  if (local.size(0) == 0) {
    local.set_size(1, 2);
    local[0] = 0.0;
    local[1] = 0.0;
    area_weights.set_size(1);
    area_weights[0] = 0.0;
    load_weights.set_size(1);
    load_weights[0] = 0.0;

    //  仅供离水诊断，不产生载荷。
  }

  loop_ub = local.size(0);
  flap_response.set_size(2, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    flap_response[2 * i] = local[i];
    flap_response[2 * i + 1] = local[i + local.size(0)];
  }

  b_flap_response.set_size(3, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    for (i1 = 0; i1 < 2; i1++) {
      b_flap_response[i1 + b_flap_response.size(0) * i] = flap_response[i1 + 2 *
        i];
    }

    b_flap_response[b_flap_response.size(0) * i + 2] = 0.0;
  }

  coder::internal::blas::mtimes(rotations[2].f1, b_flap_response, offsets);
  b_loop_ub = offsets.size(1);
  detail->wings.rear_starboard.quadrature.positions_b.set_size(3, offsets.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.intrinsic_moment_b[0]);
    r1 = _mm_loadu_pd(&offsets[3 * i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.positions_b[3 * i],
                  _mm_add_pd(r, r1));
    detail->wings.rear_starboard.quadrature.positions_b[3 * i + 2] =
      detail->wings.rear_starboard.intrinsic_moment_b[2] + offsets[3 * i + 2];
  }

  coder::repmat(&rates[6], static_cast<real_T>(local.size(0)), rdot);
  if (P->geom.rear.wing.chord_follows_arm) {
    b_P[0] = 0.0;
    b_P[1] = a->fold_rates[1];
    b_P[2] = 0.0;
    coder::repmat(b_P, static_cast<real_T>(local.size(0)), b_a);
    points_n_tmp.set_size(3, b_a.size(1));
    if (b_a.size(1) != 0) {
      nHigh = 3 * (b_a.size(1) - 1) + 1;
      for (iStart = 1; iStart <= nHigh; iStart += 3) {
        b_i = iStart - 2;
        for (i1 = iStart; i1 <= b_i; i1 += 2) {
          r = _mm_loadu_pd(&b_a[i1]);
          r1 = _mm_loadu_pd(&offsets[i1 + 1]);
          r2 = _mm_loadu_pd(&b_a[i1 + 1]);
          r3 = _mm_loadu_pd(&offsets[i1]);
          _mm_storeu_pd(&points_n_tmp[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&b_a[i1 + 1]);
          r1 = _mm_loadu_pd(&offsets[i1 - 1]);
          r2 = _mm_loadu_pd(&b_a[i1 - 1]);
          r3 = _mm_loadu_pd(&offsets[i1 + 1]);
          _mm_storeu_pd(&points_n_tmp[i1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&b_a[i1 - 1]);
          r1 = _mm_loadu_pd(&offsets[i1]);
          r2 = _mm_loadu_pd(&b_a[i1]);
          r3 = _mm_loadu_pd(&offsets[i1 - 1]);
          _mm_storeu_pd(&points_n_tmp[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
        }

        for (i1 = iStart; i1 <= iStart; i1++) {
          d = b_a[i1 + 1];
          variation = offsets[i1 + 1];
          points_n_tmp[i1 - 1] = b_a[i1] * variation - d * offsets[i1];
          plane_speed = b_a[i1 - 1];
          flap_bound = offsets[i1 - 1];
          points_n_tmp[i1] = d * flap_bound - plane_speed * variation;
          points_n_tmp[i1 + 1] = plane_speed * offsets[i1] - b_a[i1] *
            flap_bound;
        }
      }
    }

    if (rdot.size(1) == points_n_tmp.size(1)) {
      b_loop_ub = 3 * rdot.size(1);
      rdot.set_size(3, rdot.size(1));
      iStart = (b_loop_ub / 2) << 1;
      b_i = iStart - 2;
      for (i = 0; i <= b_i; i += 2) {
        r = _mm_loadu_pd(&rdot[i]);
        r1 = _mm_loadu_pd(&points_n_tmp[i]);
        _mm_storeu_pd(&rdot[i], _mm_add_pd(r, r1));
      }

      for (i = iStart; i < b_loop_ub; i++) {
        rdot[i] = rdot[i] + points_n_tmp[i];
      }
    } else {
      plus(rdot, points_n_tmp);
    }
  }

  coder::repmat(&a->nu[3], static_cast<real_T>(local.size(0)), b_a);
  offsets.set_size(3, b_a.size(1));
  if (b_a.size(1) != 0) {
    nHigh = 3 * (b_a.size(1) - 1) + 1;
    for (iStart = 1; iStart <= nHigh; iStart += 3) {
      b_i = iStart - 2;
      for (i1 = iStart; i1 <= b_i; i1 += 2) {
        r = _mm_loadu_pd(&b_a[i1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        r2 = _mm_loadu_pd(&b_a[i1 + 1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
        r = _mm_loadu_pd(&b_a[i1 + 1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        r2 = _mm_loadu_pd(&b_a[i1 - 1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2,
          r3)));
        r = _mm_loadu_pd(&b_a[i1 - 1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        r2 = _mm_loadu_pd(&b_a[i1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
      }

      for (i1 = iStart; i1 <= iStart; i1++) {
        d = b_a[i1 + 1];
        variation = detail->wings.rear_starboard.quadrature.positions_b[i1 + 1];
        offsets[i1 - 1] = b_a[i1] * variation - d *
          detail->wings.rear_starboard.quadrature.positions_b[i1];
        plane_speed = b_a[i1 - 1];
        flap_bound = detail->wings.rear_starboard.quadrature.positions_b[i1 - 1];
        offsets[i1] = d * flap_bound - plane_speed * variation;
        offsets[i1 + 1] = plane_speed *
          detail->wings.rear_starboard.quadrature.positions_b[i1] - b_a[i1] *
          flap_bound;
      }
    }
  }

  if (offsets.size(1) == rdot.size(1)) {
    b_loop_ub = rdot.size(1);
    b_a.set_size(3, rdot.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      r = _mm_loadu_pd(&center_velocity_tmp[0]);
      r1 = _mm_loadu_pd(&offsets[3 * i]);
      r2 = _mm_loadu_pd(&rdot[3 * i]);
      _mm_storeu_pd(&b_a[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
      b_a[3 * i + 2] = (center_velocity_tmp[2] + offsets[3 * i + 2]) + rdot[3 *
        i + 2];
    }

    b_loop_ub = b_a.size(1);
    offsets.set_size(3, b_a.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      offsets[3 * i] = b_a[3 * i];
      offsets[3 * i + 1] = b_a[3 * i + 1];
      offsets[3 * i + 2] = b_a[3 * i + 2];
    }

    coder::internal::blas::b_mtimes(rotations[2].f1, offsets, vl);
  } else {
    binary_expand_op_53(vl, rotations, center_velocity_tmp, offsets, rdot);
  }

  b_loop_ub = vl.size(1);
  b_vl.set_size(1, vl.size(1));
  alpha0.set_size(1, vl.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    b_vl[i] = vl[3 * i];
    alpha0[i] = vl[3 * i + 2];
  }

  b_i = b_vl.size(1);
  nHigh = alpha0.size(1);
  i = muIntScalarMin_sint32(b_i, nHigh);
  detail->wings.rear_starboard.quadrature.speed_m_s.set_size(1, i);
  for (iStart = 0; iStart < i; iStart++) {
    detail->wings.rear_starboard.quadrature.speed_m_s[iStart] =
      muDoubleScalarHypot(b_vl[iStart], alpha0[iStart]);
  }

  b_vl.set_size(1, vl.size(1));
  alpha0.set_size(1, vl.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    b_vl[i] = vl[3 * i + 2];
    alpha0[i] = vl[3 * i];
  }

  b_i = b_vl.size(1);
  nHigh = alpha0.size(1);
  i = muIntScalarMin_sint32(b_i, nHigh);
  detail->wings.rear_starboard.quadrature.alpha_rad.set_size(1, i);
  for (iStart = 0; iStart < i; iStart++) {
    detail->wings.rear_starboard.quadrature.alpha_rad[iStart] =
      muDoubleScalarAtan2(b_vl[iStart], alpha0[iStart]);
  }

  coder::internal::blas::c_mtimes(a->R,
    detail->wings.rear_starboard.quadrature.positions_b, offsets);
  b_loop_ub = offsets.size(1);
  points_n_tmp.set_size(3, offsets.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    r = _mm_loadu_pd(&b_points_n_tmp[0]);
    r1 = _mm_loadu_pd(&offsets[3 * i]);
    _mm_storeu_pd(&points_n_tmp[3 * i], _mm_add_pd(r, r1));
    points_n_tmp[3 * i + 2] = b_points_n_tmp[2] + offsets[3 * i + 2];
  }

  b_loop_ub = points_n_tmp.size(1);
  offsets.set_size(3, points_n_tmp.size(1));
  loop_ub_tmp = 3 * points_n_tmp.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    offsets[i] = points_n_tmp[i];
  }

  for (i = 0; i < 3; i++) {
    detail->wings.rear_starboard.force_b[i] = state[i] + ((a->R[i] *
      detail->wings.rear_starboard.position_b[0] + a->R[i + 3] *
      detail->wings.rear_starboard.position_b[1]) + a->R[i + 6] *
      detail->wings.rear_starboard.position_b[2]);
  }

  c_quadratureP_main_wings_integr = auv_wave_compiled
    (detail->wings.rear_starboard.force_b, b_time, P->buoy.waterline_depth,
     P->wave.height_m, P->wave.period_s, P->wave.wavelength_m,
     P->wave.direction_n, P->wave.phase0_rad, P->wave.reference_position_n,
     P->wave.reference_time_s, wave_height_m, wave_amplitude_m, variation,
     plane_speed, wave_phase_rad, wave_absolute_omega_rad_s, b_P);
  detail->wings.rear_starboard.quadrature.depth_m.set_size(1, points_n_tmp.size
    (1));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.depth_m[i] = offsets[3 * i + 2] -
      P->buoy.waterline_depth;
  }

  detail->wings.rear_starboard.quadrature.h_over_c.set_size(1,
    detail->wings.rear_starboard.quadrature.depth_m.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.depth_m.size(1);
  reference_depth = detail->wings.rear_starboard.force_b[2] -
    P->buoy.waterline_depth;
  b_a.set_size(3, points_n_tmp.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.h_over_c[i] =
      detail->wings.rear_starboard.quadrature.depth_m[i] /
      P->geom.rear.wing.chord;
    r = _mm_loadu_pd(&offsets[3 * i]);
    r1 = _mm_loadu_pd(&detail->wings.rear_starboard.force_b[0]);
    _mm_storeu_pd(&b_a[3 * i], _mm_sub_pd(r, r1));
    b_a[3 * i + 2] = offsets[3 * i + 2] - detail->wings.rear_starboard.force_b[2];
  }

  b_loop_ub = b_a.size(1);
  offsets.set_size(3, b_a.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    offsets[3 * i] = b_a[3 * i];
    offsets[3 * i + 1] = b_a[3 * i + 1];
    offsets[3 * i + 2] = b_a[3 * i + 2];
  }

  coder::internal::blas::d_mtimes(b_P, offsets,
    detail->wings.rear_starboard.quadrature.wave_phase_rad);
  detail->wings.rear_starboard.quadrature.wave_phase_rad.set_size(1,
    detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1) - 1;
  iStart = (detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.wave_phase_rad[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.wave_phase_rad[i],
                  _mm_sub_pd(_mm_set1_pd(wave_phase_rad), r));
  }

  for (i = iStart; i <= b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.wave_phase_rad[i] = wave_phase_rad -
      detail->wings.rear_starboard.quadrature.wave_phase_rad[i];
  }

  detail->wings.rear_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.h_over_c.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
  for (i = 0; i < b_loop_ub; i++) {
    flap_bound = (detail->wings.rear_starboard.quadrature.h_over_c[i] -
                  P->main_wings.near_full_hc) / P_tmp;
    detail->wings.rear_starboard.quadrature.deep_weight[i] = muDoubleScalarMin
      (muDoubleScalarMax(flap_bound, 0.0), 1.0);
  }

  detail->wings.rear_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1) - 1;
  iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i],
                  _mm_mul_pd(_mm_mul_pd(r, r), _mm_sub_pd(_mm_set1_pd(3.0),
      _mm_mul_pd(_mm_set1_pd(2.0), r))));
  }

  for (i = iStart; i <= b_loop_ub; i++) {
    d = detail->wings.rear_starboard.quadrature.deep_weight[i];
    d = d * d * (3.0 - 2.0 * d);
    detail->wings.rear_starboard.quadrature.deep_weight[i] = d;
  }

  detail->wings.rear_starboard.quadrature.near_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1);
  iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i],
                  _mm_sub_pd(_mm_set1_pd(1.0), r));
  }

  for (i = iStart; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.near_weight[i] = 1.0 -
      detail->wings.rear_starboard.quadrature.deep_weight[i];
  }

  delta0 = 0.017453292519943295 * command->main_flap_deg[2];
  delta_a = 0.0;
  theta_f = 0.0;
  if (b) {
    delta_a = 0.017453292519943295 * P->main_wings.flap.amplitude_deg[2];
    theta_f = 6.2831853071795862 * P->main_wings.flap.frequency_hz[2] * (b_time
      - P->main_wings.flap.time_origin_s) + 0.017453292519943295 *
      P->main_wings.flap.phase_deg[2];
  }

  if (!(muDoubleScalarAbs(57.295779513082323 * delta0) + 57.295779513082323 *
        delta_a <= P->main_wings.flap.limit_deg[2])) {
    b_error(emlrt_marshallOut(cv), b_emlrt_marshallOut(cv1), emlrt_marshallOut
            (3.0), emlrtMCI);
  }

  delta = delta0 + delta_a * muDoubleScalarSin(theta_f);

  //  每片翼只计算一次整翼AR及襟翼效率；面元不作为独立有限翼。
  AR_tmp = Ldelta * Ldelta / P->geom.rear.wing.area_each;
  slope_tmp = muDoubleScalarSqrt(AR_tmp * AR_tmp + 4.0) + 2.0;
  slope = P->main_wings.lift_slope_scale[2] * 2.0 * 3.1415926535897931 * AR_tmp /
    slope_tmp;
  variation = muDoubleScalarAcos(2.0 * P->main_wings.flap_chord_ratio[2] - 1.0);
  effectiveness = (1.0 - (variation - muDoubleScalarSin(variation)) /
                   3.1415926535897931) * P->main_wings.flap_span_ratio[2] *
    P->main_wings.flap_efficiency[2];
  Ldelta = slope * effectiveness;
  K = 1.0 / (3.1415926535897931 * P->main_wings.oswald_efficiency[2] * AR_tmp);
  b_loop_ub = detail->wings.rear_starboard.quadrature.alpha_rad.size(1);
  alpha0.set_size(1, detail->wings.rear_starboard.quadrature.alpha_rad.size(1));
  variation = P->main_wings.alpha_zero_rad[2];
  iStart = (detail->wings.rear_starboard.quadrature.alpha_rad.size(1) / 2) << 1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.alpha_rad[i]);
    _mm_storeu_pd(&alpha0[i], _mm_sub_pd(r, _mm_set1_pd(variation)));
  }

  for (i = iStart; i < b_loop_ub; i++) {
    alpha0[i] = detail->wings.rear_starboard.quadrature.alpha_rad[i] - variation;
  }

  b_loop_ub = alpha0.size(1);
  GDf.set_size(1, alpha0.size(1));
  nHigh = (alpha0.size(1) / 2) << 1;
  iStart = nHigh - 2;
  for (i = 0; i <= iStart; i += 2) {
    r = _mm_loadu_pd(&alpha0[i]);
    _mm_storeu_pd(&GDf[i], _mm_mul_pd(_mm_set1_pd(slope), r));
  }

  for (i = nHigh; i < b_loop_ub; i++) {
    GDf[i] = slope * alpha0[i];
  }

  b_loop_ub = GDf.size(1);
  detail->wings.rear_starboard.quadrature.CL_near.set_size(1, GDf.size(1));
  variation = Ldelta * delta0;
  detail->wings.rear_starboard.quadrature.CL_deep.set_size(1, GDf.size(1));
  plane_speed = Ldelta * delta;
  for (i = 0; i < b_loop_ub; i++) {
    d = GDf[i];
    detail->wings.rear_starboard.quadrature.CL_near[i] = muDoubleScalarMin
      (muDoubleScalarMax(d + variation, -P->main_wings.CL_limit[2]),
       P->main_wings.CL_limit[2]);
    detail->wings.rear_starboard.quadrature.CL_deep[i] = muDoubleScalarMin
      (muDoubleScalarMax(d + plane_speed, -P->main_wings.CL_limit[2]),
       P->main_wings.CL_limit[2]);
  }

  detail->wings.rear_starboard.quadrature.CD_deep.set_size(1,
    detail->wings.rear_starboard.quadrature.CL_deep.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  for (i = 0; i < b_loop_ub; i++) {
    flap_bound = detail->wings.rear_starboard.quadrature.CL_deep[i];
    detail->wings.rear_starboard.quadrature.CD_deep[i] = P->main_wings.CD0[2] +
      K * muDoubleScalarPower(flap_bound, 2.0);
  }

  alpha0.set_size(1, alpha0.size(1));
  variation = effectiveness * delta;
  b_loop_ub = alpha0.size(1) - 1;
  for (i = 0; i <= iStart; i += 2) {
    r = _mm_loadu_pd(&alpha0[i]);
    _mm_storeu_pd(&alpha0[i], _mm_add_pd(r, _mm_set1_pd(variation)));
  }

  for (i = nHigh; i <= b_loop_ub; i++) {
    alpha0[i] = alpha0[i] + variation;
  }

  i1 = alpha0.size(1);
  GDf.set_size(1, alpha0.size(1));
  for (iStart = 0; iStart < i1; iStart++) {
    GDf[iStart] = muDoubleScalarAbs(alpha0[iStart]);
  }

  if (GDf.size(1) == vl.size(1)) {
    outside.set_size(1, alpha0.size(1));
    for (i = 0; i < i1; i++) {
      outside[i] = ((GDf[i] > P->main_wings.alpha_limit_rad[2]) || (vl[3 * i] <=
        0.0));
    }
  } else {
    binary_expand_op_52(outside, GDf, P, vl);
  }

  nHigh = outside.size(1);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (outside[i]) {
      iStart++;
    }
  }

  r16.set_size(1, iStart);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (outside[i]) {
      r16[iStart] = i;
      iStart++;
    }
  }

  b_loop_ub = r16.size(1);
  GDf.set_size(1, r16.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    GDf[i] = 2.0 * detail->wings.rear_starboard.quadrature.alpha_rad[r16[i]];
  }

  plane_speed = 0.5 * P->main_wings.CD90[2];
  for (iStart = 0; iStart < b_loop_ub; iStart++) {
    GDf[iStart] = muDoubleScalarSin(GDf[iStart]);
  }

  loop_ub_tmp = GDf.size(1) - 1;
  for (i = 0; i <= loop_ub_tmp; i++) {
    detail->wings.rear_starboard.quadrature.CL_deep[r16[i]] = plane_speed *
      GDf[i];
  }

  alpha0.set_size(1, r16.size(1));
  for (iStart = 0; iStart < b_loop_ub; iStart++) {
    alpha0[iStart] = muDoubleScalarSin
      (detail->wings.rear_starboard.quadrature.alpha_rad[r16[iStart]]);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    flap_bound = alpha0[i];
    detail->wings.rear_starboard.quadrature.CD_deep[r16[i]] = P->main_wings.CD0
      [2] + P->main_wings.CD90[2] * muDoubleScalarPower(flap_bound, 2.0);
  }

  c_loop_ub = detail->wings.rear_starboard.quadrature.CL_near.size(1);
  CLmean.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
  CDmean.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    d = detail->wings.rear_starboard.quadrature.CL_near[i];
    CLmean[i] = P->main_wings.near.lift_scale[2] * d +
      P->main_wings.near.mean_CL_offset[2];
    CDmean[i] = P->main_wings.near.drag_scale[2] * (P->main_wings.CD0[2] + K *
      muDoubleScalarPower(d, 2.0)) + P->main_wings.near.mean_CD_offset[2];
  }

  flap_bound = P->main_wings.near.gain_Lf[2];
  GDf.set_size(1, 1);
  GDf[0] = P->main_wings.near.gain_Df[2];
  if (muDoubleScalarIsNaN(P->main_wings.near.gain_Lf[2])) {
    flap_bound = P->main_wings.near.lift_scale[2] * Ldelta;
  }

  crosses_branch = muDoubleScalarIsNaN(P->main_wings.near.gain_Df[2]);
  if (coder::internal::ifWhileCond((const boolean_T *)&crosses_branch)) {
    plane_speed = P->main_wings.near.drag_scale[2] * 2.0 * K;
    GDf.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
    iStart = (detail->wings.rear_starboard.quadrature.CL_near.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_near[i]);
      _mm_storeu_pd(&GDf[i], _mm_mul_pd(_mm_mul_pd(_mm_set1_pd(plane_speed), r),
        _mm_set1_pd(Ldelta)));
    }

    for (i = iStart; i < c_loop_ub; i++) {
      GDf[i] = plane_speed * detail->wings.rear_starboard.quadrature.CL_near[i] *
        Ldelta;
    }
  }

  plane_speed = muDoubleScalarSin(theta_f + P->main_wings.near.phase_Lf_rad[2]);
  variation = muDoubleScalarSin(theta_f + P->main_wings.near.phase_Df_rad[2]);
  if (local.size(0) == GDf.size(1)) {
    flap_response.set_size(2, local.size(0));
    for (i = 0; i < loop_ub; i++) {
      flap_response[2 * i] = delta_a * (flap_bound * plane_speed);
    }

    loop_ub = GDf.size(1);
    for (i = 0; i < loop_ub; i++) {
      flap_response[2 * i + 1] = delta_a * (GDf[i] * variation);
    }
  } else {
    binary_expand_op_24(flap_response, delta_a, flap_bound, plane_speed, local,
                        GDf, variation);
  }

  loop_ub = local.size(0);
  detail->wings.rear_starboard.quadrature.near_wave_response.set_size(2,
    local.size(0));
  nHigh = local.size(0) << 1;
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.near_wave_response[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.deep_wave_response.set_size(2,
    local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.deep_wave_response[i] = 0.0;
  }

  encounter.set_size(1, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    encounter[i] = 0.0;
  }

  i1 = load_weights.size(0);
  r5.set_size(1, load_weights.size(0));
  for (i = 0; i < i1; i++) {
    r5[i] = (load_weights[i] > 0.0);
  }

  if (r5.size(1) == detail->wings.rear_starboard.quadrature.speed_m_s.size(1)) {
    active.set_size(1, load_weights.size(0));
    for (i = 0; i < i1; i++) {
      active[i] = (r5[i] && (detail->wings.rear_starboard.quadrature.speed_m_s[i]
        > P->main_wings.min_speed_m_s) && P->main_wings.enable[2]);
    }
  } else {
    binary_expand_op_50(active, r5, detail, P);
  }

  if (c_quadratureP_main_wings_integr) {
    c_quadratureP_main_wings_integr = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= active.size(1))) {
      if (active[nHigh - 1]) {
        c_quadratureP_main_wings_integr = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }

    if (c_quadratureP_main_wings_integr) {
      //  将整翼标量增益作为局部系数密度近似，按各点波相位分配；仍需CFD校核空间分布。
      coder::repmat(&a->nu[3], static_cast<real_T>(local.size(0)), b_a);
      offsets.set_size(3, b_a.size(1));
      if (b_a.size(1) != 0) {
        nHigh = 3 * (b_a.size(1) - 1) + 1;
        for (iStart = 1; iStart <= nHigh; iStart += 3) {
          b_i = iStart - 2;
          for (i1 = iStart; i1 <= b_i; i1 += 2) {
            r = _mm_loadu_pd(&b_a[i1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 + 1]);
            r2 = _mm_loadu_pd(&b_a[i1 + 1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1]);
            _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1),
              _mm_mul_pd(r2, r3)));
            r = _mm_loadu_pd(&b_a[i1 + 1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 - 1]);
            r2 = _mm_loadu_pd(&b_a[i1 - 1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 + 1]);
            _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
              (r2, r3)));
            r = _mm_loadu_pd(&b_a[i1 - 1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1]);
            r2 = _mm_loadu_pd(&b_a[i1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 - 1]);
            _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1),
              _mm_mul_pd(r2, r3)));
          }

          for (i1 = iStart; i1 <= iStart; i1++) {
            d = b_a[i1 + 1];
            variation = detail->wings.rear_starboard.quadrature.positions_b[i1 +
              1];
            offsets[i1 - 1] = b_a[i1] * variation - d *
              detail->wings.rear_starboard.quadrature.positions_b[i1];
            plane_speed = b_a[i1 - 1];
            flap_bound = detail->wings.rear_starboard.quadrature.positions_b[i1
              - 1];
            offsets[i1] = d * flap_bound - plane_speed * variation;
            offsets[i1 + 1] = plane_speed *
              detail->wings.rear_starboard.quadrature.positions_b[i1] - b_a[i1] *
              flap_bound;
          }
        }
      }

      if (offsets.size(1) == rdot.size(1)) {
        i1 = rdot.size(1);
        b_a.set_size(3, rdot.size(1));
        for (i = 0; i < i1; i++) {
          r = _mm_loadu_pd(&offsets[3 * i]);
          r1 = _mm_loadu_pd(&rdot[3 * i]);
          _mm_storeu_pd(&b_a[3 * i], _mm_add_pd(_mm_add_pd(_mm_loadu_pd(&a->nu[0]),
            r), r1));
          b_a[3 * i + 2] = (a->nu[2] + offsets[3 * i + 2]) + rdot[3 * i + 2];
        }

        i1 = b_a.size(1);
        rdot.set_size(3, b_a.size(1));
        for (i = 0; i < i1; i++) {
          rdot[3 * i] = b_a[3 * i];
          rdot[3 * i + 1] = b_a[3 * i + 1];
          rdot[3 * i + 2] = b_a[3 * i + 2];
        }

        coder::internal::blas::c_mtimes(a->R, rdot, offsets);
      } else {
        binary_expand_op_22(offsets, a, rdot);
      }

      coder::internal::blas::d_mtimes(b_P, offsets, encounter);
      encounter.set_size(1, encounter.size(1));
      i1 = encounter.size(1) - 1;
      iStart = (encounter.size(1) / 2) << 1;
      b_i = iStart - 2;
      for (i = 0; i <= b_i; i += 2) {
        r = _mm_loadu_pd(&encounter[i]);
        _mm_storeu_pd(&encounter[i], _mm_sub_pd(_mm_set1_pd
          (wave_absolute_omega_rad_s), r));
      }

      for (i = iStart; i <= i1; i++) {
        encounter[i] = wave_absolute_omega_rad_s - encounter[i];
      }

      if (active.size(1) == 1) {
        b_i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
      } else {
        b_i = active.size(1);
      }

      if ((active.size(1) ==
           detail->wings.rear_starboard.quadrature.near_weight.size(1)) && (b_i ==
           outside.size(1))) {
        i1 = active.size(1);
        near_active.set_size(1, active.size(1));
        for (i = 0; i < i1; i++) {
          near_active[i] = (active[i] &&
                            (detail->
                             wings.rear_starboard.quadrature.near_weight[i] >
                             0.0) && (!outside[i]));
        }
      } else {
        binary_expand_op_21(near_active, active, detail, outside);
      }

      c_quadratureP_main_wings_integr = false;
      nHigh = 1;
      exitg1 = false;
      while ((!exitg1) && (nHigh <= near_active.size(1))) {
        if (near_active[nHigh - 1]) {
          c_quadratureP_main_wings_integr = true;
          exitg1 = true;
        } else {
          nHigh++;
        }
      }

      if (c_quadratureP_main_wings_integr) {
        bv[0] = ((!muDoubleScalarIsInf(P->main_wings.near.gain_Lw[2])) &&
                 (!muDoubleScalarIsNaN(P->main_wings.near.gain_Lw[2])));
        bv[1] = ((!muDoubleScalarIsInf(P->main_wings.near.gain_Dw[2])) &&
                 (!muDoubleScalarIsNaN(P->main_wings.near.gain_Dw[2])));
        if (!coder::all(bv)) {
          b_error(c_emlrt_marshallOut(cv2), b_emlrt_marshallOut(cv1), b_emlrtMCI);
        }

        b_i = near_active.size(1);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            iStart++;
          }
        }

        r7.set_size(iStart);
        iStart = 0;
        nHigh = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            r7[iStart] = i;
            nHigh = iStart + 1;
            iStart++;
          }
        }

        alpha0.set_size(1, nHigh);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            alpha0[iStart] =
              detail->wings.rear_starboard.quadrature.wave_phase_rad[i] +
              P->main_wings.near.phase_Lw_rad[2];
            iStart++;
          }
        }

        i1 = alpha0.size(1);
        for (iStart = 0; iStart < i1; iStart++) {
          alpha0[iStart] = muDoubleScalarSin(alpha0[iStart]);
        }

        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            iStart++;
          }
        }

        GDf.set_size(1, iStart);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            GDf[iStart] = detail->
              wings.rear_starboard.quadrature.wave_phase_rad[i] +
              P->main_wings.near.phase_Dw_rad[2];
            iStart++;
          }
        }

        nHigh = GDf.size(1);
        for (iStart = 0; iStart < nHigh; iStart++) {
          GDf[iStart] = muDoubleScalarSin(GDf[iStart]);
        }

        plane_speed = wave_height_m / P->geom.rear.wing.chord;
        for (i = 0; i < i1; i++) {
          detail->wings.rear_starboard.quadrature.near_wave_response[2 * r7[i]] =
            plane_speed * (P->main_wings.near.gain_Lw[2] * alpha0[i]);
        }

        for (i = 0; i < nHigh; i++) {
          detail->wings.rear_starboard.quadrature.near_wave_response[2 * r7[i] +
            1] = plane_speed * (P->main_wings.near.gain_Dw[2] * GDf[i]);
        }
      }

      nHigh = active.size(1);
      iStart = 0;
      for (i = 0; i < nHigh; i++) {
        if (active[i]) {
          iStart++;
        }
      }

      r17.set_size(1, iStart);
      iStart = 0;
      for (i = 0; i < nHigh; i++) {
        if (active[i]) {
          r17[iStart] = i;
          iStart++;
        }
      }

      variation = slope * wave_amplitude_m * wave_absolute_omega_rad_s;
      plane_speed = -coder::b_norm(b_P);
      i1 = r17.size(1);
      b_vl.set_size(1, r17.size(1));
      for (i = 0; i < i1; i++) {
        flap_bound = detail->wings.rear_starboard.quadrature.depth_m[r17[i]];
        b_vl[i] = plane_speed * muDoubleScalarMax(flap_bound, 0.0);
      }

      alpha0.set_size(1, r17.size(1));
      for (iStart = 0; iStart < i1; iStart++) {
        b_vl[iStart] = muDoubleScalarExp(b_vl[iStart]);
        alpha0[iStart] = muDoubleScalarCos
          (detail->wings.rear_starboard.quadrature.wave_phase_rad[r17[iStart]]);
      }

      if (r17.size(1) == alpha0.size(1)) {
        GDf.set_size(1, r17.size(1));
        for (i = 0; i < i1; i++) {
          GDf[i] = variation / detail->
            wings.rear_starboard.quadrature.speed_m_s[r17[i]] * b_vl[i] *
            alpha0[i];
        }
      } else {
        binary_expand_op_20(GDf, variation, detail, r17, b_vl, alpha0);
      }

      plane_speed = 2.0 * K;
      i1 = r17.size(1);
      r7.set_size(r17.size(1));
      for (i = 0; i < i1; i++) {
        r7[i] = r17[i];
      }

      if (r17.size(1) == GDf.size(1)) {
        nHigh = GDf.size(1);
        for (i = 0; i < nHigh; i++) {
          detail->wings.rear_starboard.quadrature.deep_wave_response[2 * r7[i]] =
            GDf[i];
        }

        for (i = 0; i < i1; i++) {
          detail->wings.rear_starboard.quadrature.deep_wave_response[2 * r7[i] +
            1] = plane_speed * detail->
            wings.rear_starboard.quadrature.CL_near[r17[i]] * GDf[i];
        }
      } else {
        binary_expand_op_19(detail, r7, GDf, plane_speed, r17);
      }
    }
  }

  if (CLmean.size(1) == 1) {
    b_i = flap_response.size(1);
  } else {
    b_i = CLmean.size(1);
  }

  if ((CLmean.size(1) == flap_response.size(1)) && (b_i ==
       detail->wings.rear_starboard.quadrature.near_wave_response.size(1))) {
    detail->wings.rear_starboard.quadrature.CL_near.set_size(1,
      detail->wings.rear_starboard.quadrature.CL_near.size(1));
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CL_near[i] = (CLmean[i] +
        flap_response[2 * i]) +
        detail->wings.rear_starboard.quadrature.near_wave_response[2 * i];
    }
  } else {
    binary_expand_op_18(detail, CLmean, flap_response);
  }

  if (CDmean.size(1) == 1) {
    b_i = flap_response.size(1);
  } else {
    b_i = CDmean.size(1);
  }

  if ((CDmean.size(1) == flap_response.size(1)) && (b_i ==
       detail->wings.rear_starboard.quadrature.near_wave_response.size(1))) {
    detail->wings.rear_starboard.quadrature.CD_near.set_size(1, c_loop_ub);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CD_near[i] = (CDmean[i] +
        flap_response[2 * i + 1]) +
        detail->wings.rear_starboard.quadrature.near_wave_response[2 * i + 1];
    }
  } else {
    binary_expand_op_17(detail, CDmean, flap_response);
  }

  if (detail->wings.rear_starboard.quadrature.CL_deep.size(1) ==
      detail->wings.rear_starboard.quadrature.deep_wave_response.size(1)) {
    detail->wings.rear_starboard.quadrature.CL_deep.set_size(1,
      detail->wings.rear_starboard.quadrature.CL_deep.size(1));
    c_loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CL_deep[i] =
        detail->wings.rear_starboard.quadrature.CL_deep[i] +
        detail->wings.rear_starboard.quadrature.deep_wave_response[2 * i];
    }
  } else {
    binary_expand_op_16(detail);
  }

  if (detail->wings.rear_starboard.quadrature.CD_deep.size(1) ==
      detail->wings.rear_starboard.quadrature.deep_wave_response.size(1)) {
    detail->wings.rear_starboard.quadrature.CD_deep.set_size(1,
      detail->wings.rear_starboard.quadrature.CD_deep.size(1));
    c_loop_ub = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CD_deep[i] =
        detail->wings.rear_starboard.quadrature.CD_deep[i] +
        detail->wings.rear_starboard.quadrature.deep_wave_response[2 * i + 1];
    }
  } else {
    binary_expand_op_15(detail);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r16[i];
    detail->wings.rear_starboard.quadrature.CL_near[i1] =
      detail->wings.rear_starboard.quadrature.CL_deep[i1];
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r16[i];
    detail->wings.rear_starboard.quadrature.CD_near[i1] =
      detail->wings.rear_starboard.quadrature.CD_deep[i1];
  }

  c_loop_ub = detail->wings.rear_starboard.quadrature.speed_m_s.size(1);
  Uref.set_size(1, detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    Uref[i] = detail->wings.rear_starboard.quadrature.speed_m_s[i];
  }

  if (b1) {
    Uref.set_size(1, local.size(0));
    for (i = 0; i < loop_ub; i++) {
      Uref[i] = P->main_wings.reference_speed_m_s;
    }
  }

  loop_ub = Uref.size(1);
  qnear.set_size(1, Uref.size(1));
  for (i = 0; i < loop_ub; i++) {
    flap_bound = Uref[i];
    qnear[i] = a_tmp * muDoubleScalarPower(flap_bound, 2.0);
  }

  qdeep.set_size(1, detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    flap_bound = detail->wings.rear_starboard.quadrature.speed_m_s[i];
    qdeep[i] = a_tmp * muDoubleScalarPower(flap_bound, 2.0);
  }

  variation = P->main_wings.CM0[2] + P->main_wings.CM_delta_per_rad[2] * delta;
  near_force.set_size(3, local.size(0));
  nHigh = 3 * local.size(0);
  deep_force.set_size(3, local.size(0));
  for (i = 0; i < nHigh; i++) {
    near_force[i] = 0.0;
    deep_force[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.forces_b.set_size(3, local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.forces_b[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.intrinsic_moments_b.set_size(3,
    local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b[i] = 0.0;
  }

  c_quadratureP_main_wings_integr = false;
  nHigh = 1;
  exitg1 = false;
  while ((!exitg1) && (nHigh <= active.size(1))) {
    if (active[nHigh - 1]) {
      c_quadratureP_main_wings_integr = true;
      exitg1 = true;
    } else {
      nHigh++;
    }
  }

  if (c_quadratureP_main_wings_integr) {
    b_i = active.size(1);
    iStart = 0;
    for (i = 0; i < b_i; i++) {
      if (active[i]) {
        iStart++;
      }
    }

    r18.set_size(1, iStart);
    iStart = 0;
    for (i = 0; i < b_i; i++) {
      if (active[i]) {
        r18[iStart] = i;
        iStart++;
      }
    }

    if (active.size(1) == 0) {
      nHigh = 0;
    } else {
      nHigh = active[0];
      for (iStart = 2; iStart <= b_i; iStart++) {
        nHigh += active[iStart - 1];
      }
    }

    loop_ub = r18.size(1);
    alpha0.set_size(1, r18.size(1));
    GDf.set_size(1, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r18[i];
      alpha0[i] = vl[3 * i1];
      GDf[i] = vl[3 * i1 + 2];
    }

    r = _mm_loadu_pd(&rotations[2].f1[0]);
    r1 = _mm_set1_pd(-1.0);
    _mm_storeu_pd(&dv[0], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[2].f1[2]);
    _mm_storeu_pd(&dv[2], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[2].f1[4]);
    _mm_storeu_pd(&dv[4], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[2].f1[6]);
    _mm_storeu_pd(&dv[6], _mm_mul_pd(r, r1));
    dv[8] = -rotations[2].f1[8];
    points_n_tmp.set_size(3, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(dv, points_n_tmp, offsets);
    alpha0.set_size(1, r18.size(1));
    GDf.set_size(1, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r18[i];
      alpha0[i] = vl[3 * i1 + 2];
      GDf[i] = -vl[3 * i1];
    }

    points_n_tmp.set_size(3, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(rotations[2].f1, points_n_tmp, b_a);
    alpha0.set_size(1, r18.size(1));
    GDf.set_size(1, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r18[i];
      alpha0[i] = vl[3 * i1];
      GDf[i] = vl[3 * i1 + 2];
    }

    points_n_tmp.set_size(3, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(rotations[2].f1, points_n_tmp, rdot);
    coder::internal::blas::d_mtimes(a->normal, rdot, GDf);
    if (rdot.size(1) == GDf.size(1)) {
      c_loop_ub = GDf.size(1);
      rdot.set_size(3, GDf.size(1));
      for (i = 0; i < c_loop_ub; i++) {
        r = _mm_loadu_pd(&rdot[3 * i]);
        _mm_storeu_pd(&rdot[3 * i], _mm_sub_pd(r, _mm_add_pd(_mm_set1_pd(0.0),
          _mm_mul_pd(_mm_loadu_pd(&a->normal[0]), _mm_set1_pd(GDf[i])))));
        rdot[3 * i + 2] = rdot[3 * i + 2] - a->normal[2] * GDf[i];
      }
    } else {
      binary_expand_op_14(rdot, a, GDf);
    }

    coder::vecnorm(rdot, b_vl);
    if (rdot.size(1) == b_vl.size(1)) {
      c_loop_ub = rdot.size(1);
      points_n_tmp.set_size(3, rdot.size(1));
      for (i = 0; i < c_loop_ub; i++) {
        r = _mm_loadu_pd(&rdot[3 * i]);
        flap_bound = b_vl[i];
        d = muDoubleScalarMax(flap_bound, 2.2204460492503131E-16);
        _mm_storeu_pd(&points_n_tmp[3 * i], _mm_div_pd(r, _mm_set1_pd(d)));
        points_n_tmp[3 * i + 2] = rdot[3 * i + 2] / d;
      }

      rdot.set_size(3, points_n_tmp.size(1));
      nHigh = 3 * points_n_tmp.size(1);
      for (i = 0; i < nHigh; i++) {
        rdot[i] = points_n_tmp[i];
      }
    } else {
      binary_expand_op_13(rdot, b_vl);
    }

    r7.set_size(r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      r7[i] = r18[i];
    }

    if (rdot.size(1) == 1) {
      i = r18.size(1);
    } else {
      i = rdot.size(1);
    }

    if (r18.size(1) == 1) {
      b_i = i;
    } else {
      b_i = r18.size(1);
    }

    if ((rdot.size(1) == r18.size(1)) && (r18.size(1) == i) && (r18.size(1) ==
         b_i)) {
      _mm_storeu_pd(&b_P[0], _mm_mul_pd(_mm_loadu_pd(&a->normal[0]), r1));
      b_P[2] = -a->normal[2];
      for (i = 0; i < loop_ub; i++) {
        i1 = r18[i];
        r = _mm_loadu_pd(&b_P[0]);
        r1 = _mm_loadu_pd(&rdot[3 * i]);
        d = P->geom.rear.wing.area_each * qnear[i1];
        _mm_storeu_pd(&near_force[3 * r7[i]], _mm_mul_pd(_mm_set1_pd(d),
          _mm_sub_pd(_mm_mul_pd(r, _mm_set1_pd
          (detail->wings.rear_starboard.quadrature.CL_near[i1])), _mm_mul_pd(r1,
          _mm_set1_pd(detail->wings.rear_starboard.quadrature.CD_near[i1])))));
        near_force[3 * r7[i] + 2] = d * (b_P[2] *
          detail->wings.rear_starboard.quadrature.CL_near[i1] -
          detail->wings.rear_starboard.quadrature.CD_near[i1] * rdot[3 * i + 2]);
      }
    } else {
      binary_expand_op_12(near_force, r7, P, qnear, r18, a, detail, rdot);
    }

    if (b_a.size(1) == 1) {
      i = r18.size(1);
    } else {
      i = b_a.size(1);
    }

    if (offsets.size(1) == 1) {
      i1 = r18.size(1);
    } else {
      i1 = offsets.size(1);
    }

    if (i == 1) {
      nHigh = r18.size(1);
    } else {
      nHigh = i;
    }

    if (i1 == 1) {
      iStart = r18.size(1);
    } else {
      iStart = i1;
    }

    if (nHigh == 1) {
      b_i = iStart;
    } else {
      b_i = nHigh;
    }

    if ((b_a.size(1) == r18.size(1)) && (i == r18.size(1)) && (offsets.size(1) ==
         r18.size(1)) && (i1 == r18.size(1)) && (nHigh == iStart) && (r18.size(1)
         == b_i)) {
      loop_ub = r7.size(0);
      for (i = 0; i < loop_ub; i++) {
        i1 = r18[i];
        r = _mm_loadu_pd(&b_a[3 * i]);
        r1 = _mm_loadu_pd(&offsets[3 * i]);
        r2 = _mm_set1_pd(detail->wings.rear_starboard.quadrature.speed_m_s[i1]);
        d = P->geom.rear.wing.area_each * qdeep[i1];
        _mm_storeu_pd(&deep_force[3 * r7[i]], _mm_mul_pd(_mm_set1_pd(d),
          _mm_add_pd(_mm_mul_pd(_mm_div_pd(r, r2), _mm_set1_pd
          (detail->wings.rear_starboard.quadrature.CL_deep[i1])), _mm_mul_pd
                     (_mm_div_pd(r1, r2), _mm_set1_pd
                      (detail->wings.rear_starboard.quadrature.CD_deep[i1])))));
        deep_force[3 * r7[i] + 2] = d * (b_a[3 * i + 2] /
          detail->wings.rear_starboard.quadrature.speed_m_s[i1] *
          detail->wings.rear_starboard.quadrature.CL_deep[i1] + offsets[3 * i +
          2] / detail->wings.rear_starboard.quadrature.speed_m_s[i1] *
          detail->wings.rear_starboard.quadrature.CD_deep[i1]);
      }
    } else {
      binary_expand_op_11(deep_force, r7, P, qdeep, r18, b_a, detail, offsets);
    }

    r11.set_size(r16.size(1));
    points_n_tmp.set_size(3, r16.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      r11[i] = r16[i];
      points_n_tmp[3 * i] = deep_force[3 * r16[i]];
      points_n_tmp[3 * i + 1] = deep_force[3 * r16[i] + 1];
      points_n_tmp[3 * i + 2] = deep_force[3 * r16[i] + 2];
    }

    for (i = 0; i < b_loop_ub; i++) {
      near_force[3 * r11[i]] = points_n_tmp[3 * i];
      near_force[3 * r11[i] + 1] = points_n_tmp[3 * i + 1];
      near_force[3 * r11[i] + 2] = points_n_tmp[3 * i + 2];
    }

    loop_ub = r18.size(1);
    points_n_tmp.set_size(3, r18.size(1));
    offsets.set_size(3, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r18[i];
      r = _mm_loadu_pd(&near_force[3 * i1]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(_mm_set1_pd
        (detail->wings.rear_starboard.quadrature.near_weight[i1]), r));
      r = _mm_loadu_pd(&deep_force[3 * i1]);
      _mm_storeu_pd(&offsets[3 * i], _mm_mul_pd(_mm_set1_pd
        (detail->wings.rear_starboard.quadrature.deep_weight[i1]), r));
      points_n_tmp[3 * i + 2] =
        detail->wings.rear_starboard.quadrature.near_weight[i1] * near_force[3 *
        i1 + 2];
      offsets[3 * i + 2] = detail->
        wings.rear_starboard.quadrature.deep_weight[i1] * deep_force[3 * i1 + 2];
    }

    if (r18.size(1) == points_n_tmp.size(1)) {
      loop_ub = r7.size(0);
      for (i = 0; i < loop_ub; i++) {
        r = _mm_loadu_pd(&points_n_tmp[3 * i]);
        r1 = _mm_loadu_pd(&offsets[3 * i]);
        d = load_weights[r18[i]];
        _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 * r7[i]],
                      _mm_mul_pd(_mm_set1_pd(d), _mm_add_pd(r, r1)));
        detail->wings.rear_starboard.quadrature.forces_b[3 * r7[i] + 2] = d *
          (points_n_tmp[3 * i + 2] + offsets[3 * i + 2]);
      }
    } else {
      binary_expand_op_10(detail, r7, load_weights, r18, points_n_tmp, offsets);
    }

    loop_ub = r18.size(1);
    b_vl.set_size(1, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r18[i];
      b_vl[i] = load_weights[i1] *
        (detail->wings.rear_starboard.quadrature.near_weight[i1] * qnear[i1] +
         detail->wings.rear_starboard.quadrature.deep_weight[i1] * qdeep[i1]) *
        P->geom.rear.wing.area_each * P->geom.rear.wing.chord * variation;
    }

    points_n_tmp.set_size(3, r18.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&rotations[2].f1[3]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd(b_vl[i])));
      points_n_tmp[3 * i + 2] = rotations[2].f1[5] * b_vl[i];
    }

    loop_ub = r7.size(0);
    for (i = 0; i < loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i]] =
        points_n_tmp[3 * i];
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i] + 1]
        = points_n_tmp[3 * i + 1];
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i] + 2]
        = points_n_tmp[3 * i + 2];
    }
  }

  if (P->main_wings.enable[2]) {
    i1 = vl.size(1);
    GDf.set_size(1, vl.size(1));
    for (iStart = 0; iStart < i1; iStart++) {
      GDf[iStart] = muDoubleScalarAbs(vl[3 * iStart + 1]);
    }

    if (load_weights.size(0) == 1) {
      i = vl.size(1);
    } else {
      i = load_weights.size(0);
    }

    if (i == 1) {
      b_i = GDf.size(1);
    } else {
      b_i = i;
    }

    if ((load_weights.size(0) == vl.size(1)) && (i == GDf.size(1)) &&
        (detail->wings.rear_starboard.quadrature.forces_b.size(1) == b_i)) {
      loop_ub = load_weights.size(0);
      b_vl.set_size(1, load_weights.size(0));
      for (i = 0; i < loop_ub; i++) {
        b_vl[i] = load_weights[i] * 0.5 * P->env.rho *
          P->main_wings.span_drag_coefficient[2] * P->geom.rear.wing.chord *
          P->geom.rear.wing.thickness * vl[3 * i + 1] * GDf[i];
      }

      detail->wings.rear_starboard.quadrature.forces_b.set_size(3,
        load_weights.size(0));
      for (i = 0; i < loop_ub; i++) {
        r = _mm_loadu_pd(&rotations[2].f1[3]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 *
                          i]);
        _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 * i],
                      _mm_sub_pd(r1, _mm_add_pd(_mm_set1_pd(0.0), _mm_mul_pd(r,
          _mm_set1_pd(b_vl[i])))));
        detail->wings.rear_starboard.quadrature.forces_b[3 * i + 2] =
          detail->wings.rear_starboard.quadrature.forces_b[3 * i + 2] -
          rotations[2].f1[5] * b_vl[i];
      }
    } else {
      binary_expand_op_36(detail, rotations, load_weights, P, vl, GDf);
    }
  }

  coder::sum(detail->wings.rear_starboard.quadrature.forces_b,
             detail->wings.rear_starboard.force_b);
  coder::sum(detail->wings.rear_starboard.quadrature.intrinsic_moments_b,
             detail->wings.rear_starboard.intrinsic_moment_b);
  offsets.set_size(3, detail->wings.rear_starboard.quadrature.positions_b.size(1));
  if (detail->wings.rear_starboard.quadrature.positions_b.size(1) != 0) {
    nHigh = 3 * (detail->wings.rear_starboard.quadrature.positions_b.size(1) - 1)
      + 1;
    for (iStart = 1; iStart <= nHigh; iStart += 3) {
      b_i = iStart - 2;
      for (i1 = iStart; i1 <= b_i; i1 += 2) {
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 +
                          1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1]);
        _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1
                         + 1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 -
                          1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 +
                          1]);
        _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2,
          r3)));
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1
                         - 1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 -
                          1]);
        _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
      }

      for (i1 = iStart; i1 <= iStart; i1++) {
        d = detail->wings.rear_starboard.quadrature.positions_b[i1 + 1];
        variation = detail->wings.rear_starboard.quadrature.forces_b[i1 + 1];
        offsets[i1 - 1] = detail->wings.rear_starboard.quadrature.positions_b[i1]
          * variation - d * detail->wings.rear_starboard.quadrature.forces_b[i1];
        plane_speed = detail->wings.rear_starboard.quadrature.positions_b[i1 - 1];
        flap_bound = detail->wings.rear_starboard.quadrature.forces_b[i1 - 1];
        offsets[i1] = d * flap_bound - plane_speed * variation;
        offsets[i1 + 1] = plane_speed *
          detail->wings.rear_starboard.quadrature.forces_b[i1] -
          detail->wings.rear_starboard.quadrature.positions_b[i1] * flap_bound;
      }
    }
  }

  coder::sum(offsets, detail->wings.rear_starboard.force_moment_b);
  detail->wings.rear_starboard.distributed_moment_b[0] =
    detail->wings.rear_starboard.force_moment_b[0] -
    (detail->wings.rear_starboard.position_b[1] *
     detail->wings.rear_starboard.force_b[2] -
     detail->wings.rear_starboard.force_b[1] *
     detail->wings.rear_starboard.position_b[2]);
  detail->wings.rear_starboard.distributed_moment_b[1] =
    detail->wings.rear_starboard.force_moment_b[1] -
    (detail->wings.rear_starboard.force_b[0] *
     detail->wings.rear_starboard.position_b[2] -
     detail->wings.rear_starboard.position_b[0] *
     detail->wings.rear_starboard.force_b[2]);
  detail->wings.rear_starboard.distributed_moment_b[2] =
    detail->wings.rear_starboard.force_moment_b[2] -
    (detail->wings.rear_starboard.position_b[0] *
     detail->wings.rear_starboard.force_b[1] -
     detail->wings.rear_starboard.force_b[0] *
     detail->wings.rear_starboard.position_b[1]);
  r = _mm_loadu_pd(&detail->wings.rear_starboard.force_b[0]);
  _mm_storeu_pd(&detail->wings.rear_starboard.wrench_b[0], r);
  r = _mm_loadu_pd(&detail->wings.rear_starboard.force_moment_b[0]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.intrinsic_moment_b[0]);
  _mm_storeu_pd(&detail->wings.rear_starboard.wrench_b[3], _mm_add_pd(r, r1));
  detail->wings.rear_starboard.wrench_b[2] =
    detail->wings.rear_starboard.force_b[2];
  detail->wings.rear_starboard.wrench_b[5] =
    detail->wings.rear_starboard.force_moment_b[2] +
    detail->wings.rear_starboard.intrinsic_moment_b[2];
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));

  //  中间RK4级仍逐面元算力，仅不构建未请求的诊断数组。
  //  显示诊断沿用同一面元载荷权重和近/深水分支，不用合力模长冒充升阻力。
  qnear.set_size(1, qnear.size(1));
  loop_ub = qnear.size(1) - 1;
  iStart = (qnear.size(1) / 2) << 1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&qnear[i]);
    _mm_storeu_pd(&qnear[i], _mm_mul_pd(_mm_set1_pd(P->geom.rear.wing.area_each),
      r));
  }

  for (i = iStart; i <= loop_ub; i++) {
    qnear[i] = P->geom.rear.wing.area_each * qnear[i];
  }

  if (qnear.size(1) == detail->wings.rear_starboard.quadrature.CL_near.size(1))
  {
    loop_ub = qnear.size(1);
    alpha0.set_size(1, qnear.size(1));
    iStart = (qnear.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&qnear[i]);
      r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_near[i]);
      _mm_storeu_pd(&alpha0[i], _mm_mul_pd(r, r1));
    }

    for (i = iStart; i < loop_ub; i++) {
      alpha0[i] = qnear[i] * detail->wings.rear_starboard.quadrature.CL_near[i];
    }
  } else {
    binary_expand_op_8(alpha0, qnear, detail);
  }

  if (qnear.size(1) == detail->wings.rear_starboard.quadrature.CD_near.size(1))
  {
    loop_ub = qnear.size(1) - 1;
    qnear.set_size(1, qnear.size(1));
    iStart = (qnear.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&qnear[i]);
      r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CD_near[i]);
      _mm_storeu_pd(&qnear[i], _mm_mul_pd(r, r1));
    }

    for (i = iStart; i <= loop_ub; i++) {
      qnear[i] = qnear[i] * detail->wings.rear_starboard.quadrature.CD_near[i];
    }
  } else {
    binary_expand_op_7(qnear, detail);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r16[i];
    alpha0[i1] = P->geom.rear.wing.area_each * qdeep[i1] *
      detail->wings.rear_starboard.quadrature.CL_deep[i1];
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r16[i];
    qnear[i1] = P->geom.rear.wing.area_each * qdeep[i1] *
      detail->wings.rear_starboard.quadrature.CD_deep[i1];
  }

  if (detail->wings.rear_starboard.quadrature.deep_weight.size(1) == qdeep.size
      (1)) {
    loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1) - 1;
    qdeep.set_size(1, detail->wings.rear_starboard.quadrature.deep_weight.size(1));
    iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
      1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
      r1 = _mm_loadu_pd(&qdeep[i]);
      _mm_storeu_pd(&qdeep[i], _mm_mul_pd(_mm_mul_pd(r, _mm_set1_pd
        (P->geom.rear.wing.area_each)), r1));
    }

    for (i = iStart; i <= loop_ub; i++) {
      qdeep[i] = detail->wings.rear_starboard.quadrature.deep_weight[i] *
        P->geom.rear.wing.area_each * qdeep[i];
    }
  } else {
    binary_expand_op_6(qdeep, detail, P);
  }

  if (detail->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
    i = alpha0.size(1);
  } else {
    i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  }

  if (qdeep.size(1) == 1) {
    i1 = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  } else {
    i1 = qdeep.size(1);
  }

  if (i == 1) {
    nHigh = i1;
  } else {
    nHigh = i;
  }

  if ((detail->wings.rear_starboard.quadrature.near_weight.size(1) ==
       alpha0.size(1)) && (qdeep.size(1) ==
       detail->wings.rear_starboard.quadrature.CL_deep.size(1)) && (i == i1) &&
      (load_weights.size(0) == nHigh)) {
    loop_ub = load_weights.size(0);
    alpha0.set_size(1, load_weights.size(0));
    iStart = (load_weights.size(0) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i]);
      r1 = _mm_loadu_pd(&alpha0[i]);
      r2 = _mm_loadu_pd(&qdeep[i]);
      r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_deep[i]);
      r9 = _mm_loadu_pd(&load_weights[i]);
      _mm_storeu_pd(&alpha0[i], _mm_mul_pd(r9, _mm_add_pd(_mm_mul_pd(r, r1),
        _mm_mul_pd(r2, r3))));
    }

    for (i = iStart; i < loop_ub; i++) {
      alpha0[i] = load_weights[i] *
        (detail->wings.rear_starboard.quadrature.near_weight[i] * alpha0[i] +
         qdeep[i] * detail->wings.rear_starboard.quadrature.CL_deep[i]);
    }
  } else {
    binary_expand_op_5(alpha0, load_weights, detail, qdeep);
  }

  if (detail->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
    i = qnear.size(1);
  } else {
    i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  }

  if (qdeep.size(1) == 1) {
    i1 = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
  } else {
    i1 = qdeep.size(1);
  }

  if (i == 1) {
    b_i = i1;
  } else {
    b_i = i;
  }

  if ((detail->wings.rear_starboard.quadrature.near_weight.size(1) == qnear.size
       (1)) && (qdeep.size(1) ==
                detail->wings.rear_starboard.quadrature.CD_deep.size(1)) && (i ==
       i1) && (load_weights.size(0) == b_i)) {
    loop_ub = load_weights.size(0);
    qnear.set_size(1, load_weights.size(0));
    iStart = (load_weights.size(0) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i]);
      r1 = _mm_loadu_pd(&qnear[i]);
      r2 = _mm_loadu_pd(&qdeep[i]);
      r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CD_deep[i]);
      r9 = _mm_loadu_pd(&load_weights[i]);
      _mm_storeu_pd(&qnear[i], _mm_mul_pd(r9, _mm_add_pd(_mm_mul_pd(r, r1),
        _mm_mul_pd(r2, r3))));
    }

    for (i = iStart; i < loop_ub; i++) {
      qnear[i] = load_weights[i] *
        (detail->wings.rear_starboard.quadrature.near_weight[i] * qnear[i] +
         qdeep[i] * detail->wings.rear_starboard.quadrature.CD_deep[i]);
    }
  } else {
    binary_expand_op_4(qnear, load_weights, detail, qdeep);
  }

  nHigh = active.size(1);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (!active[i]) {
      iStart++;
    }
  }

  r19.set_size(1, iStart);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (!active[i]) {
      r19[iStart] = i;
      iStart++;
    }
  }

  loop_ub_tmp = r19.size(1) - 1;
  for (i = 0; i <= loop_ub_tmp; i++) {
    alpha0[r19[i]] = 0.0;
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    qnear[r19[i]] = 0.0;
  }

  if ((detail->wings.rear_starboard.wet_geometry.wet_fraction > 0.0) &&
      (detail->wings.rear_starboard.wet_geometry.wet_fraction < 1.0)) {
    c_quadratureP_main_wings_integr = true;
  } else {
    c_quadratureP_main_wings_integr = false;
  }

  loop_ub = load_weights.size(0);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  variation = average(detail->wings.rear_starboard.quadrature.near_weight, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  plane_speed = average(detail->wings.rear_starboard.quadrature.deep_weight,
                        b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  flap_bound = average(detail->wings.rear_starboard.quadrature.speed_m_s, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  Ldelta = average(detail->wings.rear_starboard.quadrature.alpha_rad, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  theta_f = average(CLmean, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  K = average(CDmean, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(flap_response, b_vl, detail->wings.rear_starboard.near_flap_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(detail->wings.rear_starboard.quadrature.near_wave_response, b_vl,
          detail->wings.rear_starboard.near_wave_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(detail->wings.rear_starboard.quadrature.deep_wave_response, b_vl,
          detail->wings.rear_starboard.deep_wave_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_height_m = average(detail->wings.rear_starboard.quadrature.CL_near, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_amplitude_m = average(detail->wings.rear_starboard.quadrature.CD_near,
    b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_absolute_omega_rad_s = average
    (detail->wings.rear_starboard.quadrature.CL_deep, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  info_CD_deep = average(detail->wings.rear_starboard.quadrature.CD_deep, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  info_encounter_omega_rad_s = average(encounter, b_vl);
  if (load_weights.size(0) == near_force.size(1)) {
    loop_ub = near_force.size(1);
    points_n_tmp.set_size(3, near_force.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&near_force[3 * i]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd
        (load_weights[i])));
      points_n_tmp[3 * i + 2] = near_force[3 * i + 2] * load_weights[i];
    }

    coder::sum(points_n_tmp, detail->wings.rear_starboard.near_force_b);
  } else {
    binary_expand_op_3(detail, near_force, load_weights);
  }

  if (load_weights.size(0) == deep_force.size(1)) {
    loop_ub = deep_force.size(1);
    points_n_tmp.set_size(3, deep_force.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&deep_force[3 * i]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd
        (load_weights[i])));
      points_n_tmp[3 * i + 2] = deep_force[3 * i + 2] * load_weights[i];
    }

    coder::sum(points_n_tmp, detail->wings.rear_starboard.deep_force_b);
  } else {
    binary_expand_op_2(detail, deep_force, load_weights);
  }

  if (outside.size(1) == r5.size(1)) {
    loop_ub = outside.size(1);
    b_outside.set_size(1, outside.size(1));
    for (i = 0; i < loop_ub; i++) {
      b_outside[i] = (outside[i] && r5[i]);
    }

    crosses_branch = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= b_outside.size(1))) {
      if (b_outside[nHigh - 1]) {
        crosses_branch = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
  } else {
    crosses_branch = binary_expand_op_1(outside, r5);
  }

  if (detail->wings.rear_starboard.quadrature.h_over_c.size(1) == r5.size(1)) {
    loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
    b_outside.set_size(1, detail->wings.rear_starboard.quadrature.h_over_c.size
                       (1));
    for (i = 0; i < loop_ub; i++) {
      d = detail->wings.rear_starboard.quadrature.h_over_c[i];
      b_outside[i] = (((d < P->main_wings.report_hc_range[0]) || (d >
        P->main_wings.report_hc_range[1])) && r5[i]);
    }

    info_outside_report_depth = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= b_outside.size(1))) {
      if (b_outside[nHigh - 1]) {
        info_outside_report_depth = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
  } else {
    info_outside_report_depth = binary_expand_op(detail, P, r5);
  }

  loop_ub = load_weights.size(0);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  nHigh = 0;
  i = r5.size(1);
  for (iStart = 0; iStart < i; iStart++) {
    if (r5[iStart]) {
      nHigh++;
    }
  }

  b_loop_ub = area_weights.size(0);
  detail->wings.rear_starboard.quadrature.area_weights.set_size(1,
    area_weights.size(0));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.area_weights[i] = area_weights[i];
  }

  detail->wings.rear_starboard.quadrature.load_weights.set_size(1,
    load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.load_weights[i] = load_weights[i];
  }

  for (i = 0; i < 6; i++) {
    detail->wings.rear_port.wrench_b[i] = detail->
      wings.rear_starboard.wrench_b[i];
  }

  detail->wings.rear_port.lift_N = coder::sum(alpha0);
  detail->wings.rear_port.drag_N = coder::sum(qnear);
  detail->wings.rear_port.force_b[0] = detail->wings.rear_starboard.force_b[0];
  detail->wings.rear_port.intrinsic_moment_b[0] =
    detail->wings.rear_starboard.intrinsic_moment_b[0];
  detail->wings.rear_port.position_b[0] =
    detail->wings.rear_starboard.position_b[0];
  detail->wings.rear_port.force_moment_b[0] =
    detail->wings.rear_starboard.force_moment_b[0];
  detail->wings.rear_port.distributed_moment_b[0] =
    detail->wings.rear_starboard.distributed_moment_b[0];
  detail->wings.rear_port.force_b[1] = detail->wings.rear_starboard.force_b[1];
  detail->wings.rear_port.intrinsic_moment_b[1] =
    detail->wings.rear_starboard.intrinsic_moment_b[1];
  detail->wings.rear_port.position_b[1] =
    detail->wings.rear_starboard.position_b[1];
  detail->wings.rear_port.force_moment_b[1] =
    detail->wings.rear_starboard.force_moment_b[1];
  detail->wings.rear_port.distributed_moment_b[1] =
    detail->wings.rear_starboard.distributed_moment_b[1];
  detail->wings.rear_port.force_b[2] = detail->wings.rear_starboard.force_b[2];
  detail->wings.rear_port.intrinsic_moment_b[2] =
    detail->wings.rear_starboard.intrinsic_moment_b[2];
  detail->wings.rear_port.position_b[2] =
    detail->wings.rear_starboard.position_b[2];
  detail->wings.rear_port.force_moment_b[2] =
    detail->wings.rear_starboard.force_moment_b[2];
  detail->wings.rear_port.distributed_moment_b[2] =
    detail->wings.rear_starboard.distributed_moment_b[2];
  detail->wings.rear_port.depth_m = reference_depth;
  detail->wings.rear_port.h_over_c = reference_depth / P->geom.rear.wing.chord;
  detail->wings.rear_port.wet_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.rear_port.wet_area_m2 = P->geom.rear.wing.area_each *
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.rear_port.wet_load_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_load_fraction;
  detail->wings.rear_port.near_weight = variation;
  detail->wings.rear_port.deep_weight = plane_speed;
  detail->wings.rear_port.speed_m_s = flap_bound;
  detail->wings.rear_port.alpha_rad = Ldelta;
  detail->wings.rear_port.delta_rad = delta;
  detail->wings.rear_port.delta_mean_rad = delta0;
  detail->wings.rear_port.delta_amplitude_rad = delta_a;
  detail->wings.rear_port.aspect_ratio = AR_tmp;
  detail->wings.rear_port.lift_slope_per_rad = slope;
  detail->wings.rear_port.flap_effectiveness = effectiveness;
  detail->wings.rear_port.CL_mean_near = theta_f;
  detail->wings.rear_port.CD_mean_near = K;
  detail->wings.rear_port.near_flap_response[0] =
    detail->wings.rear_starboard.near_flap_response[0];
  detail->wings.rear_port.near_wave_response[0] =
    detail->wings.rear_starboard.near_wave_response[0];
  detail->wings.rear_port.deep_wave_response[0] =
    detail->wings.rear_starboard.deep_wave_response[0];
  detail->wings.rear_port.near_flap_response[1] =
    detail->wings.rear_starboard.near_flap_response[1];
  detail->wings.rear_port.near_wave_response[1] =
    detail->wings.rear_starboard.near_wave_response[1];
  detail->wings.rear_port.deep_wave_response[1] =
    detail->wings.rear_starboard.deep_wave_response[1];
  detail->wings.rear_port.CL_near = wave_height_m;
  detail->wings.rear_port.CD_near = wave_amplitude_m;
  detail->wings.rear_port.CL_deep = wave_absolute_omega_rad_s;
  detail->wings.rear_port.CD_deep = info_CD_deep;
  detail->wings.rear_port.wave_phase_rad = wave_phase_rad;
  detail->wings.rear_port.encounter_omega_rad_s = info_encounter_omega_rad_s;
  detail->wings.rear_port.near_force_b[0] =
    detail->wings.rear_starboard.near_force_b[0];
  detail->wings.rear_port.deep_force_b[0] =
    detail->wings.rear_starboard.deep_force_b[0];
  detail->wings.rear_port.near_force_b[1] =
    detail->wings.rear_starboard.near_force_b[1];
  detail->wings.rear_port.deep_force_b[1] =
    detail->wings.rear_starboard.deep_force_b[1];
  detail->wings.rear_port.near_force_b[2] =
    detail->wings.rear_starboard.near_force_b[2];
  detail->wings.rear_port.deep_force_b[2] =
    detail->wings.rear_starboard.deep_force_b[2];
  detail->wings.rear_port.empirical_fallback = crosses_branch;
  detail->wings.rear_port.partial_immersion_unvalidated =
    c_quadratureP_main_wings_integr;
  detail->wings.rear_port.outside_report_depth = info_outside_report_depth;
  detail->wings.rear_port.provisional_parameters = true;
  detail->wings.rear_port.near_data_marked_calibrated =
    P->main_wings.near.calibrated;
  detail->wings.rear_port.reference_speed_m_s = average(Uref, b_vl);
  detail->wings.rear_port.integration_points = info_integration_points;
  detail->wings.rear_port.load_evaluation_points = nHigh;
  detail->wings.rear_port.wet_geometry.wet_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.rear_port.wet_geometry.wet_load_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_load_fraction;
  detail->wings.rear_port.wet_geometry.wet_centroid_local_m[0] =
    detail->wings.rear_starboard.wet_geometry.wet_centroid_local_m[0];
  detail->wings.rear_port.wet_geometry.load_centroid_local_m[0] =
    detail->wings.rear_starboard.wet_geometry.load_centroid_local_m[0];
  detail->wings.rear_port.wet_geometry.wet_centroid_local_m[1] =
    detail->wings.rear_starboard.wet_geometry.wet_centroid_local_m[1];
  detail->wings.rear_port.wet_geometry.load_centroid_local_m[1] =
    detail->wings.rear_starboard.wet_geometry.load_centroid_local_m[1];
  detail->wings.rear_port.wet_geometry.shallowest_depth_m =
    detail->wings.rear_starboard.wet_geometry.shallowest_depth_m;
  detail->wings.rear_port.wet_geometry.deepest_depth_m =
    detail->wings.rear_starboard.wet_geometry.deepest_depth_m;
  detail->wings.rear_port.wet_geometry.chord_load_power =
    detail->wings.rear_starboard.wet_geometry.chord_load_power;
  detail->wings.rear_port.wet_geometry.c_wave_surface_linearized_per_c =
    detail->wings.rear_starboard.wet_geometry.c_wave_surface_linearized_per_c;
  detail->wings.rear_port.quadrature.positions_b.set_size(3,
    detail->wings.rear_starboard.quadrature.positions_b.size(1));
  loop_ub_tmp = 3 * detail->wings.rear_starboard.quadrature.positions_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.rear_port.quadrature.positions_b[i] =
      detail->wings.rear_starboard.quadrature.positions_b[i];
  }

  detail->wings.rear_port.quadrature.area_weights.set_size(1,
    detail->wings.rear_port.quadrature.area_weights.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.area_weights.size(1);
  detail->wings.rear_port.quadrature.area_weights.set_size
    (detail->wings.rear_port.quadrature.area_weights.size(0),
     detail->wings.rear_starboard.quadrature.area_weights.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.area_weights[i] =
      detail->wings.rear_starboard.quadrature.area_weights[i];
  }

  detail->wings.rear_port.quadrature.load_weights.set_size(1,
    detail->wings.rear_port.quadrature.load_weights.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.load_weights.size(1);
  detail->wings.rear_port.quadrature.load_weights.set_size
    (detail->wings.rear_port.quadrature.load_weights.size(0),
     detail->wings.rear_starboard.quadrature.load_weights.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.load_weights[i] =
      detail->wings.rear_starboard.quadrature.load_weights[i];
  }

  detail->wings.rear_port.quadrature.forces_b.set_size(3,
    detail->wings.rear_starboard.quadrature.forces_b.size(1));
  loop_ub_tmp = 3 * detail->wings.rear_starboard.quadrature.forces_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.rear_port.quadrature.forces_b[i] =
      detail->wings.rear_starboard.quadrature.forces_b[i];
  }

  detail->wings.rear_port.quadrature.intrinsic_moments_b.set_size(3,
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b.size(1));
  loop_ub_tmp = 3 *
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.rear_port.quadrature.intrinsic_moments_b[i] =
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[i];
  }

  detail->wings.rear_port.quadrature.depth_m.set_size(1,
    detail->wings.rear_port.quadrature.depth_m.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.depth_m.size(1);
  detail->wings.rear_port.quadrature.depth_m.set_size
    (detail->wings.rear_port.quadrature.depth_m.size(0),
     detail->wings.rear_starboard.quadrature.depth_m.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.depth_m[i] =
      detail->wings.rear_starboard.quadrature.depth_m[i];
  }

  detail->wings.rear_port.quadrature.h_over_c.set_size(1,
    detail->wings.rear_port.quadrature.h_over_c.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
  detail->wings.rear_port.quadrature.h_over_c.set_size
    (detail->wings.rear_port.quadrature.h_over_c.size(0),
     detail->wings.rear_starboard.quadrature.h_over_c.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.h_over_c[i] =
      detail->wings.rear_starboard.quadrature.h_over_c[i];
  }

  detail->wings.rear_port.quadrature.near_weight.set_size(1,
    detail->wings.rear_port.quadrature.near_weight.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  detail->wings.rear_port.quadrature.near_weight.set_size
    (detail->wings.rear_port.quadrature.near_weight.size(0),
     detail->wings.rear_starboard.quadrature.near_weight.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.near_weight[i] =
      detail->wings.rear_starboard.quadrature.near_weight[i];
  }

  detail->wings.rear_port.quadrature.deep_weight.set_size(1,
    detail->wings.rear_port.quadrature.deep_weight.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1);
  detail->wings.rear_port.quadrature.deep_weight.set_size
    (detail->wings.rear_port.quadrature.deep_weight.size(0),
     detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.deep_weight[i] =
      detail->wings.rear_starboard.quadrature.deep_weight[i];
  }

  detail->wings.rear_port.quadrature.speed_m_s.set_size(1,
    detail->wings.rear_port.quadrature.speed_m_s.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.speed_m_s.size(1);
  detail->wings.rear_port.quadrature.speed_m_s.set_size
    (detail->wings.rear_port.quadrature.speed_m_s.size(0),
     detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.speed_m_s[i] =
      detail->wings.rear_starboard.quadrature.speed_m_s[i];
  }

  detail->wings.rear_port.quadrature.alpha_rad.set_size(1,
    detail->wings.rear_port.quadrature.alpha_rad.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.alpha_rad.size(1);
  detail->wings.rear_port.quadrature.alpha_rad.set_size
    (detail->wings.rear_port.quadrature.alpha_rad.size(0),
     detail->wings.rear_starboard.quadrature.alpha_rad.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.alpha_rad[i] =
      detail->wings.rear_starboard.quadrature.alpha_rad[i];
  }

  detail->wings.rear_port.quadrature.wave_phase_rad.set_size(1,
    detail->wings.rear_port.quadrature.wave_phase_rad.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1);
  detail->wings.rear_port.quadrature.wave_phase_rad.set_size
    (detail->wings.rear_port.quadrature.wave_phase_rad.size(0),
     detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.wave_phase_rad[i] =
      detail->wings.rear_starboard.quadrature.wave_phase_rad[i];
  }

  detail->wings.rear_port.quadrature.CL_near.set_size(1,
    detail->wings.rear_port.quadrature.CL_near.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CL_near.size(1);
  detail->wings.rear_port.quadrature.CL_near.set_size
    (detail->wings.rear_port.quadrature.CL_near.size(0),
     detail->wings.rear_starboard.quadrature.CL_near.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.CL_near[i] =
      detail->wings.rear_starboard.quadrature.CL_near[i];
  }

  detail->wings.rear_port.quadrature.CD_near.set_size(1,
    detail->wings.rear_port.quadrature.CD_near.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CD_near.size(1);
  detail->wings.rear_port.quadrature.CD_near.set_size
    (detail->wings.rear_port.quadrature.CD_near.size(0),
     detail->wings.rear_starboard.quadrature.CD_near.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.CD_near[i] =
      detail->wings.rear_starboard.quadrature.CD_near[i];
  }

  detail->wings.rear_port.quadrature.CL_deep.set_size(1,
    detail->wings.rear_port.quadrature.CL_deep.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  detail->wings.rear_port.quadrature.CL_deep.set_size
    (detail->wings.rear_port.quadrature.CL_deep.size(0),
     detail->wings.rear_starboard.quadrature.CL_deep.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.CL_deep[i] =
      detail->wings.rear_starboard.quadrature.CL_deep[i];
  }

  detail->wings.rear_port.quadrature.CD_deep.set_size(1,
    detail->wings.rear_port.quadrature.CD_deep.size(1));
  loop_ub = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
  detail->wings.rear_port.quadrature.CD_deep.set_size
    (detail->wings.rear_port.quadrature.CD_deep.size(0),
     detail->wings.rear_starboard.quadrature.CD_deep.size(1));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_port.quadrature.CD_deep[i] =
      detail->wings.rear_starboard.quadrature.CD_deep[i];
  }

  detail->wings.rear_port.quadrature.near_wave_response.set_size(2,
    detail->wings.rear_starboard.quadrature.near_wave_response.size(1));
  loop_ub_tmp = detail->wings.rear_starboard.quadrature.near_wave_response.size
    (1) << 1;
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.rear_port.quadrature.near_wave_response[i] =
      detail->wings.rear_starboard.quadrature.near_wave_response[i];
  }

  detail->wings.rear_port.quadrature.deep_wave_response.set_size(2,
    detail->wings.rear_starboard.quadrature.deep_wave_response.size(1));
  loop_ub_tmp = detail->wings.rear_starboard.quadrature.deep_wave_response.size
    (1) << 1;
  for (i = 0; i < loop_ub_tmp; i++) {
    detail->wings.rear_port.quadrature.deep_wave_response[i] =
      detail->wings.rear_starboard.quadrature.deep_wave_response[i];
  }

  b_P[0] = P->main_wings.quarter_chord_offset_c[3] * P->geom.rear.wing.chord;

  //  Resolve strong local-flow gradients with the original dense rule.
  c_quadratureP_main_wings_integr = P->main_wings.integration.strip_enable;
  detail->wings.rear_starboard.force_moment_b[0] = (a->nu_r[0] +
    (a->geometry.r_rwr[2] * a->nu[4] - a->geometry.r_rwr[1] * a->nu[5])) +
    a->geometry.rdot_rwr[0];
  detail->wings.rear_starboard.force_moment_b[1] = (a->nu_r[1] +
    (a->geometry.r_rwr[0] * a->nu[5] - a->geometry.r_rwr[2] * a->nu[3])) +
    a->geometry.rdot_rwr[1];
  detail->wings.rear_starboard.force_moment_b[2] = (a->nu_r[2] +
    (a->geometry.r_rwr[1] * a->nu[3] - a->geometry.r_rwr[0] * a->nu[4])) +
    a->geometry.rdot_rwr[2];
  for (i = 0; i < 3; i++) {
    d = positions[i + 9];
    detail->wings.rear_starboard.intrinsic_moment_b[i] = d;
    detail->wings.rear_starboard.position_b[i] = d + ((rotations[3].f1[i] * b_P
      [0] + rotations[3].f1[i + 3] * 0.0) + rotations[3].f1[i + 6] * 0.0);
    detail->wings.rear_starboard.force_b[i] = a->nu[i + 3];
  }

  if (P->geom.rear.wing.chord_follows_arm) {
    detail->wings.rear_starboard.force_b[0] = a->nu[3];
    detail->wings.rear_starboard.force_b[1] = a->fold_rates[1] + a->nu[4];
    detail->wings.rear_starboard.force_b[2] = a->nu[5];
  }

  variation = coder::b_norm(detail->wings.rear_starboard.force_b) *
    variation_tmp / 2.0;
  for (i = 0; i < 3; i++) {
    detail->wings.rear_starboard.force_b[i] = 0.0;
    detail->wings.rear_starboard.force_b[i] += rotations[3].f1[3 * i] *
      detail->wings.rear_starboard.force_moment_b[0];
    detail->wings.rear_starboard.force_b[i] += rotations[3].f1[3 * i + 1] *
      detail->wings.rear_starboard.force_moment_b[1];
    detail->wings.rear_starboard.force_b[i] += rotations[3].f1[3 * i + 2] *
      detail->wings.rear_starboard.force_moment_b[2];
  }

  plane_speed = muDoubleScalarHypot(detail->wings.rear_starboard.force_b[0],
    detail->wings.rear_starboard.force_b[2]);
  flap_bound = 0.017453292519943295 * muDoubleScalarAbs(command->main_flap_deg[3]);
  if (b) {
    flap_bound += 0.017453292519943295 * P->main_wings.flap.amplitude_deg[3];
  }

  if ((variation > 0.0) && ((muDoubleScalarAbs(muDoubleScalarAbs
         (muDoubleScalarAtan2(detail->wings.rear_starboard.force_b[2],
           detail->wings.rear_starboard.force_b[0]) -
          P->main_wings.alpha_zero_rad[3]) - P->main_wings.alpha_limit_rad[3]) <=
        muDoubleScalarAsin(muDoubleScalarMin(variation / muDoubleScalarMax
          (plane_speed, 2.2204460492503131E-16), 1.0)) + flap_bound) ||
       (detail->wings.rear_starboard.force_b[0] <= variation) ||
       (muDoubleScalarAbs(plane_speed - P->main_wings.min_speed_m_s) <=
        variation))) {
    crosses_branch = true;
  } else {
    crosses_branch = false;
  }

  if ((variation > P->main_wings.integration.velocity_variation_limit *
       muDoubleScalarMax(coder::b_norm
                         (detail->wings.rear_starboard.force_moment_b),
                         P->main_wings.min_speed_m_s)) || crosses_branch) {
    c_quadratureP_main_wings_integr = false;
  }

  std::copy(&rotations[3].f1[0], &rotations[3].f1[9], &dv[0]);
  std::copy(&state[0], &state[12], &b_state[0]);
  b_P[0] = P->wave.direction_n[0];
  b_P[1] = P->wave.direction_n[1];
  b_P[2] = P->wave.direction_n[2];
  c_P[0] = P->wave.reference_position_n[0];
  c_P[1] = P->wave.reference_position_n[1];
  c_P[2] = P->wave.reference_position_n[2];
  auv_main_quadrature_compiled(P->geom.rear.wing.span, P->geom.rear.wing.chord,
    P->geom.rear.wing.thickness, dv, &positions[9], b_state,
    c_quadratureP_main_wings_integr,
    P->main_wings.integration.chord_subdivisions,
    P->main_wings.integration.span_subdivisions, P->buoy.waterline_depth,
    P->surface.enable, P->wave.height_m, P->wave.period_s, P->wave.wavelength_m,
    b_P, P->wave.phase0_rad, c_P, P->wave.reference_time_s, b_time,
    P->main_wings.quarter_chord_offset_c[3], local, area_weights, load_weights,
    detail->wings.rear_starboard.wet_geometry);
  info_integration_points = local.size(0);
  if (local.size(0) == 0) {
    local.set_size(1, 2);
    local[0] = 0.0;
    local[1] = 0.0;
    area_weights.set_size(1);
    area_weights[0] = 0.0;
    load_weights.set_size(1);
    load_weights[0] = 0.0;

    //  仅供离水诊断，不产生载荷。
  }

  loop_ub = local.size(0);
  flap_response.set_size(2, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    flap_response[2 * i] = local[i];
    flap_response[2 * i + 1] = local[i + local.size(0)];
  }

  b_flap_response.set_size(3, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    for (i1 = 0; i1 < 2; i1++) {
      b_flap_response[i1 + b_flap_response.size(0) * i] = flap_response[i1 + 2 *
        i];
    }

    b_flap_response[b_flap_response.size(0) * i + 2] = 0.0;
  }

  coder::internal::blas::mtimes(rotations[3].f1, b_flap_response, offsets);
  b_loop_ub = offsets.size(1);
  detail->wings.rear_starboard.quadrature.positions_b.set_size(3, offsets.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.intrinsic_moment_b[0]);
    r1 = _mm_loadu_pd(&offsets[3 * i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.positions_b[3 * i],
                  _mm_add_pd(r, r1));
    detail->wings.rear_starboard.quadrature.positions_b[3 * i + 2] =
      detail->wings.rear_starboard.intrinsic_moment_b[2] + offsets[3 * i + 2];
  }

  coder::repmat(&rates[9], static_cast<real_T>(local.size(0)), rdot);
  if (P->geom.rear.wing.chord_follows_arm) {
    b_P[0] = 0.0;
    b_P[1] = a->fold_rates[1];
    b_P[2] = 0.0;
    coder::repmat(b_P, static_cast<real_T>(local.size(0)), b_a);
    points_n_tmp.set_size(3, b_a.size(1));
    if (b_a.size(1) != 0) {
      nHigh = 3 * (b_a.size(1) - 1) + 1;
      for (iStart = 1; iStart <= nHigh; iStart += 3) {
        b_i = iStart - 2;
        for (i1 = iStart; i1 <= b_i; i1 += 2) {
          r = _mm_loadu_pd(&b_a[i1]);
          r1 = _mm_loadu_pd(&offsets[i1 + 1]);
          r2 = _mm_loadu_pd(&b_a[i1 + 1]);
          r3 = _mm_loadu_pd(&offsets[i1]);
          _mm_storeu_pd(&points_n_tmp[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&b_a[i1 + 1]);
          r1 = _mm_loadu_pd(&offsets[i1 - 1]);
          r2 = _mm_loadu_pd(&b_a[i1 - 1]);
          r3 = _mm_loadu_pd(&offsets[i1 + 1]);
          _mm_storeu_pd(&points_n_tmp[i1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
          r = _mm_loadu_pd(&b_a[i1 - 1]);
          r1 = _mm_loadu_pd(&offsets[i1]);
          r2 = _mm_loadu_pd(&b_a[i1]);
          r3 = _mm_loadu_pd(&offsets[i1 - 1]);
          _mm_storeu_pd(&points_n_tmp[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1),
            _mm_mul_pd(r2, r3)));
        }

        for (i1 = iStart; i1 <= iStart; i1++) {
          d = b_a[i1 + 1];
          variation = offsets[i1 + 1];
          points_n_tmp[i1 - 1] = b_a[i1] * variation - d * offsets[i1];
          plane_speed = b_a[i1 - 1];
          flap_bound = offsets[i1 - 1];
          points_n_tmp[i1] = d * flap_bound - plane_speed * variation;
          points_n_tmp[i1 + 1] = plane_speed * offsets[i1] - b_a[i1] *
            flap_bound;
        }
      }
    }

    if (rdot.size(1) == points_n_tmp.size(1)) {
      b_loop_ub = 3 * rdot.size(1);
      rdot.set_size(3, rdot.size(1));
      iStart = (b_loop_ub / 2) << 1;
      b_i = iStart - 2;
      for (i = 0; i <= b_i; i += 2) {
        r = _mm_loadu_pd(&rdot[i]);
        r1 = _mm_loadu_pd(&points_n_tmp[i]);
        _mm_storeu_pd(&rdot[i], _mm_add_pd(r, r1));
      }

      for (i = iStart; i < b_loop_ub; i++) {
        rdot[i] = rdot[i] + points_n_tmp[i];
      }
    } else {
      plus(rdot, points_n_tmp);
    }
  }

  coder::repmat(&a->nu[3], static_cast<real_T>(local.size(0)), b_a);
  offsets.set_size(3, b_a.size(1));
  if (b_a.size(1) != 0) {
    nHigh = 3 * (b_a.size(1) - 1) + 1;
    for (iStart = 1; iStart <= nHigh; iStart += 3) {
      b_i = iStart - 2;
      for (i1 = iStart; i1 <= b_i; i1 += 2) {
        r = _mm_loadu_pd(&b_a[i1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        r2 = _mm_loadu_pd(&b_a[i1 + 1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
        r = _mm_loadu_pd(&b_a[i1 + 1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        r2 = _mm_loadu_pd(&b_a[i1 - 1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2,
          r3)));
        r = _mm_loadu_pd(&b_a[i1 - 1]);
        r1 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        r2 = _mm_loadu_pd(&b_a[i1]);
        r3 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
      }

      for (i1 = iStart; i1 <= iStart; i1++) {
        d = b_a[i1 + 1];
        variation = detail->wings.rear_starboard.quadrature.positions_b[i1 + 1];
        offsets[i1 - 1] = b_a[i1] * variation - d *
          detail->wings.rear_starboard.quadrature.positions_b[i1];
        plane_speed = b_a[i1 - 1];
        flap_bound = detail->wings.rear_starboard.quadrature.positions_b[i1 - 1];
        offsets[i1] = d * flap_bound - plane_speed * variation;
        offsets[i1 + 1] = plane_speed *
          detail->wings.rear_starboard.quadrature.positions_b[i1] - b_a[i1] *
          flap_bound;
      }
    }
  }

  if (offsets.size(1) == rdot.size(1)) {
    b_loop_ub = rdot.size(1);
    b_a.set_size(3, rdot.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      r = _mm_loadu_pd(&center_velocity_tmp[0]);
      r1 = _mm_loadu_pd(&offsets[3 * i]);
      r2 = _mm_loadu_pd(&rdot[3 * i]);
      _mm_storeu_pd(&b_a[3 * i], _mm_add_pd(_mm_add_pd(r, r1), r2));
      b_a[3 * i + 2] = (center_velocity_tmp[2] + offsets[3 * i + 2]) + rdot[3 *
        i + 2];
    }

    b_loop_ub = b_a.size(1);
    offsets.set_size(3, b_a.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      offsets[3 * i] = b_a[3 * i];
      offsets[3 * i + 1] = b_a[3 * i + 1];
      offsets[3 * i + 2] = b_a[3 * i + 2];
    }

    coder::internal::blas::b_mtimes(rotations[3].f1, offsets, vl);
  } else {
    binary_expand_op_26(vl, rotations, center_velocity_tmp, offsets, rdot);
  }

  b_loop_ub = vl.size(1);
  b_vl.set_size(1, vl.size(1));
  alpha0.set_size(1, vl.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    b_vl[i] = vl[3 * i];
    alpha0[i] = vl[3 * i + 2];
  }

  b_i = b_vl.size(1);
  nHigh = alpha0.size(1);
  i = muIntScalarMin_sint32(b_i, nHigh);
  detail->wings.rear_starboard.quadrature.speed_m_s.set_size(1, i);
  for (iStart = 0; iStart < i; iStart++) {
    detail->wings.rear_starboard.quadrature.speed_m_s[iStart] =
      muDoubleScalarHypot(b_vl[iStart], alpha0[iStart]);
  }

  b_vl.set_size(1, vl.size(1));
  alpha0.set_size(1, vl.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    b_vl[i] = vl[3 * i + 2];
    alpha0[i] = vl[3 * i];
  }

  nHigh = b_vl.size(1);
  b_i = alpha0.size(1);
  i = muIntScalarMin_sint32(nHigh, b_i);
  detail->wings.rear_starboard.quadrature.alpha_rad.set_size(1, i);
  for (iStart = 0; iStart < i; iStart++) {
    detail->wings.rear_starboard.quadrature.alpha_rad[iStart] =
      muDoubleScalarAtan2(b_vl[iStart], alpha0[iStart]);
  }

  coder::internal::blas::c_mtimes(a->R,
    detail->wings.rear_starboard.quadrature.positions_b, offsets);
  b_loop_ub = offsets.size(1);
  points_n_tmp.set_size(3, offsets.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    r = _mm_loadu_pd(&b_points_n_tmp[0]);
    r1 = _mm_loadu_pd(&offsets[3 * i]);
    _mm_storeu_pd(&points_n_tmp[3 * i], _mm_add_pd(r, r1));
    points_n_tmp[3 * i + 2] = b_points_n_tmp[2] + offsets[3 * i + 2];
  }

  b_loop_ub = points_n_tmp.size(1);
  offsets.set_size(3, points_n_tmp.size(1));
  loop_ub_tmp = 3 * points_n_tmp.size(1);
  for (i = 0; i < loop_ub_tmp; i++) {
    offsets[i] = points_n_tmp[i];
  }

  for (i = 0; i < 3; i++) {
    detail->wings.rear_starboard.force_b[i] = state[i] + ((a->R[i] *
      detail->wings.rear_starboard.position_b[0] + a->R[i + 3] *
      detail->wings.rear_starboard.position_b[1]) + a->R[i + 6] *
      detail->wings.rear_starboard.position_b[2]);
  }

  c_quadratureP_main_wings_integr = auv_wave_compiled
    (detail->wings.rear_starboard.force_b, b_time, P->buoy.waterline_depth,
     P->wave.height_m, P->wave.period_s, P->wave.wavelength_m,
     P->wave.direction_n, P->wave.phase0_rad, P->wave.reference_position_n,
     P->wave.reference_time_s, wave_height_m, wave_amplitude_m, variation,
     plane_speed, wave_phase_rad, wave_absolute_omega_rad_s, b_P);
  detail->wings.rear_starboard.quadrature.depth_m.set_size(1, points_n_tmp.size
    (1));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.depth_m[i] = offsets[3 * i + 2] -
      P->buoy.waterline_depth;
  }

  detail->wings.rear_starboard.quadrature.h_over_c.set_size(1,
    detail->wings.rear_starboard.quadrature.depth_m.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.depth_m.size(1);
  reference_depth = detail->wings.rear_starboard.force_b[2] -
    P->buoy.waterline_depth;
  b_a.set_size(3, points_n_tmp.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.h_over_c[i] =
      detail->wings.rear_starboard.quadrature.depth_m[i] /
      P->geom.rear.wing.chord;
    r = _mm_loadu_pd(&offsets[3 * i]);
    r1 = _mm_loadu_pd(&detail->wings.rear_starboard.force_b[0]);
    _mm_storeu_pd(&b_a[3 * i], _mm_sub_pd(r, r1));
    b_a[3 * i + 2] = offsets[3 * i + 2] - detail->wings.rear_starboard.force_b[2];
  }

  b_loop_ub = b_a.size(1);
  offsets.set_size(3, b_a.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    offsets[3 * i] = b_a[3 * i];
    offsets[3 * i + 1] = b_a[3 * i + 1];
    offsets[3 * i + 2] = b_a[3 * i + 2];
  }

  coder::internal::blas::d_mtimes(b_P, offsets,
    detail->wings.rear_starboard.quadrature.wave_phase_rad);
  detail->wings.rear_starboard.quadrature.wave_phase_rad.set_size(1,
    detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1) - 1;
  iStart = (detail->wings.rear_starboard.quadrature.wave_phase_rad.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.wave_phase_rad[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.wave_phase_rad[i],
                  _mm_sub_pd(_mm_set1_pd(wave_phase_rad), r));
  }

  for (i = iStart; i <= b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.wave_phase_rad[i] = wave_phase_rad -
      detail->wings.rear_starboard.quadrature.wave_phase_rad[i];
  }

  detail->wings.rear_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.h_over_c.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
  for (i = 0; i < b_loop_ub; i++) {
    flap_bound = (detail->wings.rear_starboard.quadrature.h_over_c[i] -
                  P->main_wings.near_full_hc) / P_tmp;
    detail->wings.rear_starboard.quadrature.deep_weight[i] = muDoubleScalarMin
      (muDoubleScalarMax(flap_bound, 0.0), 1.0);
  }

  detail->wings.rear_starboard.quadrature.deep_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1) - 1;
  iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i],
                  _mm_mul_pd(_mm_mul_pd(r, r), _mm_sub_pd(_mm_set1_pd(3.0),
      _mm_mul_pd(_mm_set1_pd(2.0), r))));
  }

  for (i = iStart; i <= b_loop_ub; i++) {
    d = detail->wings.rear_starboard.quadrature.deep_weight[i];
    d = d * d * (3.0 - 2.0 * d);
    detail->wings.rear_starboard.quadrature.deep_weight[i] = d;
  }

  detail->wings.rear_starboard.quadrature.near_weight.set_size(1,
    detail->wings.rear_starboard.quadrature.deep_weight.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1);
  iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
    1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
    _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i],
                  _mm_sub_pd(_mm_set1_pd(1.0), r));
  }

  for (i = iStart; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.near_weight[i] = 1.0 -
      detail->wings.rear_starboard.quadrature.deep_weight[i];
  }

  delta0 = 0.017453292519943295 * command->main_flap_deg[3];
  delta_a = 0.0;
  theta_f = 0.0;
  if (b) {
    delta_a = 0.017453292519943295 * P->main_wings.flap.amplitude_deg[3];
    theta_f = 6.2831853071795862 * P->main_wings.flap.frequency_hz[3] * (b_time
      - P->main_wings.flap.time_origin_s) + 0.017453292519943295 *
      P->main_wings.flap.phase_deg[3];
  }

  if (!(muDoubleScalarAbs(57.295779513082323 * delta0) + 57.295779513082323 *
        delta_a <= P->main_wings.flap.limit_deg[3])) {
    b_error(emlrt_marshallOut(cv), b_emlrt_marshallOut(cv1), emlrt_marshallOut
            (4.0), emlrtMCI);
  }

  delta = delta0 + delta_a * muDoubleScalarSin(theta_f);

  //  每片翼只计算一次整翼AR及襟翼效率；面元不作为独立有限翼。
  slope = P->main_wings.lift_slope_scale[3] * 2.0 * 3.1415926535897931 * AR_tmp /
    slope_tmp;
  variation = muDoubleScalarAcos(2.0 * P->main_wings.flap_chord_ratio[3] - 1.0);
  effectiveness = (1.0 - (variation - muDoubleScalarSin(variation)) /
                   3.1415926535897931) * P->main_wings.flap_span_ratio[3] *
    P->main_wings.flap_efficiency[3];
  Ldelta = slope * effectiveness;
  K = 1.0 / (3.1415926535897931 * P->main_wings.oswald_efficiency[3] * AR_tmp);
  b_loop_ub = detail->wings.rear_starboard.quadrature.alpha_rad.size(1);
  alpha0.set_size(1, detail->wings.rear_starboard.quadrature.alpha_rad.size(1));
  variation = P->main_wings.alpha_zero_rad[3];
  iStart = (detail->wings.rear_starboard.quadrature.alpha_rad.size(1) / 2) << 1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.alpha_rad[i]);
    _mm_storeu_pd(&alpha0[i], _mm_sub_pd(r, _mm_set1_pd(variation)));
  }

  for (i = iStart; i < b_loop_ub; i++) {
    alpha0[i] = detail->wings.rear_starboard.quadrature.alpha_rad[i] - variation;
  }

  b_loop_ub = alpha0.size(1);
  GDf.set_size(1, alpha0.size(1));
  nHigh = (alpha0.size(1) / 2) << 1;
  iStart = nHigh - 2;
  for (i = 0; i <= iStart; i += 2) {
    r = _mm_loadu_pd(&alpha0[i]);
    _mm_storeu_pd(&GDf[i], _mm_mul_pd(_mm_set1_pd(slope), r));
  }

  for (i = nHigh; i < b_loop_ub; i++) {
    GDf[i] = slope * alpha0[i];
  }

  b_loop_ub = GDf.size(1);
  detail->wings.rear_starboard.quadrature.CL_near.set_size(1, GDf.size(1));
  variation = Ldelta * delta0;
  detail->wings.rear_starboard.quadrature.CL_deep.set_size(1, GDf.size(1));
  plane_speed = Ldelta * delta;
  for (i = 0; i < b_loop_ub; i++) {
    d = GDf[i];
    detail->wings.rear_starboard.quadrature.CL_near[i] = muDoubleScalarMin
      (muDoubleScalarMax(d + variation, -P->main_wings.CL_limit[3]),
       P->main_wings.CL_limit[3]);
    detail->wings.rear_starboard.quadrature.CL_deep[i] = muDoubleScalarMin
      (muDoubleScalarMax(d + plane_speed, -P->main_wings.CL_limit[3]),
       P->main_wings.CL_limit[3]);
  }

  detail->wings.rear_starboard.quadrature.CD_deep.set_size(1,
    detail->wings.rear_starboard.quadrature.CL_deep.size(1));
  b_loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  for (i = 0; i < b_loop_ub; i++) {
    flap_bound = detail->wings.rear_starboard.quadrature.CL_deep[i];
    detail->wings.rear_starboard.quadrature.CD_deep[i] = P->main_wings.CD0[3] +
      K * muDoubleScalarPower(flap_bound, 2.0);
  }

  alpha0.set_size(1, alpha0.size(1));
  variation = effectiveness * delta;
  b_loop_ub = alpha0.size(1) - 1;
  for (i = 0; i <= iStart; i += 2) {
    r = _mm_loadu_pd(&alpha0[i]);
    _mm_storeu_pd(&alpha0[i], _mm_add_pd(r, _mm_set1_pd(variation)));
  }

  for (i = nHigh; i <= b_loop_ub; i++) {
    alpha0[i] = alpha0[i] + variation;
  }

  i1 = alpha0.size(1);
  GDf.set_size(1, alpha0.size(1));
  for (iStart = 0; iStart < i1; iStart++) {
    GDf[iStart] = muDoubleScalarAbs(alpha0[iStart]);
  }

  if (GDf.size(1) == vl.size(1)) {
    outside.set_size(1, alpha0.size(1));
    for (i = 0; i < i1; i++) {
      outside[i] = ((GDf[i] > P->main_wings.alpha_limit_rad[3]) || (vl[3 * i] <=
        0.0));
    }
  } else {
    binary_expand_op_25(outside, GDf, P, vl);
  }

  nHigh = outside.size(1);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (outside[i]) {
      iStart++;
    }
  }

  r20.set_size(1, iStart);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (outside[i]) {
      r20[iStart] = i;
      iStart++;
    }
  }

  b_loop_ub = r20.size(1);
  GDf.set_size(1, r20.size(1));
  for (i = 0; i < b_loop_ub; i++) {
    GDf[i] = 2.0 * detail->wings.rear_starboard.quadrature.alpha_rad[r20[i]];
  }

  plane_speed = 0.5 * P->main_wings.CD90[3];
  for (iStart = 0; iStart < b_loop_ub; iStart++) {
    GDf[iStart] = muDoubleScalarSin(GDf[iStart]);
  }

  loop_ub_tmp = GDf.size(1) - 1;
  for (i = 0; i <= loop_ub_tmp; i++) {
    detail->wings.rear_starboard.quadrature.CL_deep[r20[i]] = plane_speed *
      GDf[i];
  }

  alpha0.set_size(1, r20.size(1));
  for (iStart = 0; iStart < b_loop_ub; iStart++) {
    alpha0[iStart] = muDoubleScalarSin
      (detail->wings.rear_starboard.quadrature.alpha_rad[r20[iStart]]);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    flap_bound = alpha0[i];
    detail->wings.rear_starboard.quadrature.CD_deep[r20[i]] = P->main_wings.CD0
      [3] + P->main_wings.CD90[3] * muDoubleScalarPower(flap_bound, 2.0);
  }

  c_loop_ub = detail->wings.rear_starboard.quadrature.CL_near.size(1);
  CLmean.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
  CDmean.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    d = detail->wings.rear_starboard.quadrature.CL_near[i];
    CLmean[i] = P->main_wings.near.lift_scale[3] * d +
      P->main_wings.near.mean_CL_offset[3];
    CDmean[i] = P->main_wings.near.drag_scale[3] * (P->main_wings.CD0[3] + K *
      muDoubleScalarPower(d, 2.0)) + P->main_wings.near.mean_CD_offset[3];
  }

  flap_bound = P->main_wings.near.gain_Lf[3];
  GDf.set_size(1, 1);
  GDf[0] = P->main_wings.near.gain_Df[3];
  if (muDoubleScalarIsNaN(P->main_wings.near.gain_Lf[3])) {
    flap_bound = P->main_wings.near.lift_scale[3] * Ldelta;
  }

  crosses_branch = muDoubleScalarIsNaN(P->main_wings.near.gain_Df[3]);
  if (coder::internal::ifWhileCond((const boolean_T *)&crosses_branch)) {
    plane_speed = P->main_wings.near.drag_scale[3] * 2.0 * K;
    GDf.set_size(1, detail->wings.rear_starboard.quadrature.CL_near.size(1));
    iStart = (detail->wings.rear_starboard.quadrature.CL_near.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_near[i]);
      _mm_storeu_pd(&GDf[i], _mm_mul_pd(_mm_mul_pd(_mm_set1_pd(plane_speed), r),
        _mm_set1_pd(Ldelta)));
    }

    for (i = iStart; i < c_loop_ub; i++) {
      GDf[i] = plane_speed * detail->wings.rear_starboard.quadrature.CL_near[i] *
        Ldelta;
    }
  }

  plane_speed = muDoubleScalarSin(theta_f + P->main_wings.near.phase_Lf_rad[3]);
  variation = muDoubleScalarSin(theta_f + P->main_wings.near.phase_Df_rad[3]);
  if (local.size(0) == GDf.size(1)) {
    flap_response.set_size(2, local.size(0));
    for (i = 0; i < loop_ub; i++) {
      flap_response[2 * i] = delta_a * (flap_bound * plane_speed);
    }

    loop_ub = GDf.size(1);
    for (i = 0; i < loop_ub; i++) {
      flap_response[2 * i + 1] = delta_a * (GDf[i] * variation);
    }
  } else {
    binary_expand_op_24(flap_response, delta_a, flap_bound, plane_speed, local,
                        GDf, variation);
  }

  loop_ub = local.size(0);
  detail->wings.rear_starboard.quadrature.near_wave_response.set_size(2,
    local.size(0));
  nHigh = local.size(0) << 1;
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.near_wave_response[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.deep_wave_response.set_size(2,
    local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.deep_wave_response[i] = 0.0;
  }

  encounter.set_size(1, local.size(0));
  for (i = 0; i < loop_ub; i++) {
    encounter[i] = 0.0;
  }

  i1 = load_weights.size(0);
  r5.set_size(1, load_weights.size(0));
  for (i = 0; i < i1; i++) {
    r5[i] = (load_weights[i] > 0.0);
  }

  if (r5.size(1) == detail->wings.rear_starboard.quadrature.speed_m_s.size(1)) {
    active.set_size(1, load_weights.size(0));
    for (i = 0; i < i1; i++) {
      active[i] = (r5[i] && (detail->wings.rear_starboard.quadrature.speed_m_s[i]
        > P->main_wings.min_speed_m_s) && P->main_wings.enable[3]);
    }
  } else {
    binary_expand_op_23(active, r5, detail, P);
  }

  if (c_quadratureP_main_wings_integr) {
    c_quadratureP_main_wings_integr = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= active.size(1))) {
      if (active[nHigh - 1]) {
        c_quadratureP_main_wings_integr = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }

    if (c_quadratureP_main_wings_integr) {
      //  将整翼标量增益作为局部系数密度近似，按各点波相位分配；仍需CFD校核空间分布。
      coder::repmat(&a->nu[3], static_cast<real_T>(local.size(0)), b_a);
      offsets.set_size(3, b_a.size(1));
      if (b_a.size(1) != 0) {
        nHigh = 3 * (b_a.size(1) - 1) + 1;
        for (iStart = 1; iStart <= nHigh; iStart += 3) {
          b_i = iStart - 2;
          for (i1 = iStart; i1 <= b_i; i1 += 2) {
            r = _mm_loadu_pd(&b_a[i1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 + 1]);
            r2 = _mm_loadu_pd(&b_a[i1 + 1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1]);
            _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1),
              _mm_mul_pd(r2, r3)));
            r = _mm_loadu_pd(&b_a[i1 + 1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 - 1]);
            r2 = _mm_loadu_pd(&b_a[i1 - 1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 + 1]);
            _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
              (r2, r3)));
            r = _mm_loadu_pd(&b_a[i1 - 1]);
            r1 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1]);
            r2 = _mm_loadu_pd(&b_a[i1]);
            r3 = _mm_loadu_pd
              (&detail->wings.rear_starboard.quadrature.positions_b[i1 - 1]);
            _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1),
              _mm_mul_pd(r2, r3)));
          }

          for (i1 = iStart; i1 <= iStart; i1++) {
            d = b_a[i1 + 1];
            variation = detail->wings.rear_starboard.quadrature.positions_b[i1 +
              1];
            offsets[i1 - 1] = b_a[i1] * variation - d *
              detail->wings.rear_starboard.quadrature.positions_b[i1];
            plane_speed = b_a[i1 - 1];
            flap_bound = detail->wings.rear_starboard.quadrature.positions_b[i1
              - 1];
            offsets[i1] = d * flap_bound - plane_speed * variation;
            offsets[i1 + 1] = plane_speed *
              detail->wings.rear_starboard.quadrature.positions_b[i1] - b_a[i1] *
              flap_bound;
          }
        }
      }

      if (offsets.size(1) == rdot.size(1)) {
        i1 = rdot.size(1);
        b_a.set_size(3, rdot.size(1));
        for (i = 0; i < i1; i++) {
          r = _mm_loadu_pd(&offsets[3 * i]);
          r1 = _mm_loadu_pd(&rdot[3 * i]);
          _mm_storeu_pd(&b_a[3 * i], _mm_add_pd(_mm_add_pd(_mm_loadu_pd(&a->nu[0]),
            r), r1));
          b_a[3 * i + 2] = (a->nu[2] + offsets[3 * i + 2]) + rdot[3 * i + 2];
        }

        i1 = b_a.size(1);
        rdot.set_size(3, b_a.size(1));
        for (i = 0; i < i1; i++) {
          rdot[3 * i] = b_a[3 * i];
          rdot[3 * i + 1] = b_a[3 * i + 1];
          rdot[3 * i + 2] = b_a[3 * i + 2];
        }

        coder::internal::blas::c_mtimes(a->R, rdot, offsets);
      } else {
        binary_expand_op_22(offsets, a, rdot);
      }

      coder::internal::blas::d_mtimes(b_P, offsets, encounter);
      encounter.set_size(1, encounter.size(1));
      i1 = encounter.size(1) - 1;
      iStart = (encounter.size(1) / 2) << 1;
      b_i = iStart - 2;
      for (i = 0; i <= b_i; i += 2) {
        r = _mm_loadu_pd(&encounter[i]);
        _mm_storeu_pd(&encounter[i], _mm_sub_pd(_mm_set1_pd
          (wave_absolute_omega_rad_s), r));
      }

      for (i = iStart; i <= i1; i++) {
        encounter[i] = wave_absolute_omega_rad_s - encounter[i];
      }

      if (active.size(1) == 1) {
        b_i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
      } else {
        b_i = active.size(1);
      }

      if ((active.size(1) ==
           detail->wings.rear_starboard.quadrature.near_weight.size(1)) && (b_i ==
           outside.size(1))) {
        i1 = active.size(1);
        near_active.set_size(1, active.size(1));
        for (i = 0; i < i1; i++) {
          near_active[i] = (active[i] &&
                            (detail->
                             wings.rear_starboard.quadrature.near_weight[i] >
                             0.0) && (!outside[i]));
        }
      } else {
        binary_expand_op_21(near_active, active, detail, outside);
      }

      c_quadratureP_main_wings_integr = false;
      nHigh = 1;
      exitg1 = false;
      while ((!exitg1) && (nHigh <= near_active.size(1))) {
        if (near_active[nHigh - 1]) {
          c_quadratureP_main_wings_integr = true;
          exitg1 = true;
        } else {
          nHigh++;
        }
      }

      if (c_quadratureP_main_wings_integr) {
        bv[0] = ((!muDoubleScalarIsInf(P->main_wings.near.gain_Lw[3])) &&
                 (!muDoubleScalarIsNaN(P->main_wings.near.gain_Lw[3])));
        bv[1] = ((!muDoubleScalarIsInf(P->main_wings.near.gain_Dw[3])) &&
                 (!muDoubleScalarIsNaN(P->main_wings.near.gain_Dw[3])));
        if (!coder::all(bv)) {
          b_error(c_emlrt_marshallOut(cv2), b_emlrt_marshallOut(cv1), b_emlrtMCI);
        }

        b_i = near_active.size(1);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            iStart++;
          }
        }

        r7.set_size(iStart);
        iStart = 0;
        nHigh = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            r7[iStart] = i;
            nHigh = iStart + 1;
            iStart++;
          }
        }

        alpha0.set_size(1, nHigh);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            alpha0[iStart] =
              detail->wings.rear_starboard.quadrature.wave_phase_rad[i] +
              P->main_wings.near.phase_Lw_rad[3];
            iStart++;
          }
        }

        i1 = alpha0.size(1);
        for (iStart = 0; iStart < i1; iStart++) {
          alpha0[iStart] = muDoubleScalarSin(alpha0[iStart]);
        }

        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            iStart++;
          }
        }

        GDf.set_size(1, iStart);
        iStart = 0;
        for (i = 0; i < b_i; i++) {
          if (near_active[i]) {
            GDf[iStart] = detail->
              wings.rear_starboard.quadrature.wave_phase_rad[i] +
              P->main_wings.near.phase_Dw_rad[3];
            iStart++;
          }
        }

        nHigh = GDf.size(1);
        for (iStart = 0; iStart < nHigh; iStart++) {
          GDf[iStart] = muDoubleScalarSin(GDf[iStart]);
        }

        plane_speed = wave_height_m / P->geom.rear.wing.chord;
        for (i = 0; i < i1; i++) {
          detail->wings.rear_starboard.quadrature.near_wave_response[2 * r7[i]] =
            plane_speed * (P->main_wings.near.gain_Lw[3] * alpha0[i]);
        }

        for (i = 0; i < nHigh; i++) {
          detail->wings.rear_starboard.quadrature.near_wave_response[2 * r7[i] +
            1] = plane_speed * (P->main_wings.near.gain_Dw[3] * GDf[i]);
        }
      }

      nHigh = active.size(1);
      iStart = 0;
      for (i = 0; i < nHigh; i++) {
        if (active[i]) {
          iStart++;
        }
      }

      r21.set_size(1, iStart);
      iStart = 0;
      for (i = 0; i < nHigh; i++) {
        if (active[i]) {
          r21[iStart] = i;
          iStart++;
        }
      }

      variation = slope * wave_amplitude_m * wave_absolute_omega_rad_s;
      plane_speed = -coder::b_norm(b_P);
      i1 = r21.size(1);
      b_vl.set_size(1, r21.size(1));
      for (i = 0; i < i1; i++) {
        flap_bound = detail->wings.rear_starboard.quadrature.depth_m[r21[i]];
        b_vl[i] = plane_speed * muDoubleScalarMax(flap_bound, 0.0);
      }

      alpha0.set_size(1, r21.size(1));
      for (iStart = 0; iStart < i1; iStart++) {
        b_vl[iStart] = muDoubleScalarExp(b_vl[iStart]);
        alpha0[iStart] = muDoubleScalarCos
          (detail->wings.rear_starboard.quadrature.wave_phase_rad[r21[iStart]]);
      }

      if (r21.size(1) == alpha0.size(1)) {
        GDf.set_size(1, r21.size(1));
        for (i = 0; i < i1; i++) {
          GDf[i] = variation / detail->
            wings.rear_starboard.quadrature.speed_m_s[r21[i]] * b_vl[i] *
            alpha0[i];
        }
      } else {
        binary_expand_op_20(GDf, variation, detail, r21, b_vl, alpha0);
      }

      plane_speed = 2.0 * K;
      i1 = r21.size(1);
      r7.set_size(r21.size(1));
      for (i = 0; i < i1; i++) {
        r7[i] = r21[i];
      }

      if (r21.size(1) == GDf.size(1)) {
        nHigh = GDf.size(1);
        for (i = 0; i < nHigh; i++) {
          detail->wings.rear_starboard.quadrature.deep_wave_response[2 * r7[i]] =
            GDf[i];
        }

        for (i = 0; i < i1; i++) {
          detail->wings.rear_starboard.quadrature.deep_wave_response[2 * r7[i] +
            1] = plane_speed * detail->
            wings.rear_starboard.quadrature.CL_near[r21[i]] * GDf[i];
        }
      } else {
        binary_expand_op_19(detail, r7, GDf, plane_speed, r21);
      }
    }
  }

  if (CLmean.size(1) == 1) {
    b_i = flap_response.size(1);
  } else {
    b_i = CLmean.size(1);
  }

  if ((CLmean.size(1) == flap_response.size(1)) && (b_i ==
       detail->wings.rear_starboard.quadrature.near_wave_response.size(1))) {
    detail->wings.rear_starboard.quadrature.CL_near.set_size(1,
      detail->wings.rear_starboard.quadrature.CL_near.size(1));
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CL_near[i] = (CLmean[i] +
        flap_response[2 * i]) +
        detail->wings.rear_starboard.quadrature.near_wave_response[2 * i];
    }
  } else {
    binary_expand_op_18(detail, CLmean, flap_response);
  }

  if (CDmean.size(1) == 1) {
    b_i = flap_response.size(1);
  } else {
    b_i = CDmean.size(1);
  }

  if ((CDmean.size(1) == flap_response.size(1)) && (b_i ==
       detail->wings.rear_starboard.quadrature.near_wave_response.size(1))) {
    detail->wings.rear_starboard.quadrature.CD_near.set_size(1, c_loop_ub);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CD_near[i] = (CDmean[i] +
        flap_response[2 * i + 1]) +
        detail->wings.rear_starboard.quadrature.near_wave_response[2 * i + 1];
    }
  } else {
    binary_expand_op_17(detail, CDmean, flap_response);
  }

  if (detail->wings.rear_starboard.quadrature.CL_deep.size(1) ==
      detail->wings.rear_starboard.quadrature.deep_wave_response.size(1)) {
    detail->wings.rear_starboard.quadrature.CL_deep.set_size(1,
      detail->wings.rear_starboard.quadrature.CL_deep.size(1));
    c_loop_ub = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CL_deep[i] =
        detail->wings.rear_starboard.quadrature.CL_deep[i] +
        detail->wings.rear_starboard.quadrature.deep_wave_response[2 * i];
    }
  } else {
    binary_expand_op_16(detail);
  }

  if (detail->wings.rear_starboard.quadrature.CD_deep.size(1) ==
      detail->wings.rear_starboard.quadrature.deep_wave_response.size(1)) {
    detail->wings.rear_starboard.quadrature.CD_deep.set_size(1,
      detail->wings.rear_starboard.quadrature.CD_deep.size(1));
    c_loop_ub = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
    for (i = 0; i < c_loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.CD_deep[i] =
        detail->wings.rear_starboard.quadrature.CD_deep[i] +
        detail->wings.rear_starboard.quadrature.deep_wave_response[2 * i + 1];
    }
  } else {
    binary_expand_op_15(detail);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r20[i];
    detail->wings.rear_starboard.quadrature.CL_near[i1] =
      detail->wings.rear_starboard.quadrature.CL_deep[i1];
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r20[i];
    detail->wings.rear_starboard.quadrature.CD_near[i1] =
      detail->wings.rear_starboard.quadrature.CD_deep[i1];
  }

  c_loop_ub = detail->wings.rear_starboard.quadrature.speed_m_s.size(1);
  Uref.set_size(1, detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    Uref[i] = detail->wings.rear_starboard.quadrature.speed_m_s[i];
  }

  if (b1) {
    Uref.set_size(1, local.size(0));
    for (i = 0; i < loop_ub; i++) {
      Uref[i] = P->main_wings.reference_speed_m_s;
    }
  }

  loop_ub = Uref.size(1);
  qnear.set_size(1, Uref.size(1));
  for (i = 0; i < loop_ub; i++) {
    flap_bound = Uref[i];
    qnear[i] = a_tmp * muDoubleScalarPower(flap_bound, 2.0);
  }

  qdeep.set_size(1, detail->wings.rear_starboard.quadrature.speed_m_s.size(1));
  for (i = 0; i < c_loop_ub; i++) {
    flap_bound = detail->wings.rear_starboard.quadrature.speed_m_s[i];
    qdeep[i] = a_tmp * muDoubleScalarPower(flap_bound, 2.0);
  }

  variation = P->main_wings.CM0[3] + P->main_wings.CM_delta_per_rad[3] * delta;
  near_force.set_size(3, local.size(0));
  nHigh = 3 * local.size(0);
  deep_force.set_size(3, local.size(0));
  for (i = 0; i < nHigh; i++) {
    near_force[i] = 0.0;
    deep_force[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.forces_b.set_size(3, local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.forces_b[i] = 0.0;
  }

  detail->wings.rear_starboard.quadrature.intrinsic_moments_b.set_size(3,
    local.size(0));
  for (i = 0; i < nHigh; i++) {
    detail->wings.rear_starboard.quadrature.intrinsic_moments_b[i] = 0.0;
  }

  c_quadratureP_main_wings_integr = false;
  nHigh = 1;
  exitg1 = false;
  while ((!exitg1) && (nHigh <= active.size(1))) {
    if (active[nHigh - 1]) {
      c_quadratureP_main_wings_integr = true;
      exitg1 = true;
    } else {
      nHigh++;
    }
  }

  if (c_quadratureP_main_wings_integr) {
    b_i = active.size(1);
    iStart = 0;
    for (i = 0; i < b_i; i++) {
      if (active[i]) {
        iStart++;
      }
    }

    r22.set_size(1, iStart);
    iStart = 0;
    for (i = 0; i < b_i; i++) {
      if (active[i]) {
        r22[iStart] = i;
        iStart++;
      }
    }

    if (active.size(1) == 0) {
      nHigh = 0;
    } else {
      nHigh = active[0];
      for (iStart = 2; iStart <= b_i; iStart++) {
        nHigh += active[iStart - 1];
      }
    }

    loop_ub = r22.size(1);
    alpha0.set_size(1, r22.size(1));
    GDf.set_size(1, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r22[i];
      alpha0[i] = vl[3 * i1];
      GDf[i] = vl[3 * i1 + 2];
    }

    r = _mm_loadu_pd(&rotations[3].f1[0]);
    r1 = _mm_set1_pd(-1.0);
    _mm_storeu_pd(&dv[0], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[3].f1[2]);
    _mm_storeu_pd(&dv[2], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[3].f1[4]);
    _mm_storeu_pd(&dv[4], _mm_mul_pd(r, r1));
    r = _mm_loadu_pd(&rotations[3].f1[6]);
    _mm_storeu_pd(&dv[6], _mm_mul_pd(r, r1));
    dv[8] = -rotations[3].f1[8];
    points_n_tmp.set_size(3, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(dv, points_n_tmp, offsets);
    alpha0.set_size(1, r22.size(1));
    GDf.set_size(1, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r22[i];
      alpha0[i] = vl[3 * i1 + 2];
      GDf[i] = -vl[3 * i1];
    }

    points_n_tmp.set_size(3, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(rotations[3].f1, points_n_tmp, b_a);
    alpha0.set_size(1, r22.size(1));
    GDf.set_size(1, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r22[i];
      alpha0[i] = vl[3 * i1];
      GDf[i] = vl[3 * i1 + 2];
    }

    points_n_tmp.set_size(3, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i] = alpha0[i];
    }

    for (i = 0; i < nHigh; i++) {
      points_n_tmp[3 * i + 1] = 0.0;
    }

    for (i = 0; i < loop_ub; i++) {
      points_n_tmp[3 * i + 2] = GDf[i];
    }

    coder::internal::blas::c_mtimes(rotations[3].f1, points_n_tmp, rdot);
    coder::internal::blas::d_mtimes(a->normal, rdot, GDf);
    if (rdot.size(1) == GDf.size(1)) {
      c_loop_ub = GDf.size(1);
      rdot.set_size(3, GDf.size(1));
      for (i = 0; i < c_loop_ub; i++) {
        r = _mm_loadu_pd(&rdot[3 * i]);
        _mm_storeu_pd(&rdot[3 * i], _mm_sub_pd(r, _mm_add_pd(_mm_set1_pd(0.0),
          _mm_mul_pd(_mm_loadu_pd(&a->normal[0]), _mm_set1_pd(GDf[i])))));
        rdot[3 * i + 2] = rdot[3 * i + 2] - a->normal[2] * GDf[i];
      }
    } else {
      binary_expand_op_14(rdot, a, GDf);
    }

    coder::vecnorm(rdot, b_vl);
    if (rdot.size(1) == b_vl.size(1)) {
      c_loop_ub = rdot.size(1);
      points_n_tmp.set_size(3, rdot.size(1));
      for (i = 0; i < c_loop_ub; i++) {
        r = _mm_loadu_pd(&rdot[3 * i]);
        flap_bound = b_vl[i];
        d = muDoubleScalarMax(flap_bound, 2.2204460492503131E-16);
        _mm_storeu_pd(&points_n_tmp[3 * i], _mm_div_pd(r, _mm_set1_pd(d)));
        points_n_tmp[3 * i + 2] = rdot[3 * i + 2] / d;
      }

      rdot.set_size(3, points_n_tmp.size(1));
      nHigh = 3 * points_n_tmp.size(1);
      for (i = 0; i < nHigh; i++) {
        rdot[i] = points_n_tmp[i];
      }
    } else {
      binary_expand_op_13(rdot, b_vl);
    }

    r7.set_size(r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      r7[i] = r22[i];
    }

    if (rdot.size(1) == 1) {
      i = r22.size(1);
    } else {
      i = rdot.size(1);
    }

    if (r22.size(1) == 1) {
      b_i = i;
    } else {
      b_i = r22.size(1);
    }

    if ((rdot.size(1) == r22.size(1)) && (r22.size(1) == i) && (r22.size(1) ==
         b_i)) {
      _mm_storeu_pd(&b_P[0], _mm_mul_pd(_mm_loadu_pd(&a->normal[0]), r1));
      b_P[2] = -a->normal[2];
      for (i = 0; i < loop_ub; i++) {
        i1 = r22[i];
        r = _mm_loadu_pd(&b_P[0]);
        r1 = _mm_loadu_pd(&rdot[3 * i]);
        d = P->geom.rear.wing.area_each * qnear[i1];
        _mm_storeu_pd(&near_force[3 * r7[i]], _mm_mul_pd(_mm_set1_pd(d),
          _mm_sub_pd(_mm_mul_pd(r, _mm_set1_pd
          (detail->wings.rear_starboard.quadrature.CL_near[i1])), _mm_mul_pd(r1,
          _mm_set1_pd(detail->wings.rear_starboard.quadrature.CD_near[i1])))));
        near_force[3 * r7[i] + 2] = d * (b_P[2] *
          detail->wings.rear_starboard.quadrature.CL_near[i1] -
          detail->wings.rear_starboard.quadrature.CD_near[i1] * rdot[3 * i + 2]);
      }
    } else {
      binary_expand_op_12(near_force, r7, P, qnear, r22, a, detail, rdot);
    }

    if (b_a.size(1) == 1) {
      i = r22.size(1);
    } else {
      i = b_a.size(1);
    }

    if (offsets.size(1) == 1) {
      i1 = r22.size(1);
    } else {
      i1 = offsets.size(1);
    }

    if (i == 1) {
      nHigh = r22.size(1);
    } else {
      nHigh = i;
    }

    if (i1 == 1) {
      iStart = r22.size(1);
    } else {
      iStart = i1;
    }

    if (nHigh == 1) {
      b_i = iStart;
    } else {
      b_i = nHigh;
    }

    if ((b_a.size(1) == r22.size(1)) && (i == r22.size(1)) && (offsets.size(1) ==
         r22.size(1)) && (i1 == r22.size(1)) && (nHigh == iStart) && (r22.size(1)
         == b_i)) {
      loop_ub = r7.size(0);
      for (i = 0; i < loop_ub; i++) {
        i1 = r22[i];
        r = _mm_loadu_pd(&b_a[3 * i]);
        r1 = _mm_loadu_pd(&offsets[3 * i]);
        r2 = _mm_set1_pd(detail->wings.rear_starboard.quadrature.speed_m_s[i1]);
        d = P->geom.rear.wing.area_each * qdeep[i1];
        _mm_storeu_pd(&deep_force[3 * r7[i]], _mm_mul_pd(_mm_set1_pd(d),
          _mm_add_pd(_mm_mul_pd(_mm_div_pd(r, r2), _mm_set1_pd
          (detail->wings.rear_starboard.quadrature.CL_deep[i1])), _mm_mul_pd
                     (_mm_div_pd(r1, r2), _mm_set1_pd
                      (detail->wings.rear_starboard.quadrature.CD_deep[i1])))));
        deep_force[3 * r7[i] + 2] = d * (b_a[3 * i + 2] /
          detail->wings.rear_starboard.quadrature.speed_m_s[i1] *
          detail->wings.rear_starboard.quadrature.CL_deep[i1] + offsets[3 * i +
          2] / detail->wings.rear_starboard.quadrature.speed_m_s[i1] *
          detail->wings.rear_starboard.quadrature.CD_deep[i1]);
      }
    } else {
      binary_expand_op_11(deep_force, r7, P, qdeep, r22, b_a, detail, offsets);
    }

    r11.set_size(r20.size(1));
    points_n_tmp.set_size(3, r20.size(1));
    for (i = 0; i < b_loop_ub; i++) {
      r11[i] = r20[i];
      points_n_tmp[3 * i] = deep_force[3 * r20[i]];
      points_n_tmp[3 * i + 1] = deep_force[3 * r20[i] + 1];
      points_n_tmp[3 * i + 2] = deep_force[3 * r20[i] + 2];
    }

    for (i = 0; i < b_loop_ub; i++) {
      near_force[3 * r11[i]] = points_n_tmp[3 * i];
      near_force[3 * r11[i] + 1] = points_n_tmp[3 * i + 1];
      near_force[3 * r11[i] + 2] = points_n_tmp[3 * i + 2];
    }

    loop_ub = r22.size(1);
    points_n_tmp.set_size(3, r22.size(1));
    offsets.set_size(3, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r22[i];
      r = _mm_loadu_pd(&near_force[3 * i1]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(_mm_set1_pd
        (detail->wings.rear_starboard.quadrature.near_weight[i1]), r));
      r = _mm_loadu_pd(&deep_force[3 * i1]);
      _mm_storeu_pd(&offsets[3 * i], _mm_mul_pd(_mm_set1_pd
        (detail->wings.rear_starboard.quadrature.deep_weight[i1]), r));
      points_n_tmp[3 * i + 2] =
        detail->wings.rear_starboard.quadrature.near_weight[i1] * near_force[3 *
        i1 + 2];
      offsets[3 * i + 2] = detail->
        wings.rear_starboard.quadrature.deep_weight[i1] * deep_force[3 * i1 + 2];
    }

    if (r22.size(1) == points_n_tmp.size(1)) {
      loop_ub = r7.size(0);
      for (i = 0; i < loop_ub; i++) {
        r = _mm_loadu_pd(&points_n_tmp[3 * i]);
        r1 = _mm_loadu_pd(&offsets[3 * i]);
        d = load_weights[r22[i]];
        _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 * r7[i]],
                      _mm_mul_pd(_mm_set1_pd(d), _mm_add_pd(r, r1)));
        detail->wings.rear_starboard.quadrature.forces_b[3 * r7[i] + 2] = d *
          (points_n_tmp[3 * i + 2] + offsets[3 * i + 2]);
      }
    } else {
      binary_expand_op_10(detail, r7, load_weights, r22, points_n_tmp, offsets);
    }

    loop_ub = r22.size(1);
    b_vl.set_size(1, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      i1 = r22[i];
      b_vl[i] = load_weights[i1] *
        (detail->wings.rear_starboard.quadrature.near_weight[i1] * qnear[i1] +
         detail->wings.rear_starboard.quadrature.deep_weight[i1] * qdeep[i1]) *
        P->geom.rear.wing.area_each * P->geom.rear.wing.chord * variation;
    }

    points_n_tmp.set_size(3, r22.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&rotations[3].f1[3]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd(b_vl[i])));
      points_n_tmp[3 * i + 2] = rotations[3].f1[5] * b_vl[i];
    }

    loop_ub = r7.size(0);
    for (i = 0; i < loop_ub; i++) {
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i]] =
        points_n_tmp[3 * i];
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i] + 1]
        = points_n_tmp[3 * i + 1];
      detail->wings.rear_starboard.quadrature.intrinsic_moments_b[3 * r7[i] + 2]
        = points_n_tmp[3 * i + 2];
    }
  }

  if (P->main_wings.enable[3]) {
    i1 = vl.size(1);
    GDf.set_size(1, vl.size(1));
    for (iStart = 0; iStart < i1; iStart++) {
      GDf[iStart] = muDoubleScalarAbs(vl[3 * iStart + 1]);
    }

    if (load_weights.size(0) == 1) {
      i = vl.size(1);
    } else {
      i = load_weights.size(0);
    }

    if (i == 1) {
      nHigh = GDf.size(1);
    } else {
      nHigh = i;
    }

    if ((load_weights.size(0) == vl.size(1)) && (i == GDf.size(1)) &&
        (detail->wings.rear_starboard.quadrature.forces_b.size(1) == nHigh)) {
      loop_ub = load_weights.size(0);
      b_vl.set_size(1, load_weights.size(0));
      for (i = 0; i < loop_ub; i++) {
        b_vl[i] = load_weights[i] * 0.5 * P->env.rho *
          P->main_wings.span_drag_coefficient[3] * P->geom.rear.wing.chord *
          P->geom.rear.wing.thickness * vl[3 * i + 1] * GDf[i];
      }

      detail->wings.rear_starboard.quadrature.forces_b.set_size(3,
        load_weights.size(0));
      for (i = 0; i < loop_ub; i++) {
        r = _mm_loadu_pd(&rotations[3].f1[3]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 *
                          i]);
        _mm_storeu_pd(&detail->wings.rear_starboard.quadrature.forces_b[3 * i],
                      _mm_sub_pd(r1, _mm_add_pd(_mm_set1_pd(0.0), _mm_mul_pd(r,
          _mm_set1_pd(b_vl[i])))));
        detail->wings.rear_starboard.quadrature.forces_b[3 * i + 2] =
          detail->wings.rear_starboard.quadrature.forces_b[3 * i + 2] -
          rotations[3].f1[5] * b_vl[i];
      }
    } else {
      binary_expand_op_9(detail, rotations, load_weights, P, vl, GDf);
    }
  }

  coder::sum(detail->wings.rear_starboard.quadrature.forces_b,
             detail->wings.rear_starboard.force_b);
  coder::sum(detail->wings.rear_starboard.quadrature.intrinsic_moments_b,
             detail->wings.rear_starboard.intrinsic_moment_b);
  offsets.set_size(3, detail->wings.rear_starboard.quadrature.positions_b.size(1));
  if (detail->wings.rear_starboard.quadrature.positions_b.size(1) != 0) {
    nHigh = 3 * (detail->wings.rear_starboard.quadrature.positions_b.size(1) - 1)
      + 1;
    for (iStart = 1; iStart <= nHigh; iStart += 3) {
      b_i = iStart - 2;
      for (i1 = iStart; i1 <= b_i; i1 += 2) {
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 +
                          1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 + 1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1]);
        _mm_storeu_pd(&offsets[i1 - 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1
                         + 1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 -
                          1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1 - 1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 +
                          1]);
        _mm_storeu_pd(&offsets[i1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd(r2,
          r3)));
        r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.positions_b[i1
                         - 1]);
        r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1]);
        r2 = _mm_loadu_pd(&detail->
                          wings.rear_starboard.quadrature.positions_b[i1]);
        r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.forces_b[i1 -
                          1]);
        _mm_storeu_pd(&offsets[i1 + 1], _mm_sub_pd(_mm_mul_pd(r, r1), _mm_mul_pd
          (r2, r3)));
      }

      for (i1 = iStart; i1 <= iStart; i1++) {
        d = detail->wings.rear_starboard.quadrature.positions_b[i1 + 1];
        variation = detail->wings.rear_starboard.quadrature.forces_b[i1 + 1];
        offsets[i1 - 1] = detail->wings.rear_starboard.quadrature.positions_b[i1]
          * variation - d * detail->wings.rear_starboard.quadrature.forces_b[i1];
        plane_speed = detail->wings.rear_starboard.quadrature.positions_b[i1 - 1];
        flap_bound = detail->wings.rear_starboard.quadrature.forces_b[i1 - 1];
        offsets[i1] = d * flap_bound - plane_speed * variation;
        offsets[i1 + 1] = plane_speed *
          detail->wings.rear_starboard.quadrature.forces_b[i1] -
          detail->wings.rear_starboard.quadrature.positions_b[i1] * flap_bound;
      }
    }
  }

  coder::sum(offsets, detail->wings.rear_starboard.force_moment_b);
  detail->wings.rear_starboard.distributed_moment_b[0] =
    detail->wings.rear_starboard.force_moment_b[0] -
    (detail->wings.rear_starboard.position_b[1] *
     detail->wings.rear_starboard.force_b[2] -
     detail->wings.rear_starboard.force_b[1] *
     detail->wings.rear_starboard.position_b[2]);
  detail->wings.rear_starboard.distributed_moment_b[1] =
    detail->wings.rear_starboard.force_moment_b[1] -
    (detail->wings.rear_starboard.force_b[0] *
     detail->wings.rear_starboard.position_b[2] -
     detail->wings.rear_starboard.position_b[0] *
     detail->wings.rear_starboard.force_b[2]);
  detail->wings.rear_starboard.distributed_moment_b[2] =
    detail->wings.rear_starboard.force_moment_b[2] -
    (detail->wings.rear_starboard.position_b[0] *
     detail->wings.rear_starboard.force_b[1] -
     detail->wings.rear_starboard.force_b[0] *
     detail->wings.rear_starboard.position_b[1]);
  r = _mm_loadu_pd(&detail->wings.rear_starboard.force_b[0]);
  _mm_storeu_pd(&detail->wings.rear_starboard.wrench_b[0], r);
  r = _mm_loadu_pd(&detail->wings.rear_starboard.force_moment_b[0]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.intrinsic_moment_b[0]);
  _mm_storeu_pd(&detail->wings.rear_starboard.wrench_b[3], _mm_add_pd(r, r1));
  detail->wings.rear_starboard.wrench_b[2] =
    detail->wings.rear_starboard.force_b[2];
  detail->wings.rear_starboard.wrench_b[5] =
    detail->wings.rear_starboard.force_moment_b[2] +
    detail->wings.rear_starboard.intrinsic_moment_b[2];
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&detail->wings.rear_starboard.wrench_b[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));

  //  中间RK4级仍逐面元算力，仅不构建未请求的诊断数组。
  //  显示诊断沿用同一面元载荷权重和近/深水分支，不用合力模长冒充升阻力。
  qnear.set_size(1, qnear.size(1));
  loop_ub = qnear.size(1) - 1;
  iStart = (qnear.size(1) / 2) << 1;
  b_i = iStart - 2;
  for (i = 0; i <= b_i; i += 2) {
    r = _mm_loadu_pd(&qnear[i]);
    _mm_storeu_pd(&qnear[i], _mm_mul_pd(_mm_set1_pd(P->geom.rear.wing.area_each),
      r));
  }

  for (i = iStart; i <= loop_ub; i++) {
    qnear[i] = P->geom.rear.wing.area_each * qnear[i];
  }

  if (qnear.size(1) == detail->wings.rear_starboard.quadrature.CL_near.size(1))
  {
    loop_ub = qnear.size(1);
    alpha0.set_size(1, qnear.size(1));
    iStart = (qnear.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&qnear[i]);
      r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_near[i]);
      _mm_storeu_pd(&alpha0[i], _mm_mul_pd(r, r1));
    }

    for (i = iStart; i < loop_ub; i++) {
      alpha0[i] = qnear[i] * detail->wings.rear_starboard.quadrature.CL_near[i];
    }
  } else {
    binary_expand_op_8(alpha0, qnear, detail);
  }

  if (qnear.size(1) == detail->wings.rear_starboard.quadrature.CD_near.size(1))
  {
    loop_ub = qnear.size(1) - 1;
    qnear.set_size(1, qnear.size(1));
    iStart = (qnear.size(1) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&qnear[i]);
      r1 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CD_near[i]);
      _mm_storeu_pd(&qnear[i], _mm_mul_pd(r, r1));
    }

    for (i = iStart; i <= loop_ub; i++) {
      qnear[i] = qnear[i] * detail->wings.rear_starboard.quadrature.CD_near[i];
    }
  } else {
    binary_expand_op_7(qnear, detail);
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r20[i];
    alpha0[i1] = P->geom.rear.wing.area_each * qdeep[i1] *
      detail->wings.rear_starboard.quadrature.CL_deep[i1];
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    i1 = r20[i];
    qnear[i1] = P->geom.rear.wing.area_each * qdeep[i1] *
      detail->wings.rear_starboard.quadrature.CD_deep[i1];
  }

  if (detail->wings.rear_starboard.quadrature.deep_weight.size(1) == qdeep.size
      (1)) {
    loop_ub = detail->wings.rear_starboard.quadrature.deep_weight.size(1) - 1;
    qdeep.set_size(1, detail->wings.rear_starboard.quadrature.deep_weight.size(1));
    iStart = (detail->wings.rear_starboard.quadrature.deep_weight.size(1) / 2) <<
      1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.deep_weight[i]);
      r1 = _mm_loadu_pd(&qdeep[i]);
      _mm_storeu_pd(&qdeep[i], _mm_mul_pd(_mm_mul_pd(r, _mm_set1_pd
        (P->geom.rear.wing.area_each)), r1));
    }

    for (i = iStart; i <= loop_ub; i++) {
      qdeep[i] = detail->wings.rear_starboard.quadrature.deep_weight[i] *
        P->geom.rear.wing.area_each * qdeep[i];
    }
  } else {
    binary_expand_op_6(qdeep, detail, P);
  }

  if (detail->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
    i = alpha0.size(1);
  } else {
    i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  }

  if (qdeep.size(1) == 1) {
    i1 = detail->wings.rear_starboard.quadrature.CL_deep.size(1);
  } else {
    i1 = qdeep.size(1);
  }

  if (i == 1) {
    b_i = i1;
  } else {
    b_i = i;
  }

  if ((detail->wings.rear_starboard.quadrature.near_weight.size(1) ==
       alpha0.size(1)) && (qdeep.size(1) ==
       detail->wings.rear_starboard.quadrature.CL_deep.size(1)) && (i == i1) &&
      (load_weights.size(0) == b_i)) {
    loop_ub = load_weights.size(0);
    alpha0.set_size(1, load_weights.size(0));
    iStart = (load_weights.size(0) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i]);
      r1 = _mm_loadu_pd(&alpha0[i]);
      r2 = _mm_loadu_pd(&qdeep[i]);
      r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CL_deep[i]);
      r9 = _mm_loadu_pd(&load_weights[i]);
      _mm_storeu_pd(&alpha0[i], _mm_mul_pd(r9, _mm_add_pd(_mm_mul_pd(r, r1),
        _mm_mul_pd(r2, r3))));
    }

    for (i = iStart; i < loop_ub; i++) {
      alpha0[i] = load_weights[i] *
        (detail->wings.rear_starboard.quadrature.near_weight[i] * alpha0[i] +
         qdeep[i] * detail->wings.rear_starboard.quadrature.CL_deep[i]);
    }
  } else {
    binary_expand_op_5(alpha0, load_weights, detail, qdeep);
  }

  if (detail->wings.rear_starboard.quadrature.near_weight.size(1) == 1) {
    i = qnear.size(1);
  } else {
    i = detail->wings.rear_starboard.quadrature.near_weight.size(1);
  }

  if (qdeep.size(1) == 1) {
    i1 = detail->wings.rear_starboard.quadrature.CD_deep.size(1);
  } else {
    i1 = qdeep.size(1);
  }

  if (i == 1) {
    nHigh = i1;
  } else {
    nHigh = i;
  }

  if ((detail->wings.rear_starboard.quadrature.near_weight.size(1) == qnear.size
       (1)) && (qdeep.size(1) ==
                detail->wings.rear_starboard.quadrature.CD_deep.size(1)) && (i ==
       i1) && (load_weights.size(0) == nHigh)) {
    loop_ub = load_weights.size(0);
    qnear.set_size(1, load_weights.size(0));
    iStart = (load_weights.size(0) / 2) << 1;
    b_i = iStart - 2;
    for (i = 0; i <= b_i; i += 2) {
      r = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.near_weight[i]);
      r1 = _mm_loadu_pd(&qnear[i]);
      r2 = _mm_loadu_pd(&qdeep[i]);
      r3 = _mm_loadu_pd(&detail->wings.rear_starboard.quadrature.CD_deep[i]);
      r9 = _mm_loadu_pd(&load_weights[i]);
      _mm_storeu_pd(&qnear[i], _mm_mul_pd(r9, _mm_add_pd(_mm_mul_pd(r, r1),
        _mm_mul_pd(r2, r3))));
    }

    for (i = iStart; i < loop_ub; i++) {
      qnear[i] = load_weights[i] *
        (detail->wings.rear_starboard.quadrature.near_weight[i] * qnear[i] +
         qdeep[i] * detail->wings.rear_starboard.quadrature.CD_deep[i]);
    }
  } else {
    binary_expand_op_4(qnear, load_weights, detail, qdeep);
  }

  nHigh = active.size(1);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (!active[i]) {
      iStart++;
    }
  }

  r23.set_size(1, iStart);
  iStart = 0;
  for (i = 0; i < nHigh; i++) {
    if (!active[i]) {
      r23[iStart] = i;
      iStart++;
    }
  }

  loop_ub_tmp = r23.size(1) - 1;
  for (i = 0; i <= loop_ub_tmp; i++) {
    alpha0[r23[i]] = 0.0;
  }

  for (i = 0; i <= loop_ub_tmp; i++) {
    qnear[r23[i]] = 0.0;
  }

  if ((detail->wings.rear_starboard.wet_geometry.wet_fraction > 0.0) &&
      (detail->wings.rear_starboard.wet_geometry.wet_fraction < 1.0)) {
    c_quadratureP_main_wings_integr = true;
  } else {
    c_quadratureP_main_wings_integr = false;
  }

  loop_ub = load_weights.size(0);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  variation = average(detail->wings.rear_starboard.quadrature.near_weight, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  plane_speed = average(detail->wings.rear_starboard.quadrature.deep_weight,
                        b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  flap_bound = average(detail->wings.rear_starboard.quadrature.speed_m_s, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  Ldelta = average(detail->wings.rear_starboard.quadrature.alpha_rad, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  theta_f = average(CLmean, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  K = average(CDmean, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(flap_response, b_vl, detail->wings.rear_starboard.near_flap_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(detail->wings.rear_starboard.quadrature.near_wave_response, b_vl,
          detail->wings.rear_starboard.near_wave_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  average(detail->wings.rear_starboard.quadrature.deep_wave_response, b_vl,
          detail->wings.rear_starboard.deep_wave_response);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_height_m = average(detail->wings.rear_starboard.quadrature.CL_near, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_amplitude_m = average(detail->wings.rear_starboard.quadrature.CD_near,
    b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  wave_absolute_omega_rad_s = average
    (detail->wings.rear_starboard.quadrature.CL_deep, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  info_CD_deep = average(detail->wings.rear_starboard.quadrature.CD_deep, b_vl);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  info_encounter_omega_rad_s = average(encounter, b_vl);
  if (load_weights.size(0) == near_force.size(1)) {
    loop_ub = near_force.size(1);
    points_n_tmp.set_size(3, near_force.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&near_force[3 * i]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd
        (load_weights[i])));
      points_n_tmp[3 * i + 2] = near_force[3 * i + 2] * load_weights[i];
    }

    coder::sum(points_n_tmp, detail->wings.rear_starboard.near_force_b);
  } else {
    binary_expand_op_3(detail, near_force, load_weights);
  }

  if (load_weights.size(0) == deep_force.size(1)) {
    loop_ub = deep_force.size(1);
    points_n_tmp.set_size(3, deep_force.size(1));
    for (i = 0; i < loop_ub; i++) {
      r = _mm_loadu_pd(&deep_force[3 * i]);
      _mm_storeu_pd(&points_n_tmp[3 * i], _mm_mul_pd(r, _mm_set1_pd
        (load_weights[i])));
      points_n_tmp[3 * i + 2] = deep_force[3 * i + 2] * load_weights[i];
    }

    coder::sum(points_n_tmp, detail->wings.rear_starboard.deep_force_b);
  } else {
    binary_expand_op_2(detail, deep_force, load_weights);
  }

  if (outside.size(1) == r5.size(1)) {
    loop_ub = outside.size(1);
    b_outside.set_size(1, outside.size(1));
    for (i = 0; i < loop_ub; i++) {
      b_outside[i] = (outside[i] && r5[i]);
    }

    crosses_branch = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= b_outside.size(1))) {
      if (b_outside[nHigh - 1]) {
        crosses_branch = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
  } else {
    crosses_branch = binary_expand_op_1(outside, r5);
  }

  if (detail->wings.rear_starboard.quadrature.h_over_c.size(1) == r5.size(1)) {
    loop_ub = detail->wings.rear_starboard.quadrature.h_over_c.size(1);
    b_outside.set_size(1, detail->wings.rear_starboard.quadrature.h_over_c.size
                       (1));
    for (i = 0; i < loop_ub; i++) {
      d = detail->wings.rear_starboard.quadrature.h_over_c[i];
      b_outside[i] = (((d < P->main_wings.report_hc_range[0]) || (d >
        P->main_wings.report_hc_range[1])) && r5[i]);
    }

    info_outside_report_depth = false;
    nHigh = 1;
    exitg1 = false;
    while ((!exitg1) && (nHigh <= b_outside.size(1))) {
      if (b_outside[nHigh - 1]) {
        info_outside_report_depth = true;
        exitg1 = true;
      } else {
        nHigh++;
      }
    }
  } else {
    info_outside_report_depth = binary_expand_op(detail, P, r5);
  }

  loop_ub = load_weights.size(0);
  b_vl.set_size(1, load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    b_vl[i] = load_weights[i];
  }

  nHigh = 0;
  i = r5.size(1);
  for (iStart = 0; iStart < i; iStart++) {
    if (r5[iStart]) {
      nHigh++;
    }
  }

  b_loop_ub = area_weights.size(0);
  detail->wings.rear_starboard.quadrature.area_weights.set_size(1,
    area_weights.size(0));
  for (i = 0; i < b_loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.area_weights[i] = area_weights[i];
  }

  detail->wings.rear_starboard.quadrature.load_weights.set_size(1,
    load_weights.size(0));
  for (i = 0; i < loop_ub; i++) {
    detail->wings.rear_starboard.quadrature.load_weights[i] = load_weights[i];
  }

  detail->wings.rear_starboard.lift_N = coder::sum(alpha0);
  detail->wings.rear_starboard.drag_N = coder::sum(qnear);
  detail->wings.rear_starboard.depth_m = reference_depth;
  detail->wings.rear_starboard.h_over_c = reference_depth /
    P->geom.rear.wing.chord;
  detail->wings.rear_starboard.wet_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.rear_starboard.wet_area_m2 = P->geom.rear.wing.area_each *
    detail->wings.rear_starboard.wet_geometry.wet_fraction;
  detail->wings.rear_starboard.wet_load_fraction =
    detail->wings.rear_starboard.wet_geometry.wet_load_fraction;
  detail->wings.rear_starboard.near_weight = variation;
  detail->wings.rear_starboard.deep_weight = plane_speed;
  detail->wings.rear_starboard.speed_m_s = flap_bound;
  detail->wings.rear_starboard.alpha_rad = Ldelta;
  detail->wings.rear_starboard.delta_rad = delta;
  detail->wings.rear_starboard.delta_mean_rad = delta0;
  detail->wings.rear_starboard.delta_amplitude_rad = delta_a;
  detail->wings.rear_starboard.aspect_ratio = AR_tmp;
  detail->wings.rear_starboard.lift_slope_per_rad = slope;
  detail->wings.rear_starboard.flap_effectiveness = effectiveness;
  detail->wings.rear_starboard.CL_mean_near = theta_f;
  detail->wings.rear_starboard.CD_mean_near = K;
  detail->wings.rear_starboard.CL_near = wave_height_m;
  detail->wings.rear_starboard.CD_near = wave_amplitude_m;
  detail->wings.rear_starboard.CL_deep = wave_absolute_omega_rad_s;
  detail->wings.rear_starboard.CD_deep = info_CD_deep;
  detail->wings.rear_starboard.wave_phase_rad = wave_phase_rad;
  detail->wings.rear_starboard.encounter_omega_rad_s =
    info_encounter_omega_rad_s;
  detail->wings.rear_starboard.empirical_fallback = crosses_branch;
  detail->wings.rear_starboard.partial_immersion_unvalidated =
    c_quadratureP_main_wings_integr;
  detail->wings.rear_starboard.outside_report_depth = info_outside_report_depth;
  detail->wings.rear_starboard.provisional_parameters = true;
  detail->wings.rear_starboard.near_data_marked_calibrated =
    P->main_wings.near.calibrated;
  detail->wings.rear_starboard.reference_speed_m_s = average(Uref, b_vl);
  detail->wings.rear_starboard.integration_points = info_integration_points;
  detail->wings.rear_starboard.load_evaluation_points = nHigh;
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (auv_main_detail_compiled.cpp)
