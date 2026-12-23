//
// div.cpp
//
// Code generation for function 'div'
//

// Include files
#include "div.h"
#include "auv_main_detail_compiled_data.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include <emmintrin.h>

// Function Definitions
void binary_expand_op_13(coder::array<real_T, 2U> &in1,
                         const coder::array<real_T, 2U> &in3)
{
  coder::array<real_T, 2U> b_in1;
  int32_T aux_0_1;
  int32_T aux_1_1;
  int32_T loop_ub;
  int32_T stride_0_1;
  int32_T stride_1_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (in3.size(1) == 1) {
    loop_ub = in1.size(1);
  } else {
    loop_ub = in3.size(1);
  }
  b_in1.set_size(3, loop_ub);
  stride_0_1 = (in1.size(1) != 1);
  stride_1_1 = (in3.size(1) != 1);
  aux_0_1 = 0;
  aux_1_1 = 0;
  for (int32_T i{0}; i < loop_ub; i++) {
    __m128d r;
    real_T varargin_1;
    r = _mm_loadu_pd(&in1[3 * aux_0_1]);
    varargin_1 = in3[aux_1_1];
    _mm_storeu_pd(&b_in1[3 * i],
                  _mm_div_pd(r, _mm_set1_pd(muDoubleScalarMax(
                                    varargin_1, 2.2204460492503131E-16))));
    varargin_1 = in3[aux_1_1];
    b_in1[3 * i + 2] = in1[3 * aux_0_1 + 2] /
                       muDoubleScalarMax(varargin_1, 2.2204460492503131E-16);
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

// End of code generation (div.cpp)
