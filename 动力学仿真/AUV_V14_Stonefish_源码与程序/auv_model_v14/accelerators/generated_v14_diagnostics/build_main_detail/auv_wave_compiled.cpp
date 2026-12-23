//
// auv_wave_compiled.cpp
//
// Code generation for function 'auv_wave_compiled'
//

// Include files
#include "auv_wave_compiled.h"
#include "auv_main_detail_compiled_data.h"
#include "auv_main_detail_compiled_mexutil.h"
#include "rt_nonfinite.h"
#include "blas.h"
#include "mwmathutil.h"
#include <cstddef>
#include <emmintrin.h>

// Variable Definitions
static emlrtMCInfo c_emlrtMCI{
    27,                  // lineNo
    1,                   // colNo
    "auv_wave_compiled", // fName
    "C:"
    "\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7\x9b\xae"
    "\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
    "ized\\auv_model_v14\\accelerators\\generated_v14\\auv_wave_compiled.m" // pName
};

// Function Definitions
boolean_T auv_wave_compiled(
    const real_T position_n[3], real_T b_time, real_T P_buoy_waterline_depth,
    real_T P_wave_height_m, real_T P_wave_period_s, real_T P_wave_wavelength_m,
    const real_T P_wave_direction_n[3], real_T P_wave_phase0_rad,
    const real_T P_wave_reference_position_n[3], real_T P_wave_reference_time_s,
    real_T &wave_height_m, real_T &wave_amplitude_m, real_T &wave_elevation_m,
    real_T &wave_surface_z_n, real_T &wave_phase_rad,
    real_T &wave_absolute_omega_rad_s, real_T wave_wavevector_n[3])
{
  static const int32_T iv[2]{1, 17};
  static const int32_T iv1[2]{1, 37};
  static const char_T b_u[37]{'V', '1', '4', ' ', 'n', 'u', 'm', 'e', 'r', 'i',
                              'c', ' ', 'k', 'e', 'r', 'n', 'e', 'l', ' ', 'v',
                              'a', 'l', 'i', 'd', 'a', 't', 'i', 'o', 'n', ' ',
                              'f', 'a', 'i', 'l', 'e', 'd', '.'};
  static const char_T u[17]{'V', '1', '4', ':', 'W', 'a', 'v', 'e', 'D',
                            'i', 'r', 'e', 'c', 't', 'i', 'o', 'n'};
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  const mxArray *c_y;
  const mxArray *m;
  const mxArray *y;
  real_T b[3];
  boolean_T wave_active;
  //  波浪环境：查询给定位置/时刻的入射波面信号；本脚本不计算力与力矩。
  //  所需参数：P.wave.height_m [m]、period_s [s]、wavelength_m [m]、direction_n
  //  [-]。 所需参数：P.wave.phase0_rad [rad]、reference_position_n
  //  [m]、reference_time_s [s]。 所需参数：P.buoy.waterline_depth
  //  [m]，为平静自由液面的NED z坐标。 输入：position_n为查询点世界NED坐标
  //  [m]；time为绝对仿真时间 [s]。
  //  输出：elevation_m为波面向上位移，surface_z_n为NED波面z坐标；不输出波浪轨道速度。
  //  H=0时不需要频率或波长，不查询水动力响应表，波浪激励幅值严格为零。
  //  H>0仅生成规定平面规则波的波面/相位；不代表已建立整艇波浪受力或波面裁剪耦合。
  wave_active = false;
  wave_height_m = P_wave_height_m;
  wave_amplitude_m = P_wave_height_m / 2.0;
  wave_elevation_m = 0.0;
  wave_surface_z_n = P_buoy_waterline_depth;
  wave_phase_rad = rtNaN;
  wave_absolute_omega_rad_s = rtNaN;
  wave_wavevector_n[0] = 0.0;
  wave_wavevector_n[1] = 0.0;
  wave_wavevector_n[2] = 0.0;
  if (!(P_wave_height_m == 0.0)) {
    real_T a;
    real_T absxk;
    real_T b_y;
    real_T scale;
    real_T t;
    boolean_T guard1;
    guard1 = false;
    if (P_wave_direction_n[2] == 0.0) {
      scale = 3.3121686421112381E-170;
      absxk = muDoubleScalarAbs(P_wave_direction_n[0]);
      if (absxk > 3.3121686421112381E-170) {
        b_y = 1.0;
        scale = absxk;
      } else {
        t = absxk / 3.3121686421112381E-170;
        b_y = t * t;
      }
      absxk = muDoubleScalarAbs(P_wave_direction_n[1]);
      if (absxk > scale) {
        t = scale / absxk;
        b_y = b_y * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        b_y += t * t;
      }
      b_y = scale * muDoubleScalarSqrt(b_y);
      if (!(b_y > 0.0)) {
        guard1 = true;
      }
    } else {
      guard1 = true;
    }
    if (guard1) {
      y = nullptr;
      m = emlrtCreateCharArray(2, &iv[0]);
      emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 17, m, &u[0]);
      emlrtAssign(&y, m);
      c_y = nullptr;
      m = emlrtCreateCharArray(2, &iv1[0]);
      emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 37, m, &b_u[0]);
      emlrtAssign(&c_y, m);
      b_error(y, c_y, c_emlrtMCI);
    }
    wave_absolute_omega_rad_s = 6.2831853071795862 / P_wave_period_s;
    a = 6.2831853071795862 / P_wave_wavelength_m;
    scale = 3.3121686421112381E-170;
    absxk = muDoubleScalarAbs(P_wave_direction_n[0]);
    if (absxk > 3.3121686421112381E-170) {
      b_y = 1.0;
      scale = absxk;
    } else {
      t = absxk / 3.3121686421112381E-170;
      b_y = t * t;
    }
    absxk = muDoubleScalarAbs(P_wave_direction_n[1]);
    if (absxk > scale) {
      t = scale / absxk;
      b_y = b_y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      b_y += t * t;
    }
    absxk = muDoubleScalarAbs(P_wave_direction_n[2]);
    if (absxk > scale) {
      t = scale / absxk;
      b_y = b_y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      b_y += t * t;
    }
    b_y = scale * muDoubleScalarSqrt(b_y);
    _mm_storeu_pd(&wave_wavevector_n[0],
                  _mm_mul_pd(_mm_set1_pd(a),
                             _mm_div_pd(_mm_loadu_pd(&P_wave_direction_n[0]),
                                        _mm_set1_pd(b_y))));
    _mm_storeu_pd(&b[0],
                  _mm_sub_pd(_mm_loadu_pd(&position_n[0]),
                             _mm_loadu_pd(&P_wave_reference_position_n[0])));
    wave_wavevector_n[2] = a * (P_wave_direction_n[2] / b_y);
    b[2] = position_n[2] - P_wave_reference_position_n[2];
    n_t = (ptrdiff_t)3;
    incx_t = (ptrdiff_t)1;
    incy_t = (ptrdiff_t)1;
    scale = ddot(&n_t, &wave_wavevector_n[0], &incx_t, &b[0], &incy_t);
    wave_phase_rad =
        (wave_absolute_omega_rad_s * (b_time - P_wave_reference_time_s) -
         scale) +
        P_wave_phase0_rad;
    wave_active = true;
    wave_elevation_m =
        P_wave_height_m / 2.0 * muDoubleScalarSin(wave_phase_rad);
    wave_surface_z_n = P_buoy_waterline_depth - wave_elevation_m;
  }
  return wave_active;
}

// End of code generation (auv_wave_compiled.cpp)
