//
// rhs_propeller_submergence.cpp
//
// Code generation for function 'rhs_propeller_submergence'
//

// Include files
#include "rhs_propeller_submergence.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "auv_wave_compiled.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include <emmintrin.h>

// Function Definitions
real_T rhs_propeller_submergence(
    const real_T position_n[3], real_T axis_n[3], real_T diameter,
    boolean_T P_surface_enable, real_T P_prop_loss_coefficient,
    real_T P_prop_loss_depth_coefficient, real_T P_prop_loss_exponent,
    real_T P_prop_loss_zero_depth_ratio, real_T P_prop_loss_full_depth_ratio,
    real_T P_prop_loss_torque_exponent,
    boolean_T c_P_transition_prop_immersion_e, real_T P_buoy_waterline_depth,
    const eb_struct_T &P_wave, real_T b_time, real_T &s_submergence_ratio,
    real_T &s_disk_wet_fraction, real_T &s_beta_T, real_T &s_beta_Q,
    real_T &s_surface_z_n, real_T &s_vertical_radius_m)
{
  __m128d r;
  real_T expl_temp[3];
  real_T R;
  real_T absxk;
  real_T b_expl_temp;
  real_T s_shaft_depth_m;
  real_T scale;
  real_T t;
  //  双尾推共用的桨盘边界与Minsaas平均浸深损失查询；不产生独立力项。
  //  所需参数：P.prop_loss.*经验式系数；P.transition.prop_immersion_enable损失开关。
  //  所需参数：P.surface.enable边界总开关；P.wave.*、P.buoy.waterline_depth
  //  [m]。
  //  输入：桨轴中心世界NED位置[m]、世界轴单位方向、桨直径[m]、绝对时间[s]。
  //  h沿世界竖直向下为正；h/R用于经验式，桨盘湿面积仅作诊断，不重复乘入推力。
  //  来源：Smogeli (2006)式(2.75)、(2.77)，ITTC 7.5-02-03-01.5
  //  (2008)式(1)~(5)。
  //  https://assor.folk.ntnu.no/PhD%20Thesis/Smogeli_PhD_Thesis.pdf
  //  https://ittc.info/media/4070/75-02-03-015.pdf
  //  暂未建动态通气/恢复滞回、双桨干扰；倾斜桨盘与波浪按中心处水平面近似。
  auv_wave_compiled(position_n, b_time, P_buoy_waterline_depth, P_wave.height_m,
                    P_wave.period_s, P_wave.wavelength_m, P_wave.direction_n,
                    P_wave.phase0_rad, P_wave.reference_position_n,
                    P_wave.reference_time_s, R, scale, absxk, s_surface_z_n, t,
                    b_expl_temp, expl_temp);
  R = diameter / 2.0;
  s_shaft_depth_m = position_n[2] - s_surface_z_n;
  s_submergence_ratio = s_shaft_depth_m / R;
  scale = 3.3121686421112381E-170;
  absxk = muDoubleScalarAbs(axis_n[0]);
  if (absxk > 3.3121686421112381E-170) {
    b_expl_temp = 1.0;
    scale = absxk;
  } else {
    t = absxk / 3.3121686421112381E-170;
    b_expl_temp = t * t;
  }
  absxk = muDoubleScalarAbs(axis_n[1]);
  if (absxk > scale) {
    t = scale / absxk;
    b_expl_temp = b_expl_temp * t * t + 1.0;
    scale = absxk;
  } else {
    t = absxk / scale;
    b_expl_temp += t * t;
  }
  absxk = muDoubleScalarAbs(axis_n[2]);
  if (absxk > scale) {
    t = scale / absxk;
    b_expl_temp = b_expl_temp * t * t + 1.0;
    scale = absxk;
  } else {
    t = absxk / scale;
    b_expl_temp += t * t;
  }
  b_expl_temp = scale * muDoubleScalarSqrt(b_expl_temp);
  r = _mm_loadu_pd(&axis_n[0]);
  _mm_storeu_pd(&axis_n[0], _mm_div_pd(r, _mm_set1_pd(b_expl_temp)));
  axis_n[2] /= b_expl_temp;
  s_vertical_radius_m =
      R *
      muDoubleScalarSqrt(muDoubleScalarMax(0.0, 1.0 - axis_n[2] * axis_n[2]));
  if (s_vertical_radius_m < 1.0E-12) {
    s_disk_wet_fraction = (s_shaft_depth_m >= 0.0);
  } else {
    R = muDoubleScalarMin(
        muDoubleScalarMax(s_shaft_depth_m / s_vertical_radius_m, -1.0), 1.0);
    s_disk_wet_fraction =
        (muDoubleScalarAcos(-R) + R * muDoubleScalarSqrt(1.0 - R * R)) /
        3.1415926535897931;
  }
  if (s_submergence_ratio < P_prop_loss_zero_depth_ratio) {
    s_beta_T = 0.0;
  } else if (s_submergence_ratio >= P_prop_loss_full_depth_ratio) {
    s_beta_T = 1.0;
  } else {
    s_beta_T = muDoubleScalarMin(
        muDoubleScalarMax(
            1.0 - P_prop_loss_coefficient *
                      muDoubleScalarPower(
                          muDoubleScalarMax(
                              0.0, 1.0 - P_prop_loss_depth_coefficient *
                                             s_submergence_ratio),
                          P_prop_loss_exponent),
            0.0),
        1.0);
  }
  //  几何完全出水不允许延续水中桨力，尤其在接近竖直的桨轴姿态下。
  if (s_disk_wet_fraction == 0.0) {
    s_beta_T = 0.0;
  }
  if (!P_surface_enable) {
    s_disk_wet_fraction = 1.0;
    s_beta_T = 1.0;
  } else if (!c_P_transition_prop_immersion_e) {
    s_beta_T = 1.0;
  }
  s_beta_Q = muDoubleScalarPower(s_beta_T, P_prop_loss_torque_exponent);
  return s_shaft_depth_m;
}

// End of code generation (rhs_propeller_submergence.cpp)
