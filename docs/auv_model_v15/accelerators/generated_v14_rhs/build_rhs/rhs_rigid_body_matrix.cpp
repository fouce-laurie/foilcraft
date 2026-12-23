//
// rhs_rigid_body_matrix.cpp
//
// Code generation for function 'rhs_rigid_body_matrix'
//

// Include files
#include "rhs_rigid_body_matrix.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void rhs_rigid_body_matrix(const xc_struct_T &geom, const bd_struct_T &P,
                           real_T MRB[36], oc_struct_T &info)
{
  cell_wrap_14 Ilocal[11];
  cell_wrap_14 R6[11];
  cell_wrap_14 b_r;
  real_T b_dv[36];
  real_T r[33];
  real_T masses[11];
  real_T b_R6[9];
  real_T c_geom[9];
  real_T d;
  real_T m;
  int32_T MRB_tmp;
  int32_T geom_tmp;
  //  MASS_PROPERTIES 计算整艇质量、重心、惯量和刚体质量矩阵。
  //  各部件局部惯量经旋转和平行轴定理换算到固定艇体原点 Ob。
  //  可选water来自统一舱水质量属性模型；旧活塞不额外增加质量。
  //  不传water的机构惯性反作用内部调用仍只处理原固定/收放部件。
  //  此文件只计算惯性，排水体积与浮心在独立浮力文件计算。
  masses[0] = P.mass.hull;
  masses[1] = P.mass.front_arm;
  masses[2] = P.mass.front_wing;
  masses[3] = P.mass.rear_arm;
  masses[4] = P.mass.rear_wing;
  masses[5] = P.mass.prop;
  masses[6] = P.midwing.mass_each;
  masses[7] = P.midwing.mass_each;
  masses[8] = 0.0;
  masses[9] = 0.0;
  masses[10] = P.fixed_prop.mass_kg;
  r[0] = P.mass.hull_cg_b[0];
  r[3] = geom.r_fa[0];
  r[6] = geom.r_fw[0];
  r[9] = geom.r_ra[0];
  r[12] = geom.r_rw[0];
  r[15] = geom.r_prop[0];
  r[18] = geom.r_mid_port[0];
  r[21] = geom.r_mid_starboard[0];
  r[24] = P.piston.front_position_b[0];
  r[27] = P.piston.rear_position_b[0];
  r[30] = geom.r_fixed_prop[0];
  r[1] = P.mass.hull_cg_b[1];
  r[4] = geom.r_fa[1];
  r[7] = geom.r_fw[1];
  r[10] = geom.r_ra[1];
  r[13] = geom.r_rw[1];
  r[16] = geom.r_prop[1];
  r[19] = geom.r_mid_port[1];
  r[22] = geom.r_mid_starboard[1];
  r[25] = P.piston.front_position_b[1];
  r[28] = P.piston.rear_position_b[1];
  r[31] = geom.r_fixed_prop[1];
  r[2] = P.mass.hull_cg_b[2];
  r[5] = geom.r_fa[2];
  r[8] = geom.r_fw[2];
  r[11] = geom.r_ra[2];
  r[14] = geom.r_rw[2];
  r[17] = geom.r_prop[2];
  r[20] = geom.r_mid_port[2];
  r[23] = geom.r_mid_starboard[2];
  r[26] = P.piston.front_position_b[2];
  r[29] = P.piston.rear_position_b[2];
  r[32] = geom.r_fixed_prop[2];
  std::memset(&b_r.f1[0], 0, 9U * sizeof(real_T));
  b_r.f1[0] = 1.0;
  b_r.f1[4] = 1.0;
  b_r.f1[8] = 1.0;
  R6[0] = b_r;
  R6[8] = b_r;
  R6[9] = b_r;
  for (int32_T i{0}; i < 9; i++) {
    R6[1].f1[i] = geom.R_f_arm[i];
    R6[2].f1[i] = geom.R_wf[i];
    R6[3].f1[i] = geom.R_r_arm[i];
    R6[4].f1[i] = geom.R_wr[i];
    R6[5].f1[i] = geom.R_prop[i];
    R6[6].f1[i] = geom.R_mid_port[i];
    R6[7].f1[i] = geom.R_mid_starboard[i];
    R6[10].f1[i] = geom.R_fixed_prop[i];
    Ilocal[0].f1[i] = P.mass.inertia_body[i];
    Ilocal[1].f1[i] = P.mass.inertia_front_arm[i];
    Ilocal[2].f1[i] = P.mass.inertia_front_wing[i];
    Ilocal[3].f1[i] = P.mass.inertia_rear_arm[i];
    Ilocal[4].f1[i] = P.mass.inertia_rear_wing[i];
    Ilocal[5].f1[i] = P.mass.inertia_prop[i];
    d = P.mass.inertia_midwing[i];
    Ilocal[6].f1[i] = d;
    Ilocal[7].f1[i] = d;
    info.inertia_about_origin[i] = 0.0;
    Ilocal[8].f1[i] = 0.0;
    Ilocal[9].f1[i] = 0.0;
    Ilocal[10].f1[i] = P.fixed_prop.inertia_b[i];
  }
  m = coder::d_sumColumnB(masses);
  for (int32_T i{0}; i < 3; i++) {
    d = 0.0;
    for (MRB_tmp = 0; MRB_tmp < 11; MRB_tmp++) {
      d += r[i + 3 * MRB_tmp] * masses[MRB_tmp];
    }
    info.center_of_gravity_b[i] = d / m;
  }
  for (int32_T k{0}; k < 11; k++) {
    __m128d r1;
    __m128d r2;
    __m128d r3;
    real_T b_geom[9];
    real_T R6_tmp;
    real_T c_r;
    real_T d1;
    real_T d2;
    real_T d3;
    real_T d4;
    real_T d5;
    real_T d6;
    for (int32_T i{0}; i < 3; i++) {
      d = R6[k].f1[i];
      d1 = R6[k].f1[i + 3];
      d2 = R6[k].f1[i + 6];
      for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
        b_R6[i + 3 * MRB_tmp] = (d * Ilocal[k].f1[3 * MRB_tmp] +
                                 d1 * Ilocal[k].f1[3 * MRB_tmp + 1]) +
                                d2 * Ilocal[k].f1[3 * MRB_tmp + 2];
      }
      d = b_R6[i];
      d1 = b_R6[i + 3];
      d2 = b_R6[i + 6];
      for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
        b_r.f1[i + 3 * MRB_tmp] =
            (d * R6[k].f1[MRB_tmp] + d1 * R6[k].f1[MRB_tmp + 3]) +
            d2 * R6[k].f1[MRB_tmp + 6];
      }
    }
    if (k + 1 == 3) {
      for (int32_T i{0}; i < 3; i++) {
        d = geom.R_wfl[i];
        d1 = geom.R_wfr[i];
        d2 = geom.R_wfl[i + 3];
        c_r = geom.R_wfr[i + 3];
        R6_tmp = geom.R_wfl[i + 6];
        d3 = geom.R_wfr[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          d4 = Ilocal[2].f1[3 * MRB_tmp];
          d5 = d * d4;
          d6 = d1 * d4;
          d4 = Ilocal[2].f1[3 * MRB_tmp + 1];
          d5 += d2 * d4;
          d6 += c_r * d4;
          d4 = Ilocal[2].f1[3 * MRB_tmp + 2];
          d5 += R6_tmp * d4;
          d6 += d3 * d4;
          geom_tmp = i + 3 * MRB_tmp;
          b_geom[geom_tmp] = d6;
          b_R6[geom_tmp] = d5;
        }
        d = b_R6[i];
        d1 = b_R6[i + 3];
        d2 = b_R6[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          c_geom[i + 3 * MRB_tmp] =
              (d * geom.R_wfl[MRB_tmp] + d1 * geom.R_wfl[MRB_tmp + 3]) +
              d2 * geom.R_wfl[MRB_tmp + 6];
        }
        d = b_geom[i];
        d1 = b_geom[i + 3];
        d2 = b_geom[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          b_R6[i + 3 * MRB_tmp] =
              (d * geom.R_wfr[MRB_tmp] + d1 * geom.R_wfr[MRB_tmp + 3]) +
              d2 * geom.R_wfr[MRB_tmp + 6];
        }
      }
      r1 = _mm_loadu_pd(&c_geom[0]);
      r2 = _mm_loadu_pd(&b_R6[0]);
      r3 = _mm_set1_pd(0.5);
      _mm_storeu_pd(&b_r.f1[0], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[2]);
      r2 = _mm_loadu_pd(&b_R6[2]);
      _mm_storeu_pd(&b_r.f1[2], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[4]);
      r2 = _mm_loadu_pd(&b_R6[4]);
      _mm_storeu_pd(&b_r.f1[4], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[6]);
      r2 = _mm_loadu_pd(&b_R6[6]);
      _mm_storeu_pd(&b_r.f1[6], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      b_r.f1[8] = 0.5 * (c_geom[8] + b_R6[8]);
    }
    if (k + 1 == 5) {
      for (int32_T i{0}; i < 3; i++) {
        d = geom.R_wrl[i];
        d1 = geom.R_wrr[i];
        d2 = geom.R_wrl[i + 3];
        c_r = geom.R_wrr[i + 3];
        R6_tmp = geom.R_wrl[i + 6];
        d3 = geom.R_wrr[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          d4 = Ilocal[4].f1[3 * MRB_tmp];
          d5 = d * d4;
          d6 = d1 * d4;
          d4 = Ilocal[4].f1[3 * MRB_tmp + 1];
          d5 += d2 * d4;
          d6 += c_r * d4;
          d4 = Ilocal[4].f1[3 * MRB_tmp + 2];
          d5 += R6_tmp * d4;
          d6 += d3 * d4;
          geom_tmp = i + 3 * MRB_tmp;
          b_geom[geom_tmp] = d6;
          b_R6[geom_tmp] = d5;
        }
        d = b_R6[i];
        d1 = b_R6[i + 3];
        d2 = b_R6[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          c_geom[i + 3 * MRB_tmp] =
              (d * geom.R_wrl[MRB_tmp] + d1 * geom.R_wrl[MRB_tmp + 3]) +
              d2 * geom.R_wrl[MRB_tmp + 6];
        }
        d = b_geom[i];
        d1 = b_geom[i + 3];
        d2 = b_geom[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          b_R6[i + 3 * MRB_tmp] =
              (d * geom.R_wrr[MRB_tmp] + d1 * geom.R_wrr[MRB_tmp + 3]) +
              d2 * geom.R_wrr[MRB_tmp + 6];
        }
      }
      r1 = _mm_loadu_pd(&c_geom[0]);
      r2 = _mm_loadu_pd(&b_R6[0]);
      r3 = _mm_set1_pd(0.5);
      _mm_storeu_pd(&b_r.f1[0], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[2]);
      r2 = _mm_loadu_pd(&b_R6[2]);
      _mm_storeu_pd(&b_r.f1[2], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[4]);
      r2 = _mm_loadu_pd(&b_R6[4]);
      _mm_storeu_pd(&b_r.f1[4], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[6]);
      r2 = _mm_loadu_pd(&b_R6[6]);
      _mm_storeu_pd(&b_r.f1[6], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      b_r.f1[8] = 0.5 * (c_geom[8] + b_R6[8]);
    }
    d = r[3 * k];
    d1 = r[3 * k + 1];
    d2 = r[3 * k + 2];
    c_r = (d * d + d1 * d1) + d2 * d2;
    for (int32_T i{0}; i < 3; i++) {
      R6_tmp = r[i + 3 * k];
      b_R6[3 * i] = c_r * static_cast<real_T>(iv[3 * i]) - d * R6_tmp;
      geom_tmp = 3 * i + 1;
      b_R6[geom_tmp] = c_r * static_cast<real_T>(iv[geom_tmp]) - d1 * R6_tmp;
      geom_tmp = 3 * i + 2;
      b_R6[geom_tmp] = c_r * static_cast<real_T>(iv[geom_tmp]) - d2 * R6_tmp;
    }
    __m128d r4;
    r1 = _mm_loadu_pd(&info.inertia_about_origin[0]);
    r2 = _mm_loadu_pd(&b_r.f1[0]);
    r3 = _mm_loadu_pd(&b_R6[0]);
    d = masses[k];
    r4 = _mm_set1_pd(d);
    _mm_storeu_pd(&info.inertia_about_origin[0],
                  _mm_add_pd(_mm_add_pd(r1, r2), _mm_mul_pd(r4, r3)));
    r1 = _mm_loadu_pd(&info.inertia_about_origin[2]);
    r2 = _mm_loadu_pd(&b_r.f1[2]);
    r3 = _mm_loadu_pd(&b_R6[2]);
    _mm_storeu_pd(&info.inertia_about_origin[2],
                  _mm_add_pd(_mm_add_pd(r1, r2), _mm_mul_pd(r4, r3)));
    r1 = _mm_loadu_pd(&info.inertia_about_origin[4]);
    r2 = _mm_loadu_pd(&b_r.f1[4]);
    r3 = _mm_loadu_pd(&b_R6[4]);
    _mm_storeu_pd(&info.inertia_about_origin[4],
                  _mm_add_pd(_mm_add_pd(r1, r2), _mm_mul_pd(r4, r3)));
    r1 = _mm_loadu_pd(&info.inertia_about_origin[6]);
    r2 = _mm_loadu_pd(&b_r.f1[6]);
    r3 = _mm_loadu_pd(&b_R6[6]);
    _mm_storeu_pd(&info.inertia_about_origin[6],
                  _mm_add_pd(_mm_add_pd(r1, r2), _mm_mul_pd(r4, r3)));
    info.inertia_about_origin[8] =
        (info.inertia_about_origin[8] + b_r.f1[8]) + d * b_R6[8];
  }
  b_r.f1[0] = 0.0;
  b_r.f1[3] = -info.center_of_gravity_b[2];
  b_r.f1[6] = info.center_of_gravity_b[1];
  b_r.f1[1] = info.center_of_gravity_b[2];
  b_r.f1[4] = 0.0;
  b_r.f1[7] = -info.center_of_gravity_b[0];
  b_r.f1[2] = -info.center_of_gravity_b[1];
  b_r.f1[5] = info.center_of_gravity_b[0];
  b_r.f1[8] = 0.0;
  for (int32_T i{0}; i < 3; i++) {
    MRB[6 * i] = m * static_cast<real_T>(iv[3 * i]);
    d = b_r.f1[3 * i];
    geom_tmp = 6 * (i + 3);
    MRB[geom_tmp] = -m * d;
    MRB[6 * i + 3] = m * d;
    MRB[geom_tmp + 3] = info.inertia_about_origin[3 * i];
    MRB_tmp = 3 * i + 1;
    MRB[6 * i + 1] = m * static_cast<real_T>(iv[MRB_tmp]);
    d = b_r.f1[MRB_tmp];
    MRB[geom_tmp + 1] = -m * d;
    MRB[6 * i + 4] = m * d;
    MRB[geom_tmp + 4] = info.inertia_about_origin[MRB_tmp];
    MRB_tmp = 3 * i + 2;
    MRB[6 * i + 2] = m * static_cast<real_T>(iv[MRB_tmp]);
    d = b_r.f1[MRB_tmp];
    MRB[geom_tmp + 2] = -m * d;
    MRB[6 * i + 5] = m * d;
    MRB[geom_tmp + 5] = info.inertia_about_origin[MRB_tmp];
  }
  for (int32_T i{0}; i < 6; i++) {
    for (MRB_tmp = 0; MRB_tmp < 6; MRB_tmp++) {
      geom_tmp = MRB_tmp + 6 * i;
      b_dv[geom_tmp] = 0.5 * (MRB[geom_tmp] + MRB[i + 6 * MRB_tmp]);
    }
  }
  std::copy(&b_dv[0], &b_dv[36], &MRB[0]);
  info.mass_total = m;
  info.dry_mass_kg = m;
  info.water_mass_kg = 0.0;
}

void rhs_rigid_body_matrix(const xc_struct_T &geom, const bd_struct_T &P,
                           real_T MRB[36])
{
  cell_wrap_14 Ilocal[11];
  cell_wrap_14 R6[11];
  cell_wrap_14 b_r;
  real_T b_dv[36];
  real_T r[33];
  real_T masses[11];
  real_T I_O[9];
  real_T b_R6[9];
  real_T c_geom[9];
  real_T rg[3];
  real_T d;
  real_T m;
  int32_T MRB_tmp;
  int32_T geom_tmp;
  //  MASS_PROPERTIES 计算整艇质量、重心、惯量和刚体质量矩阵。
  //  各部件局部惯量经旋转和平行轴定理换算到固定艇体原点 Ob。
  //  可选water来自统一舱水质量属性模型；旧活塞不额外增加质量。
  //  不传water的机构惯性反作用内部调用仍只处理原固定/收放部件。
  //  此文件只计算惯性，排水体积与浮心在独立浮力文件计算。
  masses[0] = P.mass.hull;
  masses[1] = P.mass.front_arm;
  masses[2] = P.mass.front_wing;
  masses[3] = P.mass.rear_arm;
  masses[4] = P.mass.rear_wing;
  masses[5] = P.mass.prop;
  masses[6] = P.midwing.mass_each;
  masses[7] = P.midwing.mass_each;
  masses[8] = 0.0;
  masses[9] = 0.0;
  masses[10] = P.fixed_prop.mass_kg;
  r[0] = P.mass.hull_cg_b[0];
  r[3] = geom.r_fa[0];
  r[6] = geom.r_fw[0];
  r[9] = geom.r_ra[0];
  r[12] = geom.r_rw[0];
  r[15] = geom.r_prop[0];
  r[18] = geom.r_mid_port[0];
  r[21] = geom.r_mid_starboard[0];
  r[24] = P.piston.front_position_b[0];
  r[27] = P.piston.rear_position_b[0];
  r[30] = geom.r_fixed_prop[0];
  r[1] = P.mass.hull_cg_b[1];
  r[4] = geom.r_fa[1];
  r[7] = geom.r_fw[1];
  r[10] = geom.r_ra[1];
  r[13] = geom.r_rw[1];
  r[16] = geom.r_prop[1];
  r[19] = geom.r_mid_port[1];
  r[22] = geom.r_mid_starboard[1];
  r[25] = P.piston.front_position_b[1];
  r[28] = P.piston.rear_position_b[1];
  r[31] = geom.r_fixed_prop[1];
  r[2] = P.mass.hull_cg_b[2];
  r[5] = geom.r_fa[2];
  r[8] = geom.r_fw[2];
  r[11] = geom.r_ra[2];
  r[14] = geom.r_rw[2];
  r[17] = geom.r_prop[2];
  r[20] = geom.r_mid_port[2];
  r[23] = geom.r_mid_starboard[2];
  r[26] = P.piston.front_position_b[2];
  r[29] = P.piston.rear_position_b[2];
  r[32] = geom.r_fixed_prop[2];
  std::memset(&b_r.f1[0], 0, 9U * sizeof(real_T));
  b_r.f1[0] = 1.0;
  b_r.f1[4] = 1.0;
  b_r.f1[8] = 1.0;
  R6[0] = b_r;
  R6[8] = b_r;
  R6[9] = b_r;
  for (int32_T i{0}; i < 9; i++) {
    Ilocal[8].f1[i] = geom.R_f_arm[i];
    Ilocal[9].f1[i] = geom.R_wf[i];
    Ilocal[10].f1[i] = geom.R_r_arm[i];
    R6[4].f1[i] = geom.R_wr[i];
    R6[5].f1[i] = geom.R_prop[i];
    R6[6].f1[i] = geom.R_mid_port[i];
    R6[7].f1[i] = geom.R_mid_starboard[i];
    R6[10].f1[i] = geom.R_fixed_prop[i];
    Ilocal[0].f1[i] = P.mass.inertia_body[i];
    Ilocal[1].f1[i] = P.mass.inertia_front_arm[i];
    Ilocal[2].f1[i] = P.mass.inertia_front_wing[i];
    Ilocal[3].f1[i] = P.mass.inertia_rear_arm[i];
    Ilocal[4].f1[i] = P.mass.inertia_rear_wing[i];
    Ilocal[5].f1[i] = P.mass.inertia_prop[i];
    d = P.mass.inertia_midwing[i];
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
    Ilocal[10].f1[i] = P.fixed_prop.inertia_b[i];
  }
  m = coder::d_sumColumnB(masses);
  for (int32_T i{0}; i < 3; i++) {
    d = 0.0;
    for (MRB_tmp = 0; MRB_tmp < 11; MRB_tmp++) {
      d += r[i + 3 * MRB_tmp] * masses[MRB_tmp];
    }
    rg[i] = d / m;
  }
  for (int32_T k{0}; k < 11; k++) {
    __m128d r1;
    __m128d r2;
    __m128d r3;
    real_T b_geom[9];
    real_T R6_tmp;
    real_T c_r;
    real_T d1;
    real_T d2;
    real_T d3;
    real_T d4;
    real_T d5;
    real_T d6;
    for (int32_T i{0}; i < 3; i++) {
      d = R6[k].f1[i];
      d1 = R6[k].f1[i + 3];
      d2 = R6[k].f1[i + 6];
      for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
        b_R6[i + 3 * MRB_tmp] = (d * Ilocal[k].f1[3 * MRB_tmp] +
                                 d1 * Ilocal[k].f1[3 * MRB_tmp + 1]) +
                                d2 * Ilocal[k].f1[3 * MRB_tmp + 2];
      }
      d = b_R6[i];
      d1 = b_R6[i + 3];
      d2 = b_R6[i + 6];
      for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
        b_r.f1[i + 3 * MRB_tmp] =
            (d * R6[k].f1[MRB_tmp] + d1 * R6[k].f1[MRB_tmp + 3]) +
            d2 * R6[k].f1[MRB_tmp + 6];
      }
    }
    if (k + 1 == 3) {
      for (int32_T i{0}; i < 3; i++) {
        d = geom.R_wfl[i];
        d1 = geom.R_wfr[i];
        d2 = geom.R_wfl[i + 3];
        c_r = geom.R_wfr[i + 3];
        R6_tmp = geom.R_wfl[i + 6];
        d3 = geom.R_wfr[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          d4 = Ilocal[2].f1[3 * MRB_tmp];
          d5 = d * d4;
          d6 = d1 * d4;
          d4 = Ilocal[2].f1[3 * MRB_tmp + 1];
          d5 += d2 * d4;
          d6 += c_r * d4;
          d4 = Ilocal[2].f1[3 * MRB_tmp + 2];
          d5 += R6_tmp * d4;
          d6 += d3 * d4;
          geom_tmp = i + 3 * MRB_tmp;
          b_geom[geom_tmp] = d6;
          b_R6[geom_tmp] = d5;
        }
        d = b_R6[i];
        d1 = b_R6[i + 3];
        d2 = b_R6[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          c_geom[i + 3 * MRB_tmp] =
              (d * geom.R_wfl[MRB_tmp] + d1 * geom.R_wfl[MRB_tmp + 3]) +
              d2 * geom.R_wfl[MRB_tmp + 6];
        }
        d = b_geom[i];
        d1 = b_geom[i + 3];
        d2 = b_geom[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          b_R6[i + 3 * MRB_tmp] =
              (d * geom.R_wfr[MRB_tmp] + d1 * geom.R_wfr[MRB_tmp + 3]) +
              d2 * geom.R_wfr[MRB_tmp + 6];
        }
      }
      r1 = _mm_loadu_pd(&c_geom[0]);
      r2 = _mm_loadu_pd(&b_R6[0]);
      r3 = _mm_set1_pd(0.5);
      _mm_storeu_pd(&b_r.f1[0], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[2]);
      r2 = _mm_loadu_pd(&b_R6[2]);
      _mm_storeu_pd(&b_r.f1[2], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[4]);
      r2 = _mm_loadu_pd(&b_R6[4]);
      _mm_storeu_pd(&b_r.f1[4], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[6]);
      r2 = _mm_loadu_pd(&b_R6[6]);
      _mm_storeu_pd(&b_r.f1[6], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      b_r.f1[8] = 0.5 * (c_geom[8] + b_R6[8]);
    }
    if (k + 1 == 5) {
      for (int32_T i{0}; i < 3; i++) {
        d = geom.R_wrl[i];
        d1 = geom.R_wrr[i];
        d2 = geom.R_wrl[i + 3];
        c_r = geom.R_wrr[i + 3];
        R6_tmp = geom.R_wrl[i + 6];
        d3 = geom.R_wrr[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          d4 = Ilocal[4].f1[3 * MRB_tmp];
          d5 = d * d4;
          d6 = d1 * d4;
          d4 = Ilocal[4].f1[3 * MRB_tmp + 1];
          d5 += d2 * d4;
          d6 += c_r * d4;
          d4 = Ilocal[4].f1[3 * MRB_tmp + 2];
          d5 += R6_tmp * d4;
          d6 += d3 * d4;
          geom_tmp = i + 3 * MRB_tmp;
          b_geom[geom_tmp] = d6;
          b_R6[geom_tmp] = d5;
        }
        d = b_R6[i];
        d1 = b_R6[i + 3];
        d2 = b_R6[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          c_geom[i + 3 * MRB_tmp] =
              (d * geom.R_wrl[MRB_tmp] + d1 * geom.R_wrl[MRB_tmp + 3]) +
              d2 * geom.R_wrl[MRB_tmp + 6];
        }
        d = b_geom[i];
        d1 = b_geom[i + 3];
        d2 = b_geom[i + 6];
        for (MRB_tmp = 0; MRB_tmp < 3; MRB_tmp++) {
          b_R6[i + 3 * MRB_tmp] =
              (d * geom.R_wrr[MRB_tmp] + d1 * geom.R_wrr[MRB_tmp + 3]) +
              d2 * geom.R_wrr[MRB_tmp + 6];
        }
      }
      r1 = _mm_loadu_pd(&c_geom[0]);
      r2 = _mm_loadu_pd(&b_R6[0]);
      r3 = _mm_set1_pd(0.5);
      _mm_storeu_pd(&b_r.f1[0], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[2]);
      r2 = _mm_loadu_pd(&b_R6[2]);
      _mm_storeu_pd(&b_r.f1[2], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[4]);
      r2 = _mm_loadu_pd(&b_R6[4]);
      _mm_storeu_pd(&b_r.f1[4], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      r1 = _mm_loadu_pd(&c_geom[6]);
      r2 = _mm_loadu_pd(&b_R6[6]);
      _mm_storeu_pd(&b_r.f1[6], _mm_mul_pd(r3, _mm_add_pd(r1, r2)));
      b_r.f1[8] = 0.5 * (c_geom[8] + b_R6[8]);
    }
    d = r[3 * k];
    d1 = r[3 * k + 1];
    d2 = r[3 * k + 2];
    c_r = (d * d + d1 * d1) + d2 * d2;
    for (int32_T i{0}; i < 3; i++) {
      R6_tmp = r[i + 3 * k];
      b_R6[3 * i] = c_r * static_cast<real_T>(iv[3 * i]) - d * R6_tmp;
      geom_tmp = 3 * i + 1;
      b_R6[geom_tmp] = c_r * static_cast<real_T>(iv[geom_tmp]) - d1 * R6_tmp;
      geom_tmp = 3 * i + 2;
      b_R6[geom_tmp] = c_r * static_cast<real_T>(iv[geom_tmp]) - d2 * R6_tmp;
    }
    __m128d r4;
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
  b_r.f1[3] = -rg[2];
  b_r.f1[6] = rg[1];
  b_r.f1[1] = rg[2];
  b_r.f1[4] = 0.0;
  b_r.f1[7] = -rg[0];
  b_r.f1[2] = -rg[1];
  b_r.f1[5] = rg[0];
  b_r.f1[8] = 0.0;
  for (int32_T i{0}; i < 3; i++) {
    MRB[6 * i] = m * static_cast<real_T>(iv[3 * i]);
    d = b_r.f1[3 * i];
    geom_tmp = 6 * (i + 3);
    MRB[geom_tmp] = -m * d;
    MRB[6 * i + 3] = m * d;
    MRB[geom_tmp + 3] = I_O[3 * i];
    MRB_tmp = 3 * i + 1;
    MRB[6 * i + 1] = m * static_cast<real_T>(iv[MRB_tmp]);
    d = b_r.f1[MRB_tmp];
    MRB[geom_tmp + 1] = -m * d;
    MRB[6 * i + 4] = m * d;
    MRB[geom_tmp + 4] = I_O[MRB_tmp];
    MRB_tmp = 3 * i + 2;
    MRB[6 * i + 2] = m * static_cast<real_T>(iv[MRB_tmp]);
    d = b_r.f1[MRB_tmp];
    MRB[geom_tmp + 2] = -m * d;
    MRB[6 * i + 5] = m * d;
    MRB[geom_tmp + 5] = I_O[MRB_tmp];
  }
  for (int32_T i{0}; i < 6; i++) {
    for (MRB_tmp = 0; MRB_tmp < 6; MRB_tmp++) {
      geom_tmp = MRB_tmp + 6 * i;
      b_dv[geom_tmp] = 0.5 * (MRB[geom_tmp] + MRB[i + 6 * MRB_tmp]);
    }
  }
  std::copy(&b_dv[0], &b_dv[36], &MRB[0]);
}

// End of code generation (rhs_rigid_body_matrix.cpp)
