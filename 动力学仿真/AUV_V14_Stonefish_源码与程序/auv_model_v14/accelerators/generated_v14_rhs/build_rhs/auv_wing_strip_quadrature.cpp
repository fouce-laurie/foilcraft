//
// auv_wing_strip_quadrature.cpp
//
// Code generation for function 'auv_wing_strip_quadrature'
//

// Include files
#include "auv_wing_strip_quadrature.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include <cstring>
#include <emmintrin.h>

// Function Declarations
static void polygon_moments(const coder::array<real_T, 2U> &poly, real_T M[15]);

// Function Definitions
static void polygon_moments(const coder::array<real_T, 2U> &poly, real_T M[15])
{
  //  Green's theorem: integral x^p*y^q dA = integral x^(p+1)*y^q dy/(p+1).
  //  Polynomial edge antiderivatives, with no spatial quadrature points.
  std::memset(&M[0], 0, 15U * sizeof(real_T));
  if (poly.size(0) >= 3) {
    int32_T i;
    i = poly.size(0);
    for (int32_T e{0}; e < i; e++) {
      real_T dx;
      real_T dy;
      real_T x;
      real_T y;
      int32_T r;
      r = static_cast<int32_T>(muDoubleScalarRem(
          static_cast<real_T>(e) + 1.0, static_cast<real_T>(poly.size(0))));
      x = poly[e];
      y = poly[e + poly.size(0)];
      dx = poly[r] - x;
      dy = poly[r + poly.size(0)] - y;
      for (int32_T p{0}; p < 5; p++) {
        for (int32_T q{0}; q < 3; q++) {
          if (p + q <= 4) {
            real_T cx;
            real_T edge;
            edge = 0.0;
            cx = 1.0;
            r = p + 1;
            for (int32_T b_i{0}; b_i <= r; b_i++) {
              real_T cy;
              cy = 1.0;
              for (int32_T k{0}; k <= q; k++) {
                int32_T edge_tmp;
                edge_tmp = q - k;
                edge +=
                    cx * cy *
                    muDoubleScalarPower(x, static_cast<real_T>(p - b_i) + 1.0) *
                    muDoubleScalarPower(dx, static_cast<real_T>(b_i)) *
                    muDoubleScalarPower(y, static_cast<real_T>(edge_tmp)) *
                    muDoubleScalarPower(dy, static_cast<real_T>(k)) /
                    (static_cast<real_T>(b_i + k) + 1.0);
                if (k < q) {
                  cy = cy * static_cast<real_T>(edge_tmp) /
                       (static_cast<real_T>(k) + 1.0);
                }
              }
              if (b_i < p + 1) {
                cx = cx * (static_cast<real_T>(p - b_i) + 1.0) /
                     (static_cast<real_T>(b_i) + 1.0);
              }
            }
            r = p + 5 * q;
            M[r] += dy * edge / (static_cast<real_T>(p) + 1.0);
          }
        }
      }
    }
  }
}

void auv_wing_strip_quadrature(real_T c, real_T b, real_T t, const real_T n[3],
                               real_T H, real_T nx, real_T ny, real_T offset,
                               coder::array<real_T, 2U> &points,
                               coder::array<real_T, 1U> &area_weights,
                               coder::array<real_T, 1U> &load_weights,
                               real_T wet_center[2], real_T load_center[2])
{
  coder::array<real_T, 2U> b_transition;
  coder::array<real_T, 2U> out;
  coder::array<real_T, 2U> transition;
  real_T M[15];
  real_T rect[8];
  real_T depth[4];
  real_T cl[2];
  real_T first_area[2];
  real_T first_load[2];
  real_T previous[2];
  real_T a;
  real_T slope_idx_0;
  real_T slope_idx_1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  //  V14 sparse spatial rule; exact polygon area and first load moments.
  //  Coordinates are normalized by chord/span for well-conditioned moments.
  //  Wet thickness fraction is the original clipped linear ramp, not a switch.
  //  offset=0: uniform chord load; offset=+/-0.25: quadratic chord profile.
  //  Area-only nodes preserve geometric moments independently of load nodes.
  //  These nodes carry zero load; each wet cell has just one force sample.
  points.set_size(0, 2);
  area_weights.set_size(0);
  load_weights.set_size(0);
  slope_idx_0 = n[0] * c;
  slope_idx_1 = n[1] * b;
  a = muDoubleScalarAbs(n[2]) * t / 2.0;
  wet_center[0] = rtNaN;
  load_center[0] = rtNaN;
  previous[0] = muDoubleScalarAbs(slope_idx_0);
  wet_center[1] = rtNaN;
  load_center[1] = rtNaN;
  previous[1] = muDoubleScalarAbs(slope_idx_1);
  if (!(H + coder::b_sumColumnB(previous) / 2.0 <= -a)) {
    __m128d r;
    real_T profile_idx_0;
    real_T profile_idx_1;
    real_T total_area;
    real_T total_load;
    int32_T i;
    int32_T profile_idx_2;
    profile_idx_0 = 1.0;
    profile_idx_1 = 0.0;
    profile_idx_2 = 0;
    if (offset != 0.0) {
      profile_idx_0 = 0.75;
      profile_idx_1 = 3.0 * muDoubleScalarSign(offset);
      profile_idx_2 = 3;
    }
    total_area = 0.0;
    total_load = 0.0;
    first_area[0] = 0.0;
    first_load[0] = 0.0;
    first_area[1] = 0.0;
    first_load[1] = 0.0;
    i = static_cast<int32_T>(nx);
    for (int32_T ix{0}; ix < i; ix++) {
      real_T x0;
      real_T x1;
      int32_T i1;
      x0 = ((static_cast<real_T>(ix) + 1.0) - 1.0) / nx - 0.5;
      x1 = (static_cast<real_T>(ix) + 1.0) / nx - 0.5;
      i1 = static_cast<int32_T>(ny);
      if (static_cast<int32_T>(ny) - 1 >= 0) {
        rect[0] = x0;
        rect[1] = x1;
        rect[2] = x1;
        rect[3] = x0;
      }
      for (int32_T iy{0}; iy < i1; iy++) {
        __m128d r1;
        real_T b_y0;
        real_T b_y1;
        real_T dp;
        real_T dp_tmp;
        int32_T i2;
        int32_T idx;
        int32_T k;
        boolean_T b_b;
        boolean_T exitg1;
        b_y0 = ((static_cast<real_T>(iy) + 1.0) - 1.0) / ny - 0.5;
        b_y1 = (static_cast<real_T>(iy) + 1.0) / ny - 0.5;
        rect[4] = b_y0;
        rect[5] = b_y0;
        rect[6] = b_y1;
        rect[7] = b_y1;
        for (i2 = 0; i2 <= 2; i2 += 2) {
          r = _mm_loadu_pd(&rect[i2]);
          r = _mm_mul_pd(r, _mm_set1_pd(slope_idx_0));
          r1 = _mm_loadu_pd(&rect[i2 + 4]);
          r1 = _mm_mul_pd(r1, _mm_set1_pd(slope_idx_1));
          r = _mm_add_pd(r, r1);
          r = _mm_add_pd(_mm_set1_pd(H), r);
          _mm_storeu_pd(&depth[i2], r);
        }
        b_b = !muDoubleScalarIsNaN(depth[0]);
        if (b_b) {
          idx = 1;
        } else {
          idx = 0;
          k = 2;
          exitg1 = false;
          while ((!exitg1) && (k < 5)) {
            if (!muDoubleScalarIsNaN(depth[k - 1])) {
              idx = k;
              exitg1 = true;
            } else {
              k++;
            }
          }
        }
        if (idx == 0) {
          dp = depth[0];
        } else {
          dp = depth[idx - 1];
          i2 = idx + 1;
          for (k = i2; k < 5; k++) {
            dp_tmp = depth[k - 1];
            if (dp < dp_tmp) {
              dp = dp_tmp;
            }
          }
        }
        if (!(dp <= -a)) {
          int32_T i3;
          if (b_b) {
            idx = 1;
          } else {
            idx = 0;
            k = 2;
            exitg1 = false;
            while ((!exitg1) && (k < 5)) {
              if (!muDoubleScalarIsNaN(depth[k - 1])) {
                idx = k;
                exitg1 = true;
              } else {
                k++;
              }
            }
          }
          if (idx == 0) {
            dp = depth[0];
          } else {
            dp = depth[idx - 1];
            i2 = idx + 1;
            for (k = i2; k < 5; k++) {
              dp_tmp = depth[k - 1];
              if (dp > dp_tmp) {
                dp = dp_tmp;
              }
            }
          }
          if (dp >= a) {
            std::memset(&M[0], 0, 15U * sizeof(real_T));
            for (idx = 0; idx < 5; idx++) {
              dp_tmp =
                  (muDoubleScalarPower(x1, static_cast<real_T>(idx) + 1.0) -
                   muDoubleScalarPower(x0, static_cast<real_T>(idx) + 1.0)) /
                  (static_cast<real_T>(idx) + 1.0);
              M[idx] = dp_tmp * (muDoubleScalarPower(b_y1, 1.0) -
                                 muDoubleScalarPower(b_y0, 1.0));
              if (idx + 1 <= 4) {
                M[idx + 5] = dp_tmp *
                             (muDoubleScalarPower(b_y1, 2.0) -
                              muDoubleScalarPower(b_y0, 2.0)) /
                             2.0;
              }
              if (idx + 2 <= 4) {
                M[idx + 10] = dp_tmp *
                              (muDoubleScalarPower(b_y1, 3.0) -
                               muDoubleScalarPower(b_y0, 3.0)) /
                              3.0;
              }
            }
          } else {
            real_T b_dp;
            real_T dc;
            //  Integrate the full-wet polygon and the linear-thickness polygon.
            out.set_size(0, 2);
            previous[0] = rect[3];
            previous[1] = b_y1;
            dp_tmp = H + (rect[3] * slope_idx_0 + b_y1 * slope_idx_1);
            dp = dp_tmp - a;
            for (idx = 0; idx < 4; idx++) {
              b_y0 = rect[idx + 4];
              dc = (H + (rect[idx] * slope_idx_0 + b_y0 * slope_idx_1)) - a;
              if ((dc >= 0.0) != (dp >= 0.0)) {
                b_dp = dp - dc;
                k = out.size(0);
                i2 = out.size(0) + 1;
                transition.set_size(out.size(0) + 1, 2);
                for (i3 = 0; i3 < 2; i3++) {
                  for (int32_T i4{0}; i4 < k; i4++) {
                    transition[i4 + transition.size(0) * i3] =
                        out[i4 + out.size(0) * i3];
                  }
                }
                transition[out.size(0)] =
                    previous[0] + (rect[idx] - previous[0]) * dp / b_dp;
                transition[out.size(0) + transition.size(0)] =
                    previous[1] + (b_y0 - previous[1]) * dp / b_dp;
                out.set_size(i2, 2);
                k = transition.size(0) << 1;
                for (i2 = 0; i2 < k; i2++) {
                  out[i2] = transition[i2];
                }
              }
              if (dc >= 0.0) {
                k = out.size(0);
                i2 = out.size(0) + 1;
                transition.set_size(out.size(0) + 1, 2);
                for (i3 = 0; i3 < 2; i3++) {
                  for (int32_T i4{0}; i4 < k; i4++) {
                    transition[i4 + transition.size(0) * i3] =
                        out[i4 + out.size(0) * i3];
                  }
                }
                transition[out.size(0)] = rect[idx];
                transition[out.size(0) + transition.size(0)] = b_y0;
                out.set_size(i2, 2);
                k = transition.size(0) << 1;
                for (i2 = 0; i2 < k; i2++) {
                  out[i2] = transition[i2];
                }
              }
              previous[0] = rect[idx];
              previous[1] = b_y0;
              dp = dc;
            }
            polygon_moments(out, M);
            if (a > 0.0) {
              real_T T[15];
              out.set_size(0, 2);
              previous[0] = rect[3];
              previous[1] = b_y1;
              dp = dp_tmp - (-a);
              for (idx = 0; idx < 4; idx++) {
                b_y0 = rect[idx + 4];
                dc =
                    (H + (rect[idx] * slope_idx_0 + b_y0 * slope_idx_1)) - (-a);
                if ((dc >= 0.0) != (dp >= 0.0)) {
                  b_dp = dp - dc;
                  k = out.size(0);
                  i2 = out.size(0) + 1;
                  transition.set_size(out.size(0) + 1, 2);
                  for (i3 = 0; i3 < 2; i3++) {
                    for (int32_T i4{0}; i4 < k; i4++) {
                      transition[i4 + transition.size(0) * i3] =
                          out[i4 + out.size(0) * i3];
                    }
                  }
                  transition[out.size(0)] =
                      previous[0] + (rect[idx] - previous[0]) * dp / b_dp;
                  transition[out.size(0) + transition.size(0)] =
                      previous[1] + (b_y0 - previous[1]) * dp / b_dp;
                  out.set_size(i2, 2);
                  k = transition.size(0) << 1;
                  for (i2 = 0; i2 < k; i2++) {
                    out[i2] = transition[i2];
                  }
                }
                if (dc >= 0.0) {
                  k = out.size(0);
                  i2 = out.size(0) + 1;
                  transition.set_size(out.size(0) + 1, 2);
                  for (i3 = 0; i3 < 2; i3++) {
                    for (int32_T i4{0}; i4 < k; i4++) {
                      transition[i4 + transition.size(0) * i3] =
                          out[i4 + out.size(0) * i3];
                    }
                  }
                  transition[out.size(0)] = rect[idx];
                  transition[out.size(0) + transition.size(0)] = b_y0;
                  out.set_size(i2, 2);
                  k = transition.size(0) << 1;
                  for (i2 = 0; i2 < k; i2++) {
                    out[i2] = transition[i2];
                  }
                }
                previous[0] = rect[idx];
                previous[1] = b_y0;
                dp = dc;
              }
              transition.set_size(0, 2);
              if (out.size(0) != 0) {
                dp = out[out.size(0) - 1];
                previous[0] = dp;
                dp_tmp = out[(out.size(0) + out.size(0)) - 1];
                previous[1] = dp_tmp;
                dp = -((H + (dp * slope_idx_0 + dp_tmp * slope_idx_1)) - a);
                i2 = out.size(0);
                for (idx = 0; idx < i2; idx++) {
                  dc = -((H + (out[idx] * slope_idx_0 +
                               out[idx + out.size(0)] * slope_idx_1)) -
                         a);
                  if ((dc >= 0.0) != (dp >= 0.0)) {
                    b_dp = dp - dc;
                    k = transition.size(0);
                    i3 = transition.size(0) + 1;
                    b_transition.set_size(transition.size(0) + 1, 2);
                    for (int32_T i4{0}; i4 < 2; i4++) {
                      for (int32_T i5{0}; i5 < k; i5++) {
                        b_transition[i5 + b_transition.size(0) * i4] =
                            transition[i5 + transition.size(0) * i4];
                      }
                    }
                    b_transition[transition.size(0)] =
                        previous[0] + (out[idx] - previous[0]) * dp / b_dp;
                    b_transition[transition.size(0) + b_transition.size(0)] =
                        previous[1] +
                        (out[idx + out.size(0)] - previous[1]) * dp / b_dp;
                    transition.set_size(i3, 2);
                    k = b_transition.size(0) << 1;
                    for (i3 = 0; i3 < k; i3++) {
                      transition[i3] = b_transition[i3];
                    }
                  }
                  if (dc >= 0.0) {
                    k = transition.size(0);
                    i3 = transition.size(0) + 1;
                    b_transition.set_size(transition.size(0) + 1, 2);
                    for (int32_T i4{0}; i4 < 2; i4++) {
                      for (int32_T i5{0}; i5 < k; i5++) {
                        b_transition[i5 + b_transition.size(0) * i4] =
                            transition[i5 + transition.size(0) * i4];
                      }
                    }
                    b_transition[transition.size(0)] = out[idx];
                    b_transition[transition.size(0) + b_transition.size(0)] =
                        out[idx + out.size(0)];
                    transition.set_size(i3, 2);
                    k = b_transition.size(0) << 1;
                    for (i3 = 0; i3 < k; i3++) {
                      transition[i3] = b_transition[i3];
                    }
                  }
                  previous[0] = out[idx];
                  previous[1] = out[idx + out.size(0)];
                  dp = dc;
                }
              }
              polygon_moments(transition, T);
              dp_tmp = H + a;
              for (idx = 0; idx < 4; idx++) {
                dp = T[idx + 5];
                M[idx] += ((dp_tmp * T[idx] + slope_idx_0 * T[idx + 1]) +
                           slope_idx_1 * dp) /
                          (2.0 * a);
                if (idx + 1 <= 3) {
                  M[idx + 5] += ((dp_tmp * dp + slope_idx_0 * T[idx + 6]) +
                                 slope_idx_1 * T[idx + 10]) /
                                (2.0 * a);
                }
              }
            }
          }
          dp_tmp = 1.0E-16 / (nx * ny);
          if (!(M[0] <= dp_tmp)) {
            dp = (profile_idx_0 * M[0] + profile_idx_1 * M[1]) +
                 static_cast<real_T>(profile_idx_2) * M[2];
            if (!(dp <= dp_tmp)) {
              previous[0] = c * M[1] / M[0];
              previous[1] = b * M[5] / M[0];
              cl[0] = c *
                      ((profile_idx_0 * M[1] + profile_idx_1 * M[2]) +
                       static_cast<real_T>(profile_idx_2) * M[3]) /
                      dp;
              cl[1] = b *
                      ((profile_idx_0 * M[5] + profile_idx_1 * M[6]) +
                       static_cast<real_T>(profile_idx_2) * M[7]) /
                      dp;
              total_area += M[0];
              total_load += dp;
              r = _mm_loadu_pd(&previous[0]);
              r1 = _mm_loadu_pd(&first_area[0]);
              _mm_storeu_pd(&first_area[0],
                            _mm_add_pd(r1, _mm_mul_pd(_mm_set1_pd(M[0]), r)));
              r = _mm_loadu_pd(&cl[0]);
              r1 = _mm_loadu_pd(&first_load[0]);
              _mm_storeu_pd(&first_load[0],
                            _mm_add_pd(r1, _mm_mul_pd(_mm_set1_pd(dp), r)));
              if (offset == 0.0) {
                k = points.size(0);
                i2 = points.size(0) + 1;
                transition.set_size(points.size(0) + 1, 2);
                for (i3 = 0; i3 < 2; i3++) {
                  for (int32_T i4{0}; i4 < k; i4++) {
                    transition[i4 + transition.size(0) * i3] =
                        points[i4 + points.size(0) * i3];
                  }
                }
                transition[points.size(0)] = previous[0];
                transition[points.size(0) + transition.size(0)] = previous[1];
                points.set_size(i2, 2);
                idx = transition.size(0) << 1;
                for (i3 = 0; i3 < idx; i3++) {
                  points[i3] = transition[i3];
                }
                area_weights.set_size(i2);
                area_weights[k] = M[0];
                load_weights.set_size(i2);
                load_weights[k] = dp;
              } else {
                k = points.size(0);
                i2 = points.size(0) + 2;
                transition.set_size(points.size(0) + 2, 2);
                for (i3 = 0; i3 < 2; i3++) {
                  for (int32_T i4{0}; i4 < k; i4++) {
                    transition[i4 + transition.size(0) * i3] =
                        points[i4 + points.size(0) * i3];
                  }
                }
                transition[points.size(0)] = previous[0];
                transition[points.size(0) + transition.size(0)] = previous[1];
                transition[points.size(0) + 1] = cl[0];
                transition[(points.size(0) + transition.size(0)) + 1] = cl[1];
                points.set_size(i2, 2);
                idx = transition.size(0) << 1;
                for (i3 = 0; i3 < idx; i3++) {
                  points[i3] = transition[i3];
                }
                area_weights.set_size(i2);
                area_weights[k] = M[0];
                area_weights[k + 1] = 0.0;
                load_weights.set_size(i2);
                load_weights[k] = 0.0;
                load_weights[k + 1] = dp;
              }
            }
          }
        }
      }
    }
    if (total_area > 0.0) {
      r = _mm_loadu_pd(&first_area[0]);
      _mm_storeu_pd(&wet_center[0], _mm_div_pd(r, _mm_set1_pd(total_area)));
    }
    if (total_load > 0.0) {
      r = _mm_loadu_pd(&first_load[0]);
      _mm_storeu_pd(&load_center[0], _mm_div_pd(r, _mm_set1_pd(total_load)));
    }
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (auv_wing_strip_quadrature.cpp)
