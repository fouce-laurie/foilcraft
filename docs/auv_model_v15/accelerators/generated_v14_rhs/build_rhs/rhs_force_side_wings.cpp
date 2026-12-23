//
// rhs_force_side_wings.cpp
//
// Code generation for function 'rhs_force_side_wings'
//

// Include files
#include "rhs_force_side_wings.h"
#include "auv_foil_batch_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "auv_wing_strip_quadrature.h"
#include "mean.h"
#include "ref.h"
#include "rt_nonfinite.h"
#include "sort.h"
#include "sum.h"
#include "sumMatrixIncludeNaN.h"
#include "unique.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include <algorithm>
#include <emmintrin.h>

// Function Declarations
static real_T auv_foil_surface_quadrature(
    real_T foil_span, real_T foil_chord, real_T foil_thickness,
    const real_T R[9], const real_T normal[3], real_T H,
    boolean_T P_surface_enable, boolean_T P_surface_foil_strip_enable,
    real_T c_P_surface_foil_quadrature_sub, coder::array<real_T, 2U> &points,
    coder::array<real_T, 1U> &weights);

static void foil_wrench(real_T v_origin[3], real_T omega[3], real_T r_cp[3],
                        real_T R_bw[9], real_T foil_span, real_T foil_chord,
                        real_T foil_thickness, real_T foil_area_each,
                        boolean_T foil_area_each_user_override, real_T imm,
                        boolean_T P_surface_enable,
                        boolean_T P_surface_foil_strip_enable,
                        real_T c_P_surface_foil_quadrature_sub,
                        const mb_struct_T &P_execution_side_hydro,
                        const qb_struct_T &P_execution_side_parameters,
                        real_T H, real_T normal[3], real_T tau[6],
                        real_T aux[3]);

// Function Definitions
static real_T auv_foil_surface_quadrature(
    real_T foil_span, real_T foil_chord, real_T foil_thickness,
    const real_T R[9], const real_T normal[3], real_T H,
    boolean_T P_surface_enable, boolean_T P_surface_foil_strip_enable,
    real_T c_P_surface_foil_quadrature_sub, coder::array<real_T, 2U> &points,
    coder::array<real_T, 1U> &weights)
{
  static const real_T bary[9]{
      0.66666666666666663, 0.16666666666666666, 0.16666666666666666,
      0.16666666666666666, 0.66666666666666663, 0.16666666666666666,
      0.16666666666666666, 0.16666666666666666, 0.66666666666666663};
  coder::b_captured_var n;
  coder::captured_var a;
  coder::captured_var b_H;
  coder::array<real_T, 2U> poly;
  coder::array<real_T, 2U> qx;
  coder::array<real_T, 2U> qy;
  coder::array<real_T, 2U> xx;
  coder::array<real_T, 2U> y;
  coder::array<real_T, 1U> a__3;
  real_T rect[8];
  real_T breaks_data[5];
  real_T depth[4];
  real_T v[2];
  real_T w[2];
  real_T dy;
  real_T shared;
  real_T wet;
  int32_T end;
  int32_T i;
  int8_T tmp_data[5];
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_H.contents = H;
  //  Integrate a finite-thickness rectangular prism's wet planar area.
  //  Each rectangle is split at depth breakpoints; cut polygons use degree-2
  //  triangles.
  wet = normal[0];
  dy = normal[1];
  shared = normal[2];
  for (i = 0; i < 3; i++) {
    n.contents[i] =
        (R[3 * i] * wet + R[3 * i + 1] * dy) + R[3 * i + 2] * shared;
  }
  a.contents = muDoubleScalarAbs(n.contents[2]) * foil_thickness / 2.0;
  //  Uniform chord profile: area centroid equals load centroid in each cell.
  if (P_surface_foil_strip_enable) {
    if (!P_surface_enable) {
      n.contents[0] = 0.0;
      n.contents[1] = 0.0;
      n.contents[2] = 1.0;
      b_H.contents = muDoubleScalarMax(foil_thickness, 1.0);
    }
    auv_wing_strip_quadrature(foil_chord, foil_span, foil_thickness, n.contents,
                              b_H.contents, c_P_surface_foil_quadrature_sub,
                              2.0 * c_P_surface_foil_quadrature_sub, 0.0,
                              points, weights, a__3, v, w);
    wet = muDoubleScalarMin(muDoubleScalarMax(coder::sum(weights), 0.0), 1.0);
  } else {
    real_T dx;
    real_T nx;
    real_T ny;
    real_T step;
    boolean_T b;
    nx = c_P_surface_foil_quadrature_sub;
    ny = c_P_surface_foil_quadrature_sub;
    dx = muDoubleScalarAbs(n.contents[0]) * foil_chord;
    dy = muDoubleScalarAbs(n.contents[1]) * foil_span;
    wet = (dx + dy) / 2.0;
    if (H - wet < 5.0 * foil_chord) {
      shared = muDoubleScalarSqrt(dx * dy);
      step = muDoubleScalarMax(0.25 * foil_chord, 1.0E-6);
      nx = muDoubleScalarMax(
          c_P_surface_foil_quadrature_sub,
          muDoubleScalarMin(12.0, muDoubleScalarCeil((dx + shared) / step)));
      ny = muDoubleScalarMax(
          c_P_surface_foil_quadrature_sub,
          muDoubleScalarMin(12.0, muDoubleScalarCeil((dy + shared) / step)));
    }
    b = !P_surface_enable;
    if (b) {
      n.contents[0] = 0.0;
      n.contents[1] = 0.0;
      n.contents[2] = 1.0;
      b_H.contents = 1.0;
      a.contents = 0.0;
    }
    points.set_size(0, 2);
    weights.set_size(0);
    if ((b_H.contents + wet) + a.contents < 0.0) {
      wet = 0.0;
    } else {
      real_T varargin_1[3];
      int32_T idx;
      int32_T k;
      boolean_T exitg1;
      varargin_1[0] = a.contents;
      varargin_1[1] = foil_thickness / 2.0;
      varargin_1[2] = foil_thickness;
      if (!muDoubleScalarIsNaN(a.contents)) {
        idx = 1;
      } else {
        idx = 0;
        k = 2;
        exitg1 = false;
        while ((!exitg1) && (k < 4)) {
          if (!muDoubleScalarIsNaN(varargin_1[k - 1])) {
            idx = k;
            exitg1 = true;
          } else {
            k++;
          }
        }
      }
      if (idx == 0) {
        step = a.contents;
      } else {
        step = varargin_1[idx - 1];
        i = idx + 1;
        for (k = i; k < 4; k++) {
          dy = varargin_1[k - 1];
          if (step < dy) {
            step = dy;
          }
        }
      }
      if (((b_H.contents - wet) - a.contents >= step) || b) {
        __m128d r;
        int32_T partialTrueCount;
        int32_T trueCount;
        if (muDoubleScalarIsNaN(nx - 1.0)) {
          y.set_size(1, 1);
          y[0] = rtNaN;
        } else if (nx - 1.0 < 0.0) {
          y.set_size(1, 0);
        } else {
          y.set_size(1, static_cast<int32_T>(nx - 1.0) + 1);
          idx = static_cast<int32_T>(nx - 1.0);
          for (i = 0; i <= idx; i++) {
            y[i] = i;
          }
        }
        idx = y.size(1);
        weights.set_size(y.size(1));
        partialTrueCount = (y.size(1) / 2) << 1;
        trueCount = partialTrueCount - 2;
        for (i = 0; i <= trueCount; i += 2) {
          r = _mm_loadu_pd(&y[i]);
          _mm_storeu_pd(&weights[i],
                        _mm_div_pd(_mm_mul_pd(_mm_add_pd(r, _mm_set1_pd(0.5)),
                                              _mm_set1_pd(foil_chord)),
                                   _mm_set1_pd(nx)));
        }
        for (i = partialTrueCount; i < idx; i++) {
          weights[i] = (y[i] + 0.5) * foil_chord / nx;
        }
        step = foil_chord / nx / 3.4641016151377544;
        shared = -foil_chord / 2.0;
        idx = weights.size(0);
        xx.set_size(weights.size(0), 2);
        partialTrueCount = (idx / 2) << 1;
        trueCount = partialTrueCount - 2;
        for (i = 0; i < 2; i++) {
          for (int32_T i1{0}; i1 <= trueCount; i1 += 2) {
            r = _mm_loadu_pd(&weights[i1]);
            _mm_storeu_pd(
                &xx[i1 + xx.size(0) * i],
                _mm_add_pd(
                    _mm_add_pd(_mm_set1_pd(shared), r),
                    _mm_set1_pd((2.0 * static_cast<real_T>(i) - 1.0) * step)));
          }
          for (int32_T i1{partialTrueCount}; i1 < idx; i1++) {
            xx[i1 + xx.size(0) * i] =
                (shared + weights[i1]) +
                (2.0 * static_cast<real_T>(i) - 1.0) * step;
          }
        }
        if (muDoubleScalarIsNaN(ny - 1.0)) {
          y.set_size(1, 1);
          y[0] = rtNaN;
        } else if (ny - 1.0 < 0.0) {
          y.set_size(1, 0);
        } else {
          y.set_size(1, static_cast<int32_T>(ny - 1.0) + 1);
          idx = static_cast<int32_T>(ny - 1.0);
          for (i = 0; i <= idx; i++) {
            y[i] = i;
          }
        }
        idx = y.size(1);
        weights.set_size(y.size(1));
        partialTrueCount = (y.size(1) / 2) << 1;
        trueCount = partialTrueCount - 2;
        for (i = 0; i <= trueCount; i += 2) {
          r = _mm_loadu_pd(&y[i]);
          _mm_storeu_pd(&weights[i],
                        _mm_div_pd(_mm_mul_pd(_mm_add_pd(r, _mm_set1_pd(0.5)),
                                              _mm_set1_pd(foil_span)),
                                   _mm_set1_pd(ny)));
        }
        for (i = partialTrueCount; i < idx; i++) {
          weights[i] = (y[i] + 0.5) * foil_span / ny;
        }
        step = foil_span / ny / 3.4641016151377544;
        shared = -foil_span / 2.0;
        idx = weights.size(0);
        poly.set_size(weights.size(0), 2);
        partialTrueCount = (idx / 2) << 1;
        trueCount = partialTrueCount - 2;
        for (i = 0; i < 2; i++) {
          for (int32_T i1{0}; i1 <= trueCount; i1 += 2) {
            r = _mm_loadu_pd(&weights[i1]);
            _mm_storeu_pd(
                &poly[i1 + poly.size(0) * i],
                _mm_add_pd(
                    _mm_add_pd(_mm_set1_pd(shared), r),
                    _mm_set1_pd((2.0 * static_cast<real_T>(i) - 1.0) * step)));
          }
          for (int32_T i1{partialTrueCount}; i1 < idx; i1++) {
            poly[i1 + poly.size(0) * i] =
                (shared + weights[i1]) +
                (2.0 * static_cast<real_T>(i) - 1.0) * step;
          }
        }
        idx = xx.size(0) << 1;
        partialTrueCount = poly.size(0) << 1;
        qx.set_size(idx, partialTrueCount);
        qy.set_size(idx, partialTrueCount);
        for (k = 0; k < partialTrueCount; k++) {
          for (trueCount = 0; trueCount < idx; trueCount++) {
            qx[trueCount + qx.size(0) * k] = xx[trueCount];
          }
          for (trueCount = 0; trueCount < idx; trueCount++) {
            qy[trueCount + qy.size(0) * k] = poly[k];
          }
        }
        idx = qx.size(0) * qx.size(1);
        points.set_size(idx, 2);
        for (i = 0; i < idx; i++) {
          points[i] = qx[i];
        }
        for (i = 0; i < idx; i++) {
          points[i + points.size(0)] = qy[i];
        }
        weights.set_size(idx);
        for (i = 0; i < idx; i++) {
          weights[i] = 1.0 / static_cast<real_T>(idx);
        }
        wet = 1.0;
      } else {
        real_T b_dv[5];
        int32_T breaks_size[2];
        b_dv[0] = -a.contents;
        b_dv[1] = 0.0;
        b_dv[2] = a.contents;
        b_dv[3] = foil_thickness / 2.0;
        b_dv[4] = foil_thickness;
        coder::internal::b_sort(b_dv);
        coder::unique_vector(b_dv, breaks_data, breaks_size);
        i = static_cast<int32_T>(nx);
        for (int32_T ix{0}; ix < i; ix++) {
          real_T x0;
          real_T x1;
          int32_T i1;
          x0 = -foil_chord / 2.0 +
               ((static_cast<real_T>(ix) + 1.0) - 1.0) * foil_chord / nx;
          x1 = x0 + foil_chord / nx;
          i1 = static_cast<int32_T>(ny);
          if (static_cast<int32_T>(ny) - 1 >= 0) {
            rect[0] = x0;
            rect[1] = x1;
            rect[2] = x1;
            rect[3] = x0;
            end = breaks_size[1];
          }
          for (int32_T iy{0}; iy < i1; iy++) {
            real_T b_y0;
            real_T b_y1;
            int32_T i2;
            int32_T partialTrueCount;
            int32_T trueCount;
            b_y0 = -foil_span / 2.0 +
                   ((static_cast<real_T>(iy) + 1.0) - 1.0) * foil_span / ny;
            b_y1 = b_y0 + foil_span / ny;
            rect[4] = b_y0;
            rect[5] = b_y0;
            rect[6] = b_y1;
            rect[7] = b_y1;
            wet = n.contents[0];
            dy = n.contents[1];
            for (i2 = 0; i2 <= 2; i2 += 2) {
              __m128d r;
              __m128d r1;
              r = _mm_loadu_pd(&rect[i2]);
              r = _mm_mul_pd(r, _mm_set1_pd(wet));
              r1 = _mm_loadu_pd(&rect[i2 + 4]);
              r1 = _mm_mul_pd(r1, _mm_set1_pd(dy));
              r = _mm_add_pd(r, r1);
              r = _mm_add_pd(_mm_set1_pd(b_H.contents), r);
              _mm_storeu_pd(&depth[i2], r);
            }
            b = !muDoubleScalarIsNaN(depth[0]);
            if (b) {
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
              step = depth[0];
            } else {
              step = depth[idx - 1];
              i2 = idx + 1;
              for (k = i2; k < 5; k++) {
                wet = depth[k - 1];
                if (step > wet) {
                  step = wet;
                }
              }
            }
            if (b) {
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
              shared = depth[0];
            } else {
              shared = depth[idx - 1];
              i2 = idx + 1;
              for (k = i2; k < 5; k++) {
                wet = depth[k - 1];
                if (shared < wet) {
                  shared = wet;
                }
              }
            }
            trueCount = 0;
            partialTrueCount = 0;
            for (idx = 0; idx < end; idx++) {
              wet = breaks_data[idx];
              if ((wet > step + 1.0E-14) && (wet < shared - 1.0E-14)) {
                trueCount++;
                tmp_data[partialTrueCount] = static_cast<int8_T>(idx);
                partialTrueCount++;
              }
            }
            if (trueCount == 0) {
              step = x1 - x0;
              dx = b_y1 - b_y0;
              for (idx = 0; idx < 2; idx++) {
                v[0] = (x0 + x1) / 2.0 +
                       (1.1547005383792517 * static_cast<real_T>(idx) -
                        0.57735026918962584) *
                           step / 2.0;
                for (partialTrueCount = 0; partialTrueCount < 2;
                     partialTrueCount++) {
                  wet = (b_y0 + b_y1) / 2.0 +
                        (1.1547005383792517 *
                             static_cast<real_T>(partialTrueCount) -
                         0.57735026918962584) *
                            dx / 2.0;
                  shared = b_H.contents +
                           (v[0] * n.contents[0] + wet * n.contents[1]);
                  if (a.contents > 1.0E-14) {
                    shared = muDoubleScalarMin(
                        muDoubleScalarMax(
                            (shared + a.contents) / (2.0 * a.contents), 0.0),
                        1.0);
                  } else {
                    shared = (shared >= 0.0);
                  }
                  shared = step * dx / 4.0 * shared / (foil_chord * foil_span);
                  if (shared > 0.0) {
                    int32_T loop_ub_tmp;
                    loop_ub_tmp = points.size(0);
                    i2 = points.size(0) + 1;
                    xx.set_size(points.size(0) + 1, 2);
                    for (int32_T i3{0}; i3 < 2; i3++) {
                      for (int32_T i4{0}; i4 < loop_ub_tmp; i4++) {
                        xx[i4 + xx.size(0) * i3] =
                            points[i4 + points.size(0) * i3];
                      }
                    }
                    xx[points.size(0)] = v[0];
                    xx[points.size(0) + xx.size(0)] = wet;
                    points.set_size(i2, 2);
                    trueCount = xx.size(0) << 1;
                    for (int32_T i3{0}; i3 < trueCount; i3++) {
                      points[i3] = xx[i3];
                    }
                    weights.set_size(i2);
                    weights[loop_ub_tmp] = shared;
                  }
                }
              }
            } else {
              real_T limits_data[7];
              int32_T i3;
              i2 = trueCount + 2;
              limits_data[0] = rtMinusInf;
              for (i3 = 0; i3 < trueCount; i3++) {
                limits_data[i3 + 1] = breaks_data[tmp_data[i3]];
              }
              limits_data[trueCount + 1] = rtInf;
              for (k = 0; k <= i2 - 2; k++) {
                clip_polygon(rect, &n.contents[0], b_H.contents, limits_data[k],
                             xx);
                clip_polygon(xx, &n.contents[0], b_H.contents,
                             limits_data[k + 1], poly);
                i3 = poly.size(0);
                for (int32_T j{0}; j < i3; j++) {
                  real_T tri[6];
                  idx = j + 1;
                  if (poly.size(0) != 0) {
                    idx = static_cast<int32_T>(
                        muDoubleScalarRem(static_cast<real_T>(j) + 1.0,
                                          static_cast<real_T>(poly.size(0))));
                  }
                  coder::mean(poly, v);
                  wet = v[0];
                  tri[0] = v[0];
                  dy = poly[j];
                  tri[1] = dy;
                  shared = poly[idx];
                  tri[2] = shared;
                  v[0] = dy - v[0];
                  w[0] = shared - wet;
                  wet = v[1];
                  tri[3] = v[1];
                  dy = poly[j + poly.size(0)];
                  tri[4] = dy;
                  shared = poly[idx + poly.size(0)];
                  tri[5] = shared;
                  v[1] = dy - v[1];
                  b_y0 =
                      muDoubleScalarAbs(v[0] * (shared - wet) - w[0] * v[1]) /
                      2.0;
                  for (partialTrueCount = 0; partialTrueCount < 3;
                       partialTrueCount++) {
                    int32_T i4;
                    step = 0.0;
                    wet = bary[partialTrueCount];
                    dy = bary[partialTrueCount + 3];
                    shared = bary[partialTrueCount + 6];
                    for (i4 = 0; i4 < 2; i4++) {
                      dx = (wet * tri[3 * i4] + dy * tri[3 * i4 + 1]) +
                           shared * tri[3 * i4 + 2];
                      v[i4] = dx;
                      step += dx * n.contents[i4];
                    }
                    shared = b_H.contents + step;
                    if (a.contents > 1.0E-14) {
                      shared = muDoubleScalarMin(
                          muDoubleScalarMax(
                              (shared + a.contents) / (2.0 * a.contents), 0.0),
                          1.0);
                    } else {
                      shared = (shared >= 0.0);
                    }
                    shared = b_y0 / 3.0 * shared / (foil_chord * foil_span);
                    if (shared > 0.0) {
                      int32_T loop_ub_tmp;
                      loop_ub_tmp = points.size(0);
                      i4 = points.size(0) + 1;
                      xx.set_size(points.size(0) + 1, 2);
                      for (int32_T i5{0}; i5 < 2; i5++) {
                        for (idx = 0; idx < loop_ub_tmp; idx++) {
                          xx[idx + xx.size(0) * i5] =
                              points[idx + points.size(0) * i5];
                        }
                      }
                      xx[points.size(0)] = v[0];
                      xx[points.size(0) + xx.size(0)] = v[1];
                      points.set_size(i4, 2);
                      trueCount = xx.size(0) << 1;
                      for (int32_T i5{0}; i5 < trueCount; i5++) {
                        points[i5] = xx[i5];
                      }
                      weights.set_size(i4);
                      weights[loop_ub_tmp] = shared;
                    }
                  }
                }
              }
            }
          }
        }
        wet =
            muDoubleScalarMin(muDoubleScalarMax(coder::sum(weights), 0.0), 1.0);
      }
    }
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
  return wet;
}

static void foil_wrench(real_T v_origin[3], real_T omega[3], real_T r_cp[3],
                        real_T R_bw[9], real_T foil_span, real_T foil_chord,
                        real_T foil_thickness, real_T foil_area_each,
                        boolean_T foil_area_each_user_override, real_T imm,
                        boolean_T P_surface_enable,
                        boolean_T P_surface_foil_strip_enable,
                        real_T c_P_surface_foil_quadrature_sub,
                        const mb_struct_T &P_execution_side_hydro,
                        const qb_struct_T &P_execution_side_parameters,
                        real_T H, real_T normal[3], real_T tau[6],
                        real_T aux[3])
{
  coder::array<real_T, 2U> points;
  coder::array<real_T, 1U> weights;
  fc_struct_T expl_temp;
  real_T a[3];
  real_T rdot_cp[3];
  real_T d;
  real_T d1;
  real_T d2;
  real_T x;
  boolean_T mirrored;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  rdot_cp[0] = 0.0;
  rdot_cp[1] = 0.0;
  rdot_cp[2] = 0.0;
  //  Evaluate starboard in reflected coordinates so mirror quadrature points
  //  and all reductions have identical order. Polar vectors use S; angular
  //  velocity and moments use det(S)*S. This is a coordinate change for
  //  arbitrary states, including real asymmetric inputs, not a force/state
  //  symmetry projection.
  mirrored = (r_cp[1] > 0.0);
  if (mirrored) {
    real_T b_a[9];
    x = v_origin[0];
    d = v_origin[1];
    d1 = v_origin[2];
    for (int32_T i{0}; i < 3; i++) {
      a[i] = (static_cast<real_T>(iv4[i]) * x +
              static_cast<real_T>(iv4[i + 3]) * d) +
             static_cast<real_T>(iv4[i + 6]) * d1;
    }
    x = omega[0];
    d = omega[1];
    d1 = omega[2];
    for (int32_T i{0}; i < 3; i++) {
      v_origin[i] = a[i];
      a[i] = (static_cast<real_T>(iv1[i]) * x +
              static_cast<real_T>(iv1[i + 3]) * d) +
             static_cast<real_T>(iv1[i + 6]) * d1;
    }
    x = r_cp[0];
    d = r_cp[1];
    d1 = r_cp[2];
    for (int32_T i{0}; i < 3; i++) {
      omega[i] = a[i];
      a[i] = (static_cast<real_T>(iv4[i]) * x +
              static_cast<real_T>(iv4[i + 3]) * d) +
             static_cast<real_T>(iv4[i + 6]) * d1;
    }
    for (int32_T i{0}; i < 3; i++) {
      int8_T i1;
      int8_T i2;
      int8_T i3;
      r_cp[i] = a[i];
      i1 = iv4[i];
      i2 = iv4[i + 3];
      i3 = iv4[i + 6];
      for (int32_T b_i{0}; b_i < 3; b_i++) {
        b_a[i + 3 * b_i] = (static_cast<real_T>(i1) * R_bw[3 * b_i] +
                            static_cast<real_T>(i2) * R_bw[3 * b_i + 1]) +
                           static_cast<real_T>(i3) * R_bw[3 * b_i + 2];
      }
    }
    for (int32_T b_i{0}; b_i < 3; b_i++) {
      rdot_cp[b_i] = 0.0;
      x = b_a[b_i];
      d = b_a[b_i + 3];
      d1 = b_a[b_i + 6];
      d2 = 0.0;
      for (int32_T i{0}; i < 3; i++) {
        int32_T R_bw_tmp;
        R_bw_tmp = b_i + 3 * i;
        R_bw[R_bw_tmp] = (x * static_cast<real_T>(iv4[3 * i]) +
                          d * static_cast<real_T>(iv4[3 * i + 1])) +
                         d1 * static_cast<real_T>(iv4[3 * i + 2]);
        d2 += static_cast<real_T>(iv4[R_bw_tmp]) * normal[i];
      }
      a[b_i] = d2;
    }
    normal[0] = a[0];
    normal[1] = a[1];
    normal[2] = a[2];
  }
  x = auv_foil_surface_quadrature(
      foil_span, foil_chord, foil_thickness, R_bw, normal, H, P_surface_enable,
      P_surface_foil_strip_enable, c_P_surface_foil_quadrature_sub, points,
      weights);
  expl_temp.area_each = foil_area_each;
  expl_temp.area_each_user_override = foil_area_each_user_override;
  expl_temp.thickness = foil_thickness;
  expl_temp.span = foil_span;
  expl_temp.chord = foil_chord;
  auv_foil_batch_compiled(
      v_origin, omega, r_cp, R_bw, P_execution_side_hydro.enable,
      P_execution_side_hydro.incidence, P_execution_side_hydro.Cy,
      P_execution_side_hydro.alpha_stall, P_execution_side_hydro.K,
      P_execution_side_hydro.CD0, P_execution_side_hydro.CM0,
      P_execution_side_hydro.CL_alpha, P_execution_side_hydro.CL_max,
      P_execution_side_hydro.use_common_table,
      P_execution_side_hydro.use_pressure_center_table, expl_temp,
      imm / muDoubleScalarMax(x, 2.2250738585072014E-308),
      P_execution_side_parameters, H, rdot_cp, normal, points, weights, tau,
      aux);
  if (mirrored) {
    real_T d3;
    real_T d4;
    x = tau[3];
    d = tau[4];
    d1 = tau[5];
    d2 = tau[0];
    d3 = tau[1];
    d4 = tau[2];
    for (int32_T i{0}; i < 3; i++) {
      rdot_cp[i] = (static_cast<real_T>(iv1[i]) * x +
                    static_cast<real_T>(iv1[i + 3]) * d) +
                   static_cast<real_T>(iv1[i + 6]) * d1;
      a[i] = (static_cast<real_T>(iv4[i]) * d2 +
              static_cast<real_T>(iv4[i + 3]) * d3) +
             static_cast<real_T>(iv4[i + 6]) * d4;
    }
    tau[0] = a[0];
    tau[3] = rdot_cp[0];
    tau[1] = a[1];
    tau[4] = rdot_cp[1];
    tau[2] = a[2];
    tau[5] = rdot_cp[2];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void clip_polygon(const real_T poly[8], const real_T n[2], real_T H,
                  real_T bound, coder::array<real_T, 2U> &out)
{
  coder::array<real_T, 2U> b_out;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if (muDoubleScalarIsInf(bound) || muDoubleScalarIsNaN(bound)) {
    out.set_size(4, 2);
    for (int32_T i{0}; i < 8; i++) {
      out[i] = poly[i];
    }
  } else {
    real_T dp;
    real_T previous_idx_0;
    real_T previous_idx_1;
    out.set_size(0, 2);
    previous_idx_0 = poly[3];
    previous_idx_1 = poly[7];
    dp = (H + (n[0] * poly[3] + n[1] * poly[7])) - bound;
    for (int32_T j{0}; j < 4; j++) {
      real_T dc;
      real_T poly_tmp;
      int32_T i;
      int32_T loop_ub_tmp;
      poly_tmp = poly[j + 4];
      dc = (H + (poly[j] * n[0] + poly_tmp * n[1])) - bound;
      if ((dc >= 0.0) != (dp >= 0.0)) {
        real_T b_dp;
        b_dp = dp - dc;
        loop_ub_tmp = out.size(0);
        i = out.size(0) + 1;
        b_out.set_size(out.size(0) + 1, 2);
        for (int32_T i1{0}; i1 < 2; i1++) {
          for (int32_T i2{0}; i2 < loop_ub_tmp; i2++) {
            b_out[i2 + b_out.size(0) * i1] = out[i2 + out.size(0) * i1];
          }
        }
        b_out[out.size(0)] =
            previous_idx_0 + (poly[j] - previous_idx_0) * dp / b_dp;
        b_out[out.size(0) + b_out.size(0)] =
            previous_idx_1 + (poly_tmp - previous_idx_1) * dp / b_dp;
        out.set_size(i, 2);
        loop_ub_tmp = b_out.size(0) << 1;
        for (i = 0; i < loop_ub_tmp; i++) {
          out[i] = b_out[i];
        }
      }
      if (dc >= 0.0) {
        loop_ub_tmp = out.size(0);
        i = out.size(0) + 1;
        b_out.set_size(out.size(0) + 1, 2);
        for (int32_T i1{0}; i1 < 2; i1++) {
          for (int32_T i2{0}; i2 < loop_ub_tmp; i2++) {
            b_out[i2 + b_out.size(0) * i1] = out[i2 + out.size(0) * i1];
          }
        }
        b_out[out.size(0)] = poly[j];
        b_out[out.size(0) + b_out.size(0)] = poly_tmp;
        out.set_size(i, 2);
        loop_ub_tmp = b_out.size(0) << 1;
        for (i = 0; i < loop_ub_tmp; i++) {
          out[i] = b_out[i];
        }
      }
      previous_idx_0 = poly[j];
      previous_idx_1 = poly_tmp;
      dp = dc;
    }
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void clip_polygon(const coder::array<real_T, 2U> &poly, const real_T n[2],
                  real_T H, real_T bound, coder::array<real_T, 2U> &out)
{
  coder::array<real_T, 2U> b_out;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  if ((poly.size(0) == 0) ||
      (muDoubleScalarIsInf(bound) || muDoubleScalarIsNaN(bound))) {
    int32_T loop_ub_tmp;
    out.set_size(poly.size(0), 2);
    loop_ub_tmp = poly.size(0) << 1;
    for (int32_T i{0}; i < loop_ub_tmp; i++) {
      out[i] = poly[i];
    }
  } else {
    real_T dp;
    real_T previous_idx_0;
    real_T previous_idx_1;
    int32_T i;
    out.set_size(0, 2);
    previous_idx_0 = poly[poly.size(0) - 1];
    previous_idx_1 = poly[(poly.size(0) + poly.size(0)) - 1];
    dp = -((H + (previous_idx_0 * n[0] + previous_idx_1 * n[1])) - bound);
    i = poly.size(0);
    for (int32_T j{0}; j < i; j++) {
      real_T dc;
      int32_T i1;
      int32_T loop_ub_tmp;
      dc = -((H + (poly[j] * n[0] + poly[j + poly.size(0)] * n[1])) - bound);
      if ((dc >= 0.0) != (dp >= 0.0)) {
        real_T b_dp;
        b_dp = dp - dc;
        loop_ub_tmp = out.size(0);
        i1 = out.size(0) + 1;
        b_out.set_size(out.size(0) + 1, 2);
        for (int32_T i2{0}; i2 < 2; i2++) {
          for (int32_T i3{0}; i3 < loop_ub_tmp; i3++) {
            b_out[i3 + b_out.size(0) * i2] = out[i3 + out.size(0) * i2];
          }
        }
        b_out[out.size(0)] =
            previous_idx_0 + (poly[j] - previous_idx_0) * dp / b_dp;
        b_out[out.size(0) + b_out.size(0)] =
            previous_idx_1 +
            (poly[j + poly.size(0)] - previous_idx_1) * dp / b_dp;
        out.set_size(i1, 2);
        loop_ub_tmp = b_out.size(0) << 1;
        for (i1 = 0; i1 < loop_ub_tmp; i1++) {
          out[i1] = b_out[i1];
        }
      }
      if (dc >= 0.0) {
        loop_ub_tmp = out.size(0);
        i1 = out.size(0) + 1;
        b_out.set_size(out.size(0) + 1, 2);
        for (int32_T i2{0}; i2 < 2; i2++) {
          for (int32_T i3{0}; i3 < loop_ub_tmp; i3++) {
            b_out[i3 + b_out.size(0) * i2] = out[i3 + out.size(0) * i2];
          }
        }
        b_out[out.size(0)] = poly[j];
        b_out[out.size(0) + b_out.size(0)] = poly[j + poly.size(0)];
        out.set_size(i1, 2);
        loop_ub_tmp = b_out.size(0) << 1;
        for (i1 = 0; i1 < loop_ub_tmp; i1++) {
          out[i1] = b_out[i1];
        }
      }
      previous_idx_0 = poly[j];
      previous_idx_1 = poly[j + poly.size(0)];
      dp = dc;
    }
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void rhs_force_side_wings(
    const real_T state_data[], real_T P_geom_midwing_span,
    real_T P_geom_midwing_chord, real_T P_geom_midwing_thickness,
    real_T P_midwing_area_each, boolean_T c_P_midwing_area_each_user_over,
    real_T P_hydro_min_speed, boolean_T P_surface_enable,
    boolean_T c_P_surface_foil_integration_en,
    real_T c_P_surface_foil_strip_velocity,
    boolean_T P_surface_foil_strip_enable,
    real_T c_P_surface_foil_quadrature_sub, real_T P_buoy_waterline_depth,
    const mb_struct_T &P_execution_side_hydro,
    const qb_struct_T &P_execution_side_parameters,
    const yc_struct_T &P_evaluation_context, real_T tau[6])
{
  __m128d r2;
  __m128d r3;
  coder::array<real_T, 2U> a__1;
  coder::array<real_T, 1U> a__2;
  cell_wrap_14 r;
  cell_wrap_14 r1;
  real_T R[9];
  real_T a[9];
  real_T part[6];
  real_T positions[6];
  real_T b_P_evaluation_context[3];
  real_T b_y[3];
  real_T c_P_evaluation_context[3];
  real_T d_P_evaluation_context[3];
  real_T n[3];
  real_T H;
  real_T absxk;
  real_T b_scale;
  real_T scale;
  real_T t;
  real_T y;
  int32_T i;
  int8_T i1;
  int8_T i2;
  int8_T i3;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  //  代表的力：中部左右侧翼的升力、阻力及力矩；支持整片转角的准静态控制。
  //  包含内容：两片固定侧翼的升力、弦向/法向来流阻力、展向阻力及对应力矩和翼面力偶。
  //  调用状态：沿用侧翼受力并已接入外部载荷汇总；四片主翼另在主翼机构脚本计算。
  //  中部两片固定侧翼机构：沿用V12局部来流、湿面积积分和近自由面修正。
  //  参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
  //  所需参数：P.geom.midwing.span/chord/thickness [m]；P.midwing.area_each
  //  [m^2]、area_each_user_override。
  //  所需参数：P.midwing.position_port_b/position_starboard_b
  //  [m]、mount_angle/fixed_incidence_port/starboard [rad]。
  //  所需参数：P.midwing.rotation.enable、trim_deg/min_deg/max_deg
  //  [左;右，deg]；转角进入几何、湿面积和来流计算。
  //  所需参数：P.hydro.midwing.*：enable、use_common_table、use_pressure_center_table、incidence、CL_alpha、CD0、K、CL_max、alpha_stall、CM0、Cy。
  //  所需参数：P.hydro.foil_*：攻角[deg]、CL/CD表、压力中心[m]、大攻角CD90、表格对称开关和速度平滑宽度[m/s]。
  //  所需参数：P.hydro.min_speed
  //  [m/s]、underwater_drag_enable、glide_KL_min/glide_KD_surface、glide_KL_depth/glide_KD_depth。
  //  所需参数：P.surface.enable、foil_integration_enable、foil_empirical_enable、foil_quadrature_subdivisions、foil_depth_coefficient、foil_wave_drag_scale。
  //  所需参数：P.unified.near_surface_drag_depth
  //  [-]；P.env.rho/g/current_n；P.buoy.waterline_depth [m]。
  //  输入：state位姿/速度；command.side_wing_rotation_deg=[左;右]整片转角增量[deg]；不含转角速率水动力。
  //  输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
  //  Use the same resolution for wet-area normalization and the force rule.
  scale = 3.3121686421112381E-170;
  b_scale = 3.3121686421112381E-170;
  absxk = muDoubleScalarAbs(P_evaluation_context.nu[3]);
  if (absxk > 3.3121686421112381E-170) {
    H = 1.0;
    scale = absxk;
  } else {
    t = absxk / 3.3121686421112381E-170;
    H = t * t;
  }
  absxk = muDoubleScalarAbs(P_evaluation_context.nu_r[0]);
  if (absxk > 3.3121686421112381E-170) {
    y = 1.0;
    b_scale = absxk;
  } else {
    t = absxk / 3.3121686421112381E-170;
    y = t * t;
  }
  positions[0] = P_evaluation_context.geometry.r_mid_port[0];
  positions[3] = P_evaluation_context.geometry.r_mid_starboard[0];
  absxk = muDoubleScalarAbs(P_evaluation_context.nu[4]);
  if (absxk > scale) {
    t = scale / absxk;
    H = H * t * t + 1.0;
    scale = absxk;
  } else {
    t = absxk / scale;
    H += t * t;
  }
  absxk = muDoubleScalarAbs(P_evaluation_context.nu_r[1]);
  if (absxk > b_scale) {
    t = b_scale / absxk;
    y = y * t * t + 1.0;
    b_scale = absxk;
  } else {
    t = absxk / b_scale;
    y += t * t;
  }
  positions[1] = P_evaluation_context.geometry.r_mid_port[1];
  positions[4] = P_evaluation_context.geometry.r_mid_starboard[1];
  absxk = muDoubleScalarAbs(P_evaluation_context.nu[5]);
  if (absxk > scale) {
    t = scale / absxk;
    H = H * t * t + 1.0;
    scale = absxk;
  } else {
    t = absxk / scale;
    H += t * t;
  }
  absxk = muDoubleScalarAbs(P_evaluation_context.nu_r[2]);
  if (absxk > b_scale) {
    t = b_scale / absxk;
    y = y * t * t + 1.0;
    b_scale = absxk;
  } else {
    t = absxk / b_scale;
    y += t * t;
  }
  positions[2] = P_evaluation_context.geometry.r_mid_port[2];
  positions[5] = P_evaluation_context.geometry.r_mid_starboard[2];
  H = scale * muDoubleScalarSqrt(H);
  y = b_scale * muDoubleScalarSqrt(y);
  P_surface_foil_strip_enable =
      ((!(H * muDoubleScalarHypot(P_geom_midwing_chord, P_geom_midwing_span) /
              2.0 >
          c_P_surface_foil_strip_velocity *
              muDoubleScalarMax(y, P_hydro_min_speed))) &&
       P_surface_foil_strip_enable);
  std::copy(&P_evaluation_context.geometry.R_mid_port[0],
            &P_evaluation_context.geometry.R_mid_port[9], &r.f1[0]);
  std::copy(&P_evaluation_context.geometry.R_mid_starboard[0],
            &P_evaluation_context.geometry.R_mid_starboard[9], &r1.f1[0]);
  H = (state_data[2] + ((P_evaluation_context.normal[0] *
                             P_evaluation_context.geometry.r_mid_port[0] +
                         P_evaluation_context.normal[1] *
                             P_evaluation_context.geometry.r_mid_port[1]) +
                        P_evaluation_context.normal[2] *
                            P_evaluation_context.geometry.r_mid_port[2])) -
      P_buoy_waterline_depth;
  if (c_P_surface_foil_integration_en) {
    std::copy(&r.f1[0], &r.f1[9], &R[0]);
    n[0] = P_evaluation_context.normal[0];
    n[1] = P_evaluation_context.normal[1];
    n[2] = P_evaluation_context.normal[2];
    //  Use the same coordinate convention for normalization and load
    //  quadrature.
    if (P_evaluation_context.geometry.r_mid_port[1] > 0.0) {
      for (int32_T b_i{0}; b_i < 3; b_i++) {
        i1 = iv4[b_i];
        i2 = iv4[b_i + 3];
        i3 = iv4[b_i + 6];
        for (int32_T i4{0}; i4 < 3; i4++) {
          a[b_i + 3 * i4] = (static_cast<real_T>(i1) * r.f1[3 * i4] +
                             static_cast<real_T>(i2) * r.f1[3 * i4 + 1]) +
                            static_cast<real_T>(i3) * r.f1[3 * i4 + 2];
        }
        scale = a[b_i];
        b_scale = a[b_i + 3];
        absxk = a[b_i + 6];
        t = 0.0;
        for (int32_T i4{0}; i4 < 3; i4++) {
          i = b_i + 3 * i4;
          R[i] = (scale * static_cast<real_T>(iv4[3 * i4]) +
                  b_scale * static_cast<real_T>(iv4[3 * i4 + 1])) +
                 absxk * static_cast<real_T>(iv4[3 * i4 + 2]);
          t += static_cast<real_T>(iv4[i]) * P_evaluation_context.normal[i4];
        }
        n[b_i] = t;
      }
    }
    scale = auv_foil_surface_quadrature(
        P_geom_midwing_span, P_geom_midwing_chord, P_geom_midwing_thickness, R,
        n, H, P_surface_enable, P_surface_foil_strip_enable,
        c_P_surface_foil_quadrature_sub, a__1, a__2);

    //  V12旋转包络投影浸没率；不计算载荷。
  } else if (!P_surface_enable) {
    scale = 1.0;
  } else {
    scale = muDoubleScalarCos(state_data[4]);
    n[0] = -muDoubleScalarSin(state_data[4]);
    n[1] = scale * muDoubleScalarSin(state_data[3]);
    n[2] = scale * muDoubleScalarCos(state_data[3]);
    scale = 0.0;
    for (i = 0; i < 3; i++) {
      b_y[i] = muDoubleScalarAbs((n[0] * r.f1[3 * i] + n[1] * r.f1[3 * i + 1]) +
                                 n[2] * r.f1[3 * i + 2]);
      scale += n[i] * positions[i];
    }
    n[0] = b_y[0] * P_geom_midwing_chord;
    n[1] = b_y[1] * P_geom_midwing_span;
    n[2] = b_y[2] * P_geom_midwing_thickness;
    b_scale = 0.5 * coder::c_sumColumnB(n);
    scale = muDoubleScalarMin(
        muDoubleScalarMax(
            (((state_data[2] + scale) - P_buoy_waterline_depth) + b_scale) /
                muDoubleScalarMax(2.0 * b_scale, 1.0E-6),
            0.0),
        1.0);
  }
  b_y[0] = P_evaluation_context.nu_r[0];
  b_y[1] = P_evaluation_context.nu_r[1];
  b_y[2] = P_evaluation_context.nu_r[2];
  b_P_evaluation_context[0] = P_evaluation_context.nu[3];
  b_P_evaluation_context[1] = P_evaluation_context.nu[4];
  b_P_evaluation_context[2] = P_evaluation_context.nu[5];
  c_P_evaluation_context[0] = positions[0];
  c_P_evaluation_context[1] = positions[1];
  c_P_evaluation_context[2] = positions[2];
  d_P_evaluation_context[0] = P_evaluation_context.normal[0];
  d_P_evaluation_context[1] = P_evaluation_context.normal[1];
  d_P_evaluation_context[2] = P_evaluation_context.normal[2];
  foil_wrench(b_y, b_P_evaluation_context, c_P_evaluation_context, r.f1,
              P_geom_midwing_span, P_geom_midwing_chord,
              P_geom_midwing_thickness, P_midwing_area_each,
              c_P_midwing_area_each_user_over, scale, P_surface_enable,
              P_surface_foil_strip_enable, c_P_surface_foil_quadrature_sub,
              P_execution_side_hydro, P_execution_side_parameters, H,
              d_P_evaluation_context, part, n);
  for (i = 0; i < 6; i++) {
    tau[i] = part[i];
  }
  H = (state_data[2] + ((P_evaluation_context.normal[0] *
                             P_evaluation_context.geometry.r_mid_starboard[0] +
                         P_evaluation_context.normal[1] *
                             P_evaluation_context.geometry.r_mid_starboard[1]) +
                        P_evaluation_context.normal[2] *
                            P_evaluation_context.geometry.r_mid_starboard[2])) -
      P_buoy_waterline_depth;
  if (c_P_surface_foil_integration_en) {
    std::copy(&r1.f1[0], &r1.f1[9], &R[0]);
    n[0] = P_evaluation_context.normal[0];
    n[1] = P_evaluation_context.normal[1];
    n[2] = P_evaluation_context.normal[2];
    //  Use the same coordinate convention for normalization and load
    //  quadrature.
    if (P_evaluation_context.geometry.r_mid_starboard[1] > 0.0) {
      for (int32_T b_i{0}; b_i < 3; b_i++) {
        i1 = iv4[b_i];
        i2 = iv4[b_i + 3];
        i3 = iv4[b_i + 6];
        for (int32_T i4{0}; i4 < 3; i4++) {
          a[b_i + 3 * i4] = (static_cast<real_T>(i1) * r1.f1[3 * i4] +
                             static_cast<real_T>(i2) * r1.f1[3 * i4 + 1]) +
                            static_cast<real_T>(i3) * r1.f1[3 * i4 + 2];
        }
        scale = a[b_i];
        b_scale = a[b_i + 3];
        absxk = a[b_i + 6];
        t = 0.0;
        for (int32_T i4{0}; i4 < 3; i4++) {
          i = b_i + 3 * i4;
          R[i] = (scale * static_cast<real_T>(iv4[3 * i4]) +
                  b_scale * static_cast<real_T>(iv4[3 * i4 + 1])) +
                 absxk * static_cast<real_T>(iv4[3 * i4 + 2]);
          t += static_cast<real_T>(iv4[i]) * P_evaluation_context.normal[i4];
        }
        n[b_i] = t;
      }
    }
    scale = auv_foil_surface_quadrature(
        P_geom_midwing_span, P_geom_midwing_chord, P_geom_midwing_thickness, R,
        n, H, P_surface_enable, P_surface_foil_strip_enable,
        c_P_surface_foil_quadrature_sub, a__1, a__2);

    //  V12旋转包络投影浸没率；不计算载荷。
  } else if (!P_surface_enable) {
    scale = 1.0;
  } else {
    scale = muDoubleScalarCos(state_data[4]);
    n[0] = -muDoubleScalarSin(state_data[4]);
    n[1] = scale * muDoubleScalarSin(state_data[3]);
    n[2] = scale * muDoubleScalarCos(state_data[3]);
    scale = 0.0;
    for (i = 0; i < 3; i++) {
      b_y[i] =
          muDoubleScalarAbs((n[0] * r1.f1[3 * i] + n[1] * r1.f1[3 * i + 1]) +
                            n[2] * r1.f1[3 * i + 2]);
      scale += n[i] * positions[i + 3];
    }
    n[0] = b_y[0] * P_geom_midwing_chord;
    n[1] = b_y[1] * P_geom_midwing_span;
    n[2] = b_y[2] * P_geom_midwing_thickness;
    b_scale = 0.5 * coder::c_sumColumnB(n);
    scale = muDoubleScalarMin(
        muDoubleScalarMax(
            (((state_data[2] + scale) - P_buoy_waterline_depth) + b_scale) /
                muDoubleScalarMax(2.0 * b_scale, 1.0E-6),
            0.0),
        1.0);
  }
  b_y[0] = P_evaluation_context.nu_r[0];
  b_y[1] = P_evaluation_context.nu_r[1];
  b_y[2] = P_evaluation_context.nu_r[2];
  b_P_evaluation_context[0] = P_evaluation_context.nu[3];
  b_P_evaluation_context[1] = P_evaluation_context.nu[4];
  b_P_evaluation_context[2] = P_evaluation_context.nu[5];
  c_P_evaluation_context[0] = P_evaluation_context.normal[0];
  c_P_evaluation_context[1] = P_evaluation_context.normal[1];
  c_P_evaluation_context[2] = P_evaluation_context.normal[2];
  foil_wrench(b_y, b_P_evaluation_context, &positions[3], r1.f1,
              P_geom_midwing_span, P_geom_midwing_chord,
              P_geom_midwing_thickness, P_midwing_area_each,
              c_P_midwing_area_each_user_over, scale, P_surface_enable,
              P_surface_foil_strip_enable, c_P_surface_foil_quadrature_sub,
              P_execution_side_hydro, P_execution_side_parameters, H,
              c_P_evaluation_context, part, n);
  r2 = _mm_loadu_pd(&tau[0]);
  r3 = _mm_loadu_pd(&part[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r2, r3));
  r2 = _mm_loadu_pd(&tau[2]);
  r3 = _mm_loadu_pd(&part[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r2, r3));
  r2 = _mm_loadu_pd(&tau[4]);
  r3 = _mm_loadu_pd(&part[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r2, r3));
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (rhs_force_side_wings.cpp)
