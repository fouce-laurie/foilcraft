//
// auv_added_mass_compiled.cpp
//
// Code generation for function 'auv_added_mass_compiled'
//

// Include files
#include "auv_added_mass_compiled.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Declarations
static real_T ellipsoid_part(real_T z, const real_T R[9], const real_T r[3],
                             const real_T Q[9], const real_T dimensions[3],
                             const real_T diagonal[6],
                             real_T A_surface_smoothing,
                             real_T A_residual_fraction,
                             boolean_T A_surface_enable, real_T M[36]);

static real_T strip_part(real_T z, const real_T R[9], const real_T r[3],
                         const real_T Q[9], const real_T dimensions[3],
                         real_T axis, const real_T density[6],
                         real_T A_strip_count, real_T A_surface_smoothing,
                         real_T A_residual_fraction, boolean_T A_surface_enable,
                         real_T M[36]);

// Function Definitions
static real_T ellipsoid_part(real_T z, const real_T R[9], const real_T r[3],
                             const real_T Q[9], const real_T dimensions[3],
                             const real_T diagonal[6],
                             real_T A_surface_smoothing,
                             real_T A_residual_fraction,
                             boolean_T A_surface_enable, real_T M[36])
{
  real_T J[36];
  real_T b[36];
  real_T b_J[36];
  real_T J_tmp[9];
  real_T b_J_tmp[9];
  real_T b_dv[9];
  real_T c_J_tmp[9];
  real_T y[3];
  real_T a;
  real_T d;
  real_T d1;
  real_T v;
  real_T wet;
  int32_T d_J_tmp;
  int32_T k;
  v = R[2];
  d = R[5];
  d1 = R[8];
  for (k = 0; k < 3; k++) {
    y[k] = muDoubleScalarPower(
        ((v * Q[3 * k] + d * Q[3 * k + 1]) + d1 * Q[3 * k + 2]) *
            dimensions[k] / 2.0,
        2.0);
  }
  if (!A_surface_enable) {
    wet = 1.0;
  } else {
    v = muDoubleScalarMax(muDoubleScalarSqrt(coder::d_sumColumnB(y)),
                          A_surface_smoothing / 2.0);
    v = muDoubleScalarMin(
        muDoubleScalarMax(
            ((z + ((r[0] * R[2] + r[1] * R[5]) + r[2] * R[8])) + v) / (2.0 * v),
            0.0),
        1.0);
    wet = v * v * (3.0 - 2.0 * v);
  }
  a = A_residual_fraction + (1.0 - A_residual_fraction) * wet;
  std::memset(&b[0], 0, 36U * sizeof(real_T));
  for (k = 0; k < 6; k++) {
    b[k + 6 * k] = diagonal[k];
  }
  for (int32_T i{0}; i < 3; i++) {
    J_tmp[3 * i] = Q[i];
    J_tmp[3 * i + 1] = Q[i + 3];
    J_tmp[3 * i + 2] = Q[i + 6];
  }
  __m128d b_r;
  __m128d r1;
  b_r = _mm_loadu_pd(&J_tmp[0]);
  r1 = _mm_set1_pd(-1.0);
  _mm_storeu_pd(&b_J_tmp[0], _mm_mul_pd(b_r, r1));
  b_r = _mm_loadu_pd(&J_tmp[2]);
  _mm_storeu_pd(&b_J_tmp[2], _mm_mul_pd(b_r, r1));
  b_r = _mm_loadu_pd(&J_tmp[4]);
  _mm_storeu_pd(&b_J_tmp[4], _mm_mul_pd(b_r, r1));
  b_r = _mm_loadu_pd(&J_tmp[6]);
  _mm_storeu_pd(&b_J_tmp[6], _mm_mul_pd(b_r, r1));
  b_J_tmp[8] = -J_tmp[8];
  b_dv[0] = 0.0;
  b_dv[3] = -r[2];
  b_dv[6] = r[1];
  b_dv[1] = r[2];
  b_dv[4] = 0.0;
  b_dv[7] = -r[0];
  b_dv[2] = -r[1];
  b_dv[5] = r[0];
  b_dv[8] = 0.0;
  for (int32_T i{0}; i < 3; i++) {
    v = b_J_tmp[i];
    d = b_J_tmp[i + 3];
    d1 = b_J_tmp[i + 6];
    for (k = 0; k < 3; k++) {
      c_J_tmp[i + 3 * k] =
          (v * b_dv[3 * k] + d * b_dv[3 * k + 1]) + d1 * b_dv[3 * k + 2];
      J[k + 6 * i] = J_tmp[k + 3 * i];
    }
  }
  for (int32_T i{0}; i < 3; i++) {
    k = 6 * (i + 3);
    J[k] = c_J_tmp[3 * i];
    J[6 * i + 3] = 0.0;
    J[k + 3] = J_tmp[3 * i];
    d_J_tmp = 3 * i + 1;
    J[k + 1] = c_J_tmp[d_J_tmp];
    J[6 * i + 4] = 0.0;
    J[k + 4] = J_tmp[d_J_tmp];
    d_J_tmp = 3 * i + 2;
    J[k + 2] = c_J_tmp[d_J_tmp];
    J[6 * i + 5] = 0.0;
    J[k + 5] = J_tmp[d_J_tmp];
  }
  for (int32_T i{0}; i < 6; i++) {
    for (k = 0; k < 6; k++) {
      v = 0.0;
      for (d_J_tmp = 0; d_J_tmp < 6; d_J_tmp++) {
        v += J[d_J_tmp + 6 * i] * (a * b[d_J_tmp + 6 * k]);
      }
      b_J[i + 6 * k] = v;
    }
    for (k = 0; k < 6; k++) {
      v = 0.0;
      for (d_J_tmp = 0; d_J_tmp < 6; d_J_tmp++) {
        v += b_J[i + 6 * d_J_tmp] * J[d_J_tmp + 6 * k];
      }
      M[i + 6 * k] = v;
    }
  }
  return wet;
}

static real_T strip_part(real_T z, const real_T R[9], const real_T r[3],
                         const real_T Q[9], const real_T dimensions[3],
                         real_T axis, const real_T density[6],
                         real_T A_strip_count, real_T A_surface_smoothing,
                         real_T A_residual_fraction, boolean_T A_surface_enable,
                         real_T M[36])
{
  real_T local[36];
  real_T pair[36];
  real_T S[9];
  real_T b[9];
  real_T point[3];
  real_T section[3];
  real_T d;
  real_T d1;
  real_T ds;
  real_T ds_tmp;
  real_T halfheight;
  real_T j;
  real_T wet;
  int32_T i;
  ds_tmp = dimensions[static_cast<int32_T>(axis) - 1];
  ds = ds_tmp / A_strip_count;
  section[0] = dimensions[0];
  section[1] = dimensions[1];
  section[2] = dimensions[2];
  section[static_cast<int32_T>(axis) - 1] = ds;
  j = R[2];
  d = R[5];
  d1 = R[8];
  for (int32_T k{0}; k < 3; k++) {
    point[k] = muDoubleScalarAbs((j * Q[3 * k] + d * Q[3 * k + 1]) +
                                 d1 * Q[3 * k + 2]) *
               section[k];
  }
  halfheight = coder::d_sumColumnB(point) / 2.0;
  std::memset(&M[0], 0, 36U * sizeof(real_T));
  wet = 0.0;
  i = static_cast<int32_T>(muDoubleScalarCeil(A_strip_count / 2.0));
  for (int32_T k{0}; k < i; k++) {
    __m128d b_r;
    __m128d r1;
    real_T pairwet;
    std::memset(&pair[0], 0, 36U * sizeof(real_T));
    pairwet = 0.0;
    for (int32_T side_index{0}; side_index < 2; side_index++) {
      boolean_T guard1;
      j = static_cast<real_T>(k) + 1.0;
      guard1 = false;
      if (side_index + 1 == 2) {
        j = (A_strip_count + 1.0) - (static_cast<real_T>(k) + 1.0);
        if (!(j == static_cast<real_T>(k) + 1.0)) {
          guard1 = true;
        }
      } else {
        guard1 = true;
      }
      if (guard1) {
        real_T J[36];
        real_T b_J[36];
        real_T b_S[9];
        real_T b_y[9];
        real_T a;
        real_T y;
        int32_T J_tmp;
        int32_T b_j;
        int32_T i2;
        section[0] = 0.0;
        section[1] = 0.0;
        section[2] = 0.0;
        section[static_cast<int32_T>(axis) - 1] =
            ((2.0 * j - 1.0) - A_strip_count) *
            (ds_tmp / (2.0 * A_strip_count));
        j = section[0];
        d = section[1];
        d1 = section[2];
        b_r = _mm_loadu_pd(&Q[0]);
        b_r = _mm_mul_pd(b_r, _mm_set1_pd(j));
        r1 = _mm_loadu_pd(&Q[3]);
        r1 = _mm_mul_pd(r1, _mm_set1_pd(d));
        b_r = _mm_add_pd(b_r, r1);
        r1 = _mm_loadu_pd(&Q[6]);
        r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
        b_r = _mm_add_pd(b_r, r1);
        r1 = _mm_loadu_pd(&r[0]);
        b_r = _mm_add_pd(r1, b_r);
        _mm_storeu_pd(&point[0], b_r);
        point[2] = r[2] + ((Q[2] * j + Q[5] * d) + Q[8] * d1);
        if (!A_surface_enable) {
          j = 1.0;
        } else {
          j = muDoubleScalarMax(halfheight, A_surface_smoothing / 2.0);
          j = muDoubleScalarMin(
              muDoubleScalarMax(((z + ((point[0] * R[2] + point[1] * R[5]) +
                                       point[2] * R[8])) +
                                 j) /
                                    (2.0 * j),
                                0.0),
              1.0);
          j = j * j * (3.0 - 2.0 * j);
        }
        pairwet += j / A_strip_count;
        a = A_residual_fraction + (1.0 - A_residual_fraction) * j;
        std::memset(&local[0], 0, 36U * sizeof(real_T));
        for (b_j = 0; b_j < 6; b_j++) {
          local[b_j + 6 * b_j] = density[b_j];
        }
        for (int32_T i1{0}; i1 <= 34; i1 += 2) {
          b_r = _mm_loadu_pd(&local[i1]);
          _mm_storeu_pd(&local[i1], _mm_mul_pd(_mm_set1_pd(ds), b_r));
        }
        section[0] = 0.0;
        section[1] = 0.0;
        section[static_cast<int32_T>(axis) - 1] = 1.0;
        S[0] = 0.0;
        S[3] = -0.0;
        S[6] = section[1];
        S[1] = 0.0;
        S[4] = 0.0;
        S[7] = -section[0];
        S[2] = -section[1];
        S[5] = section[0];
        S[8] = 0.0;
        y = muDoubleScalarPower(ds, 3.0) / 12.0;
        std::memset(&b[0], 0, 9U * sizeof(real_T));
        b[0] = density[0];
        b[4] = density[1];
        b[8] = density[2];
        for (int32_T i1{0}; i1 < 3; i1++) {
          i2 = static_cast<int32_T>(S[3 * i1]);
          b_j = static_cast<int32_T>(S[3 * i1 + 1]);
          J_tmp = static_cast<int32_T>(S[3 * i1 + 2]);
          for (int32_T i3{0}; i3 < 3; i3++) {
            b_y[i1 + 3 * i3] = (y * static_cast<real_T>(i2) * b[3 * i3] +
                                y * static_cast<real_T>(b_j) * b[3 * i3 + 1]) +
                               y * static_cast<real_T>(J_tmp) * b[3 * i3 + 2];
          }
          j = b_y[i1];
          d = b_y[i1 + 3];
          d1 = b_y[i1 + 6];
          for (i2 = 0; i2 < 3; i2++) {
            b_j = (i1 + 6 * (i2 + 3)) + 3;
            local[b_j] +=
                (j * S[3 * i2] + d * S[3 * i2 + 1]) + d1 * S[3 * i2 + 2];
          }
        }
        for (int32_T i1{0}; i1 < 3; i1++) {
          S[3 * i1] = Q[i1];
          S[3 * i1 + 1] = Q[i1 + 3];
          S[3 * i1 + 2] = Q[i1 + 6];
        }
        b_r = _mm_loadu_pd(&S[0]);
        r1 = _mm_set1_pd(-1.0);
        _mm_storeu_pd(&b[0], _mm_mul_pd(b_r, r1));
        b_r = _mm_loadu_pd(&S[2]);
        _mm_storeu_pd(&b[2], _mm_mul_pd(b_r, r1));
        b_r = _mm_loadu_pd(&S[4]);
        _mm_storeu_pd(&b[4], _mm_mul_pd(b_r, r1));
        b_r = _mm_loadu_pd(&S[6]);
        _mm_storeu_pd(&b[6], _mm_mul_pd(b_r, r1));
        b[8] = -S[8];
        b_y[0] = 0.0;
        b_y[3] = -point[2];
        b_y[6] = point[1];
        b_y[1] = point[2];
        b_y[4] = 0.0;
        b_y[7] = -point[0];
        b_y[2] = -point[1];
        b_y[5] = point[0];
        b_y[8] = 0.0;
        for (int32_T i1{0}; i1 < 3; i1++) {
          j = b[i1];
          d = b[i1 + 3];
          d1 = b[i1 + 6];
          for (i2 = 0; i2 < 3; i2++) {
            b_S[i1 + 3 * i2] =
                (j * b_y[3 * i2] + d * b_y[3 * i2 + 1]) + d1 * b_y[3 * i2 + 2];
            J[i2 + 6 * i1] = S[i2 + 3 * i1];
          }
        }
        for (int32_T i1{0}; i1 < 3; i1++) {
          b_j = 6 * (i1 + 3);
          J[b_j] = b_S[3 * i1];
          J[6 * i1 + 3] = 0.0;
          J[b_j + 3] = S[3 * i1];
          J_tmp = 3 * i1 + 1;
          J[b_j + 1] = b_S[J_tmp];
          J[6 * i1 + 4] = 0.0;
          J[b_j + 4] = S[J_tmp];
          J_tmp = 3 * i1 + 2;
          J[b_j + 2] = b_S[J_tmp];
          J[6 * i1 + 5] = 0.0;
          J[b_j + 5] = S[J_tmp];
        }
        for (int32_T i1{0}; i1 < 6; i1++) {
          for (i2 = 0; i2 < 6; i2++) {
            j = 0.0;
            for (b_j = 0; b_j < 6; b_j++) {
              j += J[b_j + 6 * i1] * (a * local[b_j + 6 * i2]);
            }
            b_J[i1 + 6 * i2] = j;
          }
          for (i2 = 0; i2 < 6; i2++) {
            j = 0.0;
            for (b_j = 0; b_j < 6; b_j++) {
              j += b_J[i1 + 6 * b_j] * J[b_j + 6 * i2];
            }
            b_j = i1 + 6 * i2;
            pair[b_j] += j;
          }
        }
      }
    }
    for (int32_T i1{0}; i1 <= 34; i1 += 2) {
      b_r = _mm_loadu_pd(&M[i1]);
      r1 = _mm_loadu_pd(&pair[i1]);
      _mm_storeu_pd(&M[i1], _mm_add_pd(b_r, r1));
    }
    wet += pairwet;
  }
  return wet;
}

void auv_added_mass_compiled(const real_T eta[6], const qc_struct_T &geom,
                             const ub_struct_T &P, real_T MA[36],
                             real_T parts[504], real_T wet[14])
{
  static const real_T b_dv[9]{1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0};
  static const real_T dv1[9]{1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, -1.0, 0.0};
  static const int8_T b_iv[8]{1, 2, 3, 4, 5, 12, 13, 14};
  static const int8_T pairs[6]{6, 8, 10, 7, 9, 11};
  __m128d r;
  __m128d r1;
  real_T b_MA[36];
  real_T R[9];
  real_T rotation[9];
  real_T density[6];
  real_T b_hinge[3];
  real_T hinge[3];
  real_T primary[3];
  real_T secondary[3];
  real_T A_residual_fraction;
  real_T A_strip_count;
  real_T A_surface_smoothing;
  real_T R_tmp;
  real_T b_R_tmp;
  real_T c_R_tmp;
  real_T d_R_tmp;
  real_T e_R_tmp;
  real_T f_R_tmp;
  real_T g_R_tmp;
  real_T z;
  int32_T b_first;
  int32_T group;
  int32_T i;
  int32_T i3;
  int32_T rod;
  boolean_T A_surface_enable;
  //  AUV_ADDED_MASS Quasi-static component approximation at fixed body origin.
  //  Order: hull, front primary/secondary, rear primary/secondary, FL/FR/RL/RR,
  //  port/starboard side foil, folding/fixed pod, fixed vertical fin.
  //  No legacy whole-vehicle matrix is added. Force-enable switches do not
  //  remove physically present geometry. Unsteady wave, interference and impact
  //  omitted.
  std::memset(&parts[0], 0, 504U * sizeof(real_T));
  std::memset(&wet[0], 0, 14U * sizeof(real_T));
  A_strip_count = P.added_mass.strip_count;
  A_surface_smoothing = P.added_mass.surface_smoothing;
  A_residual_fraction = P.added_mass.residual_fraction;
  A_surface_enable = P.surface.enable;
  z = eta[2] - P.surface.waterline_depth;
  R_tmp = muDoubleScalarCos(eta[5]);
  b_R_tmp = muDoubleScalarSin(eta[4]);
  c_R_tmp = muDoubleScalarCos(eta[3]);
  d_R_tmp = muDoubleScalarSin(eta[5]);
  e_R_tmp = muDoubleScalarSin(eta[3]);
  f_R_tmp = muDoubleScalarCos(eta[4]);
  R[0] = R_tmp * f_R_tmp;
  g_R_tmp = R_tmp * b_R_tmp;
  R[3] = g_R_tmp * e_R_tmp - d_R_tmp * c_R_tmp;
  R[6] = g_R_tmp * c_R_tmp + d_R_tmp * e_R_tmp;
  R[1] = d_R_tmp * f_R_tmp;
  d_R_tmp *= b_R_tmp;
  R[4] = d_R_tmp * e_R_tmp + R_tmp * c_R_tmp;
  R[7] = d_R_tmp * c_R_tmp - R_tmp * e_R_tmp;
  R[2] = -b_R_tmp;
  R[5] = f_R_tmp * e_R_tmp;
  R[8] = f_R_tmp * c_R_tmp;
  secondary[0] = P.geom.hull.L;
  secondary[1] = P.geom.hull.W;
  secondary[2] = P.geom.hull.H;
  wet[0] = ellipsoid_part(
      z, R, P.geom.hull.center_b, b_dv, secondary, P.added_mass.hull_diagonal,
      P.added_mass.surface_smoothing, P.added_mass.residual_fraction,
      P.surface.enable, &parts[0]);
  g_R_tmp = P.env.rho * 3.1415926535897931;
  density[0] = g_R_tmp * 0.0;
  density[4] = g_R_tmp * 0.0;
  density[5] = g_R_tmp * 0.0;
  for (group = 0; group < 2; group++) {
    if (group + 1 == 1) {
      std::copy(&geom.R_f_arm[0], &geom.R_f_arm[9], &rotation[0]);
      R_tmp = P.geom.front.arm.L;
      b_R_tmp = P.geom.front.arm.W;
      c_R_tmp = P.geom.front.arm.H;
      primary[0] = geom.front_hinge_b[0];
      secondary[0] = geom.front_secondary_hinge_b[0];
      primary[1] = geom.front_hinge_b[1];
      secondary[1] = geom.front_secondary_hinge_b[1];
      primary[2] = geom.front_hinge_b[2];
      secondary[2] = geom.front_secondary_hinge_b[2];
      b_first = 1;
    } else {
      std::copy(&geom.R_r_arm[0], &geom.R_r_arm[9], &rotation[0]);
      R_tmp = P.geom.rear.arm.L;
      b_R_tmp = P.geom.rear.arm.W;
      c_R_tmp = P.geom.rear.arm.H;
      primary[0] = geom.rear_hinge_b[0];
      secondary[0] = geom.rear_secondary_hinge_b[0];
      primary[1] = geom.rear_hinge_b[1];
      secondary[1] = geom.rear_secondary_hinge_b[1];
      primary[2] = geom.rear_hinge_b[2];
      secondary[2] = geom.rear_secondary_hinge_b[2];
      b_first = 3;
    }
    e_R_tmp = c_R_tmp / 2.0;
    f_R_tmp = b_R_tmp / 2.0;
    d_R_tmp = b_R_tmp * b_R_tmp - c_R_tmp * c_R_tmp;
    density[1] = g_R_tmp * (e_R_tmp * e_R_tmp);
    density[2] = g_R_tmp * (f_R_tmp * f_R_tmp);
    density[3] = g_R_tmp * (d_R_tmp * d_R_tmp / 128.0);
    for (rod = 0; rod < 2; rod++) {
      real_T arm_L[3];
      hinge[0] = primary[0];
      hinge[1] = primary[1];
      hinge[2] = primary[2];
      if (rod + 1 == 2) {
        hinge[0] = secondary[0];
        hinge[1] = secondary[1];
        hinge[2] = secondary[2];
      }
      arm_L[0] = R_tmp / 2.0;
      r = _mm_loadu_pd(&rotation[0]);
      r = _mm_mul_pd(r, _mm_set1_pd(arm_L[0]));
      r1 = _mm_loadu_pd(&rotation[3]);
      r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
      r = _mm_add_pd(r, r1);
      r1 = _mm_loadu_pd(&rotation[6]);
      r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
      r = _mm_add_pd(r, r1);
      r1 = _mm_loadu_pd(&hinge[0]);
      r = _mm_add_pd(r1, r);
      _mm_storeu_pd(&b_hinge[0], r);
      b_hinge[2] = hinge[2] + ((arm_L[0] * rotation[2] + rotation[5] * 0.0) +
                               rotation[8] * 0.0);
      arm_L[0] = R_tmp;
      arm_L[1] = b_R_tmp;
      arm_L[2] = c_R_tmp;
      i = b_first + rod;
      wet[i] =
          strip_part(z, R, b_hinge, rotation, arm_L, 1.0, density,
                     A_strip_count, A_surface_smoothing, A_residual_fraction,
                     A_surface_enable, &parts[36 * i]);
    }
  }
  density[1] = g_R_tmp * 0.0;
  density[3] = g_R_tmp * 0.0;
  density[5] = g_R_tmp * 0.0;
  for (group = 0; group < 6; group++) {
    if (group + 1 <= 2) {
      b_R_tmp = P.geom.front.wing.chord;
      secondary[0] = P.geom.front.wing.chord;
      secondary[1] = P.geom.front.wing.span / 2.0;
      R_tmp = P.geom.front.wing.thickness;
      secondary[2] = P.geom.front.wing.thickness;
      primary[0] = geom.r_fwl[0];
      primary[1] = geom.r_fwl[1];
      primary[2] = geom.r_fwl[2];
      std::copy(&geom.R_wfl[0], &geom.R_wfl[9], &rotation[0]);
      if (group + 1 == 2) {
        primary[0] = geom.r_fwr[0];
        primary[1] = geom.r_fwr[1];
        primary[2] = geom.r_fwr[2];
        std::copy(&geom.R_wfr[0], &geom.R_wfr[9], &rotation[0]);
      }
    } else if (group + 1 <= 4) {
      b_R_tmp = P.geom.rear.wing.chord;
      secondary[0] = P.geom.rear.wing.chord;
      secondary[1] = P.geom.rear.wing.span / 2.0;
      R_tmp = P.geom.rear.wing.thickness;
      secondary[2] = P.geom.rear.wing.thickness;
      primary[0] = geom.r_rwl[0];
      primary[1] = geom.r_rwl[1];
      primary[2] = geom.r_rwl[2];
      std::copy(&geom.R_wrl[0], &geom.R_wrl[9], &rotation[0]);
      if (group + 1 == 4) {
        primary[0] = geom.r_rwr[0];
        primary[1] = geom.r_rwr[1];
        primary[2] = geom.r_rwr[2];
        std::copy(&geom.R_wrr[0], &geom.R_wrr[9], &rotation[0]);
      }
    } else {
      b_R_tmp = P.geom.midwing.chord;
      secondary[0] = P.geom.midwing.chord;
      secondary[1] = P.geom.midwing.span;
      R_tmp = P.geom.midwing.thickness;
      secondary[2] = P.geom.midwing.thickness;
      primary[0] = geom.r_mid_port[0];
      primary[1] = geom.r_mid_port[1];
      primary[2] = geom.r_mid_port[2];
      std::copy(&geom.R_mid_port[0], &geom.R_mid_port[9], &rotation[0]);
      if (group + 1 == 6) {
        primary[0] = geom.r_mid_starboard[0];
        primary[1] = geom.r_mid_starboard[1];
        primary[2] = geom.r_mid_starboard[2];
        std::copy(&geom.R_mid_starboard[0], &geom.R_mid_starboard[9],
                  &rotation[0]);
      }
    }
    e_R_tmp = R_tmp / 2.0;
    f_R_tmp = b_R_tmp / 2.0;
    density[0] = g_R_tmp * (e_R_tmp * e_R_tmp);
    density[2] = g_R_tmp * (f_R_tmp * f_R_tmp);
    density[4] = g_R_tmp * (muDoubleScalarPower(b_R_tmp, 4.0) / 128.0);
    wet[group + 5] =
        strip_part(z, R, primary, rotation, secondary, 2.0, density,
                   A_strip_count, A_surface_smoothing, A_residual_fraction,
                   A_surface_enable, &parts[36 * (group + 5)]);
  }
  secondary[0] = P.geom.prop.length;
  secondary[1] = P.geom.prop.housing_diameter;
  secondary[2] = P.geom.prop.housing_diameter;
  wet[11] = ellipsoid_part(
      z, R, geom.r_prop, geom.R_prop, secondary, P.added_mass.pod_diagonal,
      P.added_mass.surface_smoothing, P.added_mass.residual_fraction,
      P.surface.enable, &parts[396]);
  secondary[0] = P.fixed_prop.length;
  secondary[1] = P.fixed_prop.housing_diameter;
  secondary[2] = P.fixed_prop.housing_diameter;
  wet[12] = ellipsoid_part(
      z, R, geom.r_fixed_prop, b_dv, secondary, P.added_mass.fixed_pod_diagonal,
      P.added_mass.surface_smoothing, P.added_mass.residual_fraction,
      P.surface.enable, &parts[432]);
  //  Fixed fin local chord x, span y -> body span z, normal -y.
  e_R_tmp = P.added_mass.fin_thickness / 2.0;
  f_R_tmp = P.rudder.chord / 2.0;
  secondary[0] = P.rudder.chord;
  secondary[1] = P.rudder.span;
  secondary[2] = P.added_mass.fin_thickness;
  density[0] = g_R_tmp * (e_R_tmp * e_R_tmp);
  density[1] = g_R_tmp * 0.0;
  density[2] = g_R_tmp * (f_R_tmp * f_R_tmp);
  density[3] = g_R_tmp * 0.0;
  density[4] = g_R_tmp * (muDoubleScalarPower(P.rudder.chord, 4.0) / 128.0);
  density[5] = g_R_tmp * 0.0;
  wet[13] =
      strip_part(z, R, P.rudder.position_b, dv1, secondary, 2.0, density,
                 P.added_mass.strip_count, P.added_mass.surface_smoothing,
                 P.added_mass.residual_fraction, P.surface.enable, &parts[468]);
  std::memset(&MA[0], 0, 36U * sizeof(real_T));
  for (group = 0; group < 14; group++) {
    r = _mm_set1_pd(P.added_mass.component_scale[group]);
    for (i = 0; i < 6; i++) {
      i3 = 6 * i + 36 * group;
      r1 = _mm_loadu_pd(&parts[i3]);
      _mm_storeu_pd(&parts[i3], _mm_mul_pd(r, r1));
      r1 = _mm_loadu_pd(&parts[i3 + 2]);
      _mm_storeu_pd(&parts[i3 + 2], _mm_mul_pd(r, r1));
      r1 = _mm_loadu_pd(&parts[i3 + 4]);
      _mm_storeu_pd(&parts[i3 + 4], _mm_mul_pd(r, r1));
    }
  }
  for (group = 0; group < 3; group++) {
    int8_T i1;
    int8_T i2;
    i1 = pairs[group];
    i2 = pairs[group + 3];
    for (i = 0; i < 6; i++) {
      __m128d r2;
      i3 = 6 * i + 36 * (i1 - 1);
      r = _mm_loadu_pd(&parts[i3]);
      b_first = 6 * i + 36 * (i2 - 1);
      r1 = _mm_loadu_pd(&parts[b_first]);
      r2 = _mm_loadu_pd(&MA[6 * i]);
      _mm_storeu_pd(&MA[6 * i], _mm_add_pd(r2, _mm_add_pd(r, r1)));
      r = _mm_loadu_pd(&parts[i3 + 2]);
      r1 = _mm_loadu_pd(&parts[b_first + 2]);
      rod = 6 * i + 2;
      r2 = _mm_loadu_pd(&MA[rod]);
      _mm_storeu_pd(&MA[rod], _mm_add_pd(r2, _mm_add_pd(r, r1)));
      r = _mm_loadu_pd(&parts[i3 + 4]);
      r1 = _mm_loadu_pd(&parts[b_first + 4]);
      i3 = 6 * i + 4;
      r2 = _mm_loadu_pd(&MA[i3]);
      _mm_storeu_pd(&MA[i3], _mm_add_pd(r2, _mm_add_pd(r, r1)));
    }
  }
  for (group = 0; group < 8; group++) {
    for (i = 0; i < 6; i++) {
      r = _mm_loadu_pd(&MA[6 * i]);
      i3 = 6 * i + 36 * (b_iv[group] - 1);
      r1 = _mm_loadu_pd(&parts[i3]);
      _mm_storeu_pd(&MA[6 * i], _mm_add_pd(r, r1));
      b_first = 6 * i + 2;
      r = _mm_loadu_pd(&MA[b_first]);
      r1 = _mm_loadu_pd(&parts[i3 + 2]);
      _mm_storeu_pd(&MA[b_first], _mm_add_pd(r, r1));
      b_first = 6 * i + 4;
      r = _mm_loadu_pd(&MA[b_first]);
      r1 = _mm_loadu_pd(&parts[i3 + 4]);
      _mm_storeu_pd(&MA[b_first], _mm_add_pd(r, r1));
    }
  }
  for (i = 0; i < 6; i++) {
    for (i3 = 0; i3 < 6; i3++) {
      group = i3 + 6 * i;
      b_MA[group] = (MA[group] + MA[i + 6 * i3]) / 2.0;
    }
  }
  std::copy(&b_MA[0], &b_MA[36], &MA[0]);
}

// End of code generation (auv_added_mass_compiled.cpp)
