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
static void propeller_wrench(const real_T vprop[3], const real_T axis[3],
                             const real_T geom_r_prop[3], real_T cmd_rpm,
                             real_T P_env_rho, real_T P_geom_prop_diameter,
                             const ac_struct_T &P_prop, real_T loss_beta_T,
                             real_T loss_beta_Q, real_T tau[6], real_T aux[6]);

// Function Definitions
static void propeller_wrench(const real_T vprop[3], const real_T axis[3],
                             const real_T geom_r_prop[3], real_T cmd_rpm,
                             real_T P_env_rho, real_T P_geom_prop_diameter,
                             const ac_struct_T &P_prop, real_T loss_beta_T,
                             real_T loss_beta_Q, real_T tau[6], real_T aux[6])
{
  __m128d r;
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  real_T F[3];
  real_T J;
  real_T KT;
  real_T Q0;
  real_T T0;
  real_T d;
  real_T n;
  real_T scale;
  real_T v_axial;
  //  T0/Q0为满浸载荷；先沿用原转速、反转、对转与推力限幅，再统一施加浸深损失。
  //  两台尾推轴线暂均保持艇体纵向；后折叠机构改变作用点及其运动速度。
  n = cmd_rpm / 60.0;
  T0 = 0.0;
  Q0 = 0.0;
  J = 0.0;
  KT = P_prop.KT0;
  if (P_prop.enable && P_prop.direct_thrust_enable) {
    T0 = P_prop.direct_thrust_N;
    J = rtNaN;
    KT = rtNaN;
  } else if (P_prop.enable) {
    d = muDoubleScalarAbs(n);
    if (d > 1.0E-8) {
      int32_T i;
      n_t = (ptrdiff_t)3;
      incx_t = (ptrdiff_t)1;
      incy_t = (ptrdiff_t)1;
      v_axial =
          ddot(&n_t, (real_T *)&vprop[0], &incx_t, (real_T *)&axis[0], &incy_t);
      scale = 3.3121686421112381E-170;
      T0 = muDoubleScalarAbs(vprop[0] - v_axial * axis[0]);
      if (T0 > 3.3121686421112381E-170) {
        J = 1.0;
        scale = T0;
      } else {
        Q0 = T0 / 3.3121686421112381E-170;
        J = Q0 * Q0;
      }
      T0 = muDoubleScalarAbs(vprop[1] - v_axial * axis[1]);
      if (T0 > scale) {
        Q0 = scale / T0;
        J = J * Q0 * Q0 + 1.0;
        scale = T0;
      } else {
        Q0 = T0 / scale;
        J += Q0 * Q0;
      }
      T0 = muDoubleScalarAbs(vprop[2] - v_axial * axis[2]);
      if (T0 > scale) {
        Q0 = scale / T0;
        J = J * Q0 * Q0 + 1.0;
        scale = T0;
      } else {
        Q0 = T0 / scale;
        J += Q0 * Q0;
      }
      J = scale * muDoubleScalarSqrt(J);
      if (n < 0.0) {
        i = -1;
      } else {
        i = 1;
      }
      J = muDoubleScalarMin(
          muDoubleScalarMax((v_axial + static_cast<real_T>(i) *
                                           P_prop.oblique_inflow_factor * J) /
                                (n * P_geom_prop_diameter),
                            -P_prop.J_max),
          P_prop.J_max);
      KT = muDoubleScalarMin(muDoubleScalarMax((P_prop.KT0 + P_prop.KT1 * J) +
                                                   P_prop.KT2 * (J * J),
                                               P_prop.KT_min),
                             P_prop.KT_max);
      T0 = P_prop.thrust_scale * P_env_rho *
           muDoubleScalarPower(P_geom_prop_diameter, 4.0) * KT * n * d;
      Q0 = P_prop.torque_scale * P_env_rho *
           muDoubleScalarPower(P_geom_prop_diameter, 5.0) * P_prop.KQ0 * n * d;
      if (n < 0.0) {
        T0 *= P_prop.reverse_efficiency;
        Q0 *= P_prop.reverse_efficiency;
      }
      T0 = muDoubleScalarMin(muDoubleScalarMax(T0, P_prop.T_min), P_prop.T_max);
      if (muDoubleScalarAbs(T0) < P_prop.deadband) {
        T0 = 0.0;
      }
      if (P_prop.counter_rotating_enable) {
        Q0 *= P_prop.residual_torque_fraction;
      }
    }
  }
  v_axial = loss_beta_T * T0;
  scale = loss_beta_Q * Q0;
  r = _mm_mul_pd(_mm_set1_pd(v_axial), _mm_loadu_pd(&axis[0]));
  _mm_storeu_pd(&F[0], r);
  _mm_storeu_pd(&tau[0], r);
  d = v_axial * axis[2];
  tau[2] = d;
  tau[3] = (geom_r_prop[1] * d - F[1] * geom_r_prop[2]) - scale * axis[0];
  tau[4] = (F[0] * geom_r_prop[2] - geom_r_prop[0] * d) - scale * axis[1];
  tau[5] = (geom_r_prop[0] * F[1] - F[0] * geom_r_prop[1]) - scale * axis[2];
  aux[0] = v_axial;
  aux[1] = scale;
  aux[2] = J;
  aux[3] = KT;
  aux[4] = T0;
  aux[5] = Q0;
}

void rhs_force_propellers(
    const real_T state[14], real_T command_folding_prop_rpm,
    real_T command_fixed_prop_rpm, real_T P_env_rho, real_T P_geom_prop_length,
    real_T P_geom_prop_housing_diameter, real_T P_geom_prop_diameter,
    const ac_struct_T &P_fixed_prop, const pc_struct_T P_surface,
    const ac_struct_T &P_prop, const r_struct_T P_prop_loss,
    const cc_struct_T &P_transition, const db_struct_T P_buoy,
    const eb_struct_T &P_wave, const sc_struct_T &P_evaluation, real_T b_time,
    real_T tau[6])
{
  __m128d r;
  __m128d r1;
  __m128d r2;
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  real_T drag[6];
  real_T thrust[6];
  real_T axis[3];
  real_T b_P_evaluation[3];
  real_T b_state[3];
  real_T n[3];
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
  //  所需参数：P.prop.*、P.fixed_prop.*：enable、axis_b、rpm_min/max
  //  [rpm]、KT0/1/2、KT_min/max、KQ0、J_max。
  //  所需参数：同上：direct_thrust_enable、direct_thrust_N
  //  [N]、T_min/max/deadband [N]、reverse_efficiency。
  //  所需参数：同上：oblique_inflow_factor、thrust_scale、torque_scale、counter_rotating_enable、residual_torque_fraction。
  //  所需参数：P.geom.prop.diameter/length/housing_diameter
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
  r = _mm_loadu_pd(&P_evaluation.context.R[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(P_evaluation.context.geometry.r_prop[0]));
  r1 = _mm_loadu_pd(&P_evaluation.context.R[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(P_evaluation.context.geometry.r_prop[1]));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&P_evaluation.context.R[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(P_evaluation.context.geometry.r_prop[2]));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&state[0]);
  r = _mm_add_pd(r1, r);
  _mm_storeu_pd(&b_state[0], r);
  axis[2] /= y;
  b_state[2] =
      state[2] +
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
      b_state, b_P_evaluation, P_geom_prop_diameter, P_surface.enable,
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
    expl_temp = muDoubleScalarCos(state[4]);
    n[0] = -muDoubleScalarSin(state[4]);
    n[1] = expl_temp * muDoubleScalarSin(state[3]);
    n[2] = expl_temp * muDoubleScalarCos(state[3]);
    expl_temp = 0.0;
    for (int32_T i{0}; i < 3; i++) {
      b_P_evaluation[i] = muDoubleScalarAbs(
          (n[0] * P_evaluation.context.geometry.R_prop[3 * i] +
           n[1] * P_evaluation.context.geometry.R_prop[3 * i + 1]) +
          n[2] * P_evaluation.context.geometry.R_prop[3 * i + 2]);
      expl_temp += n[i] * P_evaluation.context.geometry.r_prop[i];
    }
    b_state[0] = b_P_evaluation[0] * P_geom_prop_length;
    b_state[1] = b_P_evaluation[1] * P_geom_prop_housing_diameter;
    b_state[2] = b_P_evaluation[2] * P_geom_prop_housing_diameter;
    half = 0.5 * coder::d_sumColumnB(b_state);
    wet = muDoubleScalarMin(
        muDoubleScalarMax((((state[2] + expl_temp) - loss_surface_z_n) + half) /
                              muDoubleScalarMax(2.0 * half, 1.0E-6),
                          0.0),
        1.0);
  }
  //  推力、舱体阻力及显示使用同一局部来流，保持原加法与叉乘顺序。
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
  propeller_wrench(n, axis, P_evaluation.context.geometry.r_prop,
                   muDoubleScalarMin(muDoubleScalarMax(command_folding_prop_rpm,
                                                       P_prop.rpm_min),
                                     P_prop.rpm_max),
                   P_env_rho, P_geom_prop_diameter, P_prop, loss_beta_T, y,
                   thrust, drag);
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
  r1 = _mm_loadu_pd(&state[0]);
  r = _mm_add_pd(r1, r);
  _mm_storeu_pd(&b_state[0], r);
  axis[2] /= y;
  b_state[2] = state[2] + ((P_evaluation.context.geometry.r_fixed_prop[0] *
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
      b_state, b_P_evaluation, P_fixed_prop.diameter, P_surface.enable,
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
    expl_temp = muDoubleScalarCos(state[4]);
    n[0] = -muDoubleScalarSin(state[4]);
    n[1] = expl_temp * muDoubleScalarSin(state[3]);
    n[2] = expl_temp * muDoubleScalarCos(state[3]);
    expl_temp = 0.0;
    for (int32_T i{0}; i < 3; i++) {
      b_P_evaluation[i] = muDoubleScalarAbs(
          (n[0] * P_evaluation.context.geometry.R_fixed_prop[3 * i] +
           n[1] * P_evaluation.context.geometry.R_fixed_prop[3 * i + 1]) +
          n[2] * P_evaluation.context.geometry.R_fixed_prop[3 * i + 2]);
      expl_temp += n[i] * P_evaluation.context.geometry.r_fixed_prop[i];
    }
    b_state[0] = b_P_evaluation[0] * P_fixed_prop.length;
    b_state[1] = b_P_evaluation[1] * P_fixed_prop.housing_diameter;
    b_state[2] = b_P_evaluation[2] * P_fixed_prop.housing_diameter;
    half = 0.5 * coder::d_sumColumnB(b_state);
    wet = muDoubleScalarMin(
        muDoubleScalarMax((((state[2] + expl_temp) - loss_surface_z_n) + half) /
                              muDoubleScalarMax(2.0 * half, 1.0E-6),
                          0.0),
        1.0);
  }
  //  推力、舱体阻力及显示使用同一局部来流，保持原加法与叉乘顺序。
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
  propeller_wrench(n, axis, P_evaluation.context.geometry.r_fixed_prop,
                   muDoubleScalarMin(muDoubleScalarMax(command_fixed_prop_rpm,
                                                       P_fixed_prop.rpm_min),
                                     P_fixed_prop.rpm_max),
                   P_env_rho, P_fixed_prop.diameter, P_fixed_prop, loss_beta_T,
                   y, thrust, drag);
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
