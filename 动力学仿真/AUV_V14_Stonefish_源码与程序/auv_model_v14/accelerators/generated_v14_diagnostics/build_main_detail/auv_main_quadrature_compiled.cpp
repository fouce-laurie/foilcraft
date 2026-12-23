//
// auv_main_quadrature_compiled.cpp
//
// Code generation for function 'auv_main_quadrature_compiled'
//

// Include files
#include "auv_main_quadrature_compiled.h"
#include "auv_main_detail_compiled_data.h"
#include "auv_main_detail_compiled_types.h"
#include "auv_wave_compiled.h"
#include "auv_wing_strip_quadrature.h"
#include "mean.h"
#include "mod.h"
#include "mtimes.h"
#include "ref.h"
#include "rt_nonfinite.h"
#include "sum.h"
#include "sumMatrixIncludeNaN.h"
#include "unique.h"
#include "blas.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include <cstddef>
#include <emmintrin.h>

// Function Declarations
static void binary_expand_op_108(coder::d_captured_var &in1,
                                 const coder::d_captured_var &in2,
                                 const coder::captured_var in3, real_T in6,
                                 const coder::c_captured_var &in7, real_T in8);

static void integrate_rectangle(
    const coder::captured_var &c, const coder::captured_var &b,
    const coder::captured_var &reference_offset_c,
    const coder::captured_var &power, coder::c_captured_var &points,
    coder::d_captured_var &area_weights, coder::d_captured_var &load_weights,
    coder::e_captured_var &point, const coder::b_captured_var &nodes,
    const coder::b_captured_var &weights, const real_T rectangle[8]);

static void local_quadrature(
    real_T foil_span, real_T foil_chord, real_T foil_thickness,
    const real_T Q[9], const real_T center[3], const real_T state[12],
    boolean_T c_P_main_wings_integration_stri,
    real_T c_P_main_wings_integration_chor,
    real_T c_P_main_wings_integration_span, real_T P_buoy_waterline_depth,
    boolean_T P_surface_enable, real_T P_wave_height_m, real_T P_wave_period_s,
    real_T P_wave_wavelength_m, const real_T P_wave_direction_n[3],
    real_T P_wave_phase0_rad, const real_T P_wave_reference_position_n[3],
    real_T P_wave_reference_time_s, real_T b_time, real_T reference_offset_c,
    coder::array<real_T, 2U> &points, coder::array<real_T, 1U> &area_weights,
    coder::array<real_T, 1U> &load_weights, struct21_T &geometry);

// Function Definitions
static void binary_expand_op_108(coder::d_captured_var &in1,
                                 const coder::d_captured_var &in2,
                                 const coder::captured_var in3, real_T in6,
                                 const coder::c_captured_var &in7, real_T in8)
{
  int32_T loop_ub;
  int32_T stride_0_0;
  int32_T stride_1_0;
  if (in7.contents.size(0) == 1) {
    loop_ub = in2.contents.size(0);
  } else {
    loop_ub = in7.contents.size(0);
  }
  in1.contents.set_size(loop_ub);
  stride_0_0 = (in2.contents.size(0) != 1);
  stride_1_0 = (in7.contents.size(0) != 1);
  for (int32_T i{0}; i < loop_ub; i++) {
    real_T varargin_2;
    varargin_2 = in6 * in7.contents[i * stride_1_0] / in8 + 0.5;
    in1.contents[i] =
        in2.contents[i * stride_0_0] *
        ((in3.contents + 1.0) *
         muDoubleScalarPower(muDoubleScalarMax(0.0, varargin_2), in3.contents));
  }
}

static void integrate_rectangle(
    const coder::captured_var &c, const coder::captured_var &b,
    const coder::captured_var &reference_offset_c,
    const coder::captured_var &power, coder::c_captured_var &points,
    coder::d_captured_var &area_weights, coder::d_captured_var &load_weights,
    coder::e_captured_var &point, const coder::b_captured_var &nodes,
    const coder::b_captured_var &weights, const real_T rectangle[8])
{
  coder::array<real_T, 2U> b_points;
  real_T accumulatedData_idx_0;
  real_T accumulatedData_idx_1;
  real_T dx;
  real_T dy;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  accumulatedData_idx_0 = coder::sumColumnB(rectangle, 1) / 4.0;
  accumulatedData_idx_1 = coder::sumColumnB(rectangle, 2) / 4.0;
  dx = rectangle[1] - rectangle[0];
  dy = rectangle[7] - rectangle[4];
  for (int32_T gx{0}; gx < 3; gx++) {
    real_T b_nodes;
    b_nodes = nodes.contents[gx] * dx / 2.0;
    for (int32_T gy{0}; gy < 3; gy++) {
      real_T w;
      point.contents[0] = accumulatedData_idx_0 + b_nodes;
      point.contents[1] = accumulatedData_idx_1 + nodes.contents[gy] * dy / 2.0;
      w = dx * dy * weights.contents[gx] * weights.contents[gy] / 4.0 /
          (c.contents * b.contents);
      if (!(w <= 0.0)) {
        int32_T i;
        int32_T loop_ub_tmp;
        loop_ub_tmp = points.contents.size(0);
        b_points.set_size(loop_ub_tmp + 1, 2);
        for (i = 0; i < 2; i++) {
          for (int32_T i1{0}; i1 < loop_ub_tmp; i1++) {
            b_points[i1 + b_points.size(0) * i] =
                points.contents[i1 + points.contents.size(0) * i];
          }
        }
        b_points[loop_ub_tmp] = point.contents[0];
        b_points[loop_ub_tmp + b_points.size(0)] = point.contents[1];
        points.contents.set_size(b_points.size(0), 2);
        loop_ub_tmp = b_points.size(0) << 1;
        for (i = 0; i < loop_ub_tmp; i++) {
          points.contents[i] = b_points[i];
        }
        i = area_weights.contents.size(0);
        area_weights.contents.set_size(i + 1);
        area_weights.contents[i] = w;
        i = load_weights.contents.size(0);
        load_weights.contents.set_size(load_weights.contents.size(0) + 1);
        load_weights.contents[i] =
            w * ((power.contents + 1.0) *
                 muDoubleScalarPower(
                     muDoubleScalarMax(
                         0.0, muDoubleScalarSign(reference_offset_c.contents) *
                                      point.contents[0] / c.contents +
                                  0.5),
                     power.contents));
      }
    }
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

static void local_quadrature(
    real_T foil_span, real_T foil_chord, real_T foil_thickness,
    const real_T Q[9], const real_T center[3], const real_T state[12],
    boolean_T c_P_main_wings_integration_stri,
    real_T c_P_main_wings_integration_chor,
    real_T c_P_main_wings_integration_span, real_T P_buoy_waterline_depth,
    boolean_T P_surface_enable, real_T P_wave_height_m, real_T P_wave_period_s,
    real_T P_wave_wavelength_m, const real_T P_wave_direction_n[3],
    real_T P_wave_phase0_rad, const real_T P_wave_reference_position_n[3],
    real_T P_wave_reference_time_s, real_T b_time, real_T reference_offset_c,
    coder::array<real_T, 2U> &points, coder::array<real_T, 1U> &area_weights,
    coder::array<real_T, 1U> &load_weights, struct21_T &geometry)
{
  static const real_T dv[3]{0.55555555555555558, 0.88888888888888884,
                            0.55555555555555558};
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  coder::b_captured_var nodes;
  coder::b_captured_var weights;
  coder::c_captured_var b_points;
  coder::captured_var H;
  coder::captured_var a;
  coder::captured_var b;
  coder::captured_var b_reference_offset_c;
  coder::captured_var c;
  coder::captured_var power;
  coder::d_captured_var b_area_weights;
  coder::d_captured_var b_load_weights;
  coder::e_captured_var point;
  coder::array<real_T, 2U> b_out;
  coder::array<real_T, 2U> out;
  coder::array<real_T, 2U> poly;
  real_T R[9];
  real_T RQ[9];
  real_T rect[8];
  real_T depths[4];
  real_T b_b[3];
  real_T center_n[3];
  real_T point_n[3];
  real_T wave_wavevector_n[3];
  real_T breaks_data[2];
  real_T e[2];
  real_T d;
  real_T d1;
  real_T dc;
  real_T deep;
  real_T dp;
  real_T dx;
  real_T f_idx_0;
  real_T f_idx_1;
  real_T half;
  real_T jac;
  real_T shallow;
  real_T u;
  real_T wave_amplitude_m;
  real_T wave_phase_rad;
  int32_T i;
  int32_T i1;
  int32_T i2;
  int32_T i3;
  int32_T idx;
  int32_T partialTrueCount;
  int8_T tmp_data[2];
  boolean_T wave_active;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  b_reference_offset_c.contents = reference_offset_c;
  //  主翼湿区几何积分辅助，不产生独立载荷；前后四翼仍在同一机构脚本计算力。
  //  参数：P.main_wings.integration.chord_subdivisions/span_subdivisions；P.surface.enable。
  //  参数：foil.chord/span/thickness[m]（span为左右合计，单片取span/2）；P.wave.*、P.buoy.waterline_depth。
  //  输入：Q局部到艇体系，center艇体系几何中心[m]，reference_offset_c为原整翼参考点弦向偏移/c。
  //  输出：points为Nx2局部弦/展坐标[m]；area_weights为湿面积/Sgeom；load_weights含归一化弦向载荷分布。
  //  几何湿权重与载荷权重不同。全湿时两者积分均为1；部分湿区不重新归一化。
  //  非负幂函数仅重构原整翼载荷的一阶矩，非已标定压力场；局部系数仍使用整翼AR。
  half = muDoubleScalarCos(state[5]);
  dp = muDoubleScalarSin(state[4]);
  dc = muDoubleScalarCos(state[3]);
  f_idx_0 = muDoubleScalarSin(state[5]);
  f_idx_1 = muDoubleScalarSin(state[3]);
  jac = muDoubleScalarCos(state[4]);
  R[0] = half * jac;
  u = half * dp;
  R[3] = u * f_idx_1 - f_idx_0 * dc;
  R[6] = u * dc + f_idx_0 * f_idx_1;
  R[1] = f_idx_0 * jac;
  f_idx_0 *= dp;
  R[4] = f_idx_0 * f_idx_1 + half * dc;
  R[7] = f_idx_0 * dc - half * f_idx_1;
  R[2] = -dp;
  R[5] = jac * f_idx_1;
  R[8] = jac * dc;
  c.contents = foil_chord;
  b.contents = foil_span / 2.0;
  for (i = 0; i < 3; i++) {
    d = 0.0;
    for (i1 = 0; i1 < 3; i1++) {
      i2 = i + 3 * i1;
      d += R[i2] * center[i1];
      RQ[i2] = (R[i] * Q[3 * i1] + R[i + 3] * Q[3 * i1 + 1]) +
               R[i + 6] * Q[3 * i1 + 2];
    }
    center_n[i] = state[i] + d;
  }
  wave_active = auv_wave_compiled(
      center_n, b_time, P_buoy_waterline_depth, P_wave_height_m,
      P_wave_period_s, P_wave_wavelength_m, P_wave_direction_n,
      P_wave_phase0_rad, P_wave_reference_position_n, P_wave_reference_time_s,
      half, wave_amplitude_m, dp, dc, wave_phase_rad, f_idx_0,
      wave_wavevector_n);
  nodes.contents[0] = -0.7745966692414834;
  weights.contents[0] = 0.55555555555555558;
  nodes.contents[1] = 0.0;
  weights.contents[1] = 0.88888888888888884;
  nodes.contents[2] = 0.7745966692414834;
  weights.contents[2] = 0.55555555555555558;
  b_points.contents.set_size(0, 2);
  b_area_weights.contents.set_size(0);
  b_load_weights.contents.set_size(0);
  shallow = rtInf;
  deep = rtMinusInf;
  //  对正偏移w=(k+1)*(x/c+1/2)^k，对负偏移镜像；均值x/c=reference_offset_c。
  d = muDoubleScalarAbs(reference_offset_c);
  power.contents = 4.0 * d / (1.0 - 2.0 * d);
  //  The sparse rule keeps exact wet and load zeroth/first moments. Higher
  //  spatial variations of force are approximated at each cell's load centroid.
  //  Waves and non-quadratic chord profiles retain the original dense rule.
  if (c_P_main_wings_integration_stri && (!wave_active) &&
      ((muDoubleScalarAbs(power.contents - 2.0) < 1.0E-12) ||
       (power.contents == 0.0))) {
    coder::b_captured_var normal;
    normal.contents[0] = RQ[2];
    normal.contents[1] = RQ[5];
    normal.contents[2] = RQ[8];
    H.contents = center_n[2] - P_buoy_waterline_depth;
    if (!P_surface_enable) {
      normal.contents[0] = 0.0;
      normal.contents[1] = 0.0;
      normal.contents[2] = 1.0;
      H.contents = muDoubleScalarMax(foil_thickness, 1.0);
    }
    auv_wing_strip_quadrature(
        foil_chord, b.contents, foil_thickness, normal.contents, H.contents,
        c_P_main_wings_integration_chor, c_P_main_wings_integration_span,
        reference_offset_c, b_points.contents, b_area_weights.contents,
        b_load_weights.contents, geometry.wet_centroid_local_m,
        geometry.load_centroid_local_m);
    half = muDoubleScalarAbs(normal.contents[0]) * foil_chord / 2.0 +
           muDoubleScalarAbs(normal.contents[1]) * b.contents / 2.0;
    a.contents = muDoubleScalarAbs(normal.contents[2]) * foil_thickness / 2.0;
    geometry.wet_fraction = muDoubleScalarMin(
        muDoubleScalarMax(coder::sum(b_area_weights.contents), 0.0), 1.0);
    geometry.wet_load_fraction = coder::sum(b_load_weights.contents);
    geometry.shallowest_depth_m = (H.contents - half) - a.contents;
    geometry.deepest_depth_m = (H.contents + half) + a.contents;
    geometry.chord_load_power = power.contents;
    geometry.c_wave_surface_linearized_per_c = false;
  } else {
    __m128d r;
    real_T b_y1;
    real_T d2;
    real_T x0;
    real_T x1;
    boolean_T guard1;
    guard1 = false;
    if (!wave_active) {
      H.contents = center_n[2] - P_buoy_waterline_depth;
      half = muDoubleScalarAbs(RQ[2]) * foil_chord / 2.0 +
             muDoubleScalarAbs(RQ[5]) * b.contents / 2.0;
      a.contents = muDoubleScalarAbs(RQ[8]) * foil_thickness / 2.0;
      shallow = (H.contents - half) - a.contents;
      deep = (H.contents + half) + a.contents;
      if ((shallow >= 0.0) || (!P_surface_enable)) {
        uint32_T b_index;
        //  全湿的参考高斯点/权重与姿态、速度无关，只生成一次；仍保留全部积分点。
        f_idx_0 = b.contents;
        idx = static_cast<int32_T>(c_P_main_wings_integration_chor *
                                   c_P_main_wings_integration_span * 9.0);
        b_points.contents.set_size(idx, 2);
        partialTrueCount = idx << 1;
        for (i = 0; i < partialTrueCount; i++) {
          b_points.contents[i] = 0.0;
        }
        b_area_weights.contents.set_size(idx);
        for (i = 0; i < idx; i++) {
          b_area_weights.contents[i] = 0.0;
        }
        b_index = 0U;
        i = static_cast<int32_T>(c_P_main_wings_integration_chor);
        if (i - 1 >= 0) {
          i3 = static_cast<int32_T>(c_P_main_wings_integration_span);
          if (i3 - 1 >= 0) {
            d1 = foil_chord * f_idx_0;
          }
        }
        for (int32_T ix{0}; ix < i; ix++) {
          x0 = -foil_chord / 2.0 + ((static_cast<real_T>(ix) + 1.0) - 1.0) *
                                       foil_chord /
                                       c_P_main_wings_integration_chor;
          x1 = x0 + foil_chord / c_P_main_wings_integration_chor;
          if (static_cast<int32_T>(c_P_main_wings_integration_span) - 1 >= 0) {
            rect[0] = x0;
            rect[1] = x1;
            rect[2] = x1;
            rect[3] = x0;
            dx = x1 - x0;
          }
          for (int32_T iy{0}; iy < i3; iy++) {
            half = -f_idx_0 / 2.0 + ((static_cast<real_T>(iy) + 1.0) - 1.0) *
                                        f_idx_0 /
                                        c_P_main_wings_integration_span;
            b_y1 = half + f_idx_0 / c_P_main_wings_integration_span;
            rect[4] = half;
            rect[5] = half;
            rect[6] = b_y1;
            rect[7] = b_y1;
            half = b_y1 - half;
            d = coder::sumColumnB(rect, 1) / 4.0;
            d2 = coder::sumColumnB(rect, 2) / 4.0;
            for (partialTrueCount = 0; partialTrueCount < 3;
                 partialTrueCount++) {
              jac = d + (0.7745966692414834 *
                             static_cast<real_T>(partialTrueCount) -
                         0.7745966692414834) *
                            dx / 2.0;
              b_points.contents[static_cast<int32_T>(b_index)] = jac;
              b_points.contents[static_cast<int32_T>(b_index) +
                                b_points.contents.size(0)] =
                  d2 + -0.7745966692414834 * half / 2.0;
              dp = dx * half * dv[partialTrueCount];
              dc = dp * 0.55555555555555558 / 4.0 / d1;
              b_area_weights.contents[static_cast<int32_T>(b_index)] = dc;
              b_points.contents[static_cast<int32_T>(b_index + 1U)] = jac;
              b_points.contents[(static_cast<int32_T>(b_index) +
                                 b_points.contents.size(0)) +
                                1] = d2 + 0.0 * half / 2.0;
              b_area_weights.contents[static_cast<int32_T>(b_index + 1U)] =
                  dp * 0.88888888888888884 / 4.0 / d1;
              b_points.contents[static_cast<int32_T>(b_index + 2U)] = jac;
              b_points.contents[(static_cast<int32_T>(b_index) +
                                 b_points.contents.size(0)) +
                                2] = d2 + 0.7745966692414834 * half / 2.0;
              b_area_weights.contents[static_cast<int32_T>(b_index + 2U)] = dc;
              b_index += 3U;
            }
          }
        }
        dp = muDoubleScalarSign(reference_offset_c);
        if (b_area_weights.contents.size(0) == b_points.contents.size(0)) {
          b_load_weights.contents.set_size(idx);
          for (i = 0; i < idx; i++) {
            half = dp * b_points.contents[i] / foil_chord + 0.5;
            b_load_weights.contents[i] =
                b_area_weights.contents[i] *
                ((power.contents + 1.0) *
                 muDoubleScalarPower(muDoubleScalarMax(0.0, half),
                                     power.contents));
          }
        } else {
          binary_expand_op_108(b_load_weights, b_area_weights, power, dp,
                               b_points, foil_chord);
        }
        geometry.wet_fraction = 1.0;
        half = coder::sum(b_load_weights.contents);
        geometry.wet_load_fraction = half;
        coder::internal::blas::mtimes(b_points.contents,
                                      b_area_weights.contents, e);
        r = _mm_loadu_pd(&e[0]);
        _mm_storeu_pd(
            &geometry.wet_centroid_local_m[0],
            _mm_div_pd(r, _mm_set1_pd(coder::sum(b_area_weights.contents))));
        coder::internal::blas::mtimes(b_points.contents,
                                      b_load_weights.contents, e);
        r = _mm_loadu_pd(&e[0]);
        _mm_storeu_pd(&geometry.load_centroid_local_m[0],
                      _mm_div_pd(r, _mm_set1_pd(half)));
        geometry.shallowest_depth_m = shallow;
        geometry.deepest_depth_m = deep;
        geometry.chord_load_power = power.contents;
        geometry.c_wave_surface_linearized_per_c = false;
      } else {
        guard1 = true;
      }
    } else {
      guard1 = true;
    }
    if (guard1) {
      i = static_cast<int32_T>(c_P_main_wings_integration_chor);
      for (int32_T ix{0}; ix < i; ix++) {
        x0 = -foil_chord / 2.0 + ((static_cast<real_T>(ix) + 1.0) - 1.0) *
                                     foil_chord /
                                     c_P_main_wings_integration_chor;
        x1 = x0 + foil_chord / c_P_main_wings_integration_chor;
        i1 = static_cast<int32_T>(c_P_main_wings_integration_span);
        if (static_cast<int32_T>(c_P_main_wings_integration_span) - 1 >= 0) {
          rect[0] = x0;
          rect[1] = x1;
          rect[2] = x1;
          rect[3] = x0;
        }
        for (int32_T iy{0}; iy < i1; iy++) {
          __m128d r1;
          coder::b_captured_var normal;
          int32_T k;
          boolean_T c_b;
          boolean_T exitg1;
          half = -b.contents / 2.0 + ((static_cast<real_T>(iy) + 1.0) - 1.0) *
                                         b.contents /
                                         c_P_main_wings_integration_span;
          b_y1 = half + b.contents / c_P_main_wings_integration_span;
          rect[4] = half;
          rect[5] = half;
          rect[6] = b_y1;
          rect[7] = b_y1;
          f_idx_1 = (x0 + x1) / 2.0;
          f_idx_0 = (half + b_y1) / 2.0;
          normal.contents[0] = RQ[2];
          normal.contents[1] = RQ[5];
          normal.contents[2] = RQ[8];
          H.contents = center_n[2] - P_buoy_waterline_depth;
          if (wave_active) {
            r = _mm_loadu_pd(&RQ[0]);
            r = _mm_mul_pd(r, _mm_set1_pd(f_idx_1));
            r1 = _mm_loadu_pd(&RQ[3]);
            r1 = _mm_mul_pd(r1, _mm_set1_pd(f_idx_0));
            r = _mm_add_pd(r, r1);
            r1 = _mm_loadu_pd(&RQ[6]);
            r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
            r = _mm_add_pd(r, r1);
            r1 = _mm_loadu_pd(&center_n[0]);
            r = _mm_add_pd(r1, r);
            _mm_storeu_pd(&point_n[0], r);
            r = _mm_sub_pd(r, r1);
            _mm_storeu_pd(&b_b[0], r);
            d = center_n[2];
            d1 = d + ((RQ[2] * f_idx_1 + RQ[5] * f_idx_0) + RQ[8] * 0.0);
            point_n[2] = d1;
            b_b[2] = d1 - d;
            n_t = (ptrdiff_t)3;
            incx_t = (ptrdiff_t)1;
            incy_t = (ptrdiff_t)1;
            half = ddot(&n_t, &wave_wavevector_n[0], &incx_t, &b_b[0], &incy_t);
            half = wave_phase_rad - half;
            dp = wave_amplitude_m * muDoubleScalarCos(half);
            d = wave_wavevector_n[0];
            d1 = wave_wavevector_n[1];
            d2 = wave_wavevector_n[2];
            for (i2 = 0; i2 < 3; i2++) {
              jac = RQ[3 * i2 + 2];
              normal.contents[i2] =
                  jac - ((dp * d * RQ[3 * i2] + dp * d1 * RQ[3 * i2 + 1]) +
                         dp * d2 * jac);
            }
            H.contents =
                (point_n[2] - (P_buoy_waterline_depth -
                               wave_amplitude_m * muDoubleScalarSin(half))) -
                (normal.contents[0] * f_idx_1 + normal.contents[1] * f_idx_0);
          }
          a.contents =
              muDoubleScalarAbs(normal.contents[2]) * foil_thickness / 2.0;
          d = normal.contents[0];
          d1 = normal.contents[1];
          for (i2 = 0; i2 <= 2; i2 += 2) {
            r = _mm_loadu_pd(&rect[i2]);
            r = _mm_mul_pd(r, _mm_set1_pd(d));
            r1 = _mm_loadu_pd(&rect[i2 + 4]);
            r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
            r = _mm_add_pd(r, r1);
            r = _mm_add_pd(_mm_set1_pd(H.contents), r);
            _mm_storeu_pd(&depths[i2], r);
          }
          c_b = !muDoubleScalarIsNaN(depths[0]);
          if (c_b) {
            idx = 1;
          } else {
            idx = 0;
            k = 2;
            exitg1 = false;
            while ((!exitg1) && (k < 5)) {
              if (!muDoubleScalarIsNaN(depths[k - 1])) {
                idx = k;
                exitg1 = true;
              } else {
                k++;
              }
            }
          }
          if (idx == 0) {
            half = depths[0];
          } else {
            half = depths[idx - 1];
            i2 = idx + 1;
            for (k = i2; k < 5; k++) {
              d = depths[k - 1];
              if (half > d) {
                half = d;
              }
            }
          }
          shallow = muDoubleScalarMin(shallow, half - a.contents);
          if (c_b) {
            idx = 1;
          } else {
            idx = 0;
            k = 2;
            exitg1 = false;
            while ((!exitg1) && (k < 5)) {
              if (!muDoubleScalarIsNaN(depths[k - 1])) {
                idx = k;
                exitg1 = true;
              } else {
                k++;
              }
            }
          }
          if (idx == 0) {
            dp = depths[0];
          } else {
            dp = depths[idx - 1];
            i2 = idx + 1;
            for (k = i2; k < 5; k++) {
              d = depths[k - 1];
              if (dp < d) {
                dp = d;
              }
            }
          }
          deep = muDoubleScalarMax(deep, dp + a.contents);
          if (!P_surface_enable) {
            integrate_rectangle(c, b, b_reference_offset_c, power, b_points,
                                b_area_weights, b_load_weights, point, nodes,
                                weights, rect);
          } else if (!(dp <= -a.contents)) {
            if (half >= a.contents) {
              integrate_rectangle(c, b, b_reference_offset_c, power, b_points,
                                  b_area_weights, b_load_weights, point, nodes,
                                  weights, rect);
            } else {
              int32_T breaks_size[2];
              int32_T trueCount;
              //  在干区/部分湿厚度/全湿的线性分界上裁剪，使静水湿面积与一阶矩可精确积分。
              e[0] = -a.contents;
              e[1] = a.contents;
              coder::unique_vector(e, breaks_data, breaks_size);
              idx = breaks_size[1];
              trueCount = 0;
              partialTrueCount = 0;
              for (int32_T b_i{0}; b_i < idx; b_i++) {
                d = breaks_data[b_i];
                if ((d > half) && (d < dp)) {
                  trueCount++;
                  tmp_data[partialTrueCount] = static_cast<int8_T>(b_i);
                  partialTrueCount++;
                }
              }
              i2 = trueCount + 2;
              depths[0] = rtMinusInf;
              for (i3 = 0; i3 < trueCount; i3++) {
                depths[i3 + 1] = breaks_data[tmp_data[i3]];
              }
              depths[trueCount + 1] = rtInf;
              for (k = 0; k <= i2 - 2; k++) {
                int32_T i4;
                boolean_T guard2;
                d = depths[k];
                if (muDoubleScalarIsInf(d) || muDoubleScalarIsNaN(d)) {
                  out.set_size(4, 2);
                  for (i3 = 0; i3 < 8; i3++) {
                    out[i3] = rect[i3];
                  }
                } else {
                  out.set_size(0, 2);
                  breaks_data[0] = rect[3];
                  breaks_data[1] = b_y1;
                  dp = (H.contents + (normal.contents[0] * rect[3] +
                                      b_y1 * normal.contents[1])) -
                       d;
                  for (idx = 0; idx < 4; idx++) {
                    half = rect[idx + 4];
                    dc = (H.contents + (rect[idx] * normal.contents[0] +
                                        half * normal.contents[1])) -
                         depths[k];
                    if ((dc >= 0.0) != (dp >= 0.0)) {
                      f_idx_0 = dp - dc;
                      partialTrueCount = out.size(0);
                      i3 = out.size(0) + 1;
                      b_out.set_size(out.size(0) + 1, 2);
                      for (i4 = 0; i4 < 2; i4++) {
                        for (int32_T i5{0}; i5 < partialTrueCount; i5++) {
                          b_out[i5 + b_out.size(0) * i4] =
                              out[i5 + out.size(0) * i4];
                        }
                      }
                      b_out[out.size(0)] =
                          breaks_data[0] +
                          (rect[idx] - breaks_data[0]) * dp / f_idx_0;
                      b_out[out.size(0) + b_out.size(0)] =
                          breaks_data[1] +
                          (half - breaks_data[1]) * dp / f_idx_0;
                      out.set_size(i3, 2);
                      partialTrueCount = b_out.size(0) << 1;
                      for (i3 = 0; i3 < partialTrueCount; i3++) {
                        out[i3] = b_out[i3];
                      }
                    }
                    if (dc >= 0.0) {
                      partialTrueCount = out.size(0);
                      i3 = out.size(0) + 1;
                      b_out.set_size(out.size(0) + 1, 2);
                      for (i4 = 0; i4 < 2; i4++) {
                        for (int32_T i5{0}; i5 < partialTrueCount; i5++) {
                          b_out[i5 + b_out.size(0) * i4] =
                              out[i5 + out.size(0) * i4];
                        }
                      }
                      b_out[out.size(0)] = rect[idx];
                      b_out[out.size(0) + b_out.size(0)] = half;
                      out.set_size(i3, 2);
                      partialTrueCount = b_out.size(0) << 1;
                      for (i3 = 0; i3 < partialTrueCount; i3++) {
                        out[i3] = b_out[i3];
                      }
                    }
                    breaks_data[0] = rect[idx];
                    breaks_data[1] = half;
                    dp = dc;
                  }
                }
                guard2 = false;
                if (out.size(0) == 0) {
                  guard2 = true;
                } else {
                  d = depths[k + 1];
                  if (muDoubleScalarIsInf(d) || muDoubleScalarIsNaN(d)) {
                    guard2 = true;
                  } else {
                    poly.set_size(0, 2);
                    half = out[out.size(0) - 1];
                    breaks_data[0] = half;
                    dp = out[(out.size(0) + out.size(0)) - 1];
                    breaks_data[1] = dp;
                    dp = -((H.contents + (half * normal.contents[0] +
                                          dp * normal.contents[1])) -
                           d);
                    i3 = out.size(0);
                    for (idx = 0; idx < i3; idx++) {
                      dc = -((H.contents +
                              (out[idx] * normal.contents[0] +
                               out[idx + out.size(0)] * normal.contents[1])) -
                             d);
                      if ((dc >= 0.0) != (dp >= 0.0)) {
                        f_idx_0 = dp - dc;
                        partialTrueCount = poly.size(0);
                        i4 = poly.size(0) + 1;
                        b_out.set_size(poly.size(0) + 1, 2);
                        for (int32_T i5{0}; i5 < 2; i5++) {
                          for (trueCount = 0; trueCount < partialTrueCount;
                               trueCount++) {
                            b_out[trueCount + b_out.size(0) * i5] =
                                poly[trueCount + poly.size(0) * i5];
                          }
                        }
                        b_out[poly.size(0)] =
                            breaks_data[0] +
                            (out[idx] - breaks_data[0]) * dp / f_idx_0;
                        b_out[poly.size(0) + b_out.size(0)] =
                            breaks_data[1] +
                            (out[idx + out.size(0)] - breaks_data[1]) * dp /
                                f_idx_0;
                        poly.set_size(i4, 2);
                        partialTrueCount = b_out.size(0) << 1;
                        for (i4 = 0; i4 < partialTrueCount; i4++) {
                          poly[i4] = b_out[i4];
                        }
                      }
                      if (dc >= 0.0) {
                        partialTrueCount = poly.size(0);
                        i4 = poly.size(0) + 1;
                        b_out.set_size(poly.size(0) + 1, 2);
                        for (int32_T i5{0}; i5 < 2; i5++) {
                          for (trueCount = 0; trueCount < partialTrueCount;
                               trueCount++) {
                            b_out[trueCount + b_out.size(0) * i5] =
                                poly[trueCount + poly.size(0) * i5];
                          }
                        }
                        b_out[poly.size(0)] = out[idx];
                        b_out[poly.size(0) + b_out.size(0)] =
                            out[idx + out.size(0)];
                        poly.set_size(i4, 2);
                        partialTrueCount = b_out.size(0) << 1;
                        for (i4 = 0; i4 < partialTrueCount; i4++) {
                          poly[i4] = b_out[i4];
                        }
                      }
                      breaks_data[0] = out[idx];
                      breaks_data[1] = out[idx + out.size(0)];
                      dp = dc;
                    }
                  }
                }
                if (guard2) {
                  poly.set_size(out.size(0), 2);
                  partialTrueCount = out.size(0) << 1;
                  for (i3 = 0; i3 < partialTrueCount; i3++) {
                    poly[i3] = out[i3];
                  }
                }
                if (poly.size(0) >= 3) {
                  coder::mean(poly, breaks_data);
                  i3 = poly.size(0);
                  d = breaks_data[0];
                  d1 = breaks_data[1];
                  for (idx = 0; idx < i3; idx++) {
                    i4 = static_cast<int32_T>(
                        coder::b_mod(static_cast<real_T>(idx) + 1.0,
                                     static_cast<real_T>(poly.size(0))) +
                        1.0);
                    e[0] = poly[idx] - breaks_data[0];
                    f_idx_0 = poly[i4 - 1] - breaks_data[0];
                    e[1] = poly[idx + poly.size(0)] - breaks_data[1];
                    f_idx_1 = poly[(i4 + poly.size(0)) - 1] - breaks_data[1];
                    jac = muDoubleScalarAbs(e[0] * f_idx_1 - f_idx_0 * e[1]);
                    if (!(jac == 0.0)) {
                      //  Duffy变换：单位正方形的3x3高斯规则映射到三角形。
                      for (trueCount = 0; trueCount < 3; trueCount++) {
                        u = (nodes.contents[trueCount] + 1.0) / 2.0;
                        for (int32_T b_i{0}; b_i < 3; b_i++) {
                          dp = (1.0 - u) * ((nodes.contents[b_i] + 1.0) / 2.0);
                          d2 = (d + u * e[0]) + dp * f_idx_0;
                          point.contents[0] = d2;
                          half = d2 * normal.contents[0];
                          d2 = (d1 + u * e[1]) + dp * f_idx_1;
                          point.contents[1] = d2;
                          half += d2 * normal.contents[1];
                          half += H.contents;
                          if (a.contents > 0.0) {
                            half = muDoubleScalarMin(
                                muDoubleScalarMax((half + a.contents) /
                                                      (2.0 * a.contents),
                                                  0.0),
                                1.0);
                          } else {
                            half = (half >= 0.0);
                          }
                          half = jac * (1.0 - u) * weights.contents[trueCount] *
                                 weights.contents[b_i] / 4.0 * half /
                                 (foil_chord * b.contents);
                          if (!(half <= 0.0)) {
                            partialTrueCount = b_points.contents.size(0);
                            points.set_size(b_points.contents.size(0) + 1, 2);
                            for (i4 = 0; i4 < 2; i4++) {
                              for (int32_T i5{0}; i5 < partialTrueCount; i5++) {
                                points[i5 + points.size(0) * i4] =
                                    b_points.contents
                                        [i5 + b_points.contents.size(0) * i4];
                              }
                            }
                            points[b_points.contents.size(0)] =
                                point.contents[0];
                            points[b_points.contents.size(0) + points.size(0)] =
                                d2;
                            b_points.contents.set_size(
                                b_points.contents.size(0) + 1, 2);
                            partialTrueCount = points.size(0) << 1;
                            for (i4 = 0; i4 < partialTrueCount; i4++) {
                              b_points.contents[i4] = points[i4];
                            }
                            i4 = b_area_weights.contents.size(0);
                            b_area_weights.contents.set_size(
                                b_area_weights.contents.size(0) + 1);
                            b_area_weights.contents[i4] = half;
                            i4 = b_load_weights.contents.size(0);
                            b_load_weights.contents.set_size(
                                b_load_weights.contents.size(0) + 1);
                            b_load_weights.contents[i4] =
                                half * ((power.contents + 1.0) *
                                        muDoubleScalarPower(
                                            muDoubleScalarMax(
                                                0.0, muDoubleScalarSign(
                                                         reference_offset_c) *
                                                             point.contents[0] /
                                                             foil_chord +
                                                         0.5),
                                            power.contents));
                          }
                        }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
      half = coder::sum(b_area_weights.contents);
      geometry.wet_fraction =
          muDoubleScalarMin(muDoubleScalarMax(half, 0.0), 1.0);
      if ((shallow >= 0.0) || (!P_surface_enable)) {
        geometry.wet_fraction = 1.0;
      }
      if (b_points.contents.size(0) == 0) {
        geometry.wet_centroid_local_m[0] = rtNaN;
        geometry.load_centroid_local_m[0] = rtNaN;
        geometry.wet_centroid_local_m[1] = rtNaN;
        geometry.load_centroid_local_m[1] = rtNaN;
      } else {
        coder::internal::blas::mtimes(b_points.contents,
                                      b_area_weights.contents, breaks_data);
        r = _mm_loadu_pd(&breaks_data[0]);
        _mm_storeu_pd(&geometry.wet_centroid_local_m[0],
                      _mm_div_pd(r, _mm_set1_pd(half)));
        coder::internal::blas::mtimes(b_points.contents,
                                      b_load_weights.contents, e);
        r = _mm_loadu_pd(&e[0]);
        _mm_storeu_pd(
            &geometry.load_centroid_local_m[0],
            _mm_div_pd(r, _mm_set1_pd(coder::sum(b_load_weights.contents))));
      }
      geometry.wet_load_fraction = coder::sum(b_load_weights.contents);
      geometry.shallowest_depth_m = shallow;
      geometry.deepest_depth_m = deep;
      geometry.chord_load_power = power.contents;
      geometry.c_wave_surface_linearized_per_c = wave_active;
    }
  }
  points.set_size(b_points.contents.size(0), 2);
  partialTrueCount = b_points.contents.size(0) << 1;
  for (i = 0; i < partialTrueCount; i++) {
    points[i] = b_points.contents[i];
  }
  idx = b_area_weights.contents.size(0);
  area_weights.set_size(b_area_weights.contents.size(0));
  for (i = 0; i < idx; i++) {
    area_weights[i] = b_area_weights.contents[i];
  }
  idx = b_load_weights.contents.size(0);
  load_weights.set_size(b_load_weights.contents.size(0));
  for (i = 0; i < idx; i++) {
    load_weights[i] = b_load_weights.contents[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void auv_main_quadrature_compiled(
    real_T foil_span, real_T foil_chord, real_T foil_thickness, real_T Q[9],
    real_T center[3], real_T state[12],
    boolean_T c_P_main_wings_integration_stri,
    real_T c_P_main_wings_integration_chor,
    real_T c_P_main_wings_integration_span, real_T P_buoy_waterline_depth,
    boolean_T P_surface_enable, real_T P_wave_height_m, real_T P_wave_period_s,
    real_T P_wave_wavelength_m, real_T P_wave_direction_n[3],
    real_T P_wave_phase0_rad, real_T P_wave_reference_position_n[3],
    real_T P_wave_reference_time_s, real_T b_time, real_T reference_offset_c,
    coder::array<real_T, 2U> &points, coder::array<real_T, 1U> &area_weights,
    coder::array<real_T, 1U> &load_weights, struct21_T &geometry)
{
  static const int8_T b_a[9]{1, 0, 0, 0, -1, 0, 0, 0, 1};
  int32_T Q_tmp;
  int32_T scalarLB;
  boolean_T mirrored;
  //  Evaluate starboard in reflected coordinates. Polar positions use S and
  //  rotations use S*Q*S, then local span coordinates are reflected back.
  //  This preserves the physical query for arbitrary roll, yaw and waves while
  //  giving mirror wings identical quadrature/reduction order in symmetric
  //  flow. No force, velocity or asymmetric control input is projected to zero.
  mirrored = (center[1] > 0.0);
  if (mirrored) {
    real_T a[9];
    real_T c_a[3];
    for (int32_T i{0}; i < 3; i++) {
      int8_T i1;
      int8_T i2;
      int8_T i3;
      i1 = b_a[i];
      i2 = b_a[i + 3];
      i3 = b_a[i + 6];
      for (scalarLB = 0; scalarLB < 3; scalarLB++) {
        a[i + 3 * scalarLB] = (static_cast<real_T>(i1) * Q[3 * scalarLB] +
                               static_cast<real_T>(i2) * Q[3 * scalarLB + 1]) +
                              static_cast<real_T>(i3) * Q[3 * scalarLB + 2];
      }
    }
    for (int32_T i{0}; i < 3; i++) {
      real_T d;
      real_T d1;
      real_T d2;
      real_T d3;
      d = a[i];
      d1 = a[i + 3];
      d2 = a[i + 6];
      d3 = 0.0;
      for (scalarLB = 0; scalarLB < 3; scalarLB++) {
        Q_tmp = i + 3 * scalarLB;
        Q[Q_tmp] = (d * static_cast<real_T>(b_a[3 * scalarLB]) +
                    d1 * static_cast<real_T>(b_a[3 * scalarLB + 1])) +
                   d2 * static_cast<real_T>(b_a[3 * scalarLB + 2]);
        d3 += static_cast<real_T>(b_a[Q_tmp]) * center[scalarLB];
      }
      c_a[i] = d3;
    }
    center[0] = c_a[0];
    center[1] = c_a[1];
    center[2] = c_a[2];
    for (int32_T i{0}; i < 6; i++) {
      Q_tmp = (i << 1) + 1;
      state[Q_tmp] = -state[Q_tmp];
    }
    P_wave_direction_n[1] = -P_wave_direction_n[1];
    P_wave_reference_position_n[1] = -P_wave_reference_position_n[1];
  }
  local_quadrature(
      foil_span, foil_chord, foil_thickness, Q, center, state,
      c_P_main_wings_integration_stri, c_P_main_wings_integration_chor,
      c_P_main_wings_integration_span, P_buoy_waterline_depth, P_surface_enable,
      P_wave_height_m, P_wave_period_s, P_wave_wavelength_m, P_wave_direction_n,
      P_wave_phase0_rad, P_wave_reference_position_n, P_wave_reference_time_s,
      b_time, reference_offset_c, points, area_weights, load_weights, geometry);
  if (mirrored) {
    int32_T vectorUB;
    Q_tmp = points.size(0);
    scalarLB = (points.size(0) / 2) << 1;
    vectorUB = scalarLB - 2;
    for (int32_T i{0}; i <= vectorUB; i += 2) {
      __m128d r;
      r = _mm_loadu_pd(&points[i + points.size(0)]);
      _mm_storeu_pd(&points[i + points.size(0)],
                    _mm_mul_pd(r, _mm_set1_pd(-1.0)));
    }
    for (int32_T i{scalarLB}; i < Q_tmp; i++) {
      points[i + points.size(0)] = -points[i + points.size(0)];
    }
    geometry.wet_centroid_local_m[1] = -geometry.wet_centroid_local_m[1];
    geometry.load_centroid_local_m[1] = -geometry.load_centroid_local_m[1];
  }
}

// End of code generation (auv_main_quadrature_compiled.cpp)
