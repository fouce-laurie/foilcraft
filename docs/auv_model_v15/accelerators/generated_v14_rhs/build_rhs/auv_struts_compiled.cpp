//
// auv_struts_compiled.cpp
//
// Code generation for function 'auv_struts_compiled'
//

// Include files
#include "auv_struts_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rt_nonfinite.h"
#include "unique.h"
#include "blas.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include <cmath>
#include <cstddef>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void auv_struts_compiled(
    const real_T state[12], const f_struct_T P_geom_front_arm,
    const f_struct_T P_geom_rear_arm, real_T P_env_rho,
    real_T P_buoy_waterline_depth, boolean_T P_surface_enable,
    boolean_T P_transition_strut_drag_enable,
    boolean_T c_P_transition_stowed_shield_en,
    real_T P_transition_strut_CD_axial, real_T P_transition_strut_CD_normal_y,
    real_T P_transition_strut_CD_normal_z, real_T P_transition_strut_area_scale,
    real_T P_fold_delta_min, real_T P_fold_delta_max, const real_T a_nu[6],
    const real_T a_nu_r[6], const xc_struct_T &a_geometry, real_T tau[6])
{
  __m128d r3;
  __m128d r4;
  __m128d r5;
  __m128d r6;
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  coder::array<real_T, 2U> b_knots;
  coder::array<real_T, 2U> knots;
  coder::array<int32_T, 2U> r2;
  cell_wrap_14 rotations[4];
  real_T parts[24];
  real_T positions[12];
  real_T speeds[12];
  real_T mid_tmp[9];
  real_T b_b[6];
  real_T exposure[4];
  real_T F[3];
  real_T areas[3];
  real_T cd[3];
  real_T mid[3];
  real_T n[3];
  real_T slope[3];
  real_T b_dv[2];
  real_T dv1[2];
  real_T absx;
  real_T angles_idx_0;
  real_T angles_idx_1;
  real_T b_absx;
  real_T d;
  real_T r;
  int32_T i;
  int32_T idx;
  int32_T k;
  boolean_T b;
  boolean_T b1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  for (i = 0; i < 6; i++) {
    tau[i] = 0.0;
  }
  std::memset(&parts[0], 0, 24U * sizeof(real_T));
  //  Recover commanded joint angles from actual rotations, including zero
  //  offsets.
  angles_idx_0 =
      muDoubleScalarAtan2(-a_geometry.R_f_arm[6], a_geometry.R_f_arm[0]) -
      P_geom_front_arm.zero_angle;
  angles_idx_1 =
      muDoubleScalarAtan2(-a_geometry.R_r_arm[6], -a_geometry.R_r_arm[0]) -
      P_geom_rear_arm.zero_angle;
  absx = muDoubleScalarMax(1.0, muDoubleScalarAbs(P_fold_delta_min));
  b_absx = muDoubleScalarMax(1.0, muDoubleScalarAbs(P_fold_delta_max));
  b = muDoubleScalarIsInf(absx);
  if (b) {
    r = rtNaN;
  } else {
    std::frexp(absx, &idx);
    r = std::ldexp(1.0, idx - 53);
  }
  d = angles_idx_0;
  if (muDoubleScalarAbs(angles_idx_0 - P_fold_delta_min) <= 8.0 * r) {
    d = P_fold_delta_min;
    angles_idx_0 = P_fold_delta_min;
  }
  b1 = muDoubleScalarIsInf(b_absx);
  if (b1) {
    r = rtNaN;
  } else {
    std::frexp(b_absx, &k);
    r = std::ldexp(1.0, k - 53);
  }
  if (muDoubleScalarAbs(d - P_fold_delta_max) <= 8.0 * r) {
    angles_idx_0 = P_fold_delta_max;
  }
  if (b) {
    r = rtNaN;
  } else {
    std::frexp(absx, &idx);
    r = std::ldexp(1.0, idx - 53);
  }
  d = angles_idx_1;
  if (muDoubleScalarAbs(angles_idx_1 - P_fold_delta_min) <= 8.0 * r) {
    d = P_fold_delta_min;
    angles_idx_1 = P_fold_delta_min;
  }
  if (b1) {
    r = rtNaN;
  } else {
    std::frexp(b_absx, &k);
    r = std::ldexp(1.0, k - 53);
  }
  if (muDoubleScalarAbs(d - P_fold_delta_max) <= 8.0 * r) {
    angles_idx_1 = P_fold_delta_max;
  }
  //  Effective exposed fraction of a mechanism sheltered when stowed.
  //  End conditions follow the hardware description; intermediate smoothstep
  //  is an explicit uncalibrated approximation until slot/CAD exposure is
  //  known.
  if (!c_P_transition_stowed_shield_en) {
    r = 1.0;
    absx = 1.0;
  } else {
    b_absx = muDoubleScalarMax(P_fold_delta_max - P_fold_delta_min,
                               2.2204460492503131E-16);
    absx = muDoubleScalarMin(
        muDoubleScalarMax((angles_idx_0 - P_fold_delta_min) / b_absx, 0.0),
        1.0);
    r = absx * absx * (3.0 - 2.0 * absx);
    absx = muDoubleScalarMin(
        muDoubleScalarMax((angles_idx_1 - P_fold_delta_min) / b_absx, 0.0),
        1.0);
    absx = absx * absx * (3.0 - 2.0 * absx);
  }
  //  Effective exposed fraction of a mechanism sheltered when stowed.
  //  End conditions follow the hardware description; intermediate smoothstep
  //  is an explicit uncalibrated approximation until slot/CAD exposure is
  //  known.
  exposure[0] = r;
  exposure[1] = r;
  exposure[2] = absx;
  exposure[3] = absx;
  if (P_transition_strut_drag_enable) {
    __m128d b_r;
    __m128d r1;
    f_struct_T arms[4];
    arms[0] = P_geom_front_arm;
    arms[1] = P_geom_front_arm;
    arms[2] = P_geom_rear_arm;
    arms[3] = P_geom_rear_arm;
    for (i = 0; i < 9; i++) {
      d = a_geometry.R_f_arm[i];
      rotations[0].f1[i] = d;
      rotations[1].f1[i] = d;
      d = a_geometry.R_r_arm[i];
      rotations[2].f1[i] = d;
      rotations[3].f1[i] = d;
    }
    n[0] = P_geom_front_arm.L / 2.0;
    areas[0] = P_geom_rear_arm.L / 2.0;
    b_r = _mm_loadu_pd(&a_geometry.r_fa[0]);
    _mm_storeu_pd(&positions[0], b_r);
    b_r = _mm_loadu_pd(&a_geometry.R_f_arm[0]);
    b_r = _mm_mul_pd(b_r, _mm_set1_pd(n[0]));
    r1 = _mm_loadu_pd(&a_geometry.R_f_arm[3]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
    b_r = _mm_add_pd(b_r, r1);
    r1 = _mm_loadu_pd(&a_geometry.R_f_arm[6]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
    b_r = _mm_add_pd(b_r, r1);
    r1 = _mm_loadu_pd(&a_geometry.front_secondary_hinge_b[0]);
    b_r = _mm_add_pd(r1, b_r);
    _mm_storeu_pd(&positions[3], b_r);
    b_r = _mm_loadu_pd(&a_geometry.r_ra[0]);
    _mm_storeu_pd(&positions[6], b_r);
    b_r = _mm_loadu_pd(&a_geometry.R_r_arm[0]);
    b_r = _mm_mul_pd(b_r, _mm_set1_pd(areas[0]));
    r1 = _mm_loadu_pd(&a_geometry.R_r_arm[3]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
    b_r = _mm_add_pd(b_r, r1);
    r1 = _mm_loadu_pd(&a_geometry.R_r_arm[6]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
    b_r = _mm_add_pd(b_r, r1);
    r1 = _mm_loadu_pd(&a_geometry.rear_secondary_hinge_b[0]);
    b_r = _mm_add_pd(r1, b_r);
    _mm_storeu_pd(&positions[9], b_r);
    b_r = _mm_loadu_pd(&a_geometry.rdot_fa[0]);
    _mm_storeu_pd(&speeds[0], b_r);
    _mm_storeu_pd(&speeds[3], b_r);
    b_r = _mm_loadu_pd(&a_geometry.rdot_ra[0]);
    _mm_storeu_pd(&speeds[6], b_r);
    _mm_storeu_pd(&speeds[9], b_r);
    positions[2] = a_geometry.r_fa[2];
    positions[5] =
        a_geometry.front_secondary_hinge_b[2] +
        ((n[0] * a_geometry.R_f_arm[2] + a_geometry.R_f_arm[5] * 0.0) +
         a_geometry.R_f_arm[8] * 0.0);
    positions[8] = a_geometry.r_ra[2];
    positions[11] =
        a_geometry.rear_secondary_hinge_b[2] +
        ((areas[0] * a_geometry.R_r_arm[2] + a_geometry.R_r_arm[5] * 0.0) +
         a_geometry.R_r_arm[8] * 0.0);
    d = a_geometry.rdot_fa[2];
    speeds[2] = d;
    speeds[5] = d;
    d = a_geometry.rdot_ra[2];
    speeds[8] = d;
    speeds[11] = d;
    for (int32_T j{0}; j < 4; j++) {
      if (exposure[j] > 0.0) {
        real_T n_tmp;
        //  矩形杆三个方向的分布阻力：在湿截面和速度变号处分段三点高斯积分。
        for (i = 0; i < 6; i++) {
          b_b[i] = 0.0;
        }
        n_tmp = arms[j].L;
        n[0] = n_tmp;
        b_absx = arms[j].W;
        n[1] = b_absx;
        r = arms[j].H;
        n[2] = r;
        if (!muDoubleScalarIsNaN(n_tmp)) {
          idx = 1;
        } else {
          boolean_T exitg1;
          idx = 0;
          k = 2;
          exitg1 = false;
          while ((!exitg1) && (k < 4)) {
            if (!muDoubleScalarIsNaN(n[k - 1])) {
              idx = k;
              exitg1 = true;
            } else {
              k++;
            }
          }
        }
        if (idx == 0) {
          absx = arms[j].L;
        } else {
          absx = n[idx - 1];
          i = idx + 1;
          for (k = i; k < 4; k++) {
            d = n[k - 1];
            if (absx > d) {
              absx = d;
            }
          }
        }
        if ((!(absx <= 0.0)) && (!(P_transition_strut_area_scale <= 0.0))) {
          real_T a;
          real_T c_b;
          real_T d1;
          real_T d2;
          real_T depth;
          real_T depth_slope;
          absx = muDoubleScalarCos(state[4]);
          n[0] = -muDoubleScalarSin(state[4]);
          n[1] = absx * muDoubleScalarSin(state[3]);
          n[2] = absx * muDoubleScalarCos(state[3]);
          n_t = (ptrdiff_t)3;
          incx_t = (ptrdiff_t)1;
          incy_t = (ptrdiff_t)1;
          absx = ddot(&n_t, &n[0], &incx_t, &positions[3 * j], &incy_t);
          depth = (state[2] + absx) - P_buoy_waterline_depth;
          n_t = (ptrdiff_t)3;
          incx_t = (ptrdiff_t)1;
          incy_t = (ptrdiff_t)1;
          absx = ddot(&n_t, &n[0], &incx_t, &rotations[j].f1[0], &incy_t);
          depth_slope = n_tmp * absx;
          n_t = (ptrdiff_t)3;
          incx_t = (ptrdiff_t)1;
          incy_t = (ptrdiff_t)1;
          absx = ddot(&n_t, &n[0], &incx_t, &rotations[j].f1[3], &incy_t);
          a = muDoubleScalarAbs(absx) * b_absx / 2.0;
          n_t = (ptrdiff_t)3;
          incx_t = (ptrdiff_t)1;
          incy_t = (ptrdiff_t)1;
          absx = ddot(&n_t, &n[0], &incx_t, &rotations[j].f1[6], &incy_t);
          c_b = muDoubleScalarAbs(absx) * r / 2.0;
          for (i = 0; i < 3; i++) {
            mid_tmp[3 * i] = rotations[j].f1[i];
            mid_tmp[3 * i + 1] = rotations[j].f1[i + 3];
            mid_tmp[3 * i + 2] = rotations[j].f1[i + 6];
          }
          i = 3 * j + 2;
          d = positions[i];
          k = 3 * j + 1;
          d1 = positions[k];
          d2 = positions[3 * j];
          absx = speeds[i];
          angles_idx_0 =
              (a_nu_r[0] + (d * a_nu[4] - d1 * a_nu[5])) + speeds[3 * j];
          d = (a_nu_r[1] + (d2 * a_nu[5] - d * a_nu[3])) + speeds[k];
          d1 = (a_nu_r[2] + (d1 * a_nu[3] - d2 * a_nu[4])) + absx;
          b_r = _mm_loadu_pd(&mid_tmp[0]);
          b_r = _mm_mul_pd(b_r, _mm_set1_pd(angles_idx_0));
          r1 = _mm_loadu_pd(&mid_tmp[3]);
          r1 = _mm_mul_pd(r1, _mm_set1_pd(d));
          b_r = _mm_add_pd(b_r, r1);
          r1 = _mm_loadu_pd(&mid_tmp[6]);
          r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
          b_r = _mm_add_pd(b_r, r1);
          _mm_storeu_pd(&mid[0], b_r);
          mid[2] =
              (mid_tmp[2] * angles_idx_0 + mid_tmp[5] * d) + mid_tmp[8] * d1;
          d = rotations[j].f1[2];
          d1 = rotations[j].f1[1];
          n[0] = n_tmp * (d * a_nu[4] - d1 * a_nu[5]);
          d2 = rotations[j].f1[0];
          n[1] = n_tmp * (d2 * a_nu[5] - d * a_nu[3]);
          n[2] = n_tmp * (d1 * a_nu[3] - d2 * a_nu[4]);
          b_r = _mm_loadu_pd(&speeds[3 * j]);
          r1 = _mm_loadu_pd(&n[0]);
          _mm_storeu_pd(&n[0],
                        _mm_add_pd(r1, _mm_mul_pd(_mm_set1_pd(2.0), b_r)));
          n[2] += 2.0 * absx;
          d = n[0];
          d1 = n[1];
          d2 = n[2];
          b_r = _mm_loadu_pd(&mid_tmp[0]);
          b_r = _mm_mul_pd(b_r, _mm_set1_pd(d));
          r1 = _mm_loadu_pd(&mid_tmp[3]);
          r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
          b_r = _mm_add_pd(b_r, r1);
          r1 = _mm_loadu_pd(&mid_tmp[6]);
          r1 = _mm_mul_pd(r1, _mm_set1_pd(d2));
          b_r = _mm_add_pd(b_r, r1);
          _mm_storeu_pd(&slope[0], b_r);
          slope[2] = (mid_tmp[2] * d + mid_tmp[5] * d1) + mid_tmp[8] * d2;
          knots.set_size(1, 2);
          knots[0] = -0.5;
          knots[1] = 0.5;
          if (P_surface_enable && (depth_slope != 0.0)) {
            knots.set_size(1, 6);
            knots[0] = -0.5;
            knots[1] = 0.5;
            knots[2] = ((-a - c_b) - depth) / depth_slope;
            knots[3] = ((-a + c_b) - depth) / depth_slope;
            knots[4] = ((a - c_b) - depth) / depth_slope;
            knots[5] = ((a + c_b) - depth) / depth_slope;
          }
          if (slope[0] != 0.0) {
            idx = knots.size(1) + 1;
            knots.set_size(1, knots.size(1) + 1);
            knots[idx - 1] = -mid[0] / slope[0];
          }
          if (slope[1] != 0.0) {
            idx = knots.size(1) + 1;
            knots.set_size(1, knots.size(1) + 1);
            knots[idx - 1] = -mid[1] / slope[1];
          }
          if (slope[2] != 0.0) {
            idx = knots.size(1) + 1;
            knots.set_size(1, knots.size(1) + 1);
            knots[idx - 1] = -mid[2] / slope[2];
          }
          idx = knots.size(1);
          k = 0;
          for (i = 0; i < idx; i++) {
            d = knots[i];
            if ((d >= -0.5) && (d <= 0.5)) {
              k++;
            }
          }
          r2.set_size(1, k);
          k = 0;
          for (i = 0; i < idx; i++) {
            d = knots[i];
            if ((d >= -0.5) && (d <= 0.5)) {
              r2[k] = i;
              k++;
            }
          }
          k = r2.size(1);
          b_knots.set_size(1, r2.size(1));
          for (i = 0; i < k; i++) {
            b_knots[i] = knots[r2[i]];
          }
          coder::unique_vector(b_knots, knots);
          areas[0] = b_absx * r;
          areas[1] = n_tmp * r;
          areas[2] = n_tmp * b_absx;
          cd[0] = P_transition_strut_CD_axial;
          cd[1] = P_transition_strut_CD_normal_y;
          cd[2] = P_transition_strut_CD_normal_z;
          i = knots.size(1);
          if (i - 2 >= 0) {
            r3 = _mm_loadu_pd(&slope[0]);
            r4 = _mm_loadu_pd(&mid[0]);
            r5 = _mm_loadu_pd(&cd[0]);
            r6 = _mm_loadu_pd(&areas[0]);
          }
          for (k = 0; k <= i - 2; k++) {
            real_T half;
            real_T middle;
            d = knots[k + 1];
            d1 = knots[k];
            half = (d - d1) / 2.0;
            middle = (d + d1) / 2.0;
            for (idx = 0; idx < 3; idx++) {
              __m128d r7;
              real_T d_b;
              b_absx = middle +
                       half * (0.7745966692414834 * static_cast<real_T>(idx) -
                               0.7745966692414834);
              absx = 1.0;
              if (P_surface_enable) {
                r = depth + b_absx * depth_slope;
                angles_idx_0 = a;
                d_b = c_b;
                if (a < c_b) {
                  angles_idx_0 = c_b;
                  d_b = a;
                }
                d = angles_idx_0 + d_b;
                if (d == 0.0) {
                  absx = (r >= 0.0);
                } else if (r <= -angles_idx_0 - d_b) {
                  absx = 0.0;
                } else if (!(r >= d)) {
                  if (d_b == 0.0) {
                    absx = muDoubleScalarMin(
                        muDoubleScalarMax(r / (2.0 * angles_idx_0) + 0.5, 0.0),
                        1.0);
                  } else {
                    d1 = muDoubleScalarAbs(r);
                    if (d1 <= angles_idx_0 - d_b) {
                      absx = r / (2.0 * angles_idx_0) + 0.5;
                    } else {
                      angles_idx_1 = d - d1;
                      absx = angles_idx_1 * angles_idx_1 /
                             (8.0 * angles_idx_0 * d_b);
                      if (!(r < 0.0)) {
                        absx = 1.0 - absx;
                      }
                    }
                  }
                }
              }
              angles_idx_0 = -0.5 * P_env_rho * P_transition_strut_area_scale *
                             half * dv[idx] * absx;
              b_r = _mm_add_pd(r4, _mm_mul_pd(_mm_set1_pd(b_absx), r3));
              _mm_storeu_pd(&b_dv[0], b_r);
              dv1[0] = muDoubleScalarAbs(b_dv[0]);
              dv1[1] = muDoubleScalarAbs(b_dv[1]);
              r1 = _mm_loadu_pd(&dv1[0]);
              _mm_storeu_pd(
                  &n[0],
                  _mm_mul_pd(
                      _mm_set1_pd(angles_idx_0),
                      _mm_mul_pd(_mm_mul_pd(_mm_mul_pd(r5, r6), r1), b_r)));
              d = mid[2] + b_absx * slope[2];
              angles_idx_1 = n_tmp * b_absx;
              d_b = b_b[3];
              b_absx = b_b[4];
              r = b_b[5];
              d1 = n[0];
              d2 = n[1];
              d = angles_idx_0 * (P_transition_strut_CD_normal_z * areas[2] *
                                  muDoubleScalarAbs(d) * d);
              b_r = _mm_loadu_pd(&rotations[j].f1[0]);
              r1 = _mm_mul_pd(b_r, _mm_set1_pd(d1));
              r7 = _mm_loadu_pd(&rotations[j].f1[3]);
              r7 = _mm_mul_pd(r7, _mm_set1_pd(d2));
              r1 = _mm_add_pd(r1, r7);
              r7 = _mm_loadu_pd(&rotations[j].f1[6]);
              r7 = _mm_mul_pd(r7, _mm_set1_pd(d));
              r1 = _mm_add_pd(r1, r7);
              _mm_storeu_pd(&F[0], r1);
              b_r = _mm_mul_pd(_mm_set1_pd(angles_idx_1), b_r);
              r7 = _mm_loadu_pd(&positions[3 * j]);
              b_r = _mm_add_pd(r7, b_r);
              _mm_storeu_pd(&n[0], b_r);
              b_r = _mm_loadu_pd(&b_b[0]);
              b_r = _mm_add_pd(b_r, r1);
              _mm_storeu_pd(&b_b[0], b_r);
              angles_idx_0 = rotations[j].f1[2];
              absx = (angles_idx_0 * d1 + rotations[j].f1[5] * d2) +
                     rotations[j].f1[8] * d;
              F[2] = absx;
              n[2] = positions[2 + 3 * j] + angles_idx_1 * angles_idx_0;
              b_b[2] += absx;
              b_b[3] = d_b + (n[1] * F[2] - F[1] * n[2]);
              b_b[4] = b_absx + (F[0] * n[2] - n[0] * F[2]);
              b_b[5] = r + (n[0] * F[1] - F[0] * n[1]);
            }
          }
        }
        b_r = _mm_loadu_pd(&b_b[0]);
        r1 = _mm_set1_pd(exposure[j]);
        _mm_storeu_pd(&parts[6 * j], _mm_mul_pd(r1, b_r));
        b_r = _mm_loadu_pd(&b_b[2]);
        _mm_storeu_pd(&parts[6 * j + 2], _mm_mul_pd(r1, b_r));
        b_r = _mm_loadu_pd(&b_b[4]);
        _mm_storeu_pd(&parts[6 * j + 4], _mm_mul_pd(r1, b_r));
      }
    }
    for (idx = 0; idx < 6; idx++) {
      tau[idx] = parts[idx];
    }
    for (k = 0; k < 3; k++) {
      idx = (k + 1) * 6;
      b_r = _mm_loadu_pd(&tau[0]);
      r1 = _mm_loadu_pd(&parts[idx]);
      _mm_storeu_pd(&tau[0], _mm_add_pd(b_r, r1));
      b_r = _mm_loadu_pd(&tau[2]);
      r1 = _mm_loadu_pd(&parts[idx + 2]);
      _mm_storeu_pd(&tau[2], _mm_add_pd(b_r, r1));
      b_r = _mm_loadu_pd(&tau[4]);
      r1 = _mm_loadu_pd(&parts[idx + 4]);
      _mm_storeu_pd(&tau[4], _mm_add_pd(b_r, r1));
    }
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (auv_struts_compiled.cpp)
