//
// rhs_added_mass_rate.cpp
//
// Code generation for function 'rhs_added_mass_rate'
//

// Include files
#include "rhs_added_mass_rate.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include <emmintrin.h>

// Function Definitions
void pose_offset(const real_T eta[6], const real_T eta_dot[6],
                 const real_T omega[3], real_T b_time, real_T future[6])
{
  real_T v[3];
  real_T absxk;
  real_T scale;
  real_T speed;
  real_T t;
  //  Differentiate physical orientation R*exp(time*S(omega)), not singular
  //  Euler rates.
  for (int32_T i{0}; i < 6; i++) {
    future[i] = eta[i];
  }
  scale = 3.3121686421112381E-170;
  future[0] = eta[0] + b_time * eta_dot[0];
  absxk = muDoubleScalarAbs(omega[0]);
  if (absxk > 3.3121686421112381E-170) {
    speed = 1.0;
    scale = absxk;
  } else {
    t = absxk / 3.3121686421112381E-170;
    speed = t * t;
  }
  future[1] = eta[1] + b_time * eta_dot[1];
  absxk = muDoubleScalarAbs(omega[1]);
  if (absxk > scale) {
    t = scale / absxk;
    speed = speed * t * t + 1.0;
    scale = absxk;
  } else {
    t = absxk / scale;
    speed += t * t;
  }
  future[2] = eta[2] + b_time * eta_dot[2];
  absxk = muDoubleScalarAbs(omega[2]);
  if (absxk > scale) {
    t = scale / absxk;
    speed = speed * t * t + 1.0;
    scale = absxk;
  } else {
    t = absxk / scale;
    speed += t * t;
  }
  speed = scale * muDoubleScalarSqrt(speed);
  if ((!(speed == 0.0)) && (!(b_time == 0.0))) {
    real_T R[9];
    real_T S[9];
    real_T b_cps[9];
    real_T cph;
    real_T cps;
    real_T cth;
    real_T sph;
    real_T sps;
    real_T sth;
    int8_T b_I[9];
    //  ROTM321_AND_EULER_RATE 返回 3-2-1 姿态变换矩阵和欧拉角速率矩阵。
    //  对 cos(theta) 设置下限，避免俯仰角接近 ±90 度时数值发散。
    cph = muDoubleScalarCos(eta[3]);
    sph = muDoubleScalarSin(eta[3]);
    cth = muDoubleScalarCos(eta[4]);
    sth = muDoubleScalarSin(eta[4]);
    cps = muDoubleScalarCos(eta[5]);
    sps = muDoubleScalarSin(eta[5]);
    _mm_storeu_pd(&v[0],
                  _mm_div_pd(_mm_loadu_pd(&omega[0]), _mm_set1_pd(speed)));
    v[2] = omega[2] / speed;
    S[0] = 0.0;
    S[3] = -v[2];
    S[6] = v[1];
    S[1] = v[2];
    S[4] = 0.0;
    S[7] = -v[0];
    S[2] = -v[1];
    S[5] = v[0];
    S[8] = 0.0;
    scale = speed * b_time;
    t = muDoubleScalarSin(scale);
    scale = muDoubleScalarCos(scale);
    for (int32_T b_i{0}; b_i < 9; b_i++) {
      b_I[b_i] = 0;
    }
    for (int32_T i{0}; i < 3; i++) {
      b_I[i + 3 * i] = 1;
      for (int32_T b_i{0}; b_i < 3; b_i++) {
        R[i + 3 * b_i] = (S[i] * S[3 * b_i] + S[i + 3] * S[3 * b_i + 1]) +
                         S[i + 6] * S[3 * b_i + 2];
      }
    }
    b_cps[0] = cps * cth;
    absxk = cps * sth;
    b_cps[3] = absxk * sph - sps * cph;
    b_cps[6] = absxk * cph + sps * sph;
    b_cps[1] = sps * cth;
    absxk = sps * sth;
    b_cps[4] = absxk * sph + cps * cph;
    b_cps[7] = absxk * cph - cps * sph;
    b_cps[2] = -sth;
    b_cps[5] = cth * sph;
    b_cps[8] = cth * cph;
    for (int32_T b_i{0}; b_i < 9; b_i++) {
      S[b_i] =
          (static_cast<real_T>(b_I[b_i]) + t * S[b_i]) + (1.0 - scale) * R[b_i];
    }
    for (int32_T b_i{0}; b_i < 3; b_i++) {
      scale = b_cps[b_i];
      absxk = b_cps[b_i + 3];
      t = b_cps[b_i + 6];
      for (int32_T i{0}; i < 3; i++) {
        R[b_i + 3 * i] =
            (scale * S[3 * i] + absxk * S[3 * i + 1]) + t * S[3 * i + 2];
      }
    }
    scale = muDoubleScalarHypot(R[0], R[1]);
    if (scale > 1.0E-10) {
      future[3] = muDoubleScalarAtan2(R[5], R[8]);
      future[4] = muDoubleScalarAtan2(-R[2], scale);
      future[5] = muDoubleScalarAtan2(R[1], R[0]);
    } else {
      scale = muDoubleScalarSign(-R[2]) * 3.1415926535897931 / 2.0;
      absxk = muDoubleScalarAtan2(R[3], R[4]);
      if (scale > 0.0) {
        absxk += eta[5];
      } else {
        absxk = -absxk - eta[5];
      }
      future[3] = absxk;
      future[4] = scale;
      future[5] = eta[5];
    }
  }
}

// End of code generation (rhs_added_mass_rate.cpp)
