//
// rhs_force_rudders.cpp
//
// Code generation for function 'rhs_force_rudders'
//

// Include files
#include "rhs_force_rudders.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "blas.h"
#include "mwmathutil.h"
#include <cstddef>
#include <emmintrin.h>

// Function Declarations
static void rudder_wrench(const real_T v_origin[3], const real_T omega[3],
                          const real_T r_cp[3], real_T delta,
                          boolean_T rud_enable, real_T rud_area,
                          real_T rud_CL_alpha, real_T rud_CD0,
                          real_T rud_CY_max, real_T rud_induced_drag_factor,
                          const real_T rud_axis_b[3],
                          const real_T rud_chord0_b[3], real_T rud_chord,
                          const real_T imm[2], const tc_struct_T &P, real_T H,
                          const real_T rdot_cp[3], real_T tau[6]);

// Function Definitions
static void rudder_wrench(const real_T v_origin[3], const real_T omega[3],
                          const real_T r_cp[3], real_T delta,
                          boolean_T rud_enable, real_T rud_area,
                          real_T rud_CL_alpha, real_T rud_CD0,
                          real_T rud_CY_max, real_T rud_induced_drag_factor,
                          const real_T rud_axis_b[3],
                          const real_T rud_chord0_b[3], real_T rud_chord,
                          const real_T imm[2], const tc_struct_T &P, real_T H,
                          const real_T rdot_cp[3], real_T tau[6])
{
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  real_T axis[3];
  real_T chord[3];
  real_T normal[3];
  real_T v[3];
  int32_T i;
  //  RUDDER_WRENCH 计算垂直尾舵或水面小尾舵的侧向水动力。
  //  先去掉沿舵轴的速度分量，再在舵弦向/法向平面内计算有效攻角。
  //  舵面只使用垂直于转轴的有效来流，避免把沿转轴的速度错误地计入
  //  侧向升力；最终仍按作用点位置生成完整六维广义力。
  for (i = 0; i < 6; i++) {
    tau[i] = 0.0;
  }
  if (rud_enable) {
    boolean_T exitg1;
    boolean_T y;
    y = true;
    i = 0;
    exitg1 = false;
    while ((!exitg1) && (i <= 1)) {
      if (!(imm[i] <= 0.0)) {
        y = false;
        exitg1 = true;
      } else {
        i++;
      }
    }
    if (!y) {
      __m128d r;
      real_T V;
      real_T a;
      real_T absxk;
      real_T n;
      real_T scale;
      real_T t;
      scale = 3.3121686421112381E-170;
      absxk = muDoubleScalarAbs(rud_axis_b[0]);
      if (absxk > 3.3121686421112381E-170) {
        n = 1.0;
        scale = absxk;
      } else {
        t = absxk / 3.3121686421112381E-170;
        n = t * t;
      }
      absxk = muDoubleScalarAbs(rud_axis_b[1]);
      if (absxk > scale) {
        t = scale / absxk;
        n = n * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        n += t * t;
      }
      absxk = muDoubleScalarAbs(rud_axis_b[2]);
      if (absxk > scale) {
        t = scale / absxk;
        n = n * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        n += t * t;
      }
      n = scale * muDoubleScalarSqrt(n);
      if (n < 1.0E-12) {
        axis[0] = 1.0;
        axis[1] = 0.0;
        axis[2] = 0.0;
      } else {
        _mm_storeu_pd(&axis[0],
                      _mm_div_pd(_mm_loadu_pd(&rud_axis_b[0]), _mm_set1_pd(n)));
        axis[2] = rud_axis_b[2] / n;
      }
      n_t = (ptrdiff_t)3;
      incx_t = (ptrdiff_t)1;
      incy_t = (ptrdiff_t)1;
      a = ddot(&n_t, (real_T *)&rud_chord0_b[0], &incx_t, &axis[0], &incy_t);
      scale = 3.3121686421112381E-170;
      absxk = rud_chord0_b[0] - a * axis[0];
      chord[0] = absxk;
      absxk = muDoubleScalarAbs(absxk);
      if (absxk > 3.3121686421112381E-170) {
        n = 1.0;
        scale = absxk;
      } else {
        t = absxk / 3.3121686421112381E-170;
        n = t * t;
      }
      absxk = rud_chord0_b[1] - a * axis[1];
      chord[1] = absxk;
      absxk = muDoubleScalarAbs(absxk);
      if (absxk > scale) {
        t = scale / absxk;
        n = n * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        n += t * t;
      }
      absxk = rud_chord0_b[2] - a * axis[2];
      chord[2] = absxk;
      absxk = muDoubleScalarAbs(absxk);
      if (absxk > scale) {
        t = scale / absxk;
        n = n * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        n += t * t;
      }
      n = scale * muDoubleScalarSqrt(n);
      if (n < 1.0E-12) {
        chord[0] = 1.0;
        chord[1] = 0.0;
        chord[2] = 0.0;
      } else {
        r = _mm_loadu_pd(&chord[0]);
        _mm_storeu_pd(&chord[0], _mm_div_pd(r, _mm_set1_pd(n)));
        chord[2] /= n;
      }
      normal[0] = axis[1] * chord[2] - chord[1] * axis[2];
      normal[1] = chord[0] * axis[2] - axis[0] * chord[2];
      normal[2] = axis[0] * chord[1] - chord[0] * axis[1];
      scale = 3.3121686421112381E-170;
      absxk = muDoubleScalarAbs(normal[0]);
      if (absxk > 3.3121686421112381E-170) {
        n = 1.0;
        scale = absxk;
      } else {
        t = absxk / 3.3121686421112381E-170;
        n = t * t;
      }
      absxk = muDoubleScalarAbs(normal[1]);
      if (absxk > scale) {
        t = scale / absxk;
        n = n * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        n += t * t;
      }
      absxk = muDoubleScalarAbs(normal[2]);
      if (absxk > scale) {
        t = scale / absxk;
        n = n * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        n += t * t;
      }
      n = scale * muDoubleScalarSqrt(n);
      if (n < 1.0E-12) {
        normal[0] = 1.0;
        normal[1] = 0.0;
        normal[2] = 0.0;
      } else {
        r = _mm_loadu_pd(&normal[0]);
        _mm_storeu_pd(&normal[0], _mm_div_pd(r, _mm_set1_pd(n)));
        normal[2] /= n;
      }
      v[0] = (v_origin[0] + (omega[1] * r_cp[2] - r_cp[1] * omega[2])) +
             rdot_cp[0];
      v[1] = (v_origin[1] + (r_cp[0] * omega[2] - omega[0] * r_cp[2])) +
             rdot_cp[1];
      v[2] = (v_origin[2] + (omega[0] * r_cp[1] - r_cp[0] * omega[1])) +
             rdot_cp[2];
      n_t = (ptrdiff_t)3;
      incx_t = (ptrdiff_t)1;
      incy_t = (ptrdiff_t)1;
      a = ddot(&n_t, &v[0], &incx_t, &axis[0], &incy_t);
      scale = 3.3121686421112381E-170;
      absxk = v[0] - a * axis[0];
      v[0] = absxk;
      absxk = muDoubleScalarAbs(absxk);
      if (absxk > 3.3121686421112381E-170) {
        V = 1.0;
        scale = absxk;
      } else {
        t = absxk / 3.3121686421112381E-170;
        V = t * t;
      }
      absxk = v[1] - a * axis[1];
      v[1] = absxk;
      absxk = muDoubleScalarAbs(absxk);
      if (absxk > scale) {
        t = scale / absxk;
        V = V * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        V += t * t;
      }
      absxk = v[2] - a * axis[2];
      v[2] = absxk;
      absxk = muDoubleScalarAbs(absxk);
      if (absxk > scale) {
        t = scale / absxk;
        V = V * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        V += t * t;
      }
      V = scale * muDoubleScalarSqrt(V);
      if (!(V < P.hydro.min_speed)) {
        __m128d r1;
        real_T CY;
        n_t = (ptrdiff_t)3;
        incx_t = (ptrdiff_t)1;
        incy_t = (ptrdiff_t)1;
        absxk = ddot(&n_t, &v[0], &incx_t, &chord[0], &incy_t);
        n_t = (ptrdiff_t)3;
        incx_t = (ptrdiff_t)1;
        incy_t = (ptrdiff_t)1;
        t = ddot(&n_t, &v[0], &incx_t, &normal[0], &incy_t);
        //  Evaluate the folded angle directly from velocity components.
        //  Subtracting atan2(0,negative) gives +/-pi, whose floating sin
        //  creates a fictitious zero-deflection side force in exactly symmetric
        //  reverse chord flow.
        n = muDoubleScalarCos(delta);
        CY = muDoubleScalarSin(delta);
        CY = muDoubleScalarMin(
            muDoubleScalarMax(
                rud_CL_alpha *
                    muDoubleScalarAtan2(CY * absxk - n * t,
                                        muDoubleScalarAbs(n * absxk + CY * t)),
                -rud_CY_max),
            rud_CY_max);
        if (!P.surface.enable) {
          H = rtNaN;
        }
        if (!muDoubleScalarIsNaN(H)) {
          //  NEAR_SURFACE_FACTOR 近自由面修正 KL/KD 的指数型暂定曲线。
          //  mu=H/c；mu 越小越接近自由面，升力保留 min_factor，阻力系数按
          //  同一接口传入的 min_factor 使用倒数形式。最终应替换为
          //  CFD/水池数据。
          absxk = -muDoubleScalarMax(muDoubleScalarMax(H, 0.0) /
                                         muDoubleScalarMax(rud_chord, 1.0E-6),
                                     0.0);
          t = muDoubleScalarMin(
              muDoubleScalarMax(
                  1.0 - (1.0 - P.hydro.glide_KL_min) *
                            muDoubleScalarExp(
                                absxk / muDoubleScalarMax(
                                            P.hydro.glide_KL_depth, 1.0E-6)),
                  P.hydro.glide_KL_min),
              1.0);
          //  NEAR_SURFACE_DRAG_FACTOR 文档 3.2 的近自由面阻力修正 K_D(mu)。
          //  自由面附近阻力通常增加；surface_factor 为 mu=0 时的暂定倍率。
          absxk = (P.hydro.glide_KD_surface - 1.0) *
                      muDoubleScalarExp(
                          absxk /
                          muDoubleScalarMax(P.hydro.glide_KD_depth, 1.0E-6)) +
                  1.0;
        } else {
          t = 1.0;
          absxk = 1.0;
        }
        n = 0.5 * P.env.rho * (V * V) * rud_area;
        a = n * imm[0] * CY * t;
        CY = n * imm[1] * (rud_CD0 + rud_induced_drag_factor * (CY * CY)) *
             absxk;
        r = _mm_loadu_pd(&v[0]);
        _mm_storeu_pd(&v[0], _mm_div_pd(_mm_mul_pd(r, _mm_set1_pd(-1.0)),
                                        _mm_set1_pd(V)));
        v[2] = -v[2] / V;
        chord[0] = -(axis[1] * v[2] - v[1] * axis[2]);
        chord[1] = -(v[0] * axis[2] - axis[0] * v[2]);
        chord[2] = -(axis[0] * v[1] - v[0] * axis[1]);
        scale = 3.3121686421112381E-170;
        absxk = muDoubleScalarAbs(chord[0]);
        if (absxk > 3.3121686421112381E-170) {
          n = 1.0;
          scale = absxk;
        } else {
          t = absxk / 3.3121686421112381E-170;
          n = t * t;
        }
        absxk = muDoubleScalarAbs(chord[1]);
        if (absxk > scale) {
          t = scale / absxk;
          n = n * t * t + 1.0;
          scale = absxk;
        } else {
          t = absxk / scale;
          n += t * t;
        }
        absxk = muDoubleScalarAbs(chord[2]);
        if (absxk > scale) {
          t = scale / absxk;
          n = n * t * t + 1.0;
          scale = absxk;
        } else {
          t = absxk / scale;
          n += t * t;
        }
        n = scale * muDoubleScalarSqrt(n);
        if (n < 1.0E-12) {
          chord[0] = 1.0;
          chord[1] = 0.0;
          chord[2] = 0.0;
        } else {
          r = _mm_loadu_pd(&chord[0]);
          _mm_storeu_pd(&chord[0], _mm_div_pd(r, _mm_set1_pd(n)));
          chord[2] /= n;
        }
        r = _mm_loadu_pd(&v[0]);
        r1 = _mm_loadu_pd(&chord[0]);
        r = _mm_add_pd(_mm_mul_pd(_mm_set1_pd(CY), r),
                       _mm_mul_pd(_mm_set1_pd(a), r1));
        _mm_storeu_pd(&v[0], r);
        _mm_storeu_pd(&tau[0], r);
        absxk = CY * v[2] + a * chord[2];
        tau[2] = absxk;
        tau[3] = r_cp[1] * absxk - v[1] * r_cp[2];
        tau[4] = v[0] * r_cp[2] - r_cp[0] * absxk;
        tau[5] = r_cp[0] * v[1] - v[0] * r_cp[1];
      }
    }
  }
}

void rhs_force_rudders(const real_T state[14], real_T command_fold_front_deg,
                       real_T command_fold_rear_deg, real_T command_rudder_deg,
                       real_T command_glide_rudder_deg, const tc_struct_T &P,
                       real_T tau[6])
{
  __m128d r;
  __m128d r1;
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  s_struct_T ruds[2];
  real_T dR_tmp[9];
  real_T b_dv[6];
  real_T positions[6];
  real_T speeds[6];
  real_T b_n[3];
  real_T chord[3];
  real_T local[3];
  real_T normal[3];
  real_T q[2];
  real_T a;
  real_T d;
  real_T d1;
  real_T d2;
  real_T d3;
  real_T d4;
  real_T delta_idx_1;
  real_T fraction;
  real_T n;
  real_T q_idx_0;
  real_T rate;
  real_T scale;
  real_T t;
  int32_T k;
  boolean_T x[2];
  boolean_T exitg1;
  boolean_T full;
  boolean_T surface;
  //  代表的力：垂直尾舵与滑行小尾舵的侧向升力、阻力及力矩。
  //  包含内容：两个舵面的局部来流升阻力，以及各自作用点相对固定原点O产生的力矩。
  //  调用状态：两舵分别计算；垂直舵按自身湿比例经验折减，小尾舵主动操舵仅在同步完全展开且艇体部分浸水时使用。
  //  策略不允许操舵时小尾舵指令回中；实际仍浸水的实体保留零偏角被动水动力，不做权重互补。
  //  参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
  //  所需参数：P.rudder.*、P.glide_tail.*：enable、area [m^2]、chord/span
  //  [m]、CL_alpha [1/rad]、CD0、CY_max、induced_drag_factor、delta_limit
  //  [rad]、axis_b/chord0_b。 所需参数：P.rudder.position_b
  //  [m]；P.glide_tail.mount_fraction/mount_offset_local；P.geom.rear.*。
  //  所需参数：两舵wet_lift_exponent/wet_drag_exponent
  //  [-，待标定]；P.glide_tail.fold_tolerance_rad/sync_tolerance_rad
  //  [rad]、P.fold.delta_max [rad]。
  //  所需参数：P.hydro.min_speed、glide_KL_min/glide_KD_surface、glide_KL_depth/glide_KD_depth。
  //  所需参数：P.env.rho/current_n；P.surface.enable、P.buoy.waterline_depth；P.transition.fold_rate_f/r、P.fold.*。
  //  输入：state位姿/速度；command.rudder_deg/glide_rudder_deg [deg]、收放角。
  //  输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
  d = muDoubleScalarMin(
      muDoubleScalarMax(0.017453292519943295 * command_rudder_deg,
                        -P.rudder.delta_limit),
      P.rudder.delta_limit);
  delta_idx_1 = muDoubleScalarMin(
      muDoubleScalarMax(0.017453292519943295 * command_glide_rudder_deg,
                        -P.glide_tail.delta_limit),
      P.glide_tail.delta_limit);
  q_idx_0 = 0.017453292519943295 * command_fold_front_deg;
  t = 0.017453292519943295 * command_fold_rear_deg;
  x[0] = (muDoubleScalarAbs(q_idx_0 - P.fold.delta_max) <=
          P.glide_tail.fold_tolerance_rad);
  x[1] = (muDoubleScalarAbs(t - P.fold.delta_max) <=
          P.glide_tail.fold_tolerance_rad);
  full = true;
  k = 0;
  exitg1 = false;
  while ((!exitg1) && (k < 2)) {
    if (!x[k]) {
      full = false;
      exitg1 = true;
    } else {
      k++;
    }
  }
  if ((P.evaluation.environment.immersion > 0.0) &&
      (P.evaluation.environment.immersion < 1.0)) {
    surface = true;
  } else {
    surface = false;
  }
  if ((!full) ||
      (!(muDoubleScalarAbs(q_idx_0 - t) <= P.glide_tail.sync_tolerance_rad)) ||
      (!surface)) {
    delta_idx_1 = 0.0;
  }
  //  Effective exposed fraction of a mechanism sheltered when stowed.
  //  End conditions follow the hardware description; intermediate smoothstep
  //  is an explicit uncalibrated approximation until slot/CAD exposure is
  //  known.
  if (!P.transition.stowed_shield_enable) {
    fraction = 1.0;
  } else {
    q_idx_0 = muDoubleScalarMin(
        muDoubleScalarMax(
            (t - P.fold.delta_min) /
                muDoubleScalarMax(P.fold.delta_max - P.fold.delta_min,
                                  2.2204460492503131E-16),
            0.0),
        1.0);
    fraction = q_idx_0 * q_idx_0 * (3.0 - 2.0 * q_idx_0);
  }
  //  The red flap is attached to the rear rod, not beyond its distal tip.
  local[0] = P.glide_tail.mount_fraction * P.geom.rear.arm.L +
             P.glide_tail.mount_offset_local[0];
  local[1] = P.glide_tail.mount_offset_local[1];
  local[2] = P.glide_tail.mount_offset_local[2];
  q_idx_0 = t + P.geom.rear.arm.zero_angle;
  rate = muDoubleScalarMin(muDoubleScalarMax(P.transition.fold_rate_r,
                                             -P.transition.fold_rate_limit),
                           P.transition.fold_rate_limit);
  if (((t <= P.fold.delta_min) && (rate < 0.0)) ||
      ((t >= P.fold.delta_max) && (rate > 0.0))) {
    rate = 0.0;
  }
  n = muDoubleScalarCos(q_idx_0);
  ruds[1] = P.glide_tail;
  q_idx_0 = -muDoubleScalarSin(q_idx_0) * rate;
  dR_tmp[0] = q_idx_0;
  dR_tmp[3] = 0.0 * rate;
  dR_tmp[6] = n * rate;
  d1 = local[0];
  d2 = P.glide_tail.mount_offset_local[1];
  d3 = P.glide_tail.mount_offset_local[2];
  for (int32_T i{0}; i < 3; i++) {
    d4 = P.evaluation.context.geometry.R_r_arm[i];
    t = d4 * P.glide_tail.axis_b[0];
    a = d4 * P.glide_tail.chord0_b[0];
    scale = d4 * d1;
    d4 = P.evaluation.context.geometry.R_r_arm[i + 3];
    t += d4 * P.glide_tail.axis_b[1];
    a += d4 * P.glide_tail.chord0_b[1];
    scale += d4 * d2;
    d4 = P.evaluation.context.geometry.R_r_arm[i + 6];
    t += d4 * P.glide_tail.axis_b[2];
    a += d4 * P.glide_tail.chord0_b[2];
    scale += d4 * d3;
    ruds[1].chord0_b[i] = a;
    ruds[1].axis_b[i] = t;
    positions[i] = P.evaluation.context.geometry.r_rudder[i];
    positions[i + 3] = P.geom.rear.hinge_b[i] + scale;
    dR_tmp[3 * i + 1] = 0.0 * rate;
  }
  dR_tmp[2] = -n * rate;
  dR_tmp[5] = 0.0 * rate;
  dR_tmp[8] = q_idx_0;
  ruds[0] = P.rudder;
  n = 0.0;
  scale = 3.3121686421112381E-170;
  for (k = 0; k < 3; k++) {
    d1 = 0.0;
    d2 = dR_tmp[k];
    d3 = dR_tmp[k + 3];
    d4 = dR_tmp[k + 6];
    for (int32_T i{0}; i < 3; i++) {
      d1 += ((d2 * static_cast<real_T>(iv2[3 * i]) +
              d3 * static_cast<real_T>(iv2[3 * i + 1])) +
             d4 * static_cast<real_T>(iv2[3 * i + 2])) *
            local[i];
    }
    speeds[k] = 0.0;
    speeds[k + 3] = d1;
    q_idx_0 = muDoubleScalarAbs(P.rudder.axis_b[k]);
    if (q_idx_0 > scale) {
      t = scale / q_idx_0;
      n = n * t * t + 1.0;
      scale = q_idx_0;
    } else {
      t = q_idx_0 / scale;
      n += t * t;
    }
  }
  n = scale * muDoubleScalarSqrt(n);
  if (n < 1.0E-12) {
    local[0] = 1.0;
    local[1] = 0.0;
    local[2] = 0.0;
  } else {
    r = _mm_loadu_pd(&ruds[0].axis_b[0]);
    _mm_storeu_pd(&local[0], _mm_div_pd(r, _mm_set1_pd(n)));
    local[2] = P.rudder.axis_b[2] / n;
  }
  n_t = (ptrdiff_t)3;
  incx_t = (ptrdiff_t)1;
  incy_t = (ptrdiff_t)1;
  a = ddot(&n_t, &ruds[0].chord0_b[0], &incx_t, &local[0], &incy_t);
  scale = 3.3121686421112381E-170;
  d1 = P.rudder.chord0_b[0] - a * local[0];
  chord[0] = d1;
  q_idx_0 = muDoubleScalarAbs(d1);
  if (q_idx_0 > 3.3121686421112381E-170) {
    n = 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / 3.3121686421112381E-170;
    n = t * t;
  }
  d1 = P.rudder.chord0_b[1] - a * local[1];
  chord[1] = d1;
  q_idx_0 = muDoubleScalarAbs(d1);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  d1 = P.rudder.chord0_b[2] - a * local[2];
  chord[2] = d1;
  q_idx_0 = muDoubleScalarAbs(d1);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  n = scale * muDoubleScalarSqrt(n);
  if (n < 1.0E-12) {
    chord[0] = 1.0;
    chord[1] = 0.0;
    chord[2] = 0.0;
  } else {
    r = _mm_loadu_pd(&chord[0]);
    _mm_storeu_pd(&chord[0], _mm_div_pd(r, _mm_set1_pd(n)));
    chord[2] /= n;
  }
  normal[0] = local[1] * chord[2] - chord[1] * local[2];
  normal[1] = chord[0] * local[2] - local[0] * chord[2];
  normal[2] = local[0] * chord[1] - chord[0] * local[1];
  scale = 3.3121686421112381E-170;
  q_idx_0 = muDoubleScalarAbs(normal[0]);
  if (q_idx_0 > 3.3121686421112381E-170) {
    n = 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / 3.3121686421112381E-170;
    n = t * t;
  }
  q_idx_0 = muDoubleScalarAbs(normal[1]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  q_idx_0 = muDoubleScalarAbs(normal[2]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  n = scale * muDoubleScalarSqrt(n);
  if (n < 1.0E-12) {
    normal[0] = 1.0;
    normal[1] = 0.0;
    normal[2] = 0.0;
  } else {
    r = _mm_loadu_pd(&normal[0]);
    _mm_storeu_pd(&normal[0], _mm_div_pd(r, _mm_set1_pd(n)));
    normal[2] /= n;
  }
  a = muDoubleScalarCos(d);
  q_idx_0 = muDoubleScalarSin(d);
  r = _mm_loadu_pd(&chord[0]);
  r1 = _mm_loadu_pd(&normal[0]);
  _mm_storeu_pd(&chord[0], _mm_add_pd(_mm_mul_pd(_mm_set1_pd(a), r),
                                      _mm_mul_pd(_mm_set1_pd(q_idx_0), r1)));
  chord[2] = a * chord[2] + q_idx_0 * normal[2];
  normal[0] = local[1] * chord[2] - chord[1] * local[2];
  normal[1] = chord[0] * local[2] - local[0] * chord[2];
  normal[2] = local[0] * chord[1] - chord[0] * local[1];
  scale = 3.3121686421112381E-170;
  q_idx_0 = muDoubleScalarAbs(normal[0]);
  if (q_idx_0 > 3.3121686421112381E-170) {
    n = 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / 3.3121686421112381E-170;
    n = t * t;
  }
  q_idx_0 = muDoubleScalarAbs(normal[1]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  q_idx_0 = muDoubleScalarAbs(normal[2]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  n = scale * muDoubleScalarSqrt(n);
  if (n < 1.0E-12) {
    normal[0] = 1.0;
    normal[1] = 0.0;
    normal[2] = 0.0;
  } else {
    r = _mm_loadu_pd(&normal[0]);
    _mm_storeu_pd(&normal[0], _mm_div_pd(r, _mm_set1_pd(n)));
    normal[2] /= n;
  }
  //  V12旋转包络投影浸没率；不计算载荷。
  full = !P.surface.enable;
  if (full) {
    q_idx_0 = 1.0;
  } else {
    q_idx_0 = muDoubleScalarCos(state[4]);
    b_n[0] = -muDoubleScalarSin(state[4]);
    b_n[1] = q_idx_0 * muDoubleScalarSin(state[3]);
    b_n[2] = q_idx_0 * muDoubleScalarCos(state[3]);
    dR_tmp[0] = chord[0];
    dR_tmp[3] = normal[0];
    dR_tmp[6] = local[0];
    dR_tmp[1] = chord[1];
    dR_tmp[4] = normal[1];
    dR_tmp[7] = local[1];
    dR_tmp[2] = chord[2];
    dR_tmp[5] = normal[2];
    dR_tmp[8] = local[2];
    n = 0.0;
    for (k = 0; k < 3; k++) {
      local[k] = muDoubleScalarAbs(
          (b_n[0] * dR_tmp[3 * k] + b_n[1] * dR_tmp[3 * k + 1]) +
          b_n[2] * dR_tmp[3 * k + 2]);
      n += b_n[k] * positions[k];
    }
    chord[0] = local[0] * P.rudder.chord;
    chord[1] = local[1] * 0.0;
    chord[2] = local[2] * P.rudder.span;
    q_idx_0 = 0.5 * coder::d_sumColumnB(chord);
    q_idx_0 = muDoubleScalarMin(
        muDoubleScalarMax(
            (((state[2] + n) - P.buoy.waterline_depth) + q_idx_0) /
                muDoubleScalarMax(2.0 * q_idx_0, 1.0E-6),
            0.0),
        1.0);
  }
  q[0] = muDoubleScalarPower(q_idx_0, P.rudder.wet_lift_exponent);
  q[1] = muDoubleScalarPower(q_idx_0, P.rudder.wet_drag_exponent);
  rudder_wrench(&P.evaluation.context.nu_r[0], &P.evaluation.context.nu[3],
                &positions[0], d, P.rudder.enable, P.rudder.area,
                P.rudder.CL_alpha, P.rudder.CD0, P.rudder.CY_max,
                P.rudder.induced_drag_factor, P.rudder.axis_b,
                P.rudder.chord0_b, P.rudder.chord, q, P,
                (state[2] + ((P.evaluation.context.normal[0] * positions[0] +
                              P.evaluation.context.normal[1] * positions[1]) +
                             P.evaluation.context.normal[2] * positions[2])) -
                    P.buoy.waterline_depth,
                &speeds[0], tau);
  scale = 3.3121686421112381E-170;
  q_idx_0 = muDoubleScalarAbs(ruds[1].axis_b[0]);
  if (q_idx_0 > 3.3121686421112381E-170) {
    n = 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / 3.3121686421112381E-170;
    n = t * t;
  }
  q_idx_0 = muDoubleScalarAbs(ruds[1].axis_b[1]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  q_idx_0 = muDoubleScalarAbs(ruds[1].axis_b[2]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  n = scale * muDoubleScalarSqrt(n);
  if (n < 1.0E-12) {
    local[0] = 1.0;
    local[1] = 0.0;
    local[2] = 0.0;
  } else {
    r = _mm_loadu_pd(&ruds[1].axis_b[0]);
    _mm_storeu_pd(&local[0], _mm_div_pd(r, _mm_set1_pd(n)));
    local[2] = ruds[1].axis_b[2] / n;
  }
  n_t = (ptrdiff_t)3;
  incx_t = (ptrdiff_t)1;
  incy_t = (ptrdiff_t)1;
  a = ddot(&n_t, &ruds[1].chord0_b[0], &incx_t, &local[0], &incy_t);
  scale = 3.3121686421112381E-170;
  d = ruds[1].chord0_b[0] - a * local[0];
  chord[0] = d;
  q_idx_0 = muDoubleScalarAbs(d);
  if (q_idx_0 > 3.3121686421112381E-170) {
    n = 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / 3.3121686421112381E-170;
    n = t * t;
  }
  d = ruds[1].chord0_b[1] - a * local[1];
  chord[1] = d;
  q_idx_0 = muDoubleScalarAbs(d);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  d = ruds[1].chord0_b[2] - a * local[2];
  chord[2] = d;
  q_idx_0 = muDoubleScalarAbs(d);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  n = scale * muDoubleScalarSqrt(n);
  if (n < 1.0E-12) {
    chord[0] = 1.0;
    chord[1] = 0.0;
    chord[2] = 0.0;
  } else {
    r = _mm_loadu_pd(&chord[0]);
    _mm_storeu_pd(&chord[0], _mm_div_pd(r, _mm_set1_pd(n)));
    chord[2] /= n;
  }
  normal[0] = local[1] * chord[2] - chord[1] * local[2];
  normal[1] = chord[0] * local[2] - local[0] * chord[2];
  normal[2] = local[0] * chord[1] - chord[0] * local[1];
  scale = 3.3121686421112381E-170;
  q_idx_0 = muDoubleScalarAbs(normal[0]);
  if (q_idx_0 > 3.3121686421112381E-170) {
    n = 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / 3.3121686421112381E-170;
    n = t * t;
  }
  q_idx_0 = muDoubleScalarAbs(normal[1]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  q_idx_0 = muDoubleScalarAbs(normal[2]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  n = scale * muDoubleScalarSqrt(n);
  if (n < 1.0E-12) {
    normal[0] = 1.0;
    normal[1] = 0.0;
    normal[2] = 0.0;
  } else {
    r = _mm_loadu_pd(&normal[0]);
    _mm_storeu_pd(&normal[0], _mm_div_pd(r, _mm_set1_pd(n)));
    normal[2] /= n;
  }
  a = muDoubleScalarCos(delta_idx_1);
  q_idx_0 = muDoubleScalarSin(delta_idx_1);
  r = _mm_loadu_pd(&chord[0]);
  r1 = _mm_loadu_pd(&normal[0]);
  _mm_storeu_pd(&chord[0], _mm_add_pd(_mm_mul_pd(_mm_set1_pd(a), r),
                                      _mm_mul_pd(_mm_set1_pd(q_idx_0), r1)));
  chord[2] = a * chord[2] + q_idx_0 * normal[2];
  normal[0] = local[1] * chord[2] - chord[1] * local[2];
  normal[1] = chord[0] * local[2] - local[0] * chord[2];
  normal[2] = local[0] * chord[1] - chord[0] * local[1];
  scale = 3.3121686421112381E-170;
  q_idx_0 = muDoubleScalarAbs(normal[0]);
  if (q_idx_0 > 3.3121686421112381E-170) {
    n = 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / 3.3121686421112381E-170;
    n = t * t;
  }
  q_idx_0 = muDoubleScalarAbs(normal[1]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  q_idx_0 = muDoubleScalarAbs(normal[2]);
  if (q_idx_0 > scale) {
    t = scale / q_idx_0;
    n = n * t * t + 1.0;
    scale = q_idx_0;
  } else {
    t = q_idx_0 / scale;
    n += t * t;
  }
  n = scale * muDoubleScalarSqrt(n);
  if (n < 1.0E-12) {
    normal[0] = 1.0;
    normal[1] = 0.0;
    normal[2] = 0.0;
  } else {
    r = _mm_loadu_pd(&normal[0]);
    _mm_storeu_pd(&normal[0], _mm_div_pd(r, _mm_set1_pd(n)));
    normal[2] /= n;
  }
  //  V12旋转包络投影浸没率；不计算载荷。
  if (full) {
    q_idx_0 = 1.0;
  } else {
    q_idx_0 = muDoubleScalarCos(state[4]);
    b_n[0] = -muDoubleScalarSin(state[4]);
    b_n[1] = q_idx_0 * muDoubleScalarSin(state[3]);
    b_n[2] = q_idx_0 * muDoubleScalarCos(state[3]);
    dR_tmp[0] = chord[0];
    dR_tmp[3] = normal[0];
    dR_tmp[6] = local[0];
    dR_tmp[1] = chord[1];
    dR_tmp[4] = normal[1];
    dR_tmp[7] = local[1];
    dR_tmp[2] = chord[2];
    dR_tmp[5] = normal[2];
    dR_tmp[8] = local[2];
    n = 0.0;
    for (k = 0; k < 3; k++) {
      local[k] = muDoubleScalarAbs(
          (b_n[0] * dR_tmp[3 * k] + b_n[1] * dR_tmp[3 * k + 1]) +
          b_n[2] * dR_tmp[3 * k + 2]);
      n += b_n[k] * positions[k + 3];
    }
    chord[0] = local[0] * P.glide_tail.chord;
    chord[1] = local[1] * 0.0;
    chord[2] = local[2] * P.glide_tail.span;
    q_idx_0 = 0.5 * coder::d_sumColumnB(chord);
    q_idx_0 = muDoubleScalarMin(
        muDoubleScalarMax(
            (((state[2] + n) - P.buoy.waterline_depth) + q_idx_0) /
                muDoubleScalarMax(2.0 * q_idx_0, 1.0E-6),
            0.0),
        1.0);
  }
  q[0] =
      fraction * muDoubleScalarPower(q_idx_0, P.glide_tail.wet_lift_exponent);
  q[1] =
      fraction * muDoubleScalarPower(q_idx_0, P.glide_tail.wet_drag_exponent);
  rudder_wrench(&P.evaluation.context.nu_r[0], &P.evaluation.context.nu[3],
                &positions[3], delta_idx_1, P.glide_tail.enable,
                P.glide_tail.area, P.glide_tail.CL_alpha, P.glide_tail.CD0,
                P.glide_tail.CY_max, P.glide_tail.induced_drag_factor,
                ruds[1].axis_b, ruds[1].chord0_b, P.glide_tail.chord, q, P,
                (state[2] + ((P.evaluation.context.normal[0] * positions[3] +
                              P.evaluation.context.normal[1] * positions[4]) +
                             P.evaluation.context.normal[2] * positions[5])) -
                    P.buoy.waterline_depth,
                &speeds[3], b_dv);
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&b_dv[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&b_dv[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&b_dv[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
}

// End of code generation (rhs_force_rudders.cpp)
