//
// auv_apply_stowed_added_mass.cpp
//
// Code generation for function 'auv_apply_stowed_added_mass'
//

// Include files
#include "auv_apply_stowed_added_mass.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void auv_apply_stowed_added_mass(
    real_T MA[36], real_T parts[504], real_T wet[14], const real_T g_R_f_arm[9],
    const real_T g_R_r_arm[9], real_T P_geom_front_arm_zero_angle,
    real_T P_geom_rear_arm_zero_angle, real_T P_fold_delta_min,
    real_T P_fold_delta_max, boolean_T c_P_transition_stowed_shield_en)
{
  static const int8_T b_iv[8]{1, 2, 3, 4, 5, 12, 13, 14};
  static const int8_T pairs[6]{6, 8, 10, 7, 9, 11};
  real_T b_angles[36];
  int32_T b_index;
  int32_T exponent;
  //  Sheltered rods do not displace a second independent exterior fluid volume.
  //  Solid rod masses remain in MRB. The legacy numeric leaf ABI is unchanged.
  if (c_P_transition_stowed_shield_en) {
    __m128d b_r;
    __m128d r1;
    real_T angles[2];
    real_T absx;
    real_T b_absx;
    real_T d;
    real_T r;
    int32_T i3;
    boolean_T b;
    boolean_T b1;
    //  Recover commanded joint angles from actual rotations, including zero
    //  offsets.
    angles[0] = muDoubleScalarAtan2(-g_R_f_arm[6], g_R_f_arm[0]) -
                P_geom_front_arm_zero_angle;
    angles[1] = muDoubleScalarAtan2(-g_R_r_arm[6], -g_R_r_arm[0]) -
                P_geom_rear_arm_zero_angle;
    absx = muDoubleScalarMax(1.0, muDoubleScalarAbs(P_fold_delta_min));
    b_absx = muDoubleScalarMax(1.0, muDoubleScalarAbs(P_fold_delta_max));
    b = muDoubleScalarIsInf(absx);
    if (b) {
      r = rtNaN;
    } else {
      std::frexp(absx, &b_index);
      r = std::ldexp(1.0, b_index - 53);
    }
    d = angles[0];
    if (muDoubleScalarAbs(angles[0] - P_fold_delta_min) <= 8.0 * r) {
      d = P_fold_delta_min;
      angles[0] = P_fold_delta_min;
    }
    b1 = muDoubleScalarIsInf(b_absx);
    if (b1) {
      r = rtNaN;
    } else {
      std::frexp(b_absx, &exponent);
      r = std::ldexp(1.0, exponent - 53);
    }
    if (muDoubleScalarAbs(d - P_fold_delta_max) <= 8.0 * r) {
      angles[0] = P_fold_delta_max;
    }
    if (b) {
      r = rtNaN;
    } else {
      std::frexp(absx, &b_index);
      r = std::ldexp(1.0, b_index - 53);
    }
    d = angles[1];
    if (muDoubleScalarAbs(angles[1] - P_fold_delta_min) <= 8.0 * r) {
      d = P_fold_delta_min;
      angles[1] = P_fold_delta_min;
    }
    if (b1) {
      r = rtNaN;
    } else {
      std::frexp(b_absx, &exponent);
      r = std::ldexp(1.0, exponent - 53);
    }
    if (muDoubleScalarAbs(d - P_fold_delta_max) <= 8.0 * r) {
      angles[1] = P_fold_delta_max;
    }
    //  Effective exposed fraction of a mechanism sheltered when stowed.
    //  End conditions follow the hardware description; intermediate smoothstep
    //  is an explicit uncalibrated approximation until slot/CAD exposure is
    //  known.
    absx = muDoubleScalarMax(P_fold_delta_max - P_fold_delta_min,
                             2.2204460492503131E-16);
    b_absx = muDoubleScalarMin(
        muDoubleScalarMax((angles[0] - P_fold_delta_min) / absx, 0.0), 1.0);
    //  Effective exposed fraction of a mechanism sheltered when stowed.
    //  End conditions follow the hardware description; intermediate smoothstep
    //  is an explicit uncalibrated approximation until slot/CAD exposure is
    //  known.
    absx = muDoubleScalarMin(
        muDoubleScalarMax((angles[1] - P_fold_delta_min) / absx, 0.0), 1.0);
    angles[0] = b_absx * b_absx * (3.0 - 2.0 * b_absx);
    angles[1] = absx * absx * (3.0 - 2.0 * absx);
    for (exponent = 0; exponent < 4; exponent++) {
      b_index = (exponent + 2 >= 4);
      b_r = _mm_set1_pd(angles[b_index]);
      for (int32_T i{0}; i < 6; i++) {
        i3 = 6 * i + 36 * (exponent + 1);
        r1 = _mm_loadu_pd(&parts[i3]);
        _mm_storeu_pd(&parts[i3], _mm_mul_pd(b_r, r1));
        r1 = _mm_loadu_pd(&parts[i3 + 2]);
        _mm_storeu_pd(&parts[i3 + 2], _mm_mul_pd(b_r, r1));
        r1 = _mm_loadu_pd(&parts[i3 + 4]);
        _mm_storeu_pd(&parts[i3 + 4], _mm_mul_pd(b_r, r1));
      }
      wet[exponent + 1] *= angles[b_index];
    }
    std::memset(&MA[0], 0, 36U * sizeof(real_T));
    for (int32_T j{0}; j < 3; j++) {
      int8_T i1;
      int8_T i2;
      i1 = pairs[j];
      i2 = pairs[j + 3];
      for (int32_T i{0}; i < 6; i++) {
        __m128d r2;
        i3 = 6 * i + 36 * (i1 - 1);
        b_r = _mm_loadu_pd(&parts[i3]);
        exponent = 6 * i + 36 * (i2 - 1);
        r1 = _mm_loadu_pd(&parts[exponent]);
        r2 = _mm_loadu_pd(&MA[6 * i]);
        _mm_storeu_pd(&MA[6 * i], _mm_add_pd(r2, _mm_add_pd(b_r, r1)));
        b_r = _mm_loadu_pd(&parts[i3 + 2]);
        r1 = _mm_loadu_pd(&parts[exponent + 2]);
        b_index = 6 * i + 2;
        r2 = _mm_loadu_pd(&MA[b_index]);
        _mm_storeu_pd(&MA[b_index], _mm_add_pd(r2, _mm_add_pd(b_r, r1)));
        b_r = _mm_loadu_pd(&parts[i3 + 4]);
        r1 = _mm_loadu_pd(&parts[exponent + 4]);
        i3 = 6 * i + 4;
        r2 = _mm_loadu_pd(&MA[i3]);
        _mm_storeu_pd(&MA[i3], _mm_add_pd(r2, _mm_add_pd(b_r, r1)));
      }
    }
    for (int32_T j{0}; j < 8; j++) {
      for (int32_T i{0}; i < 6; i++) {
        b_r = _mm_loadu_pd(&MA[6 * i]);
        i3 = 6 * i + 36 * (b_iv[j] - 1);
        r1 = _mm_loadu_pd(&parts[i3]);
        _mm_storeu_pd(&MA[6 * i], _mm_add_pd(b_r, r1));
        exponent = 6 * i + 2;
        b_r = _mm_loadu_pd(&MA[exponent]);
        r1 = _mm_loadu_pd(&parts[i3 + 2]);
        _mm_storeu_pd(&MA[exponent], _mm_add_pd(b_r, r1));
        exponent = 6 * i + 4;
        b_r = _mm_loadu_pd(&MA[exponent]);
        r1 = _mm_loadu_pd(&parts[i3 + 4]);
        _mm_storeu_pd(&MA[exponent], _mm_add_pd(b_r, r1));
      }
    }
    for (int32_T i{0}; i < 6; i++) {
      for (i3 = 0; i3 < 6; i3++) {
        b_index = i3 + 6 * i;
        b_angles[b_index] = (MA[b_index] + MA[i + 6 * i3]) / 2.0;
      }
    }
    std::copy(&b_angles[0], &b_angles[36], &MA[0]);
  }
}

// End of code generation (auv_apply_stowed_added_mass.cpp)
