//
// rhs_6dof_matrices.cpp
//
// Code generation for function 'rhs_6dof_matrices'
//

// Include files
#include "rhs_6dof_matrices.h"
#include "auv_added_mass_compiled.h"
#include "auv_apply_stowed_added_mass.h"
#include "auv_geometry_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rhs_added_mass_rate.h"
#include "rhs_force_joint_reaction.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void rhs_6dof_matrices(
    const real_T state_data[], const dc_struct_T &command,
    const real_T P_env_current_n[3], real_T P_geom_hull_L, real_T P_geom_hull_W,
    real_T P_geom_hull_H, const real_T P_geom_hull_center_b[3],
    const real_T c_P_geom_main_wing_installation[4],
    boolean_T P_geom_lateral_symmetry_enable,
    const real_T P_geom_front_hinge_b[3],
    const real_T P_geom_front_secondary_hinge_b[3],
    const f_struct_T P_geom_front_arm, const g_struct_T &P_geom_front_wing,
    const h_struct_T &P_geom_rear, const i_struct_T &P_geom_prop,
    const j_struct_T P_geom_midwing, const vc_struct_T &P_mass,
    const n_struct_T &P_midwing, const gc_struct_T &P_fixed_prop,
    const q_struct_T &P_piston, const u_struct_T &P_rudder,
    const w_struct_T P_fold, ic_struct_T &P_transition,
    const kc_struct_T &P_flood, const bc_struct_T &P_added_parameters,
    const ad_struct_T &P_evaluation, cd_struct_T &matrices)
{
  __m128d r1;
  __m128d r2;
  __m128d r3;
  __m128d r4;
  cell_wrap_14 Ilocal[11];
  cell_wrap_14 R6[11];
  cell_wrap_14 b_r;
  xc_struct_T gp;
  real_T minus[36];
  real_T r[33];
  real_T masses[11];
  real_T I_O[9];
  real_T b_I_O[9];
  real_T b_R6[9];
  real_T b_matrices[9];
  real_T c_matrices[9];
  real_T b_dv[6];
  real_T momentum[6];
  real_T nu[6];
  real_T y[3];
  real_T angles[2];
  real_T c_side_wing_rotation_deg[2];
  real_T q[2];
  real_T rates[2];
  real_T v[2];
  real_T R_tmp;
  real_T absxk;
  real_T b_R_tmp;
  real_T b_q_tmp;
  real_T c_R_tmp;
  real_T d;
  real_T d1;
  real_T d2;
  real_T m;
  real_T m_tmp;
  real_T q_tmp;
  real_T rigid_water_mass_kg;
  real_T scale;
  real_T t;
  int32_T i1;
  int32_T i2;
  int32_T k;
  int32_T matrices_tmp;
  //  V12六自由度惯性装配；外部载荷由auv_force_moment独立汇总。
  q_tmp = 0.017453292519943295 * command.fold_front_deg;
  q[0] = q_tmp;
  b_q_tmp = 0.017453292519943295 * command.fold_rear_deg;
  q[1] = b_q_tmp;
  v[0] = P_transition.fold_rate_f;
  v[1] = P_transition.fold_rate_r;
  for (k = 0; k < 2; k++) {
    d = muDoubleScalarMin(
        muDoubleScalarMax(v[k], -P_transition.fold_rate_limit),
        P_transition.fold_rate_limit);
    v[k] = d;
    d1 = q[k];
    if (((d1 <= P_fold.delta_min) && (d < 0.0)) ||
        ((d1 >= P_fold.delta_max) && (d > 0.0))) {
      v[k] = 0.0;
    }
  }
  P_transition.fold_rate_f = v[0];
  P_transition.fold_rate_r = v[1];
  auv_geometry_compiled(
      command.fold_front_deg, command.fold_rear_deg,
      command.side_wing_rotation_deg, c_P_geom_main_wing_installation,
      P_geom_front_hinge_b, P_geom_front_secondary_hinge_b, P_geom_front_arm.L,
      P_geom_front_arm.zero_angle, P_geom_front_wing.half_span,
      P_geom_front_wing.offset_tip_b, P_geom_front_wing.offset_tip_local,
      P_geom_front_wing.chord_follows_arm, P_geom_rear.hinge_b,
      P_geom_rear.secondary_hinge_b, P_geom_rear.arm.L,
      P_geom_rear.arm.zero_angle, P_geom_rear.wing,
      P_geom_prop.offset_rear_tip_b, P_geom_prop.offset_rear_tip_local,
      P_midwing.mount_angle, P_midwing.position_port_b,
      P_midwing.position_starboard_b, P_midwing.root_port_b,
      P_midwing.fixed_incidence_port, P_midwing.root_starboard_b,
      P_midwing.fixed_incidence_starboard, P_midwing.rotation,
      P_fixed_prop.offset_from_folding_b, P_rudder, P_transition,
      matrices.geometry);
  //  MASS_PROPERTIES 计算整艇质量、重心、惯量和刚体质量矩阵。
  //  各部件局部惯量经旋转和平行轴定理换算到固定艇体原点 Ob。
  //  可选water来自统一舱水质量属性模型；旧活塞不额外增加质量。
  //  不传water的机构惯性反作用内部调用仍只处理原固定/收放部件。
  //  此文件只计算惯性，排水体积与浮心在独立浮力文件计算。
  masses[0] = P_mass.hull;
  masses[1] = P_mass.front_arm;
  masses[2] = P_mass.front_wing;
  masses[3] = P_mass.rear_arm;
  masses[4] = P_mass.rear_wing;
  masses[5] = P_mass.prop;
  masses[6] = P_midwing.mass_each;
  masses[7] = P_midwing.mass_each;
  masses[8] = 0.0;
  masses[9] = 0.0;
  masses[10] = P_fixed_prop.mass_kg;
  r[0] = P_mass.hull_cg_b[0];
  r[3] = matrices.geometry.r_fa[0];
  r[6] = matrices.geometry.r_fw[0];
  r[9] = matrices.geometry.r_ra[0];
  r[12] = matrices.geometry.r_rw[0];
  r[15] = matrices.geometry.r_prop[0];
  r[18] = matrices.geometry.r_mid_port[0];
  r[21] = matrices.geometry.r_mid_starboard[0];
  r[24] = P_piston.front_position_b[0];
  r[27] = P_piston.rear_position_b[0];
  r[30] = matrices.geometry.r_fixed_prop[0];
  r[1] = P_mass.hull_cg_b[1];
  r[4] = matrices.geometry.r_fa[1];
  r[7] = matrices.geometry.r_fw[1];
  r[10] = matrices.geometry.r_ra[1];
  r[13] = matrices.geometry.r_rw[1];
  r[16] = matrices.geometry.r_prop[1];
  r[19] = matrices.geometry.r_mid_port[1];
  r[22] = matrices.geometry.r_mid_starboard[1];
  r[25] = P_piston.front_position_b[1];
  r[28] = P_piston.rear_position_b[1];
  r[31] = matrices.geometry.r_fixed_prop[1];
  r[2] = P_mass.hull_cg_b[2];
  r[5] = matrices.geometry.r_fa[2];
  r[8] = matrices.geometry.r_fw[2];
  r[11] = matrices.geometry.r_ra[2];
  r[14] = matrices.geometry.r_rw[2];
  r[17] = matrices.geometry.r_prop[2];
  r[20] = matrices.geometry.r_mid_port[2];
  r[23] = matrices.geometry.r_mid_starboard[2];
  r[26] = P_piston.front_position_b[2];
  r[29] = P_piston.rear_position_b[2];
  r[32] = matrices.geometry.r_fixed_prop[2];
  std::memset(&b_r.f1[0], 0, 9U * sizeof(real_T));
  b_r.f1[0] = 1.0;
  b_r.f1[4] = 1.0;
  b_r.f1[8] = 1.0;
  R6[0] = b_r;
  R6[8] = b_r;
  R6[9] = b_r;
  for (int32_T i{0}; i < 9; i++) {
    Ilocal[8].f1[i] = matrices.geometry.R_f_arm[i];
    Ilocal[9].f1[i] = matrices.geometry.R_wf[i];
    Ilocal[10].f1[i] = matrices.geometry.R_r_arm[i];
    R6[4].f1[i] = matrices.geometry.R_wr[i];
    R6[5].f1[i] = matrices.geometry.R_prop[i];
    R6[6].f1[i] = matrices.geometry.R_mid_port[i];
    R6[7].f1[i] = matrices.geometry.R_mid_starboard[i];
    R6[10].f1[i] = matrices.geometry.R_fixed_prop[i];
    Ilocal[0].f1[i] = P_mass.inertia_body[i];
    Ilocal[1].f1[i] = P_mass.inertia_front_arm[i];
    Ilocal[2].f1[i] = P_mass.inertia_front_wing[i];
    Ilocal[3].f1[i] = P_mass.inertia_rear_arm[i];
    Ilocal[4].f1[i] = P_mass.inertia_rear_wing[i];
    Ilocal[5].f1[i] = P_mass.inertia_prop[i];
    d = P_mass.inertia_midwing[i];
    Ilocal[6].f1[i] = d;
    Ilocal[7].f1[i] = d;
  }
  R6[1] = Ilocal[8];
  R6[2] = Ilocal[9];
  R6[3] = Ilocal[10];
  for (int32_T i{0}; i < 9; i++) {
    I_O[i] = 0.0;
    Ilocal[8].f1[i] = 0.0;
    Ilocal[9].f1[i] = 0.0;
    Ilocal[10].f1[i] = P_fixed_prop.inertia_b[i];
  }
  m = coder::d_sumColumnB(masses);
  for (int32_T i{0}; i < 3; i++) {
    d = 0.0;
    for (i1 = 0; i1 < 11; i1++) {
      d += r[i + 3 * i1] * masses[i1];
    }
    matrices.current_b[i] = d / m;
  }
  for (k = 0; k < 11; k++) {
    for (int32_T i{0}; i < 3; i++) {
      d = R6[k].f1[i];
      d1 = R6[k].f1[i + 3];
      d2 = R6[k].f1[i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_R6[i + 3 * i1] =
            (d * Ilocal[k].f1[3 * i1] + d1 * Ilocal[k].f1[3 * i1 + 1]) +
            d2 * Ilocal[k].f1[3 * i1 + 2];
      }
      d = b_R6[i];
      d1 = b_R6[i + 3];
      d2 = b_R6[i + 6];
      for (i1 = 0; i1 < 3; i1++) {
        b_r.f1[i + 3 * i1] =
            (d * R6[k].f1[i1] + d1 * R6[k].f1[i1 + 3]) + d2 * R6[k].f1[i1 + 6];
      }
    }
    if (k + 1 == 3) {
      for (int32_T i{0}; i < 3; i++) {
        d = matrices.geometry.R_wfl[i];
        d1 = matrices.geometry.R_wfr[i];
        d2 = matrices.geometry.R_wfl[i + 3];
        scale = matrices.geometry.R_wfr[i + 3];
        absxk = matrices.geometry.R_wfl[i + 6];
        t = matrices.geometry.R_wfr[i + 6];
        for (i1 = 0; i1 < 3; i1++) {
          R_tmp = Ilocal[2].f1[3 * i1];
          b_R_tmp = d * R_tmp;
          c_R_tmp = d1 * R_tmp;
          R_tmp = Ilocal[2].f1[3 * i1 + 1];
          b_R_tmp += d2 * R_tmp;
          c_R_tmp += scale * R_tmp;
          R_tmp = Ilocal[2].f1[3 * i1 + 2];
          b_R_tmp += absxk * R_tmp;
          c_R_tmp += t * R_tmp;
          matrices_tmp = i + 3 * i1;
          b_matrices[matrices_tmp] = c_R_tmp;
          b_R6[matrices_tmp] = b_R_tmp;
        }
        d = b_R6[i];
        d1 = b_R6[i + 3];
        d2 = b_R6[i + 6];
        for (i1 = 0; i1 < 3; i1++) {
          c_matrices[i + 3 * i1] = (d * matrices.geometry.R_wfl[i1] +
                                    d1 * matrices.geometry.R_wfl[i1 + 3]) +
                                   d2 * matrices.geometry.R_wfl[i1 + 6];
        }
        d = b_matrices[i];
        d1 = b_matrices[i + 3];
        d2 = b_matrices[i + 6];
        for (i1 = 0; i1 < 3; i1++) {
          b_R6[i + 3 * i1] = (d * matrices.geometry.R_wfr[i1] +
                              d1 * matrices.geometry.R_wfr[i1 + 3]) +
                             d2 * matrices.geometry.R_wfr[i1 + 6];
        }
      }
      r1 = _mm_loadu_pd(&c_matrices[0]);
      r2 = _mm_loadu_pd(&b_R6[0]);
      r3 = _mm_set1_pd(0.5);
      _mm_storeu_pd(&b_r.f1[0], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_matrices[2]);
      r2 = _mm_loadu_pd(&b_R6[2]);
      _mm_storeu_pd(&b_r.f1[2], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_matrices[4]);
      r2 = _mm_loadu_pd(&b_R6[4]);
      _mm_storeu_pd(&b_r.f1[4], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_matrices[6]);
      r2 = _mm_loadu_pd(&b_R6[6]);
      _mm_storeu_pd(&b_r.f1[6], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      b_r.f1[8] = 0.5 * (c_matrices[8] + b_R6[8]);
    }
    if (k + 1 == 5) {
      for (int32_T i{0}; i < 3; i++) {
        d = matrices.geometry.R_wrl[i];
        d1 = matrices.geometry.R_wrr[i];
        d2 = matrices.geometry.R_wrl[i + 3];
        scale = matrices.geometry.R_wrr[i + 3];
        absxk = matrices.geometry.R_wrl[i + 6];
        t = matrices.geometry.R_wrr[i + 6];
        for (i1 = 0; i1 < 3; i1++) {
          R_tmp = Ilocal[4].f1[3 * i1];
          b_R_tmp = d * R_tmp;
          c_R_tmp = d1 * R_tmp;
          R_tmp = Ilocal[4].f1[3 * i1 + 1];
          b_R_tmp += d2 * R_tmp;
          c_R_tmp += scale * R_tmp;
          R_tmp = Ilocal[4].f1[3 * i1 + 2];
          b_R_tmp += absxk * R_tmp;
          c_R_tmp += t * R_tmp;
          matrices_tmp = i + 3 * i1;
          b_matrices[matrices_tmp] = c_R_tmp;
          b_R6[matrices_tmp] = b_R_tmp;
        }
        d = b_R6[i];
        d1 = b_R6[i + 3];
        d2 = b_R6[i + 6];
        for (i1 = 0; i1 < 3; i1++) {
          c_matrices[i + 3 * i1] = (d * matrices.geometry.R_wrl[i1] +
                                    d1 * matrices.geometry.R_wrl[i1 + 3]) +
                                   d2 * matrices.geometry.R_wrl[i1 + 6];
        }
        d = b_matrices[i];
        d1 = b_matrices[i + 3];
        d2 = b_matrices[i + 6];
        for (i1 = 0; i1 < 3; i1++) {
          b_R6[i + 3 * i1] = (d * matrices.geometry.R_wrr[i1] +
                              d1 * matrices.geometry.R_wrr[i1 + 3]) +
                             d2 * matrices.geometry.R_wrr[i1 + 6];
        }
      }
      r1 = _mm_loadu_pd(&c_matrices[0]);
      r2 = _mm_loadu_pd(&b_R6[0]);
      r3 = _mm_set1_pd(0.5);
      _mm_storeu_pd(&b_r.f1[0], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_matrices[2]);
      r2 = _mm_loadu_pd(&b_R6[2]);
      _mm_storeu_pd(&b_r.f1[2], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_matrices[4]);
      r2 = _mm_loadu_pd(&b_R6[4]);
      _mm_storeu_pd(&b_r.f1[4], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_matrices[6]);
      r2 = _mm_loadu_pd(&b_R6[6]);
      _mm_storeu_pd(&b_r.f1[6], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      b_r.f1[8] = 0.5 * (c_matrices[8] + b_R6[8]);
    }
    d = r[3 * k];
    d1 = r[3 * k + 1];
    d2 = r[3 * k + 2];
    absxk = (d * d + d1 * d1) + d2 * d2;
    for (int32_T i{0}; i < 3; i++) {
      scale = r[i + 3 * k];
      b_R6[3 * i] = absxk * static_cast<real_T>(iv[3 * i]) - d * scale;
      matrices_tmp = 3 * i + 1;
      b_R6[matrices_tmp] =
          absxk * static_cast<real_T>(iv[matrices_tmp]) - d1 * scale;
      matrices_tmp = 3 * i + 2;
      b_R6[matrices_tmp] =
          absxk * static_cast<real_T>(iv[matrices_tmp]) - d2 * scale;
    }
    r1 = _mm_loadu_pd(&I_O[0]);
    r2 = _mm_loadu_pd(&b_r.f1[0]);
    r3 = _mm_loadu_pd(&b_R6[0]);
    d = masses[k];
    r4 = _mm_set1_pd(d);
    _mm_storeu_pd(&I_O[0], _mm_add_pd(_mm_add_pd(r1, r2), _mm_mul_pd(r4, r3)));
    r1 = _mm_loadu_pd(&I_O[2]);
    r2 = _mm_loadu_pd(&b_r.f1[2]);
    r3 = _mm_loadu_pd(&b_R6[2]);
    _mm_storeu_pd(&I_O[2], _mm_add_pd(_mm_add_pd(r1, r2), _mm_mul_pd(r4, r3)));
    r1 = _mm_loadu_pd(&I_O[4]);
    r2 = _mm_loadu_pd(&b_r.f1[4]);
    r3 = _mm_loadu_pd(&b_R6[4]);
    _mm_storeu_pd(&I_O[4], _mm_add_pd(_mm_add_pd(r1, r2), _mm_mul_pd(r4, r3)));
    r1 = _mm_loadu_pd(&I_O[6]);
    r2 = _mm_loadu_pd(&b_r.f1[6]);
    r3 = _mm_loadu_pd(&b_R6[6]);
    _mm_storeu_pd(&I_O[6], _mm_add_pd(_mm_add_pd(r1, r2), _mm_mul_pd(r4, r3)));
    I_O[8] = (I_O[8] + b_r.f1[8]) + d * b_R6[8];
  }
  b_r.f1[0] = 0.0;
  b_r.f1[3] = -matrices.current_b[2];
  b_r.f1[6] = matrices.current_b[1];
  b_r.f1[1] = matrices.current_b[2];
  b_r.f1[4] = 0.0;
  b_r.f1[7] = -matrices.current_b[0];
  b_r.f1[2] = -matrices.current_b[1];
  b_r.f1[5] = matrices.current_b[0];
  b_r.f1[8] = 0.0;
  for (int32_T i{0}; i < 3; i++) {
    matrices.MRB[6 * i] = m * static_cast<real_T>(iv[3 * i]);
    d = b_r.f1[3 * i];
    i1 = 6 * (i + 3);
    matrices.MRB[i1] = -m * d;
    matrices.MRB[6 * i + 3] = m * d;
    matrices.MRB[i1 + 3] = I_O[3 * i];
    matrices_tmp = 3 * i + 1;
    matrices.MRB[6 * i + 1] = m * static_cast<real_T>(iv[matrices_tmp]);
    d = b_r.f1[matrices_tmp];
    matrices.MRB[i1 + 1] = -m * d;
    matrices.MRB[6 * i + 4] = m * d;
    matrices.MRB[i1 + 4] = I_O[matrices_tmp];
    matrices_tmp = 3 * i + 2;
    matrices.MRB[6 * i + 2] = m * static_cast<real_T>(iv[matrices_tmp]);
    d = b_r.f1[matrices_tmp];
    matrices.MRB[i1 + 2] = -m * d;
    matrices.MRB[6 * i + 5] = m * d;
    matrices.MRB[i1 + 5] = I_O[matrices_tmp];
  }
  for (int32_T i{0}; i < 6; i++) {
    for (i1 = 0; i1 < 6; i1++) {
      matrices_tmp = i1 + 6 * i;
      minus[matrices_tmp] =
          0.5 * (matrices.MRB[matrices_tmp] + matrices.MRB[i + 6 * i1]);
    }
  }
  std::copy(&minus[0], &minus[36], &matrices.MRB[0]);
  m_tmp = m;
  rigid_water_mass_kg = 0.0;
  matrices.rigid.center_of_gravity_b[0] = matrices.current_b[0];
  matrices.rigid.center_of_gravity_b[1] = matrices.current_b[1];
  matrices.rigid.center_of_gravity_b[2] = matrices.current_b[2];
  std::copy(&I_O[0], &I_O[9], &matrices.rigid.inertia_about_origin[0]);
  if (P_flood.enable) {
    m_tmp = m + P_evaluation.environment.water.mass_kg;
    r1 = _mm_loadu_pd(&matrices.current_b[0]);
    _mm_storeu_pd(
        &matrices.current_b[0],
        _mm_div_pd(
            _mm_add_pd(
                _mm_mul_pd(_mm_set1_pd(m), r1),
                _mm_mul_pd(
                    _mm_set1_pd(P_evaluation.environment.water.mass_kg),
                    _mm_loadu_pd(&P_evaluation.environment.water.center_b[0]))),
            _mm_set1_pd(m_tmp)));
    matrices.current_b[2] = (m * matrices.current_b[2] +
                             P_evaluation.environment.water.mass_kg *
                                 P_evaluation.environment.water.center_b[2]) /
                            m_tmp;
    r1 = _mm_loadu_pd(&I_O[0]);
    _mm_storeu_pd(
        &I_O[0],
        _mm_add_pd(r1,
                   _mm_loadu_pd(&P_evaluation.environment.water.inertia_O[0])));
    r1 = _mm_loadu_pd(&I_O[2]);
    _mm_storeu_pd(
        &I_O[2],
        _mm_add_pd(r1,
                   _mm_loadu_pd(&P_evaluation.environment.water.inertia_O[2])));
    r1 = _mm_loadu_pd(&I_O[4]);
    _mm_storeu_pd(
        &I_O[4],
        _mm_add_pd(r1,
                   _mm_loadu_pd(&P_evaluation.environment.water.inertia_O[4])));
    r1 = _mm_loadu_pd(&I_O[6]);
    _mm_storeu_pd(
        &I_O[6],
        _mm_add_pd(r1,
                   _mm_loadu_pd(&P_evaluation.environment.water.inertia_O[6])));
    I_O[8] += P_evaluation.environment.water.inertia_O[8];
    b_r.f1[0] = 0.0;
    b_r.f1[3] = -matrices.current_b[2];
    b_r.f1[6] = matrices.current_b[1];
    b_r.f1[1] = matrices.current_b[2];
    b_r.f1[4] = 0.0;
    b_r.f1[7] = -matrices.current_b[0];
    b_r.f1[2] = -matrices.current_b[1];
    b_r.f1[5] = matrices.current_b[0];
    b_r.f1[8] = 0.0;
    for (int32_T i{0}; i < 3; i++) {
      matrices.MRB[6 * i] = m_tmp * static_cast<real_T>(iv[3 * i]);
      d = b_r.f1[3 * i];
      i1 = 6 * (i + 3);
      matrices.MRB[i1] = -m_tmp * d;
      matrices.MRB[6 * i + 3] = m_tmp * d;
      matrices.MRB[i1 + 3] = I_O[3 * i];
      matrices_tmp = 3 * i + 1;
      matrices.MRB[6 * i + 1] = m_tmp * static_cast<real_T>(iv[matrices_tmp]);
      d = b_r.f1[matrices_tmp];
      matrices.MRB[i1 + 1] = -m_tmp * d;
      matrices.MRB[6 * i + 4] = m_tmp * d;
      matrices.MRB[i1 + 4] = I_O[matrices_tmp];
      matrices_tmp = 3 * i + 2;
      matrices.MRB[6 * i + 2] = m_tmp * static_cast<real_T>(iv[matrices_tmp]);
      d = b_r.f1[matrices_tmp];
      matrices.MRB[i1 + 2] = -m_tmp * d;
      matrices.MRB[6 * i + 5] = m_tmp * d;
      matrices.MRB[i1 + 5] = I_O[matrices_tmp];
    }
    for (int32_T i{0}; i < 6; i++) {
      for (i1 = 0; i1 < 6; i1++) {
        matrices_tmp = i1 + 6 * i;
        minus[matrices_tmp] =
            0.5 * (matrices.MRB[matrices_tmp] + matrices.MRB[i + 6 * i1]);
      }
    }
    std::copy(&minus[0], &minus[36], &matrices.MRB[0]);
    rigid_water_mass_kg = m_tmp - m;
    matrices.rigid.center_of_gravity_b[0] = matrices.current_b[0];
    matrices.rigid.center_of_gravity_b[1] = matrices.current_b[1];
    matrices.rigid.center_of_gravity_b[2] = matrices.current_b[2];
    std::copy(&I_O[0], &I_O[9], &matrices.rigid.inertia_about_origin[0]);
  }
  for (int32_T i{0}; i < 6; i++) {
    b_dv[i] = state_data[i];
  }
  auv_added_mass_compiled(b_dv, matrices.geometry, P_added_parameters,
                          matrices.MA, matrices.added_mass_parts,
                          matrices.added_mass_wet);
  auv_apply_stowed_added_mass(
      matrices.MA, matrices.added_mass_parts, matrices.added_mass_wet,
      matrices.geometry.R_f_arm, matrices.geometry.R_r_arm,
      P_geom_front_arm.zero_angle, P_geom_rear.arm.zero_angle, P_fold.delta_min,
      P_fold.delta_max, P_transition.stowed_shield_enable);
  scale = muDoubleScalarCos(state_data[5]);
  absxk = muDoubleScalarSin(state_data[4]);
  t = muDoubleScalarCos(state_data[3]);
  R_tmp = muDoubleScalarSin(state_data[5]);
  b_R_tmp = muDoubleScalarSin(state_data[3]);
  c_R_tmp = muDoubleScalarCos(state_data[4]);
  b_r.f1[0] = scale * c_R_tmp;
  d = scale * absxk;
  b_r.f1[3] = d * b_R_tmp - R_tmp * t;
  b_r.f1[6] = d * t + R_tmp * b_R_tmp;
  b_r.f1[1] = R_tmp * c_R_tmp;
  d = R_tmp * absxk;
  b_r.f1[4] = d * b_R_tmp + scale * t;
  b_r.f1[7] = d * t - scale * b_R_tmp;
  b_r.f1[2] = -absxk;
  b_r.f1[5] = c_R_tmp * b_R_tmp;
  b_r.f1[8] = c_R_tmp * t;
  d = P_env_current_n[0];
  d1 = P_env_current_n[1];
  d2 = P_env_current_n[2];
  for (int32_T i{0}; i < 3; i++) {
    matrices.current_b[i] =
        (b_r.f1[3 * i] * d + b_r.f1[3 * i + 1] * d1) + b_r.f1[3 * i + 2] * d2;
  }
  for (int32_T i{0}; i < 6; i++) {
    nu[i] = state_data[i + 6];
  }
  //  CORIOLIS_RIGID 计算带重心偏置的刚体科氏/向心矩阵。
  //  矩阵采用质量中心偏置 rg 的六自由度刚体形式，保证平动和转动
  //  速度耦合项不会因把参考点误当作重心而被遗漏。
  absxk = -m_tmp * 0.0;
  I_O[0] = absxk;
  I_O[3] = -m_tmp * -state_data[8];
  I_O[6] = -m_tmp * state_data[7];
  I_O[1] = -m_tmp * state_data[8];
  I_O[4] = absxk;
  I_O[7] = -m_tmp * -state_data[6];
  I_O[2] = -m_tmp * -state_data[7];
  I_O[5] = -m_tmp * state_data[6];
  I_O[8] = absxk;
  b_R6[0] = 0.0;
  b_R6[3] = -matrices.rigid.center_of_gravity_b[2];
  b_R6[6] = matrices.rigid.center_of_gravity_b[1];
  b_R6[1] = matrices.rigid.center_of_gravity_b[2];
  b_R6[4] = 0.0;
  b_R6[7] = -matrices.rigid.center_of_gravity_b[0];
  b_R6[2] = -matrices.rigid.center_of_gravity_b[1];
  b_R6[5] = matrices.rigid.center_of_gravity_b[0];
  b_R6[8] = 0.0;
  b_matrices[0] = 0.0;
  b_matrices[3] = -state_data[11];
  b_matrices[6] = state_data[10];
  b_matrices[1] = state_data[11];
  b_matrices[4] = 0.0;
  b_matrices[7] = -state_data[9];
  b_matrices[2] = -state_data[10];
  b_matrices[5] = state_data[9];
  b_matrices[8] = 0.0;
  for (int32_T i{0}; i < 3; i++) {
    matrices.nu_r[i] = nu[i] - matrices.current_b[i];
    matrices.nu_r[i + 3] = nu[i + 3];
    d = 0.0;
    for (i1 = 0; i1 < 3; i1++) {
      k = i + 3 * i1;
      d += matrices.rigid.inertia_about_origin[k] * nu[i1 + 3];
      matrices_tmp = 3 * i1 + 1;
      i2 = 3 * i1 + 2;
      d1 = I_O[k];
      c_matrices[k] = d1 - ((m_tmp * b_matrices[i] * b_R6[3 * i1] +
                             m_tmp * b_matrices[i + 3] * b_R6[matrices_tmp]) +
                            m_tmp * b_matrices[i + 6] * b_R6[i2]);
      b_I_O[k] = d1 + ((m_tmp * b_R6[i] * b_matrices[3 * i1] +
                        m_tmp * b_R6[i + 3] * b_matrices[matrices_tmp]) +
                       m_tmp * b_R6[i + 6] * b_matrices[i2]);
      matrices.CRB[i1 + 6 * i] = 0.0;
    }
    y[i] = d;
  }
  for (int32_T i{0}; i < 3; i++) {
    i1 = 6 * (i + 3);
    matrices.CRB[i1] = c_matrices[3 * i];
    matrices.CRB[6 * i + 3] = b_I_O[3 * i];
    matrices_tmp = 3 * i + 1;
    matrices.CRB[i1 + 1] = c_matrices[matrices_tmp];
    matrices.CRB[6 * i + 4] = b_I_O[matrices_tmp];
    matrices_tmp = 3 * i + 2;
    matrices.CRB[i1 + 2] = c_matrices[matrices_tmp];
    matrices.CRB[6 * i + 5] = b_I_O[matrices_tmp];
  }
  matrices.CRB[21] = -0.0;
  matrices.CRB[27] = y[2];
  matrices.CRB[33] = -y[1];
  matrices.CRB[22] = -y[2];
  matrices.CRB[28] = -0.0;
  matrices.CRB[34] = y[0];
  matrices.CRB[23] = y[1];
  matrices.CRB[29] = -y[0];
  matrices.CRB[35] = -0.0;
  //  正附加质量矩阵 MA=-水动力导数；科氏项采用负动量反对称矩阵。
  //  a,b为附加流体线动量/角动量，支持调用者提供完整6x6耦合矩阵。
  for (int32_T i{0}; i < 6; i++) {
    d = 0.0;
    for (i1 = 0; i1 < 6; i1++) {
      d += matrices.MA[i + 6 * i1] * matrices.nu_r[i1];
    }
    momentum[i] = d;
  }
  I_O[0] = -0.0;
  I_O[3] = momentum[2];
  I_O[6] = -momentum[1];
  I_O[1] = -momentum[2];
  I_O[4] = -0.0;
  I_O[7] = momentum[0];
  I_O[2] = momentum[1];
  I_O[5] = -momentum[0];
  I_O[8] = -0.0;
  for (int32_T i{0}; i < 3; i++) {
    matrices.CA[6 * i] = 0.0;
    d = I_O[3 * i];
    i1 = 6 * (i + 3);
    matrices.CA[i1] = d;
    matrices.CA[6 * i + 3] = d;
    matrices.CA[6 * i + 1] = 0.0;
    d = I_O[3 * i + 1];
    matrices.CA[i1 + 1] = d;
    matrices.CA[6 * i + 4] = d;
    matrices.CA[6 * i + 2] = 0.0;
    d = I_O[3 * i + 2];
    matrices.CA[i1 + 2] = d;
    matrices.CA[6 * i + 5] = d;
  }
  matrices.CA[21] = -0.0;
  matrices.CA[27] = momentum[5];
  matrices.CA[33] = -momentum[4];
  matrices.CA[22] = -momentum[5];
  matrices.CA[28] = -0.0;
  matrices.CA[34] = momentum[3];
  matrices.CA[23] = momentum[4];
  matrices.CA[29] = -momentum[3];
  matrices.CA[35] = -0.0;
  b_R_tmp = v[0];
  c_R_tmp = v[1];
  d = nu[0];
  d1 = nu[1];
  d2 = nu[2];
  r1 = _mm_loadu_pd(&b_r.f1[0]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d));
  r2 = _mm_loadu_pd(&b_r.f1[3]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(d1));
  r1 = _mm_add_pd(r1, r2);
  r2 = _mm_loadu_pd(&b_r.f1[6]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(d2));
  r1 = _mm_add_pd(r1, r2);
  _mm_storeu_pd(&momentum[0], r1);
  _mm_storeu_pd(&momentum[3], _mm_set1_pd(0.0));
  momentum[2] = (b_r.f1[2] * d + b_r.f1[5] * d1) + b_r.f1[8] * d2;
  momentum[5] = 0.0;
  std::memset(&matrices.MA_dot[0], 0, 36U * sizeof(real_T));
  if (P_transition.MA_dot_enable) {
    if (P_transition.MA_dot_auto_enable) {
      boolean_T guard1;
      //  沿同一构型模型求全导数：包括位置、姿态及两个独立折叠角。
      //  机构限位附近采用沿时间正向的二阶单边差分，避免裁剪后的半导数。
      std::memset(&matrices.MA_dot[0], 0, 36U * sizeof(real_T));
      scale = 3.3121686421112381E-170;
      absxk = muDoubleScalarAbs(momentum[0]);
      if (absxk > 3.3121686421112381E-170) {
        R_tmp = 1.0;
        scale = absxk;
      } else {
        t = absxk / 3.3121686421112381E-170;
        R_tmp = t * t;
      }
      absxk = muDoubleScalarAbs(momentum[1]);
      if (absxk > scale) {
        t = scale / absxk;
        R_tmp = R_tmp * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        R_tmp += t * t;
      }
      absxk = muDoubleScalarAbs(momentum[2]);
      if (absxk > scale) {
        t = scale / absxk;
        R_tmp = R_tmp * t * t + 1.0;
        scale = absxk;
      } else {
        t = absxk / scale;
        R_tmp += t * t;
      }
      R_tmp = scale * muDoubleScalarSqrt(R_tmp);
      guard1 = false;
      if (R_tmp == 0.0) {
        scale = 3.3121686421112381E-170;
        absxk = muDoubleScalarAbs(nu[3]);
        if (absxk > 3.3121686421112381E-170) {
          R_tmp = 1.0;
          scale = absxk;
        } else {
          t = absxk / 3.3121686421112381E-170;
          R_tmp = t * t;
        }
        absxk = muDoubleScalarAbs(nu[4]);
        if (absxk > scale) {
          t = scale / absxk;
          R_tmp = R_tmp * t * t + 1.0;
          scale = absxk;
        } else {
          t = absxk / scale;
          R_tmp += t * t;
        }
        absxk = muDoubleScalarAbs(nu[5]);
        if (absxk > scale) {
          t = scale / absxk;
          R_tmp = R_tmp * t * t + 1.0;
          scale = absxk;
        } else {
          t = absxk / scale;
          R_tmp += t * t;
        }
        R_tmp = scale * muDoubleScalarSqrt(R_tmp);
        if ((!(R_tmp == 0.0)) || (!(v[0] == 0.0)) || (!(v[1] == 0.0))) {
          guard1 = true;
        }
      } else {
        guard1 = true;
      }
      if (guard1) {
        ic_struct_T b_P_transition;
        real_T parts[504];
        real_T wet[14];
        real_T dv1[6];
        boolean_T x[2];
        boolean_T at_limit;
        boolean_T b;
        boolean_T exitg1;
        absxk = muDoubleScalarMax(P_transition.MA_dot_fd_step, 1.0E-7);
        angles[0] = q_tmp;
        angles[1] = b_q_tmp;
        rates[0] = v[0];
        rates[1] = v[1];
        r1 = _mm_loadu_pd(&rates[0]);
        r1 = _mm_mul_pd(_mm_set1_pd(absxk), r1);
        r2 = _mm_loadu_pd(&angles[0]);
        _mm_storeu_pd(&v[0], _mm_add_pd(r2, r1));
        _mm_storeu_pd(&q[0], _mm_sub_pd(r2, r1));
        b = true;
        k = 0;
        exitg1 = false;
        while ((!exitg1) && (k < 2)) {
          if (!(rates[k] == 0.0)) {
            b = false;
            exitg1 = true;
          } else {
            k++;
          }
        }
        if (b) {
          //  Fixed body geometry needs no reconstruction for pose-only
          //  differences.
          gp = matrices.geometry;
        } else {
          b_P_transition = P_transition;
          c_side_wing_rotation_deg[0] = 0.0;
          c_side_wing_rotation_deg[1] = 0.0;
          b_P_transition.fold_rate_f = 0.0;
          b_P_transition.fold_rate_r = 0.0;
          auv_geometry_compiled(
              57.295779513082323 *
                  muDoubleScalarMin(muDoubleScalarMax(v[0], P_fold.delta_min),
                                    P_fold.delta_max),
              57.295779513082323 *
                  muDoubleScalarMin(muDoubleScalarMax(v[1], P_fold.delta_min),
                                    P_fold.delta_max),
              c_side_wing_rotation_deg, c_P_geom_main_wing_installation,
              P_geom_front_hinge_b, P_geom_front_secondary_hinge_b,
              P_geom_front_arm.L, P_geom_front_arm.zero_angle,
              P_geom_front_wing.half_span, P_geom_front_wing.offset_tip_b,
              P_geom_front_wing.offset_tip_local,
              P_geom_front_wing.chord_follows_arm, P_geom_rear.hinge_b,
              P_geom_rear.secondary_hinge_b, P_geom_rear.arm.L,
              P_geom_rear.arm.zero_angle, P_geom_rear.wing,
              P_geom_prop.offset_rear_tip_b, P_geom_prop.offset_rear_tip_local,
              P_midwing.mount_angle, P_midwing.position_port_b,
              P_midwing.position_starboard_b, P_midwing.root_port_b,
              P_midwing.fixed_incidence_port, P_midwing.root_starboard_b,
              P_midwing.fixed_incidence_starboard, P_midwing.rotation,
              P_fixed_prop.offset_from_folding_b, P_rudder, b_P_transition, gp);
          //  折叠差分只扰动收放角；保持当前侧翼准静态控制构型，避免被默认零指令覆盖。
          std::copy(&matrices.geometry.R_mid_port[0],
                    &matrices.geometry.R_mid_port[9], &gp.R_mid_port[0]);
          std::copy(&matrices.geometry.R_mid_starboard[0],
                    &matrices.geometry.R_mid_starboard[9],
                    &gp.R_mid_starboard[0]);
        }
        pose_offset(b_dv, momentum, &nu[3], absxk, dv1);
        auv_added_mass_compiled(dv1, gp, P_added_parameters, matrices.MA_dot,
                                parts, wet);
        auv_apply_stowed_added_mass(matrices.MA_dot, parts, wet, gp.R_f_arm,
                                    gp.R_r_arm, P_geom_front_arm.zero_angle,
                                    P_geom_rear.arm.zero_angle,
                                    P_fold.delta_min, P_fold.delta_max,
                                    P_transition.stowed_shield_enable);
        x[0] = ((v[0] < P_fold.delta_min) || (v[0] > P_fold.delta_max) ||
                (q[0] < P_fold.delta_min) || (q[0] > P_fold.delta_max));
        x[1] = ((v[1] < P_fold.delta_min) || (v[1] > P_fold.delta_max) ||
                (q[1] < P_fold.delta_min) || (q[1] > P_fold.delta_max));
        at_limit = false;
        k = 0;
        exitg1 = false;
        while ((!exitg1) && (k < 2)) {
          if (x[k]) {
            at_limit = true;
            exitg1 = true;
          } else {
            k++;
          }
        }
        if (at_limit) {
          b_P_transition = P_transition;
          r1 = _mm_loadu_pd(&rates[0]);
          r2 = _mm_loadu_pd(&angles[0]);
          r3 = _mm_set1_pd(2.0 * absxk);
          _mm_storeu_pd(&angles[0], _mm_add_pd(r2, _mm_mul_pd(r3, r1)));
          _mm_storeu_pd(&c_side_wing_rotation_deg[0], _mm_set1_pd(0.0));
          b_P_transition.fold_rate_f = 0.0;
          b_P_transition.fold_rate_r = 0.0;
          auv_geometry_compiled(
              57.295779513082323 *
                  muDoubleScalarMin(
                      muDoubleScalarMax(angles[0], P_fold.delta_min),
                      P_fold.delta_max),
              57.295779513082323 *
                  muDoubleScalarMin(
                      muDoubleScalarMax(angles[1], P_fold.delta_min),
                      P_fold.delta_max),
              c_side_wing_rotation_deg, c_P_geom_main_wing_installation,
              P_geom_front_hinge_b, P_geom_front_secondary_hinge_b,
              P_geom_front_arm.L, P_geom_front_arm.zero_angle,
              P_geom_front_wing.half_span, P_geom_front_wing.offset_tip_b,
              P_geom_front_wing.offset_tip_local,
              P_geom_front_wing.chord_follows_arm, P_geom_rear.hinge_b,
              P_geom_rear.secondary_hinge_b, P_geom_rear.arm.L,
              P_geom_rear.arm.zero_angle, P_geom_rear.wing,
              P_geom_prop.offset_rear_tip_b, P_geom_prop.offset_rear_tip_local,
              P_midwing.mount_angle, P_midwing.position_port_b,
              P_midwing.position_starboard_b, P_midwing.root_port_b,
              P_midwing.fixed_incidence_port, P_midwing.root_starboard_b,
              P_midwing.fixed_incidence_starboard, P_midwing.rotation,
              P_fixed_prop.offset_from_folding_b, P_rudder, b_P_transition, gp);
          //  折叠差分只扰动收放角；保持当前侧翼准静态控制构型，避免被默认零指令覆盖。
          std::copy(&matrices.geometry.R_mid_port[0],
                    &matrices.geometry.R_mid_port[9], &gp.R_mid_port[0]);
          std::copy(&matrices.geometry.R_mid_starboard[0],
                    &matrices.geometry.R_mid_starboard[9],
                    &gp.R_mid_starboard[0]);
          pose_offset(b_dv, momentum, &nu[3], 2.0 * absxk, dv1);
          auv_added_mass_compiled(dv1, gp, P_added_parameters, minus, parts,
                                  wet);
          auv_apply_stowed_added_mass(minus, parts, wet, gp.R_f_arm, gp.R_r_arm,
                                      P_geom_front_arm.zero_angle,
                                      P_geom_rear.arm.zero_angle,
                                      P_fold.delta_min, P_fold.delta_max,
                                      P_transition.stowed_shield_enable);
          for (int32_T i{0}; i <= 34; i += 2) {
            r1 = _mm_loadu_pd(&matrices.MA[i]);
            r2 = _mm_loadu_pd(&matrices.MA_dot[i]);
            r4 = _mm_loadu_pd(&minus[i]);
            _mm_storeu_pd(
                &matrices.MA_dot[i],
                _mm_div_pd(
                    _mm_sub_pd(_mm_add_pd(_mm_mul_pd(_mm_set1_pd(-3.0), r1),
                                          _mm_mul_pd(_mm_set1_pd(4.0), r2)),
                               r4),
                    r3));
          }
        } else {
          if (b) {
            gp = matrices.geometry;
          } else {
            b_P_transition = P_transition;
            c_side_wing_rotation_deg[0] = 0.0;
            c_side_wing_rotation_deg[1] = 0.0;
            b_P_transition.fold_rate_f = 0.0;
            b_P_transition.fold_rate_r = 0.0;
            auv_geometry_compiled(
                57.295779513082323 * q[0], 57.295779513082323 * q[1],
                c_side_wing_rotation_deg, c_P_geom_main_wing_installation,
                P_geom_front_hinge_b, P_geom_front_secondary_hinge_b,
                P_geom_front_arm.L, P_geom_front_arm.zero_angle,
                P_geom_front_wing.half_span, P_geom_front_wing.offset_tip_b,
                P_geom_front_wing.offset_tip_local,
                P_geom_front_wing.chord_follows_arm, P_geom_rear.hinge_b,
                P_geom_rear.secondary_hinge_b, P_geom_rear.arm.L,
                P_geom_rear.arm.zero_angle, P_geom_rear.wing,
                P_geom_prop.offset_rear_tip_b,
                P_geom_prop.offset_rear_tip_local, P_midwing.mount_angle,
                P_midwing.position_port_b, P_midwing.position_starboard_b,
                P_midwing.root_port_b, P_midwing.fixed_incidence_port,
                P_midwing.root_starboard_b, P_midwing.fixed_incidence_starboard,
                P_midwing.rotation, P_fixed_prop.offset_from_folding_b,
                P_rudder, b_P_transition, gp);
            //  折叠差分只扰动收放角；保持当前侧翼准静态控制构型，避免被默认零指令覆盖。
            std::copy(&matrices.geometry.R_mid_port[0],
                      &matrices.geometry.R_mid_port[9], &gp.R_mid_port[0]);
            std::copy(&matrices.geometry.R_mid_starboard[0],
                      &matrices.geometry.R_mid_starboard[9],
                      &gp.R_mid_starboard[0]);
          }
          pose_offset(b_dv, momentum, &nu[3], -absxk, dv1);
          auv_added_mass_compiled(dv1, gp, P_added_parameters, minus, parts,
                                  wet);
          auv_apply_stowed_added_mass(minus, parts, wet, gp.R_f_arm, gp.R_r_arm,
                                      P_geom_front_arm.zero_angle,
                                      P_geom_rear.arm.zero_angle,
                                      P_fold.delta_min, P_fold.delta_max,
                                      P_transition.stowed_shield_enable);
          d = 2.0 * absxk;
          for (int32_T i{0}; i <= 34; i += 2) {
            r1 = _mm_loadu_pd(&matrices.MA_dot[i]);
            r2 = _mm_loadu_pd(&minus[i]);
            _mm_storeu_pd(&matrices.MA_dot[i],
                          _mm_div_pd(_mm_sub_pd(r1, r2), _mm_set1_pd(d)));
          }
        }
        for (int32_T i{0}; i < 6; i++) {
          for (i1 = 0; i1 < 6; i1++) {
            matrices_tmp = i1 + 6 * i;
            minus[matrices_tmp] =
                (matrices.MA_dot[matrices_tmp] + matrices.MA_dot[i + 6 * i1]) /
                2.0;
          }
        }
        std::copy(&minus[0], &minus[36], &matrices.MA_dot[0]);
      }
    }
    for (int32_T i{0}; i <= 34; i += 2) {
      r1 = _mm_loadu_pd(&matrices.MA_dot[i]);
      r2 = _mm_loadu_pd(&P_transition.MA_dot[i]);
      _mm_storeu_pd(&matrices.MA_dot[i], _mm_add_pd(r1, r2));
    }
  }
  rhs_force_joint_reaction(
      nu, q_tmp, b_q_tmp, b_R_tmp, c_R_tmp, P_geom_hull_L, P_geom_hull_W,
      P_geom_hull_H, P_geom_hull_center_b, c_P_geom_main_wing_installation,
      P_geom_lateral_symmetry_enable, P_geom_front_hinge_b,
      P_geom_front_secondary_hinge_b, P_geom_front_arm, P_geom_front_wing,
      P_geom_rear, P_geom_prop, P_geom_midwing, P_mass, P_midwing, P_fixed_prop,
      P_piston, P_rudder, P_fold, P_transition, matrices.tau_joint,
      matrices.MRB_dot, matrices.joint_momentum);
  for (int32_T i{0}; i < 6; i++) {
    for (i1 = 0; i1 < 6; i1++) {
      matrices_tmp = i1 + 6 * i;
      i2 = i + 6 * i1;
      matrices.M[matrices_tmp] =
          (((matrices.MRB[matrices_tmp] + matrices.MA[matrices_tmp]) +
            matrices.MRB[i2]) +
           matrices.MA[i2]) /
          2.0;
    }
  }
  matrices.rigid.mass_total = m_tmp;
  matrices.rigid.dry_mass_kg = m;
  matrices.rigid.water_mass_kg = rigid_water_mass_kg;
  matrices.command = command;
  std::copy(&P_evaluation.environment.water_mass_matrix_rate[0],
            &P_evaluation.environment.water_mass_matrix_rate[36],
            &matrices.water_mass_matrix_rate[0]);
  std::copy(&P_evaluation.environment.water_mass_configuration_rate[0],
            &P_evaluation.environment.water_mass_configuration_rate[36],
            &matrices.water_mass_configuration_rate[0]);
  matrices.flood = P_evaluation.environment;
}

// End of code generation (rhs_6dof_matrices.cpp)
