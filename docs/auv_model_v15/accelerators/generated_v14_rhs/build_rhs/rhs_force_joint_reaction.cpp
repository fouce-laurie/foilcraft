//
// rhs_force_joint_reaction.cpp
//
// Code generation for function 'rhs_force_joint_reaction'
//

// Include files
#include "rhs_force_joint_reaction.h"
#include "auv_geometry_compiled.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rhs_rigid_body_matrix.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void rhs_force_joint_reaction(
    const real_T nu[6], real_T cmd_fold_f, real_T cmd_fold_r,
    real_T cmd_fold_rate_f, real_T cmd_fold_rate_r, real_T P_geom_hull_L,
    real_T P_geom_hull_W, real_T P_geom_hull_H,
    const real_T P_geom_hull_center_b[3],
    const real_T c_P_geom_main_wing_installation[4],
    boolean_T P_geom_lateral_symmetry_enable,
    const real_T P_geom_front_hinge_b[3],
    const real_T P_geom_front_secondary_hinge_b[3],
    const f_struct_T P_geom_front_arm, const g_struct_T &P_geom_front_wing,
    const h_struct_T &P_geom_rear, const i_struct_T &P_geom_prop,
    const j_struct_T P_geom_midwing, const vc_struct_T &P_mass,
    const n_struct_T &P_midwing, const gc_struct_T &P_fixed_prop,
    const q_struct_T &P_piston, const u_struct_T &P_rudder,
    const w_struct_T P_fold, const ic_struct_T &P_transition, real_T tau[6],
    real_T Mdot[36], real_T h[6])
{
  bd_struct_T expl_temp;
  real_T b_I[54];
  real_T b_Mdot[36];
  real_T b_d[18];
  real_T r[18];
  real_T b_g[9];
  real_T d_g[9];
  real_T b_h[6];
  real_T c_h[6];
  real_T d_h[6];
  real_T m_tmp[6];
  real_T c_r[3];
  real_T p[3];
  real_T a[2];
  real_T c_side_wing_rotation_deg[2];
  real_T q[2];
  real_T qp[2];
  real_T v[2];
  real_T vp[2];
  real_T absxk;
  real_T d;
  real_T scale;
  real_T t;
  real_T y;
  int32_T i;
  boolean_T guard1;
  //  代表的力：机构收放运动产生的惯性反作用等效力与力矩。
  //  包含内容：刚体质量矩阵变化、机构相对动量变化及其输运所对应的等效广义力。
  //  调用状态：由基本矩阵装配调用一次，属于惯性耦合项；不作为驱动电机输出力矩，也不重复登记为外载荷。
  //  所需参数：P.mass.* 质量/重心/惯量、P.geom.*
  //  几何、P.midwing.*、P.fixed_prop.*、P.piston.*。
  //  所需参数：P.transition.fold_accel_f/r [rad/s^2]、fold_rate_f/r
  //  [rad/s]；P.fold.delta_min/max [rad]。 所需参数：输入nu
  //  [m/s;rad/s]、cmd收放角[rad]/速率、incidence四翼角[rad]；由基本矩阵调用一次。
  //  Spatial momentum at O: p=MRB(q)*nu+h(q,qdot).
  //  Its inertial derivative in body coordinates is p_dot+ad_nu^*p.
  //  The fixed-configuration CRB already supplies ad_nu^*(MRB*nu).
  for (i = 0; i < 6; i++) {
    tau[i] = 0.0;
  }
  std::memset(&Mdot[0], 0, 36U * sizeof(real_T));
  for (i = 0; i < 6; i++) {
    h[i] = 0.0;
  }
  q[0] = cmd_fold_f;
  q[1] = cmd_fold_r;
  v[0] = cmd_fold_rate_f;
  v[1] = cmd_fold_rate_r;
  a[0] = P_transition.fold_accel_f;
  a[1] = P_transition.fold_accel_r;
  y = 0.0;
  scale = 3.3121686421112381E-170;
  for (int32_T k{0}; k < 2; k++) {
    d = q[k];
    if (((d <= P_fold.delta_min) && (a[k] < 0.0)) ||
        ((d >= P_fold.delta_max) && (a[k] > 0.0))) {
      a[k] = 0.0;
    }
    absxk = muDoubleScalarAbs(v[k]);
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
  guard1 = false;
  if (y == 0.0) {
    scale = 3.3121686421112381E-170;
    absxk = muDoubleScalarAbs(a[0]);
    if (absxk > 3.3121686421112381E-170) {
      y = 1.0;
      scale = absxk;
    } else {
      t = absxk / 3.3121686421112381E-170;
      y = t * t;
    }
    absxk = muDoubleScalarAbs(a[1]);
    if (absxk > scale) {
      t = scale / absxk;
      y = y * t * t + 1.0;
      scale = absxk;
    } else {
      t = absxk / scale;
      y += t * t;
    }
    y = scale * muDoubleScalarSqrt(y);
    if (!(y == 0.0)) {
      guard1 = true;
    }
  } else {
    guard1 = true;
  }
  if (guard1) {
    __m128d b_r;
    __m128d r1;
    __m128d r2;
    ic_struct_T b_P_transition;
    xc_struct_T g;
    xc_struct_T gm;
    real_T axes[18];
    real_T c_g[9];
    real_T d1;
    real_T d2;
    real_T d3;
    real_T d4;
    int32_T b_i;
    int32_T i1;
    b_P_transition = P_transition;
    c_side_wing_rotation_deg[0] = 0.0;
    c_side_wing_rotation_deg[1] = 0.0;
    b_P_transition.fold_rate_f = cmd_fold_rate_f;
    b_P_transition.fold_rate_r = cmd_fold_rate_r;
    auv_geometry_compiled(
        57.295779513082323 * cmd_fold_f, 57.295779513082323 * cmd_fold_r,
        c_side_wing_rotation_deg, c_P_geom_main_wing_installation,
        P_geom_front_hinge_b, P_geom_front_secondary_hinge_b,
        P_geom_front_arm.L, P_geom_front_arm.zero_angle,
        P_geom_front_wing.half_span, P_geom_front_wing.offset_tip_b,
        P_geom_front_wing.offset_tip_local, P_geom_front_wing.chord_follows_arm,
        P_geom_rear.hinge_b, P_geom_rear.secondary_hinge_b, P_geom_rear.arm.L,
        P_geom_rear.arm.zero_angle, P_geom_rear.wing,
        P_geom_prop.offset_rear_tip_b, P_geom_prop.offset_rear_tip_local,
        P_midwing.mount_angle, P_midwing.position_port_b,
        P_midwing.position_starboard_b, P_midwing.root_port_b,
        P_midwing.fixed_incidence_port, P_midwing.root_starboard_b,
        P_midwing.fixed_incidence_starboard, P_midwing.rotation,
        P_fixed_prop.offset_from_folding_b, P_rudder, b_P_transition, g);
    b_r = _mm_loadu_pd(&g.r_fa[0]);
    _mm_storeu_pd(&r[0], b_r);
    b_r = _mm_loadu_pd(&g.r_fw[0]);
    _mm_storeu_pd(&r[3], b_r);
    b_r = _mm_loadu_pd(&g.r_ra[0]);
    _mm_storeu_pd(&r[6], b_r);
    b_r = _mm_loadu_pd(&g.r_rw[0]);
    _mm_storeu_pd(&r[9], b_r);
    b_r = _mm_loadu_pd(&g.r_prop[0]);
    _mm_storeu_pd(&r[12], b_r);
    b_r = _mm_loadu_pd(&g.r_fixed_prop[0]);
    _mm_storeu_pd(&r[15], b_r);
    b_r = _mm_loadu_pd(&g.rdot_fa[0]);
    _mm_storeu_pd(&b_d[0], b_r);
    b_r = _mm_loadu_pd(&g.rdot_fwl[0]);
    r1 = _mm_loadu_pd(&g.rdot_fwr[0]);
    r2 = _mm_set1_pd(0.5);
    _mm_storeu_pd(&b_d[3], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_r = _mm_loadu_pd(&g.rdot_ra[0]);
    _mm_storeu_pd(&b_d[6], b_r);
    b_r = _mm_loadu_pd(&g.rdot_rwl[0]);
    r1 = _mm_loadu_pd(&g.rdot_rwr[0]);
    _mm_storeu_pd(&b_d[9], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_r = _mm_loadu_pd(&g.rdot_prop[0]);
    _mm_storeu_pd(&b_d[12], b_r);
    b_r = _mm_loadu_pd(&g.rdot_fixed_prop[0]);
    _mm_storeu_pd(&b_d[15], b_r);
    r[2] = g.r_fa[2];
    r[5] = g.r_fw[2];
    r[8] = g.r_ra[2];
    r[11] = g.r_rw[2];
    r[14] = g.r_prop[2];
    r[17] = g.r_fixed_prop[2];
    b_d[2] = g.rdot_fa[2];
    b_d[5] = 0.5 * (g.rdot_fwl[2] + g.rdot_fwr[2]);
    b_d[8] = g.rdot_ra[2];
    b_d[11] = 0.5 * (g.rdot_rwl[2] + g.rdot_rwr[2]);
    b_d[14] = g.rdot_prop[2];
    b_d[17] = g.rdot_fixed_prop[2];
    m_tmp[0] = P_mass.front_arm;
    m_tmp[1] = P_mass.front_wing;
    m_tmp[2] = P_mass.rear_arm;
    m_tmp[3] = P_mass.rear_wing;
    m_tmp[4] = P_mass.prop;
    m_tmp[5] = P_fixed_prop.mass_kg;
    axes[1] = -cmd_fold_rate_f;
    axes[4] = -cmd_fold_rate_f *
              static_cast<real_T>(P_geom_front_wing.chord_follows_arm);
    axes[7] = cmd_fold_rate_r;
    axes[10] = cmd_fold_rate_r *
               static_cast<real_T>(P_geom_rear.wing.chord_follows_arm);
    axes[13] = 0.0;
    axes[16] = 0.0;
    for (b_i = 0; b_i < 6; b_i++) {
      axes[3 * b_i] = 0.0;
      axes[3 * b_i + 2] = 0.0;
    }
    std::memset(&b_I[0], 0, 54U * sizeof(real_T));
    for (b_i = 0; b_i < 3; b_i++) {
      d = g.R_f_arm[b_i];
      absxk = g.R_f_arm[b_i + 3];
      t = g.R_f_arm[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_mass.inertia_front_arm[3 * i1] +
                             absxk * P_mass.inertia_front_arm[3 * i1 + 1]) +
                            t * P_mass.inertia_front_arm[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[b_i + 3 * i1] = (d * g.R_f_arm[i1] + absxk * g.R_f_arm[i1 + 3]) +
                            t * g.R_f_arm[i1 + 6];
      }
      d = g.R_wfl[b_i];
      absxk = g.R_wfr[b_i];
      t = g.R_wfl[b_i + 3];
      y = g.R_wfr[b_i + 3];
      scale = g.R_wfl[b_i + 6];
      d1 = g.R_wfr[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d2 = P_mass.inertia_front_wing[3 * i1];
        d3 = d * d2;
        d4 = absxk * d2;
        d2 = P_mass.inertia_front_wing[3 * i1 + 1];
        d3 += t * d2;
        d4 += y * d2;
        d2 = P_mass.inertia_front_wing[3 * i1 + 2];
        d3 += scale * d2;
        d4 += d1 * d2;
        i = b_i + 3 * i1;
        c_g[i] = d4;
        b_g[i] = d3;
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d_g[b_i + 3 * i1] =
            (d * g.R_wfl[i1] + absxk * g.R_wfl[i1 + 3]) + t * g.R_wfl[i1 + 6];
      }
      d = c_g[b_i];
      absxk = c_g[b_i + 3];
      t = c_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] =
            (d * g.R_wfr[i1] + absxk * g.R_wfr[i1 + 3]) + t * g.R_wfr[i1 + 6];
      }
    }
    b_r = _mm_loadu_pd(&d_g[0]);
    r1 = _mm_loadu_pd(&b_g[0]);
    _mm_storeu_pd(&b_I[9], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[11] = 0.5 * (d_g[2] + b_g[2]);
    b_r = _mm_loadu_pd(&d_g[3]);
    r1 = _mm_loadu_pd(&b_g[3]);
    _mm_storeu_pd(&b_I[12], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[14] = 0.5 * (d_g[5] + b_g[5]);
    b_r = _mm_loadu_pd(&d_g[6]);
    r1 = _mm_loadu_pd(&b_g[6]);
    _mm_storeu_pd(&b_I[15], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[17] = 0.5 * (d_g[8] + b_g[8]);
    for (b_i = 0; b_i < 3; b_i++) {
      d = g.R_r_arm[b_i];
      absxk = g.R_r_arm[b_i + 3];
      t = g.R_r_arm[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_mass.inertia_rear_arm[3 * i1] +
                             absxk * P_mass.inertia_rear_arm[3 * i1 + 1]) +
                            t * P_mass.inertia_rear_arm[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[(b_i + 3 * i1) + 18] =
            (d * g.R_r_arm[i1] + absxk * g.R_r_arm[i1 + 3]) +
            t * g.R_r_arm[i1 + 6];
      }
      d = g.R_wrl[b_i];
      absxk = g.R_wrr[b_i];
      t = g.R_wrl[b_i + 3];
      y = g.R_wrr[b_i + 3];
      scale = g.R_wrl[b_i + 6];
      d1 = g.R_wrr[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d2 = P_mass.inertia_rear_wing[3 * i1];
        d3 = d * d2;
        d4 = absxk * d2;
        d2 = P_mass.inertia_rear_wing[3 * i1 + 1];
        d3 += t * d2;
        d4 += y * d2;
        d2 = P_mass.inertia_rear_wing[3 * i1 + 2];
        d3 += scale * d2;
        d4 += d1 * d2;
        i = b_i + 3 * i1;
        c_g[i] = d4;
        b_g[i] = d3;
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d_g[b_i + 3 * i1] =
            (d * g.R_wrl[i1] + absxk * g.R_wrl[i1 + 3]) + t * g.R_wrl[i1 + 6];
      }
      d = c_g[b_i];
      absxk = c_g[b_i + 3];
      t = c_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] =
            (d * g.R_wrr[i1] + absxk * g.R_wrr[i1 + 3]) + t * g.R_wrr[i1 + 6];
      }
    }
    b_r = _mm_loadu_pd(&d_g[0]);
    r1 = _mm_loadu_pd(&b_g[0]);
    _mm_storeu_pd(&b_I[27], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[36], _mm_loadu_pd(&P_mass.inertia_prop[0]));
    b_I[29] = 0.5 * (d_g[2] + b_g[2]);
    b_I[38] = P_mass.inertia_prop[2];
    b_r = _mm_loadu_pd(&d_g[3]);
    r1 = _mm_loadu_pd(&b_g[3]);
    _mm_storeu_pd(&b_I[30], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[39], _mm_loadu_pd(&P_mass.inertia_prop[3]));
    b_I[32] = 0.5 * (d_g[5] + b_g[5]);
    b_I[41] = P_mass.inertia_prop[5];
    b_r = _mm_loadu_pd(&d_g[6]);
    r1 = _mm_loadu_pd(&b_g[6]);
    _mm_storeu_pd(&b_I[33], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[42], _mm_loadu_pd(&P_mass.inertia_prop[6]));
    b_I[35] = 0.5 * (d_g[8] + b_g[8]);
    b_I[44] = P_mass.inertia_prop[8];
    for (b_i = 0; b_i < 3; b_i++) {
      d = g.R_fixed_prop[b_i];
      absxk = g.R_fixed_prop[b_i + 3];
      t = g.R_fixed_prop[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_fixed_prop.inertia_b[3 * i1] +
                             absxk * P_fixed_prop.inertia_b[3 * i1 + 1]) +
                            t * P_fixed_prop.inertia_b[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[(b_i + 3 * i1) + 45] =
            (d * g.R_fixed_prop[i1] + absxk * g.R_fixed_prop[i1 + 3]) +
            t * g.R_fixed_prop[i1 + 6];
      }
    }
    for (i = 0; i < 6; i++) {
      h[i] = 0.0;
    }
    for (int32_T k{0}; k < 6; k++) {
      b_r = _mm_loadu_pd(&b_d[3 * k]);
      d = m_tmp[k];
      _mm_storeu_pd(&p[0], _mm_mul_pd(_mm_set1_pd(d), b_r));
      i = 3 * k + 2;
      p[2] = d * b_d[i];
      b_i = 3 * k + 1;
      d = r[b_i];
      absxk = r[i];
      c_r[0] = d * p[2] - p[1] * absxk;
      t = r[3 * k];
      c_r[1] = p[0] * absxk - t * p[2];
      c_r[2] = t * p[1] - p[0] * d;
      d = axes[3 * k];
      absxk = axes[b_i];
      t = axes[i];
      i1 = 9 * k;
      b_r = _mm_loadu_pd(&h[0]);
      r1 = _mm_loadu_pd(&p[0]);
      b_r = _mm_add_pd(b_r, r1);
      _mm_storeu_pd(&b_h[0], b_r);
      b_r = _mm_loadu_pd(&b_I[i1]);
      b_r = _mm_mul_pd(b_r, _mm_set1_pd(d));
      r1 = _mm_loadu_pd(&b_I[i1 + 3]);
      r1 = _mm_mul_pd(r1, _mm_set1_pd(absxk));
      b_r = _mm_add_pd(b_r, r1);
      r1 = _mm_loadu_pd(&b_I[i1 + 6]);
      r1 = _mm_mul_pd(r1, _mm_set1_pd(t));
      b_r = _mm_add_pd(b_r, r1);
      r1 = _mm_loadu_pd(&c_r[0]);
      b_r = _mm_add_pd(r1, b_r);
      r1 = _mm_loadu_pd(&h[3]);
      b_r = _mm_add_pd(r1, b_r);
      _mm_storeu_pd(&b_h[3], b_r);
      i1 = 2 + 9 * k;
      b_h[2] = h[2] + p[2];
      b_h[5] = h[5] + (c_r[2] +
                       ((b_I[i1] * d + b_I[i1 + 3] * absxk) + b_I[i1 + 6] * t));
      for (b_i = 0; b_i < 6; b_i++) {
        h[b_i] = b_h[b_i];
      }
    }
    __m128d r3;
    __m128d r4;
    __m128d r5;
    __m128d r6;
    b_P_transition = P_transition;
    b_r = _mm_loadu_pd(&v[0]);
    r3 = _mm_set1_pd(1.0E-5);
    r1 = _mm_mul_pd(r3, b_r);
    r4 = _mm_loadu_pd(&a[0]);
    r5 = _mm_mul_pd(_mm_set1_pd(5.0000000000000008E-11), r4);
    r6 = _mm_loadu_pd(&q[0]);
    _mm_storeu_pd(&qp[0], _mm_add_pd(_mm_add_pd(r6, r1), r5));
    _mm_storeu_pd(&q[0], _mm_add_pd(_mm_sub_pd(r6, r1), r5));
    r1 = _mm_mul_pd(r3, r4);
    _mm_storeu_pd(&a[0], r1);
    _mm_storeu_pd(&vp[0], _mm_add_pd(b_r, r1));
    _mm_storeu_pd(&v[0], _mm_sub_pd(b_r, r1));
    _mm_storeu_pd(&c_side_wing_rotation_deg[0], _mm_set1_pd(0.0));
    b_P_transition.fold_rate_f = vp[0];
    b_P_transition.fold_rate_r = vp[1];
    auv_geometry_compiled(
        57.295779513082323 * qp[0], 57.295779513082323 * qp[1],
        c_side_wing_rotation_deg, c_P_geom_main_wing_installation,
        P_geom_front_hinge_b, P_geom_front_secondary_hinge_b,
        P_geom_front_arm.L, P_geom_front_arm.zero_angle,
        P_geom_front_wing.half_span, P_geom_front_wing.offset_tip_b,
        P_geom_front_wing.offset_tip_local, P_geom_front_wing.chord_follows_arm,
        P_geom_rear.hinge_b, P_geom_rear.secondary_hinge_b, P_geom_rear.arm.L,
        P_geom_rear.arm.zero_angle, P_geom_rear.wing,
        P_geom_prop.offset_rear_tip_b, P_geom_prop.offset_rear_tip_local,
        P_midwing.mount_angle, P_midwing.position_port_b,
        P_midwing.position_starboard_b, P_midwing.root_port_b,
        P_midwing.fixed_incidence_port, P_midwing.root_starboard_b,
        P_midwing.fixed_incidence_starboard, P_midwing.rotation,
        P_fixed_prop.offset_from_folding_b, P_rudder, b_P_transition, g);
    b_P_transition = P_transition;
    c_side_wing_rotation_deg[0] = 0.0;
    c_side_wing_rotation_deg[1] = 0.0;
    b_P_transition.fold_rate_f = v[0];
    b_P_transition.fold_rate_r = v[1];
    auv_geometry_compiled(
        57.295779513082323 * q[0], 57.295779513082323 * q[1],
        c_side_wing_rotation_deg, c_P_geom_main_wing_installation,
        P_geom_front_hinge_b, P_geom_front_secondary_hinge_b,
        P_geom_front_arm.L, P_geom_front_arm.zero_angle,
        P_geom_front_wing.half_span, P_geom_front_wing.offset_tip_b,
        P_geom_front_wing.offset_tip_local, P_geom_front_wing.chord_follows_arm,
        P_geom_rear.hinge_b, P_geom_rear.secondary_hinge_b, P_geom_rear.arm.L,
        P_geom_rear.arm.zero_angle, P_geom_rear.wing,
        P_geom_prop.offset_rear_tip_b, P_geom_prop.offset_rear_tip_local,
        P_midwing.mount_angle, P_midwing.position_port_b,
        P_midwing.position_starboard_b, P_midwing.root_port_b,
        P_midwing.fixed_incidence_port, P_midwing.root_starboard_b,
        P_midwing.fixed_incidence_starboard, P_midwing.rotation,
        P_fixed_prop.offset_from_folding_b, P_rudder, b_P_transition, gm);
    expl_temp.transition = P_transition;
    expl_temp.fold = P_fold;
    expl_temp.rudder = P_rudder;
    expl_temp.piston = P_piston;
    expl_temp.fixed_prop = P_fixed_prop;
    expl_temp.midwing = P_midwing;
    expl_temp.mass = P_mass;
    expl_temp.geom.hull.L = P_geom_hull_L;
    expl_temp.geom.hull.W = P_geom_hull_W;
    expl_temp.geom.hull.H = P_geom_hull_H;
    expl_temp.geom.hull.center_b[0] = P_geom_hull_center_b[0];
    expl_temp.geom.hull.center_b[1] = P_geom_hull_center_b[1];
    expl_temp.geom.hull.center_b[2] = P_geom_hull_center_b[2];
    expl_temp.geom.main_wing_installation_deg[0] =
        c_P_geom_main_wing_installation[0];
    expl_temp.geom.main_wing_installation_deg[1] =
        c_P_geom_main_wing_installation[1];
    expl_temp.geom.main_wing_installation_deg[2] =
        c_P_geom_main_wing_installation[2];
    expl_temp.geom.main_wing_installation_deg[3] =
        c_P_geom_main_wing_installation[3];
    expl_temp.geom.lateral_symmetry_enable = P_geom_lateral_symmetry_enable;
    expl_temp.geom.front.arm = P_geom_front_arm;
    expl_temp.geom.front.wing = P_geom_front_wing;
    expl_temp.geom.rear = P_geom_rear;
    expl_temp.geom.prop = P_geom_prop;
    expl_temp.geom.midwing = P_geom_midwing;
    expl_temp.geom.front.hinge_b[0] = P_geom_front_hinge_b[0];
    expl_temp.geom.front.secondary_hinge_b[0] =
        P_geom_front_secondary_hinge_b[0];
    expl_temp.geom.front.hinge_b[1] = P_geom_front_hinge_b[1];
    expl_temp.geom.front.secondary_hinge_b[1] =
        P_geom_front_secondary_hinge_b[1];
    expl_temp.geom.front.hinge_b[2] = P_geom_front_hinge_b[2];
    expl_temp.geom.front.secondary_hinge_b[2] =
        P_geom_front_secondary_hinge_b[2];
    rhs_rigid_body_matrix(g, expl_temp, Mdot);
    rhs_rigid_body_matrix(gm, expl_temp, b_Mdot);
    for (b_i = 0; b_i <= 34; b_i += 2) {
      b_r = _mm_loadu_pd(&Mdot[b_i]);
      r1 = _mm_loadu_pd(&b_Mdot[b_i]);
      _mm_storeu_pd(&Mdot[b_i],
                    _mm_div_pd(_mm_sub_pd(b_r, r1), _mm_set1_pd(2.0E-5)));
    }
    b_r = _mm_loadu_pd(&g.r_fa[0]);
    _mm_storeu_pd(&r[0], b_r);
    b_r = _mm_loadu_pd(&g.r_fw[0]);
    _mm_storeu_pd(&r[3], b_r);
    b_r = _mm_loadu_pd(&g.r_ra[0]);
    _mm_storeu_pd(&r[6], b_r);
    b_r = _mm_loadu_pd(&g.r_rw[0]);
    _mm_storeu_pd(&r[9], b_r);
    b_r = _mm_loadu_pd(&g.r_prop[0]);
    _mm_storeu_pd(&r[12], b_r);
    b_r = _mm_loadu_pd(&g.r_fixed_prop[0]);
    _mm_storeu_pd(&r[15], b_r);
    b_r = _mm_loadu_pd(&g.rdot_fa[0]);
    _mm_storeu_pd(&b_d[0], b_r);
    b_r = _mm_loadu_pd(&g.rdot_fwl[0]);
    r1 = _mm_loadu_pd(&g.rdot_fwr[0]);
    _mm_storeu_pd(&b_d[3], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_r = _mm_loadu_pd(&g.rdot_ra[0]);
    _mm_storeu_pd(&b_d[6], b_r);
    b_r = _mm_loadu_pd(&g.rdot_rwl[0]);
    r1 = _mm_loadu_pd(&g.rdot_rwr[0]);
    _mm_storeu_pd(&b_d[9], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_r = _mm_loadu_pd(&g.rdot_prop[0]);
    _mm_storeu_pd(&b_d[12], b_r);
    b_r = _mm_loadu_pd(&g.rdot_fixed_prop[0]);
    _mm_storeu_pd(&b_d[15], b_r);
    r[2] = g.r_fa[2];
    r[5] = g.r_fw[2];
    r[8] = g.r_ra[2];
    r[11] = g.r_rw[2];
    r[14] = g.r_prop[2];
    r[17] = g.r_fixed_prop[2];
    b_d[2] = g.rdot_fa[2];
    b_d[5] = 0.5 * (g.rdot_fwl[2] + g.rdot_fwr[2]);
    b_d[8] = g.rdot_ra[2];
    b_d[11] = 0.5 * (g.rdot_rwl[2] + g.rdot_rwr[2]);
    b_d[14] = g.rdot_prop[2];
    b_d[17] = g.rdot_fixed_prop[2];
    axes[1] = -vp[0];
    axes[4] = -vp[0] * static_cast<real_T>(P_geom_front_wing.chord_follows_arm);
    axes[7] = vp[1];
    axes[10] = vp[1] * static_cast<real_T>(P_geom_rear.wing.chord_follows_arm);
    axes[13] = 0.0;
    axes[16] = 0.0;
    for (b_i = 0; b_i < 6; b_i++) {
      axes[3 * b_i] = 0.0;
      axes[3 * b_i + 2] = 0.0;
    }
    std::memset(&b_I[0], 0, 54U * sizeof(real_T));
    for (b_i = 0; b_i < 3; b_i++) {
      d = g.R_f_arm[b_i];
      absxk = g.R_f_arm[b_i + 3];
      t = g.R_f_arm[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_mass.inertia_front_arm[3 * i1] +
                             absxk * P_mass.inertia_front_arm[3 * i1 + 1]) +
                            t * P_mass.inertia_front_arm[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[b_i + 3 * i1] = (d * g.R_f_arm[i1] + absxk * g.R_f_arm[i1 + 3]) +
                            t * g.R_f_arm[i1 + 6];
      }
      d = g.R_wfl[b_i];
      absxk = g.R_wfr[b_i];
      t = g.R_wfl[b_i + 3];
      y = g.R_wfr[b_i + 3];
      scale = g.R_wfl[b_i + 6];
      d1 = g.R_wfr[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d2 = P_mass.inertia_front_wing[3 * i1];
        d3 = d * d2;
        d4 = absxk * d2;
        d2 = P_mass.inertia_front_wing[3 * i1 + 1];
        d3 += t * d2;
        d4 += y * d2;
        d2 = P_mass.inertia_front_wing[3 * i1 + 2];
        d3 += scale * d2;
        d4 += d1 * d2;
        i = b_i + 3 * i1;
        c_g[i] = d4;
        b_g[i] = d3;
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d_g[b_i + 3 * i1] =
            (d * g.R_wfl[i1] + absxk * g.R_wfl[i1 + 3]) + t * g.R_wfl[i1 + 6];
      }
      d = c_g[b_i];
      absxk = c_g[b_i + 3];
      t = c_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] =
            (d * g.R_wfr[i1] + absxk * g.R_wfr[i1 + 3]) + t * g.R_wfr[i1 + 6];
      }
    }
    b_r = _mm_loadu_pd(&d_g[0]);
    r1 = _mm_loadu_pd(&b_g[0]);
    _mm_storeu_pd(&b_I[9], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[11] = 0.5 * (d_g[2] + b_g[2]);
    b_r = _mm_loadu_pd(&d_g[3]);
    r1 = _mm_loadu_pd(&b_g[3]);
    _mm_storeu_pd(&b_I[12], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[14] = 0.5 * (d_g[5] + b_g[5]);
    b_r = _mm_loadu_pd(&d_g[6]);
    r1 = _mm_loadu_pd(&b_g[6]);
    _mm_storeu_pd(&b_I[15], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[17] = 0.5 * (d_g[8] + b_g[8]);
    for (b_i = 0; b_i < 3; b_i++) {
      d = g.R_r_arm[b_i];
      absxk = g.R_r_arm[b_i + 3];
      t = g.R_r_arm[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_mass.inertia_rear_arm[3 * i1] +
                             absxk * P_mass.inertia_rear_arm[3 * i1 + 1]) +
                            t * P_mass.inertia_rear_arm[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[(b_i + 3 * i1) + 18] =
            (d * g.R_r_arm[i1] + absxk * g.R_r_arm[i1 + 3]) +
            t * g.R_r_arm[i1 + 6];
      }
      d = g.R_wrl[b_i];
      absxk = g.R_wrr[b_i];
      t = g.R_wrl[b_i + 3];
      y = g.R_wrr[b_i + 3];
      scale = g.R_wrl[b_i + 6];
      d1 = g.R_wrr[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d2 = P_mass.inertia_rear_wing[3 * i1];
        d3 = d * d2;
        d4 = absxk * d2;
        d2 = P_mass.inertia_rear_wing[3 * i1 + 1];
        d3 += t * d2;
        d4 += y * d2;
        d2 = P_mass.inertia_rear_wing[3 * i1 + 2];
        d3 += scale * d2;
        d4 += d1 * d2;
        i = b_i + 3 * i1;
        c_g[i] = d4;
        b_g[i] = d3;
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d_g[b_i + 3 * i1] =
            (d * g.R_wrl[i1] + absxk * g.R_wrl[i1 + 3]) + t * g.R_wrl[i1 + 6];
      }
      d = c_g[b_i];
      absxk = c_g[b_i + 3];
      t = c_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] =
            (d * g.R_wrr[i1] + absxk * g.R_wrr[i1 + 3]) + t * g.R_wrr[i1 + 6];
      }
    }
    b_r = _mm_loadu_pd(&d_g[0]);
    r1 = _mm_loadu_pd(&b_g[0]);
    _mm_storeu_pd(&b_I[27], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[36], _mm_loadu_pd(&P_mass.inertia_prop[0]));
    b_I[29] = 0.5 * (d_g[2] + b_g[2]);
    b_I[38] = P_mass.inertia_prop[2];
    b_r = _mm_loadu_pd(&d_g[3]);
    r1 = _mm_loadu_pd(&b_g[3]);
    _mm_storeu_pd(&b_I[30], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[39], _mm_loadu_pd(&P_mass.inertia_prop[3]));
    b_I[32] = 0.5 * (d_g[5] + b_g[5]);
    b_I[41] = P_mass.inertia_prop[5];
    b_r = _mm_loadu_pd(&d_g[6]);
    r1 = _mm_loadu_pd(&b_g[6]);
    _mm_storeu_pd(&b_I[33], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[42], _mm_loadu_pd(&P_mass.inertia_prop[6]));
    b_I[35] = 0.5 * (d_g[8] + b_g[8]);
    b_I[44] = P_mass.inertia_prop[8];
    for (b_i = 0; b_i < 3; b_i++) {
      d = g.R_fixed_prop[b_i];
      absxk = g.R_fixed_prop[b_i + 3];
      t = g.R_fixed_prop[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_fixed_prop.inertia_b[3 * i1] +
                             absxk * P_fixed_prop.inertia_b[3 * i1 + 1]) +
                            t * P_fixed_prop.inertia_b[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[(b_i + 3 * i1) + 45] =
            (d * g.R_fixed_prop[i1] + absxk * g.R_fixed_prop[i1 + 3]) +
            t * g.R_fixed_prop[i1 + 6];
      }
    }
    for (i = 0; i < 6; i++) {
      c_h[i] = 0.0;
    }
    for (int32_T k{0}; k < 6; k++) {
      b_r = _mm_loadu_pd(&b_d[3 * k]);
      d = m_tmp[k];
      _mm_storeu_pd(&p[0], _mm_mul_pd(_mm_set1_pd(d), b_r));
      i = 3 * k + 2;
      p[2] = d * b_d[i];
      b_i = 3 * k + 1;
      d = r[b_i];
      absxk = r[i];
      c_r[0] = d * p[2] - p[1] * absxk;
      t = r[3 * k];
      c_r[1] = p[0] * absxk - t * p[2];
      c_r[2] = t * p[1] - p[0] * d;
      d = axes[3 * k];
      absxk = axes[b_i];
      t = axes[i];
      i1 = 9 * k;
      b_r = _mm_loadu_pd(&c_h[0]);
      r1 = _mm_loadu_pd(&p[0]);
      b_r = _mm_add_pd(b_r, r1);
      _mm_storeu_pd(&b_h[0], b_r);
      b_r = _mm_loadu_pd(&b_I[i1]);
      b_r = _mm_mul_pd(b_r, _mm_set1_pd(d));
      r1 = _mm_loadu_pd(&b_I[i1 + 3]);
      r1 = _mm_mul_pd(r1, _mm_set1_pd(absxk));
      b_r = _mm_add_pd(b_r, r1);
      r1 = _mm_loadu_pd(&b_I[i1 + 6]);
      r1 = _mm_mul_pd(r1, _mm_set1_pd(t));
      b_r = _mm_add_pd(b_r, r1);
      r1 = _mm_loadu_pd(&c_r[0]);
      b_r = _mm_add_pd(r1, b_r);
      r1 = _mm_loadu_pd(&c_h[3]);
      b_r = _mm_add_pd(r1, b_r);
      _mm_storeu_pd(&b_h[3], b_r);
      i1 = 2 + 9 * k;
      b_h[2] = c_h[2] + p[2];
      b_h[5] =
          c_h[5] +
          (c_r[2] + ((b_I[i1] * d + b_I[i1 + 3] * absxk) + b_I[i1 + 6] * t));
      for (b_i = 0; b_i < 6; b_i++) {
        c_h[b_i] = b_h[b_i];
      }
    }
    b_r = _mm_loadu_pd(&gm.r_fa[0]);
    _mm_storeu_pd(&r[0], b_r);
    b_r = _mm_loadu_pd(&gm.r_fw[0]);
    _mm_storeu_pd(&r[3], b_r);
    b_r = _mm_loadu_pd(&gm.r_ra[0]);
    _mm_storeu_pd(&r[6], b_r);
    b_r = _mm_loadu_pd(&gm.r_rw[0]);
    _mm_storeu_pd(&r[9], b_r);
    b_r = _mm_loadu_pd(&gm.r_prop[0]);
    _mm_storeu_pd(&r[12], b_r);
    b_r = _mm_loadu_pd(&gm.r_fixed_prop[0]);
    _mm_storeu_pd(&r[15], b_r);
    b_r = _mm_loadu_pd(&gm.rdot_fa[0]);
    _mm_storeu_pd(&b_d[0], b_r);
    b_r = _mm_loadu_pd(&gm.rdot_fwl[0]);
    r1 = _mm_loadu_pd(&gm.rdot_fwr[0]);
    _mm_storeu_pd(&b_d[3], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_r = _mm_loadu_pd(&gm.rdot_ra[0]);
    _mm_storeu_pd(&b_d[6], b_r);
    b_r = _mm_loadu_pd(&gm.rdot_rwl[0]);
    r1 = _mm_loadu_pd(&gm.rdot_rwr[0]);
    _mm_storeu_pd(&b_d[9], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_r = _mm_loadu_pd(&gm.rdot_prop[0]);
    _mm_storeu_pd(&b_d[12], b_r);
    b_r = _mm_loadu_pd(&gm.rdot_fixed_prop[0]);
    _mm_storeu_pd(&b_d[15], b_r);
    r[2] = gm.r_fa[2];
    r[5] = gm.r_fw[2];
    r[8] = gm.r_ra[2];
    r[11] = gm.r_rw[2];
    r[14] = gm.r_prop[2];
    r[17] = gm.r_fixed_prop[2];
    b_d[2] = gm.rdot_fa[2];
    b_d[5] = 0.5 * (gm.rdot_fwl[2] + gm.rdot_fwr[2]);
    b_d[8] = gm.rdot_ra[2];
    b_d[11] = 0.5 * (gm.rdot_rwl[2] + gm.rdot_rwr[2]);
    b_d[14] = gm.rdot_prop[2];
    b_d[17] = gm.rdot_fixed_prop[2];
    axes[1] = -v[0];
    axes[4] = -v[0] * static_cast<real_T>(P_geom_front_wing.chord_follows_arm);
    axes[7] = v[1];
    axes[10] = v[1] * static_cast<real_T>(P_geom_rear.wing.chord_follows_arm);
    axes[13] = 0.0;
    axes[16] = 0.0;
    for (b_i = 0; b_i < 6; b_i++) {
      axes[3 * b_i] = 0.0;
      axes[3 * b_i + 2] = 0.0;
    }
    std::memset(&b_I[0], 0, 54U * sizeof(real_T));
    for (b_i = 0; b_i < 3; b_i++) {
      d = gm.R_f_arm[b_i];
      absxk = gm.R_f_arm[b_i + 3];
      t = gm.R_f_arm[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_mass.inertia_front_arm[3 * i1] +
                             absxk * P_mass.inertia_front_arm[3 * i1 + 1]) +
                            t * P_mass.inertia_front_arm[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[b_i + 3 * i1] = (d * gm.R_f_arm[i1] + absxk * gm.R_f_arm[i1 + 3]) +
                            t * gm.R_f_arm[i1 + 6];
      }
      d = gm.R_wfl[b_i];
      absxk = gm.R_wfr[b_i];
      t = gm.R_wfl[b_i + 3];
      y = gm.R_wfr[b_i + 3];
      scale = gm.R_wfl[b_i + 6];
      d1 = gm.R_wfr[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d2 = P_mass.inertia_front_wing[3 * i1];
        d3 = d * d2;
        d4 = absxk * d2;
        d2 = P_mass.inertia_front_wing[3 * i1 + 1];
        d3 += t * d2;
        d4 += y * d2;
        d2 = P_mass.inertia_front_wing[3 * i1 + 2];
        d3 += scale * d2;
        d4 += d1 * d2;
        i = b_i + 3 * i1;
        c_g[i] = d4;
        b_g[i] = d3;
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d_g[b_i + 3 * i1] = (d * gm.R_wfl[i1] + absxk * gm.R_wfl[i1 + 3]) +
                            t * gm.R_wfl[i1 + 6];
      }
      d = c_g[b_i];
      absxk = c_g[b_i + 3];
      t = c_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * gm.R_wfr[i1] + absxk * gm.R_wfr[i1 + 3]) +
                            t * gm.R_wfr[i1 + 6];
      }
    }
    b_r = _mm_loadu_pd(&d_g[0]);
    r1 = _mm_loadu_pd(&b_g[0]);
    _mm_storeu_pd(&b_I[9], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[11] = 0.5 * (d_g[2] + b_g[2]);
    b_r = _mm_loadu_pd(&d_g[3]);
    r1 = _mm_loadu_pd(&b_g[3]);
    _mm_storeu_pd(&b_I[12], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[14] = 0.5 * (d_g[5] + b_g[5]);
    b_r = _mm_loadu_pd(&d_g[6]);
    r1 = _mm_loadu_pd(&b_g[6]);
    _mm_storeu_pd(&b_I[15], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    b_I[17] = 0.5 * (d_g[8] + b_g[8]);
    for (b_i = 0; b_i < 3; b_i++) {
      d = gm.R_r_arm[b_i];
      absxk = gm.R_r_arm[b_i + 3];
      t = gm.R_r_arm[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_mass.inertia_rear_arm[3 * i1] +
                             absxk * P_mass.inertia_rear_arm[3 * i1 + 1]) +
                            t * P_mass.inertia_rear_arm[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[(b_i + 3 * i1) + 18] =
            (d * gm.R_r_arm[i1] + absxk * gm.R_r_arm[i1 + 3]) +
            t * gm.R_r_arm[i1 + 6];
      }
      d = gm.R_wrl[b_i];
      absxk = gm.R_wrr[b_i];
      t = gm.R_wrl[b_i + 3];
      y = gm.R_wrr[b_i + 3];
      scale = gm.R_wrl[b_i + 6];
      d1 = gm.R_wrr[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d2 = P_mass.inertia_rear_wing[3 * i1];
        d3 = d * d2;
        d4 = absxk * d2;
        d2 = P_mass.inertia_rear_wing[3 * i1 + 1];
        d3 += t * d2;
        d4 += y * d2;
        d2 = P_mass.inertia_rear_wing[3 * i1 + 2];
        d3 += scale * d2;
        d4 += d1 * d2;
        i = b_i + 3 * i1;
        c_g[i] = d4;
        b_g[i] = d3;
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        d_g[b_i + 3 * i1] = (d * gm.R_wrl[i1] + absxk * gm.R_wrl[i1 + 3]) +
                            t * gm.R_wrl[i1 + 6];
      }
      d = c_g[b_i];
      absxk = c_g[b_i + 3];
      t = c_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * gm.R_wrr[i1] + absxk * gm.R_wrr[i1 + 3]) +
                            t * gm.R_wrr[i1 + 6];
      }
    }
    b_r = _mm_loadu_pd(&d_g[0]);
    r1 = _mm_loadu_pd(&b_g[0]);
    _mm_storeu_pd(&b_I[27], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[36], _mm_loadu_pd(&P_mass.inertia_prop[0]));
    b_I[29] = 0.5 * (d_g[2] + b_g[2]);
    b_I[38] = P_mass.inertia_prop[2];
    b_r = _mm_loadu_pd(&d_g[3]);
    r1 = _mm_loadu_pd(&b_g[3]);
    _mm_storeu_pd(&b_I[30], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[39], _mm_loadu_pd(&P_mass.inertia_prop[3]));
    b_I[32] = 0.5 * (d_g[5] + b_g[5]);
    b_I[41] = P_mass.inertia_prop[5];
    b_r = _mm_loadu_pd(&d_g[6]);
    r1 = _mm_loadu_pd(&b_g[6]);
    _mm_storeu_pd(&b_I[33], _mm_mul_pd(r2, _mm_add_pd(b_r, r1)));
    _mm_storeu_pd(&b_I[42], _mm_loadu_pd(&P_mass.inertia_prop[6]));
    b_I[35] = 0.5 * (d_g[8] + b_g[8]);
    b_I[44] = P_mass.inertia_prop[8];
    for (b_i = 0; b_i < 3; b_i++) {
      d = gm.R_fixed_prop[b_i];
      absxk = gm.R_fixed_prop[b_i + 3];
      t = gm.R_fixed_prop[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_g[b_i + 3 * i1] = (d * P_fixed_prop.inertia_b[3 * i1] +
                             absxk * P_fixed_prop.inertia_b[3 * i1 + 1]) +
                            t * P_fixed_prop.inertia_b[3 * i1 + 2];
      }
      d = b_g[b_i];
      absxk = b_g[b_i + 3];
      t = b_g[b_i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_I[(b_i + 3 * i1) + 45] =
            (d * gm.R_fixed_prop[i1] + absxk * gm.R_fixed_prop[i1 + 3]) +
            t * gm.R_fixed_prop[i1 + 6];
      }
    }
    for (i = 0; i < 6; i++) {
      d_h[i] = 0.0;
    }
    for (int32_T k{0}; k < 6; k++) {
      b_r = _mm_loadu_pd(&b_d[3 * k]);
      d = m_tmp[k];
      _mm_storeu_pd(&p[0], _mm_mul_pd(_mm_set1_pd(d), b_r));
      i = 3 * k + 2;
      p[2] = d * b_d[i];
      b_i = 3 * k + 1;
      d = r[b_i];
      absxk = r[i];
      c_r[0] = d * p[2] - p[1] * absxk;
      t = r[3 * k];
      c_r[1] = p[0] * absxk - t * p[2];
      c_r[2] = t * p[1] - p[0] * d;
      d = axes[3 * k];
      absxk = axes[b_i];
      t = axes[i];
      i1 = 9 * k;
      b_r = _mm_loadu_pd(&d_h[0]);
      r1 = _mm_loadu_pd(&p[0]);
      b_r = _mm_add_pd(b_r, r1);
      _mm_storeu_pd(&b_h[0], b_r);
      b_r = _mm_loadu_pd(&b_I[i1]);
      b_r = _mm_mul_pd(b_r, _mm_set1_pd(d));
      r1 = _mm_loadu_pd(&b_I[i1 + 3]);
      r1 = _mm_mul_pd(r1, _mm_set1_pd(absxk));
      b_r = _mm_add_pd(b_r, r1);
      r1 = _mm_loadu_pd(&b_I[i1 + 6]);
      r1 = _mm_mul_pd(r1, _mm_set1_pd(t));
      b_r = _mm_add_pd(b_r, r1);
      r1 = _mm_loadu_pd(&c_r[0]);
      b_r = _mm_add_pd(r1, b_r);
      r1 = _mm_loadu_pd(&d_h[3]);
      b_r = _mm_add_pd(r1, b_r);
      _mm_storeu_pd(&b_h[3], b_r);
      i1 = 2 + 9 * k;
      b_h[2] = d_h[2] + p[2];
      b_h[5] =
          d_h[5] +
          (c_r[2] + ((b_I[i1] * d + b_I[i1 + 3] * absxk) + b_I[i1 + 6] * t));
      for (b_i = 0; b_i < 6; b_i++) {
        d_h[b_i] = b_h[b_i];
      }
    }
    for (b_i = 0; b_i <= 34; b_i += 2) {
      b_r = _mm_loadu_pd(&Mdot[b_i]);
      _mm_storeu_pd(&b_Mdot[b_i], _mm_mul_pd(b_r, _mm_set1_pd(-1.0)));
    }
    p[0] = nu[1] * h[2] - h[1] * nu[2];
    p[1] = h[0] * nu[2] - nu[0] * h[2];
    p[2] = nu[0] * h[1] - h[0] * nu[1];
    c_r[0] = nu[4] * h[5] - h[4] * nu[5];
    c_r[1] = h[3] * nu[5] - nu[3] * h[5];
    c_r[2] = nu[3] * h[4] - h[3] * nu[4];
    for (b_i = 0; b_i < 6; b_i++) {
      d = 0.0;
      for (i1 = 0; i1 < 6; i1++) {
        d += b_Mdot[b_i + 6 * i1] * nu[i1];
      }
      tau[b_i] = d - (c_h[b_i] - d_h[b_i]) / 2.0E-5;
    }
    b_h[0] = h[2] * nu[4] - h[1] * nu[5];
    b_h[1] = h[0] * nu[5] - h[2] * nu[3];
    b_h[2] = h[1] * nu[3] - h[0] * nu[4];
    b_r = _mm_loadu_pd(&p[0]);
    r1 = _mm_loadu_pd(&c_r[0]);
    _mm_storeu_pd(&b_h[3], _mm_add_pd(b_r, r1));
    b_h[5] = p[2] + c_r[2];
    b_r = _mm_loadu_pd(&tau[0]);
    r1 = _mm_loadu_pd(&b_h[0]);
    _mm_storeu_pd(&tau[0], _mm_sub_pd(b_r, r1));
    b_r = _mm_loadu_pd(&tau[2]);
    r1 = _mm_loadu_pd(&b_h[2]);
    _mm_storeu_pd(&tau[2], _mm_sub_pd(b_r, r1));
    b_r = _mm_loadu_pd(&tau[4]);
    r1 = _mm_loadu_pd(&b_h[4]);
    _mm_storeu_pd(&tau[4], _mm_sub_pd(b_r, r1));
  }
}

// End of code generation (rhs_force_joint_reaction.cpp)
