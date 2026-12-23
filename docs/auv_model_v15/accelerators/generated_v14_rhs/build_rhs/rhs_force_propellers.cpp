//
// rhs_force_propellers.cpp
//
// Code generation for function 'rhs_force_propellers'
//

// Include files
#include "rhs_force_propellers.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rhs_propeller_submergence.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "blas.h"
#include "mwmathutil.h"
#include <cstddef>
#include <emmintrin.h>

// Function Declarations
static void
propeller_wrench(real_T u, const real_T axis[3], const real_T geom_r_prop[3],
                 real_T cmd_rpm, real_T P_env_rho, real_T P_geom_prop_diameter,
                 boolean_T P_prop_enable, boolean_T P_prop_direct_thrust_enable,
                 real_T P_prop_direct_thrust_N,
                 boolean_T P_prop_counter_rotating_enable,
                 real_T P_prop_residual_torque_fraction, real_T loss_beta_T,
                 real_T loss_beta_Q, real_T tau[6], real_T aux[12]);

// Function Definitions
static void
propeller_wrench(real_T u, const real_T axis[3], const real_T geom_r_prop[3],
                 real_T cmd_rpm, real_T P_env_rho, real_T P_geom_prop_diameter,
                 boolean_T P_prop_enable, boolean_T P_prop_direct_thrust_enable,
                 real_T P_prop_direct_thrust_N,
                 boolean_T P_prop_counter_rotating_enable,
                 real_T P_prop_residual_torque_fraction, real_T loss_beta_T,
                 real_T loss_beta_Q, real_T tau[6], real_T aux[12])
{
  __m128d r;
  real_T F[3];
  real_T J;
  real_T KQ;
  real_T KT;
  real_T Q;
  real_T T;
  real_T T0;
  real_T d;
  real_T n;
  real_T shaft;
  real_T shaft0;
  int32_T model_code;
  //  Fit K_T and K_Q against body-forward boat speed and signed rev/s.
  n = cmd_rpm / 60.0;
  T0 = 0.0;
  shaft0 = 0.0;
  J = 0.0;
  KT = 0.326122;
  KQ = 0.08549;
  model_code = 0;
  if (P_prop_enable && P_prop_direct_thrust_enable) {
    T0 = P_prop_direct_thrust_N;
    J = rtNaN;
    KT = rtNaN;
    KQ = rtNaN;
    model_code = 4;
  } else if (P_prop_enable && (n != 0.0)) {
    J = u / (n * P_geom_prop_diameter);
    KT = (-0.199098 - 0.0108505 * J) * J + 0.326122;
    KQ = (-0.00446 - 0.01534 * J) * J + 0.08549;
    //  Retain the existing direction convention for a negative RPM command.
    shaft0 = muDoubleScalarAbs(n);
    T0 = P_env_rho * muDoubleScalarPower(P_geom_prop_diameter, 4.0) * KT * n *
         shaft0;
    shaft0 *=
        P_env_rho * muDoubleScalarPower(P_geom_prop_diameter, 5.0) * KQ * n;
    model_code = 5;
  }
  T = loss_beta_T * T0;
  shaft = loss_beta_Q * shaft0;
  //  Apply the mounted pair's torque cancellation only to the hull reaction.
  if (P_prop_counter_rotating_enable) {
    shaft0 *= P_prop_residual_torque_fraction;
  }
  Q = loss_beta_Q * shaft0;
  r = _mm_mul_pd(_mm_set1_pd(T), _mm_loadu_pd(&axis[0]));
  _mm_storeu_pd(&F[0], r);
  _mm_storeu_pd(&tau[0], r);
  d = T * axis[2];
  tau[2] = d;
  tau[3] = (geom_r_prop[1] * d - F[1] * geom_r_prop[2]) - Q * axis[0];
  tau[4] = (F[0] * geom_r_prop[2] - geom_r_prop[0] * d) - Q * axis[1];
  tau[5] = (geom_r_prop[0] * F[1] - F[0] * geom_r_prop[1]) - Q * axis[2];
  aux[0] = T;
  aux[1] = Q;
  aux[2] = J;
  aux[3] = KT;
  aux[4] = T0;
  aux[5] = shaft0;
  aux[6] = u;
  aux[7] = KQ;
  aux[8] = 0.0;
  aux[9] = shaft;
  aux[10] = shaft * 2.0 * 3.1415926535897931 * n;
  aux[11] = model_code;
}

void rhs_force_propellers(
    const real_T state_data[], real_T command_folding_prop_rpm,
    real_T command_fixed_prop_rpm, real_T P_env_rho, real_T P_geom_prop_length,
    real_T P_geom_prop_housing_diameter, real_T P_geom_prop_diameter,
    const gc_struct_T &P_fixed_prop, const wc_struct_T P_surface,
    const gc_struct_T &P_prop, const t_struct_T P_prop_loss,
    const ic_struct_T &P_transition, const jb_struct_T P_buoy,
    const kb_struct_T &P_wave, const ad_struct_T &P_evaluation, real_T b_time,
    real_T tau[6])
{
  __m128d r;
  __m128d r1;
  __m128d r2;
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  real_T aux[12];
  real_T drag[6];
  real_T thrust[6];
  real_T axis[3];
  real_T b_P_evaluation[3];
  real_T b_position_n_tmp[3];
  real_T n[3];
  real_T position_n_tmp[3];
  real_T absxk;
  real_T d;
  real_T d1;
  real_T expl_temp;
  real_T half;
  real_T loss_beta_T;
  real_T loss_surface_z_n;
  real_T scale;
  real_T t;
  real_T wet;
  real_T y;
  boolean_T b;
  //  代表的力：上下双尾推的轴向推力、旋转反扭矩、安装点力矩及推进舱水阻。
  //  包含内容：两台尾推随同一后折叠机构移动，共用转速/直接推力与Minsaas损失逻辑。
  //  参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
  //  P.prop / P.fixed_prop configure RPM, mounting, housing and hull torque
  //  reaction. 所需参数：P.geom.prop.diameter/length/housing_diameter
  //  [m]；P.fixed_prop对应尺寸、offset_from_folding_b [m]。
  //  所需参数：P.prop_loss.coefficient/depth_coefficient/exponent/zero_depth_ratio/full_depth_ratio/torque_exponent
  //  [-]。
  //  所需参数：P.transition.prop_immersion_enable、motor_drag_enable、motor_CD、motor_CD_cross、motor_area
  //  [m^2]。 所需参数：P.fixed_prop.drag_enable、CD_axial/CD_cross；P.env.rho
  //  [kg/m^3]、current_n [m/s]。 所需参数：P.geom.*、P.transition.fold_rate_f/r
  //  [rad/s]、P.fold.*；P.surface.enable、P.wave.*、P.buoy.waterline_depth
  //  [m]。
  //  输入：state位姿/速度；folding_prop_rpm为下尾推、fixed_prop_rpm为上尾推[rpm]，保留兼容字段名。
  //  输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
  //  Minsaas损失由实际位置/姿态/当地水面决定，不按整艇mode标签启停，不再乘旧舱体浸没倍率。
  y = 0.0;
  scale = 3.3121686421112381E-170;
  d = P_prop.axis_b[0];
  d1 = P_prop.axis_b[1];
  half = P_prop.axis_b[2];
  for (int32_T i{0}; i < 3; i++) {
    expl_temp = (P_evaluation.context.geometry.R_prop[i] * d +
                 P_evaluation.context.geometry.R_prop[i + 3] * d1) +
                P_evaluation.context.geometry.R_prop[i + 6] * half;
    axis[i] = expl_temp;
    absxk = muDoubleScalarAbs(expl_temp);
    if (absxk > scale) {
      t = scale / absxk;
      y = y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      y += t * t;
    }
  }
  y = scale * muDoubleScalarSqrt(y);
  r = _mm_loadu_pd(&axis[0]);
  r = _mm_div_pd(r, _mm_set1_pd(y));
  _mm_storeu_pd(&axis[0], r);
  r = _mm_loadu_pd(&state_data[0]);
  _mm_storeu_pd(&position_n_tmp[0], r);
  r1 = _mm_loadu_pd(&P_evaluation.context.R[0]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(P_evaluation.context.geometry.r_prop[0]));
  r2 = _mm_loadu_pd(&P_evaluation.context.R[3]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(P_evaluation.context.geometry.r_prop[1]));
  r1 = _mm_add_pd(r1, r2);
  r2 = _mm_loadu_pd(&P_evaluation.context.R[6]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(P_evaluation.context.geometry.r_prop[2]));
  r1 = _mm_add_pd(r1, r2);
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&b_position_n_tmp[0], r);
  axis[2] /= y;
  d = state_data[2];
  position_n_tmp[2] = d;
  b_position_n_tmp[2] =
      d +
      ((P_evaluation.context.geometry.r_prop[0] * P_evaluation.context.R[2] +
        P_evaluation.context.geometry.r_prop[1] * P_evaluation.context.R[5]) +
       P_evaluation.context.geometry.r_prop[2] * P_evaluation.context.R[8]);
  d = axis[0];
  d1 = axis[1];
  half = axis[2];
  r = _mm_loadu_pd(&P_evaluation.context.R[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&P_evaluation.context.R[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&P_evaluation.context.R[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(half));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&b_P_evaluation[0], r);
  b_P_evaluation[2] =
      (P_evaluation.context.R[2] * d + P_evaluation.context.R[5] * d1) +
      P_evaluation.context.R[8] * half;
  rhs_propeller_submergence(
      b_position_n_tmp, b_P_evaluation, P_geom_prop_diameter, P_surface.enable,
      P_prop_loss.coefficient, P_prop_loss.depth_coefficient,
      P_prop_loss.exponent, P_prop_loss.zero_depth_ratio,
      P_prop_loss.full_depth_ratio, P_prop_loss.torque_exponent,
      P_transition.prop_immersion_enable, P_buoy.waterline_depth, P_wave,
      b_time, half, absxk, loss_beta_T, y, loss_surface_z_n, t);
  //  舱体湿比例只用于舱体阻力；桨力单独使用Minsaas桨轴浸深比。
  //  V12旋转包络投影浸没率；不计算载荷。
  b = !P_surface.enable;
  if (b) {
    wet = 1.0;
  } else {
    expl_temp = muDoubleScalarCos(state_data[4]);
    n[0] = -muDoubleScalarSin(state_data[4]);
    n[1] = expl_temp * muDoubleScalarSin(state_data[3]);
    n[2] = expl_temp * muDoubleScalarCos(state_data[3]);
    expl_temp = 0.0;
    for (int32_T i{0}; i < 3; i++) {
      b_P_evaluation[i] = muDoubleScalarAbs(
          (n[0] * P_evaluation.context.geometry.R_prop[3 * i] +
           n[1] * P_evaluation.context.geometry.R_prop[3 * i + 1]) +
          n[2] * P_evaluation.context.geometry.R_prop[3 * i + 2]);
      expl_temp += n[i] * P_evaluation.context.geometry.r_prop[i];
    }
    b_position_n_tmp[0] = b_P_evaluation[0] * P_geom_prop_length;
    b_position_n_tmp[1] = b_P_evaluation[1] * P_geom_prop_housing_diameter;
    b_position_n_tmp[2] = b_P_evaluation[2] * P_geom_prop_housing_diameter;
    half = 0.5 * coder::c_sumColumnB(b_position_n_tmp);
    wet = muDoubleScalarMin(
        muDoubleScalarMax(
            (((state_data[2] + expl_temp) - loss_surface_z_n) + half) /
                muDoubleScalarMax(2.0 * half, 1.0E-6),
            0.0),
        1.0);
  }
  //  Only housing drag uses the local relative water velocity.
  n[0] =
      (P_evaluation.context.nu_r[0] +
       (P_evaluation.context.geometry.r_prop[2] * P_evaluation.context.nu[4] -
        P_evaluation.context.geometry.r_prop[1] * P_evaluation.context.nu[5])) +
      P_evaluation.context.geometry.rdot_prop[0];
  n[1] =
      (P_evaluation.context.nu_r[1] +
       (P_evaluation.context.geometry.r_prop[0] * P_evaluation.context.nu[5] -
        P_evaluation.context.geometry.r_prop[2] * P_evaluation.context.nu[3])) +
      P_evaluation.context.geometry.rdot_prop[1];
  n[2] =
      (P_evaluation.context.nu_r[2] +
       (P_evaluation.context.geometry.r_prop[1] * P_evaluation.context.nu[3] -
        P_evaluation.context.geometry.r_prop[0] * P_evaluation.context.nu[4])) +
      P_evaluation.context.geometry.rdot_prop[2];
  propeller_wrench(state_data[6], axis, P_evaluation.context.geometry.r_prop,
                   muDoubleScalarMin(muDoubleScalarMax(command_folding_prop_rpm,
                                                       P_prop.rpm_min),
                                     P_prop.rpm_max),
                   P_env_rho, P_geom_prop_diameter, P_prop.enable,
                   P_prop.direct_thrust_enable, P_prop.direct_thrust_N,
                   P_prop.counter_rotating_enable,
                   P_prop.residual_torque_fraction, loss_beta_T, y, thrust,
                   aux);
  for (int32_T i{0}; i < 6; i++) {
    drag[i] = 0.0;
  }
  if (P_transition.motor_drag_enable) {
    //  舱体阻力与推进损失分别计算；包含上/下尾推随机构移动的局部速度。
    n_t = (ptrdiff_t)3;
    incx_t = (ptrdiff_t)1;
    incy_t = (ptrdiff_t)1;
    loss_surface_z_n = ddot(&n_t, &n[0], &incx_t, &axis[0], &incy_t);
    scale = 3.3121686421112381E-170;
    half = 3.3121686421112381E-170;
    d = loss_surface_z_n * axis[0];
    axis[0] = d;
    d1 = n[0] - d;
    n[0] = d1;
    absxk = muDoubleScalarAbs(d);
    if (absxk > 3.3121686421112381E-170) {
      y = 1.0;
      scale = absxk;
    } else {
      t = absxk / 3.3121686421112381E-170;
      y = t * t;
    }
    absxk = muDoubleScalarAbs(d1);
    if (absxk > 3.3121686421112381E-170) {
      expl_temp = 1.0;
      half = absxk;
    } else {
      t = absxk / 3.3121686421112381E-170;
      expl_temp = t * t;
    }
    d = loss_surface_z_n * axis[1];
    axis[1] = d;
    d1 = n[1] - d;
    n[1] = d1;
    absxk = muDoubleScalarAbs(d);
    if (absxk > scale) {
      t = scale / absxk;
      y = y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      y += t * t;
    }
    absxk = muDoubleScalarAbs(d1);
    if (absxk > half) {
      t = half / absxk;
      expl_temp = expl_temp * t * t + 1.0;
      half = absxk;
    } else {
      t = absxk / half;
      expl_temp += t * t;
    }
    d = loss_surface_z_n * axis[2];
    axis[2] = d;
    d1 = n[2] - d;
    n[2] = d1;
    absxk = muDoubleScalarAbs(d);
    if (absxk > scale) {
      t = scale / absxk;
      y = y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      y += t * t;
    }
    absxk = muDoubleScalarAbs(d1);
    if (absxk > half) {
      t = half / absxk;
      expl_temp = expl_temp * t * t + 1.0;
      half = absxk;
    } else {
      t = absxk / half;
      expl_temp += t * t;
    }
    y = scale * muDoubleScalarSqrt(y);
    loss_surface_z_n =
        P_transition.motor_CD * (P_transition.motor_area * wet) * y;
    expl_temp = half * muDoubleScalarSqrt(expl_temp);
    loss_beta_T = P_transition.motor_CD_cross *
                  (P_geom_prop_length * P_geom_prop_housing_diameter * wet) *
                  expl_temp;
    expl_temp = -0.5 * P_env_rho;
    r = _mm_loadu_pd(&axis[0]);
    r1 = _mm_loadu_pd(&n[0]);
    r = _mm_mul_pd(_mm_set1_pd(expl_temp),
                   _mm_add_pd(_mm_mul_pd(_mm_set1_pd(loss_surface_z_n), r),
                              _mm_mul_pd(_mm_set1_pd(loss_beta_T), r1)));
    _mm_storeu_pd(&axis[0], r);
    _mm_storeu_pd(&drag[0], r);
    d = expl_temp * (loss_surface_z_n * axis[2] + loss_beta_T * d1);
    drag[2] = d;
    drag[3] = P_evaluation.context.geometry.r_prop[1] * d -
              axis[1] * P_evaluation.context.geometry.r_prop[2];
    drag[4] = axis[0] * P_evaluation.context.geometry.r_prop[2] -
              P_evaluation.context.geometry.r_prop[0] * d;
    drag[5] = P_evaluation.context.geometry.r_prop[0] * axis[1] -
              axis[0] * P_evaluation.context.geometry.r_prop[1];
  }
  r = _mm_loadu_pd(&thrust[0]);
  r1 = _mm_loadu_pd(&drag[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&thrust[2]);
  r1 = _mm_loadu_pd(&drag[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&thrust[4]);
  r1 = _mm_loadu_pd(&drag[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
  y = 0.0;
  scale = 3.3121686421112381E-170;
  d = P_fixed_prop.axis_b[0];
  d1 = P_fixed_prop.axis_b[1];
  half = P_fixed_prop.axis_b[2];
  for (int32_T i{0}; i < 3; i++) {
    expl_temp = (P_evaluation.context.geometry.R_fixed_prop[i] * d +
                 P_evaluation.context.geometry.R_fixed_prop[i + 3] * d1) +
                P_evaluation.context.geometry.R_fixed_prop[i + 6] * half;
    axis[i] = expl_temp;
    absxk = muDoubleScalarAbs(expl_temp);
    if (absxk > scale) {
      t = scale / absxk;
      y = y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      y += t * t;
    }
  }
  y = scale * muDoubleScalarSqrt(y);
  r = _mm_loadu_pd(&axis[0]);
  r = _mm_div_pd(r, _mm_set1_pd(y));
  _mm_storeu_pd(&axis[0], r);
  r = _mm_loadu_pd(&P_evaluation.context.R[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(P_evaluation.context.geometry.r_fixed_prop[0]));
  r1 = _mm_loadu_pd(&P_evaluation.context.R[3]);
  r1 = _mm_mul_pd(r1,
                  _mm_set1_pd(P_evaluation.context.geometry.r_fixed_prop[1]));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&P_evaluation.context.R[6]);
  r1 = _mm_mul_pd(r1,
                  _mm_set1_pd(P_evaluation.context.geometry.r_fixed_prop[2]));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&position_n_tmp[0]);
  r = _mm_add_pd(r1, r);
  _mm_storeu_pd(&b_position_n_tmp[0], r);
  axis[2] /= y;
  b_position_n_tmp[2] =
      position_n_tmp[2] + ((P_evaluation.context.geometry.r_fixed_prop[0] *
                                P_evaluation.context.R[2] +
                            P_evaluation.context.geometry.r_fixed_prop[1] *
                                P_evaluation.context.R[5]) +
                           P_evaluation.context.geometry.r_fixed_prop[2] *
                               P_evaluation.context.R[8]);
  d = axis[0];
  d1 = axis[1];
  half = axis[2];
  r = _mm_loadu_pd(&P_evaluation.context.R[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&P_evaluation.context.R[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&P_evaluation.context.R[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(half));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&b_P_evaluation[0], r);
  b_P_evaluation[2] =
      (P_evaluation.context.R[2] * d + P_evaluation.context.R[5] * d1) +
      P_evaluation.context.R[8] * half;
  rhs_propeller_submergence(
      b_position_n_tmp, b_P_evaluation, P_fixed_prop.diameter, P_surface.enable,
      P_prop_loss.coefficient, P_prop_loss.depth_coefficient,
      P_prop_loss.exponent, P_prop_loss.zero_depth_ratio,
      P_prop_loss.full_depth_ratio, P_prop_loss.torque_exponent,
      P_transition.prop_immersion_enable, P_buoy.waterline_depth, P_wave,
      b_time, half, absxk, loss_beta_T, y, loss_surface_z_n, t);
  //  舱体湿比例只用于舱体阻力；桨力单独使用Minsaas桨轴浸深比。
  //  V12旋转包络投影浸没率；不计算载荷。
  if (b) {
    wet = 1.0;
  } else {
    expl_temp = muDoubleScalarCos(state_data[4]);
    n[0] = -muDoubleScalarSin(state_data[4]);
    n[1] = expl_temp * muDoubleScalarSin(state_data[3]);
    n[2] = expl_temp * muDoubleScalarCos(state_data[3]);
    expl_temp = 0.0;
    for (int32_T i{0}; i < 3; i++) {
      b_P_evaluation[i] = muDoubleScalarAbs(
          (n[0] * P_evaluation.context.geometry.R_fixed_prop[3 * i] +
           n[1] * P_evaluation.context.geometry.R_fixed_prop[3 * i + 1]) +
          n[2] * P_evaluation.context.geometry.R_fixed_prop[3 * i + 2]);
      expl_temp += n[i] * P_evaluation.context.geometry.r_fixed_prop[i];
    }
    b_position_n_tmp[0] = b_P_evaluation[0] * P_fixed_prop.length;
    b_position_n_tmp[1] = b_P_evaluation[1] * P_fixed_prop.housing_diameter;
    b_position_n_tmp[2] = b_P_evaluation[2] * P_fixed_prop.housing_diameter;
    half = 0.5 * coder::c_sumColumnB(b_position_n_tmp);
    wet = muDoubleScalarMin(
        muDoubleScalarMax(
            (((state_data[2] + expl_temp) - loss_surface_z_n) + half) /
                muDoubleScalarMax(2.0 * half, 1.0E-6),
            0.0),
        1.0);
  }
  //  Only housing drag uses the local relative water velocity.
  n[0] = (P_evaluation.context.nu_r[0] +
          (P_evaluation.context.geometry.r_fixed_prop[2] *
               P_evaluation.context.nu[4] -
           P_evaluation.context.geometry.r_fixed_prop[1] *
               P_evaluation.context.nu[5])) +
         P_evaluation.context.geometry.rdot_fixed_prop[0];
  n[1] = (P_evaluation.context.nu_r[1] +
          (P_evaluation.context.geometry.r_fixed_prop[0] *
               P_evaluation.context.nu[5] -
           P_evaluation.context.geometry.r_fixed_prop[2] *
               P_evaluation.context.nu[3])) +
         P_evaluation.context.geometry.rdot_fixed_prop[1];
  n[2] = (P_evaluation.context.nu_r[2] +
          (P_evaluation.context.geometry.r_fixed_prop[1] *
               P_evaluation.context.nu[3] -
           P_evaluation.context.geometry.r_fixed_prop[0] *
               P_evaluation.context.nu[4])) +
         P_evaluation.context.geometry.rdot_fixed_prop[2];
  propeller_wrench(
      state_data[6], axis, P_evaluation.context.geometry.r_fixed_prop,
      muDoubleScalarMin(
          muDoubleScalarMax(command_fixed_prop_rpm, P_fixed_prop.rpm_min),
          P_fixed_prop.rpm_max),
      P_env_rho, P_fixed_prop.diameter, P_fixed_prop.enable,
      P_fixed_prop.direct_thrust_enable, P_fixed_prop.direct_thrust_N,
      P_fixed_prop.counter_rotating_enable,
      P_fixed_prop.residual_torque_fraction, loss_beta_T, y, thrust, aux);
  for (int32_T i{0}; i < 6; i++) {
    drag[i] = 0.0;
  }
  if (P_fixed_prop.drag_enable) {
    loss_surface_z_n = P_fixed_prop.housing_diameter / 2.0;
    //  舱体阻力与推进损失分别计算；包含上/下尾推随机构移动的局部速度。
    n_t = (ptrdiff_t)3;
    incx_t = (ptrdiff_t)1;
    incy_t = (ptrdiff_t)1;
    loss_beta_T = ddot(&n_t, &n[0], &incx_t, &axis[0], &incy_t);
    scale = 3.3121686421112381E-170;
    half = 3.3121686421112381E-170;
    d = loss_beta_T * axis[0];
    axis[0] = d;
    d1 = n[0] - d;
    n[0] = d1;
    absxk = muDoubleScalarAbs(d);
    if (absxk > 3.3121686421112381E-170) {
      y = 1.0;
      scale = absxk;
    } else {
      t = absxk / 3.3121686421112381E-170;
      y = t * t;
    }
    absxk = muDoubleScalarAbs(d1);
    if (absxk > 3.3121686421112381E-170) {
      expl_temp = 1.0;
      half = absxk;
    } else {
      t = absxk / 3.3121686421112381E-170;
      expl_temp = t * t;
    }
    d = loss_beta_T * axis[1];
    axis[1] = d;
    d1 = n[1] - d;
    n[1] = d1;
    absxk = muDoubleScalarAbs(d);
    if (absxk > scale) {
      t = scale / absxk;
      y = y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      y += t * t;
    }
    absxk = muDoubleScalarAbs(d1);
    if (absxk > half) {
      t = half / absxk;
      expl_temp = expl_temp * t * t + 1.0;
      half = absxk;
    } else {
      t = absxk / half;
      expl_temp += t * t;
    }
    d = loss_beta_T * axis[2];
    axis[2] = d;
    d1 = n[2] - d;
    n[2] = d1;
    absxk = muDoubleScalarAbs(d);
    if (absxk > scale) {
      t = scale / absxk;
      y = y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      y += t * t;
    }
    absxk = muDoubleScalarAbs(d1);
    if (absxk > half) {
      t = half / absxk;
      expl_temp = expl_temp * t * t + 1.0;
      half = absxk;
    } else {
      t = absxk / half;
      expl_temp += t * t;
    }
    y = scale * muDoubleScalarSqrt(y);
    loss_surface_z_n =
        P_fixed_prop.CD_axial *
        (3.1415926535897931 * (loss_surface_z_n * loss_surface_z_n) * wet) * y;
    expl_temp = half * muDoubleScalarSqrt(expl_temp);
    loss_beta_T = P_fixed_prop.CD_cross *
                  (P_fixed_prop.length * P_fixed_prop.housing_diameter * wet) *
                  expl_temp;
    expl_temp = -0.5 * P_env_rho;
    r = _mm_loadu_pd(&axis[0]);
    r1 = _mm_loadu_pd(&n[0]);
    r = _mm_mul_pd(_mm_set1_pd(expl_temp),
                   _mm_add_pd(_mm_mul_pd(_mm_set1_pd(loss_surface_z_n), r),
                              _mm_mul_pd(_mm_set1_pd(loss_beta_T), r1)));
    _mm_storeu_pd(&axis[0], r);
    _mm_storeu_pd(&drag[0], r);
    d = expl_temp * (loss_surface_z_n * axis[2] + loss_beta_T * d1);
    drag[2] = d;
    drag[3] = P_evaluation.context.geometry.r_fixed_prop[1] * d -
              axis[1] * P_evaluation.context.geometry.r_fixed_prop[2];
    drag[4] = axis[0] * P_evaluation.context.geometry.r_fixed_prop[2] -
              P_evaluation.context.geometry.r_fixed_prop[0] * d;
    drag[5] = P_evaluation.context.geometry.r_fixed_prop[0] * axis[1] -
              axis[0] * P_evaluation.context.geometry.r_fixed_prop[1];
  }
  r = _mm_loadu_pd(&thrust[0]);
  r1 = _mm_loadu_pd(&drag[0]);
  r2 = _mm_loadu_pd(&tau[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r2, _mm_add_pd(r, r1)));
  r = _mm_loadu_pd(&thrust[2]);
  r1 = _mm_loadu_pd(&drag[2]);
  r2 = _mm_loadu_pd(&tau[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r2, _mm_add_pd(r, r1)));
  r = _mm_loadu_pd(&thrust[4]);
  r1 = _mm_loadu_pd(&drag[4]);
  r2 = _mm_loadu_pd(&tau[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r2, _mm_add_pd(r, r1)));
}

// End of code generation (rhs_force_propellers.cpp)
