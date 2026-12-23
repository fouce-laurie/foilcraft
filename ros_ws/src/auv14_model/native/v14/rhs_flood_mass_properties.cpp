//
// rhs_flood_mass_properties.cpp
//
// Code generation for function 'rhs_flood_mass_properties'
//

// Include files
#include "rhs_flood_mass_properties.h"
#include "auv_flood_geometry.h"
#include "auv_geometry_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "combineVectorElements.h"
#include "rt_nonfinite.h"
#include "sort.h"
#include "sumMatrixIncludeNaN.h"
#include "blas.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstddef>
#include <cstring>
#include <emmintrin.h>

// Variable Definitions
static emlrtMCInfo emlrtMCI{
    87,                // lineNo
    96,                // colNo
    "clipped_moments", // fName
    "C:"
    "\\Users\\li145\\Desktop\\\xe6\xb7\xb7\xe5\x8a\xa8\xe9\xa1\xb9\xe7\x9b\xae"
    "\\\xe5\xbb\xba\xe6\xa8\xa1\\auv_closed_loop_parameter"
    "ized\\auv_model_v14\\accelerators\\generated_v14_rhs\\rhs_flood_mass_"
    "properties.m" // pName
};

// Function Declarations
static void b_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               real_T ret_data[], int32_T ret_size[2]);

static real_T b_positive_mean(real_T t, real_T a, real_T b);

static const mxArray *convhulln(const mxArray *m1, emlrtMCInfo &location);

static void emlrt_marshallIn(const mxArray *a__output_of_convhulln_,
                             const char_T *identifier, real_T y_data[],
                             int32_T y_size[2]);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId,
                             real_T y_data[], int32_T y_size[2]);

// Function Definitions
static void b_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               real_T ret_data[], int32_T ret_size[2])
{
  static const int32_T dims[2]{40, 3};
  boolean_T bv[2]{true, false};
  emlrtCheckVsBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 2U,
                            (const void *)&dims[0], &bv[0], &ret_size[0]);
  emlrtImportArrayR2015b(emlrtRootTLSGlobal, src, &ret_data[0], 8, false);
  emlrtDestroyArray(&src);
}

static real_T b_positive_mean(real_T t, real_T a, real_T b)
{
  real_T b_value;
  //  E[max(t-Ua-Ub,0)]；a<=b，零区间取严格极限。
  if (t <= 0.0) {
    b_value = 0.0;
  } else {
    b_value = a + b;
    if (t >= b_value) {
      b_value = t - b_value / 2.0;
    } else if (a == 0.0) {
      b_value = t * t / (2.0 * b);
    } else if (t <= a) {
      b_value = muDoubleScalarPower(t, 3.0) / (6.0 * a * b);
    } else if (t <= b) {
      b_value = ((3.0 * t * t - 3.0 * a * t) + a * a) / (6.0 * b);
    } else {
      b_value = (((3.0 * t * t - 3.0 * a * t) + a * a) -
                 muDoubleScalarPower(t - b, 3.0) / a) /
                (6.0 * b);
    }
  }
  return b_value;
}

static const mxArray *convhulln(const mxArray *m1, emlrtMCInfo &location)
{
  const mxArray *m;
  const mxArray *pArray;
  pArray = m1;
  return emlrtCallMATLABR2012b(emlrtRootTLSGlobal, 1, &m, 1, &pArray,
                               "convhulln", true, &location);
}

static void emlrt_marshallIn(const mxArray *a__output_of_convhulln_,
                             const char_T *identifier, real_T y_data[],
                             int32_T y_size[2])
{
  emlrtMsgIdentifier thisId;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  emlrt_marshallIn(emlrtAlias(a__output_of_convhulln_), &thisId, y_data,
                   y_size);
  emlrtDestroyArray(&a__output_of_convhulln_);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId,
                             real_T y_data[], int32_T y_size[2])
{
  b_emlrt_marshallIn(emlrtAlias(u), parentId, y_data, y_size);
  emlrtDestroyArray(&u);
}

void rhs_flood_mass_properties(
    real_T P_env_rho, const real_T c_P_geom_main_wing_installation[4],
    const real_T P_geom_front_hinge_b[3],
    const real_T P_geom_front_secondary_hinge_b[3], real_T P_geom_front_arm_L,
    real_T P_geom_front_arm_zero_angle, real_T P_geom_front_wing_half_span,
    const real_T P_geom_front_wing_offset_tip_b[3],
    const real_T c_P_geom_front_wing_offset_tip_[3],
    boolean_T c_P_geom_front_wing_chord_follo,
    const real_T P_geom_rear_hinge_b[3],
    const real_T P_geom_rear_secondary_hinge_b[3], real_T P_geom_rear_arm_L,
    real_T P_geom_rear_arm_zero_angle, const g_struct_T &P_geom_rear_wing,
    const real_T P_geom_prop_offset_rear_tip_b[3],
    const real_T c_P_geom_prop_offset_rear_tip_l[3], real_T P_mass_hull,
    real_T P_mass_front_arm, real_T P_mass_front_wing, real_T P_mass_rear_arm,
    real_T P_mass_rear_wing, real_T P_mass_prop,
    const real_T P_mass_hull_cg_b[3], const n_struct_T &P_midwing,
    const ac_struct_T &P_fixed_prop, const s_struct_T &P_rudder,
    const cc_struct_T &P_transition, const ec_struct_T &P_flood, real_T volume,
    real_T normal[3], real_T command_fold_front_deg,
    real_T command_fold_rear_deg,
    const real_T command_side_wing_rotation_deg[2], hc_struct_T &water)
{
  __m128d r;
  __m128d r1;
  __m128d r2;
  __m128d r3;
  ptrdiff_t b_incx_t;
  ptrdiff_t b_incy_t;
  ptrdiff_t b_n_t;
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  coder::array<real_T, 2U> b_points;
  coder::array<real_T, 2U> points;
  const mxArray *m;
  const mxArray *y;
  real_T faces_data[120];
  real_T vertices[24];
  real_T S[9];
  real_T a[9];
  real_T b[9];
  real_T s[8];
  real_T b_a[3];
  real_T b_b[3];
  real_T b_c[3];
  real_T b_first[3];
  real_T c[3];
  real_T inside[3];
  real_T target[3];
  real_T widths[3];
  real_T b_dv[2];
  real_T absxk;
  real_T cut;
  real_T scale;
  real_T t;
  real_T total;
  real_T *pData;
  int32_T faces_size[2];
  int32_T b_i;
  int32_T i;
  int32_T i1;
  int32_T idx;
  int8_T tmp_data[8];
  boolean_T reflect;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  //  连通舱剩余水的统一质量属性；不计算泵力或外部浮力。
  //  所需参数：P.flood.enable/preserve_dry_cg/capacity_m3/initial_water_volume_m3、geometry.center_b/dimensions_m
  //  [m]；P.env.rho。
  //  state(13)为水量；可选volume/normal供质量矩阵导数计算，normal为艇体系重力向下单位方向。
  //  初版：单个等效连通长方体，静水水平液面；忽略加速度液面倾斜、晃荡及内部相对动量。
  //  半空间精确裁剪后求水形；preserve_dry_cg时仅将重量/惯性等效到当前干艇重心，水面/吸口几何不平移。
  //  可选command用于当前构型干重心，缺省为零折叠角；空volume/normal表示读取状态。
  if (!P_flood.enable) {
    volume = 0.0;
  }
  volume =
      muDoubleScalarMin(muDoubleScalarMax(volume, 0.0), P_flood.capacity_m3);
  scale = 3.3121686421112381E-170;
  absxk = muDoubleScalarAbs(normal[0]);
  if (absxk > 3.3121686421112381E-170) {
    total = 1.0;
    scale = absxk;
  } else {
    t = absxk / 3.3121686421112381E-170;
    total = t * t;
  }
  absxk = muDoubleScalarAbs(normal[1]);
  if (absxk > scale) {
    t = scale / absxk;
    total = total * t * t + 1.0;
    scale = absxk;
  } else {
    t = absxk / scale;
    total += t * t;
  }
  absxk = muDoubleScalarAbs(normal[2]);
  if (absxk > scale) {
    t = scale / absxk;
    total = total * t * t + 1.0;
    scale = absxk;
  } else {
    t = absxk / scale;
    total += t * t;
  }
  total = scale * muDoubleScalarSqrt(total);
  r = _mm_loadu_pd(&normal[0]);
  _mm_storeu_pd(&normal[0], _mm_div_pd(r, _mm_set1_pd(total)));
  r = _mm_set1_pd(0.0);
  _mm_storeu_pd(&water.center_b[0], r);
  _mm_storeu_pd(&target[0], r);
  normal[2] /= total;
  water.center_b[2] = 0.0;
  target[2] = 0.0;
  if (P_flood.preserve_dry_cg && (volume > 0.0)) {
    qc_struct_T expl_temp;
    real_T b_P_mass_hull_cg_b[27];
    //  只求干艇一阶质量矩，避免为一个重心重复装配全部惯量。
    auv_geometry_compiled(
        command_fold_front_deg, command_fold_rear_deg,
        command_side_wing_rotation_deg, c_P_geom_main_wing_installation,
        P_geom_front_hinge_b, P_geom_front_secondary_hinge_b,
        P_geom_front_arm_L, P_geom_front_arm_zero_angle,
        P_geom_front_wing_half_span, P_geom_front_wing_offset_tip_b,
        c_P_geom_front_wing_offset_tip_, c_P_geom_front_wing_chord_follo,
        P_geom_rear_hinge_b, P_geom_rear_secondary_hinge_b, P_geom_rear_arm_L,
        P_geom_rear_arm_zero_angle, P_geom_rear_wing,
        P_geom_prop_offset_rear_tip_b, c_P_geom_prop_offset_rear_tip_l,
        P_midwing.mount_angle, P_midwing.position_port_b,
        P_midwing.position_starboard_b, P_midwing.root_port_b,
        P_midwing.fixed_incidence_port, P_midwing.root_starboard_b,
        P_midwing.fixed_incidence_starboard, P_midwing.rotation,
        P_fixed_prop.offset_from_folding_b, P_rudder, P_transition, expl_temp);
    water.inertia_C[0] = P_mass_hull;
    water.inertia_C[1] = P_mass_front_arm;
    water.inertia_C[2] = P_mass_front_wing;
    water.inertia_C[3] = P_mass_rear_arm;
    water.inertia_C[4] = P_mass_rear_wing;
    water.inertia_C[5] = P_mass_prop;
    water.inertia_C[6] = P_midwing.mass_each;
    water.inertia_C[7] = P_midwing.mass_each;
    water.inertia_C[8] = P_fixed_prop.mass_kg;
    total = coder::c_sumColumnB(water.inertia_C);
    for (i = 0; i < 3; i++) {
      b_P_mass_hull_cg_b[i] = P_mass_hull_cg_b[i];
      b_P_mass_hull_cg_b[i + 3] = expl_temp.r_fa[i];
      b_P_mass_hull_cg_b[i + 6] = expl_temp.r_fw[i];
      b_P_mass_hull_cg_b[i + 9] = expl_temp.r_ra[i];
      b_P_mass_hull_cg_b[i + 12] = expl_temp.r_rw[i];
      b_P_mass_hull_cg_b[i + 15] = expl_temp.r_prop[i];
      b_P_mass_hull_cg_b[i + 18] = expl_temp.r_mid_port[i];
      b_P_mass_hull_cg_b[i + 21] = expl_temp.r_mid_starboard[i];
      b_P_mass_hull_cg_b[i + 24] = expl_temp.r_fixed_prop[i];
      t = 0.0;
      for (i1 = 0; i1 < 9; i1++) {
        t += b_P_mass_hull_cg_b[i + 3 * i1] * water.inertia_C[i1];
      }
      target[i] = t / total;
    }
  }
  //  Preserve the original hull algorithm for very thin near-empty/full
  //  slivers.
  if ((volume > 1.0E-5 * P_flood.capacity_m3) &&
      (volume < 0.99999 * P_flood.capacity_m3)) {
    reflect = true;
  } else {
    reflect = false;
  }
  if (volume == 0.0) {
    std::memset(&water.inertia_O[0], 0, 9U * sizeof(real_T));
    b_first[0] =
        muDoubleScalarAbs(normal[0]) * P_flood.geometry.dimensions_m[0];
    b_first[1] =
        muDoubleScalarAbs(normal[1]) * P_flood.geometry.dimensions_m[1];
    b_first[2] =
        muDoubleScalarAbs(normal[2]) * P_flood.geometry.dimensions_m[2];
    water.surface_level_b = ((normal[0] * P_flood.geometry.center_b[0] +
                              normal[1] * P_flood.geometry.center_b[1]) +
                             normal[2] * P_flood.geometry.center_b[2]) +
                            coder::d_sumColumnB(b_first) / 2.0;
  } else {
    real_T hi;
    real_T lo;
    boolean_T guard1;
    guard1 = false;
    if (volume >= P_flood.capacity_m3) {
      guard1 = true;
    } else {
      scale = 3.3121686421112381E-170;
      absxk = muDoubleScalarAbs(normal[0]);
      if (absxk > 3.3121686421112381E-170) {
        total = 1.0;
        scale = absxk;
      } else {
        t = absxk / 3.3121686421112381E-170;
        total = t * t;
      }
      cut = muDoubleScalarAbs(normal[1]);
      if (cut > scale) {
        t = scale / cut;
        total = total * t * t + 1.0;
        scale = cut;
      } else {
        t = cut / scale;
        total += t * t;
      }
      total = scale * muDoubleScalarSqrt(total);
      if (total < 1.0E-12) {
        guard1 = true;
      } else {
        __m128d r4;
        __m128d r5;
        if (reflect) {
          total = auv_flood_geometry(P_flood.geometry.dimensions_m, normal,
                                     volume, b_first, water.inertia_O, cut);
        } else {
          int32_T k;
          int32_T trueCount;
          boolean_T exitg1;
          for (i = 0; i < 3; i++) {
            for (i1 = 0; i1 < 8; i1++) {
              idx = i1 + (i << 3);
              vertices[idx] = static_cast<real_T>(iv3[idx]) *
                              P_flood.geometry.dimensions_m[i] / 2.0;
            }
          }
          t = normal[0];
          lo = normal[1];
          scale = normal[2];
          for (i = 0; i <= 6; i += 2) {
            r1 = _mm_loadu_pd(&vertices[i]);
            r1 = _mm_mul_pd(r1, _mm_set1_pd(t));
            r2 = _mm_loadu_pd(&vertices[i + 8]);
            r2 = _mm_mul_pd(r2, _mm_set1_pd(lo));
            r1 = _mm_add_pd(r1, r2);
            r2 = _mm_loadu_pd(&vertices[i + 16]);
            r2 = _mm_mul_pd(r2, _mm_set1_pd(scale));
            r1 = _mm_add_pd(r1, r2);
            _mm_storeu_pd(&s[i], r1);
          }
          reflect = !muDoubleScalarIsNaN(s[0]);
          if (reflect) {
            idx = 1;
          } else {
            idx = 0;
            k = 2;
            exitg1 = false;
            while ((!exitg1) && (k < 9)) {
              if (!muDoubleScalarIsNaN(s[k - 1])) {
                idx = k;
                exitg1 = true;
              } else {
                k++;
              }
            }
          }
          if (idx == 0) {
            lo = s[0];
          } else {
            lo = s[idx - 1];
            i = idx + 1;
            for (k = i; k < 9; k++) {
              t = s[k - 1];
              if (lo > t) {
                lo = t;
              }
            }
          }
          if (reflect) {
            idx = 1;
          } else {
            idx = 0;
            k = 2;
            exitg1 = false;
            while ((!exitg1) && (k < 9)) {
              if (!muDoubleScalarIsNaN(s[k - 1])) {
                idx = k;
                exitg1 = true;
              } else {
                k++;
              }
            }
          }
          if (idx == 0) {
            hi = s[0];
          } else {
            hi = s[idx - 1];
            i = idx + 1;
            for (k = i; k < 9; k++) {
              t = s[k - 1];
              if (hi < t) {
                hi = t;
              }
            }
          }
          b_dv[0] = absxk;
          b_dv[1] = cut;
          r1 = _mm_loadu_pd(&b_dv[0]);
          _mm_storeu_pd(
              &widths[0],
              _mm_mul_pd(r1, _mm_loadu_pd(&P_flood.geometry.dimensions_m[0])));
          widths[2] =
              muDoubleScalarAbs(normal[2]) * P_flood.geometry.dimensions_m[2];
          coder::internal::sort(widths);
          scale = P_flood.geometry.dimensions_m[0] *
                  P_flood.geometry.dimensions_m[1] *
                  P_flood.geometry.dimensions_m[2];
          total = coder::d_sumColumnB(widths);
          for (idx = 0; idx < 38; idx++) {
            //  同一长方体的截水体积有解析分段多项式；根搜索不需要38次凸包。
            cut = (lo + hi) / 2.0;
            //  三个独立均匀区间之和的CDF，利用中心对称得到n*x>=cut的体积分数。
            //  先对两个短区间精确积分，再积第三个；因式分解避免近水平姿态相消。
            t = total / 2.0 - cut;
            if (t <= 0.0) {
              absxk = 0.0;
            } else if (t >= total) {
              absxk = 1.0;
            } else {
              reflect = (t > total / 2.0);
              if (reflect) {
                t = total - t;
              }
              absxk = muDoubleScalarMin(
                  muDoubleScalarMax(
                      (b_positive_mean(t, widths[0], widths[1]) -
                       b_positive_mean(t - widths[2], widths[0], widths[1])) /
                          widths[2],
                      0.0),
                  1.0);
              if (reflect) {
                absxk = 1.0 - absxk;
              }
            }
            if (scale * absxk > volume) {
              lo = cut;
            } else {
              hi = cut;
            }
          }
          cut = (lo + hi) / 2.0;
          r1 = _mm_loadu_pd(&s[0]);
          r2 = _mm_set1_pd(cut);
          _mm_storeu_pd(&s[0], _mm_sub_pd(r1, r2));
          r1 = _mm_loadu_pd(&s[2]);
          _mm_storeu_pd(&s[2], _mm_sub_pd(r1, r2));
          r1 = _mm_loadu_pd(&s[4]);
          _mm_storeu_pd(&s[4], _mm_sub_pd(r1, r2));
          r1 = _mm_loadu_pd(&s[6]);
          _mm_storeu_pd(&s[6], _mm_sub_pd(r1, r2));
          trueCount = 0;
          idx = 0;
          for (b_i = 0; b_i < 8; b_i++) {
            if (s[b_i] >= 0.0) {
              trueCount++;
              tmp_data[idx] = static_cast<int8_T>(b_i);
              idx++;
            }
          }
          points.set_size(trueCount, 3);
          for (i = 0; i < 3; i++) {
            for (i1 = 0; i1 < trueCount; i1++) {
              points[i1 + points.size(0) * i] =
                  vertices[tmp_data[i1] + (i << 3)];
            }
          }
          for (k = 0; k < 12; k++) {
            idx = iv4[k] - 1;
            t = s[idx];
            i = iv4[k + 12];
            lo = s[i - 1];
            if (t * lo < 0.0) {
              hi = t / (t - lo);
              trueCount = points.size(0);
              i1 = points.size(0) + 1;
              b_points.set_size(points.size(0) + 1, 3);
              for (b_i = 0; b_i < 3; b_i++) {
                for (int32_T i2{0}; i2 < trueCount; i2++) {
                  b_points[i2 + b_points.size(0) * b_i] =
                      points[i2 + points.size(0) * b_i];
                }
              }
              b_points[points.size(0)] =
                  vertices[idx] + hi * (vertices[i - 1] - vertices[idx]);
              absxk = vertices[idx + 8];
              b_points[points.size(0) + b_points.size(0)] =
                  absxk + hi * (vertices[i + 7] - absxk);
              absxk = vertices[idx + 16];
              b_points[points.size(0) + b_points.size(0) * 2] =
                  absxk + hi * (vertices[i + 15] - absxk);
              points.set_size(i1, 3);
              trueCount = b_points.size(0) * 3;
              for (i = 0; i < trueCount; i++) {
                points[i] = b_points[i];
              }
            }
          }
          total = 0.0;
          b_first[0] = 0.0;
          b_first[1] = 0.0;
          b_first[2] = 0.0;
          std::memset(&water.inertia_O[0], 0, 9U * sizeof(real_T));
          if (points.size(0) >= 4) {
            y = nullptr;
            faces_size[0] = points.size(0);
            faces_size[1] = 3;
            m = emlrtCreateNumericArray(2, &faces_size[0], mxDOUBLE_CLASS,
                                        mxREAL);
            pData = emlrtMxGetPr(m);
            i = 0;
            for (b_i = 0; b_i < points.size(0); b_i++) {
              pData[i] = points[b_i];
              i++;
            }
            for (b_i = 0; b_i < points.size(0); b_i++) {
              pData[i] = points[b_i + points.size(0)];
              i++;
            }
            for (b_i = 0; b_i < points.size(0); b_i++) {
              pData[i] = points[b_i + points.size(0) * 2];
              i++;
            }
            emlrtAssign(&y, m);
            emlrt_marshallIn(convhulln(y, emlrtMCI), "<output of convhulln>",
                             faces_data, faces_size);
            coder::combineVectorElements(points, inside);
            r1 = _mm_loadu_pd(&inside[0]);
            _mm_storeu_pd(&inside[0],
                          _mm_div_pd(r1, _mm_set1_pd(static_cast<real_T>(
                                             points.size(0)))));
            inside[2] /= static_cast<real_T>(points.size(0));
            i = faces_size[0];
            if (i - 1 >= 0) {
              r3 = _mm_loadu_pd(&inside[0]);
              n_t = (ptrdiff_t)3;
              incx_t = (ptrdiff_t)1;
              incy_t = (ptrdiff_t)1;
              b_n_t = (ptrdiff_t)3;
              b_incx_t = (ptrdiff_t)1;
              b_incy_t = (ptrdiff_t)1;
            }
            for (k = 0; k < i; k++) {
              idx = static_cast<int32_T>(faces_data[k]);
              trueCount = static_cast<int32_T>(faces_data[k + faces_size[0]]);
              b_i = static_cast<int32_T>(faces_data[k + faces_size[0] * 2]);
              t = points[idx - 1];
              b_a[0] = t;
              lo = points[trueCount - 1];
              b_b[0] = lo;
              scale = points[b_i - 1];
              c[0] = scale;
              widths[0] = lo - t;
              water.center_b[0] = scale - t;
              t = points[(idx + points.size(0)) - 1];
              b_a[1] = t;
              lo = points[(trueCount + points.size(0)) - 1];
              b_b[1] = lo;
              scale = points[(b_i + points.size(0)) - 1];
              c[1] = scale;
              widths[1] = lo - t;
              water.center_b[1] = scale - t;
              t = points[(idx + points.size(0) * 2) - 1];
              b_a[2] = t;
              lo = points[(trueCount + points.size(0) * 2) - 1];
              b_b[2] = lo;
              scale = points[(b_i + points.size(0) * 2) - 1];
              c[2] = scale;
              widths[2] = lo - t;
              water.center_b[2] = scale - t;
              b_c[0] =
                  widths[1] * water.center_b[2] - water.center_b[1] * widths[2];
              b_c[1] =
                  water.center_b[0] * widths[2] - widths[0] * water.center_b[2];
              b_c[2] =
                  widths[0] * water.center_b[1] - water.center_b[0] * widths[1];
              r1 = _mm_loadu_pd(&b_a[0]);
              r2 = _mm_loadu_pd(&b_b[0]);
              r4 = _mm_loadu_pd(&c[0]);
              _mm_storeu_pd(
                  &water.center_b[0],
                  _mm_sub_pd(_mm_div_pd(_mm_add_pd(_mm_add_pd(r1, r2), r4),
                                        _mm_set1_pd(3.0)),
                             r3));
              water.center_b[2] = ((t + lo) + scale) / 3.0 - inside[2];
              absxk = ddot(&n_t, &b_c[0], &incx_t, &water.center_b[0], &incy_t);
              if (absxk < 0.0) {
                absxk = b_b[0];
                b_b[0] = c[0];
                c[0] = absxk;
                absxk = b_b[1];
                b_b[1] = c[1];
                c[1] = absxk;
                b_b[2] = scale;
                c[2] = lo;
              }
              b_c[0] = b_b[1] * c[2] - c[1] * b_b[2];
              b_c[1] = c[0] * b_b[2] - b_b[0] * c[2];
              b_c[2] = b_b[0] * c[1] - c[0] * b_b[1];
              absxk = ddot(&b_n_t, &b_a[0], &b_incx_t, &b_c[0], &b_incy_t);
              absxk /= 6.0;
              total += absxk;
              hi = absxk / 20.0;
              lo = (b_a[0] + b_b[0]) + c[0];
              widths[0] = lo;
              b_first[0] += absxk * lo / 4.0;
              r1 = _mm_loadu_pd(&b_a[0]);
              r2 = _mm_loadu_pd(&b_b[0]);
              r4 = _mm_loadu_pd(&c[0]);
              _mm_storeu_pd(
                  &a[0],
                  _mm_add_pd(_mm_add_pd(_mm_mul_pd(r1, _mm_set1_pd(b_a[0])),
                                        _mm_mul_pd(r2, _mm_set1_pd(b_b[0]))),
                             _mm_add_pd(r, _mm_mul_pd(r4, _mm_set1_pd(c[0])))));
              a[2] = (b_a[0] * t + b_b[0] * b_b[2]) + c[0] * c[2];
              lo = (b_a[1] + b_b[1]) + c[1];
              widths[1] = lo;
              b_first[1] += absxk * lo / 4.0;
              r1 = _mm_loadu_pd(&b_a[0]);
              r2 = _mm_loadu_pd(&b_b[0]);
              r4 = _mm_loadu_pd(&c[0]);
              _mm_storeu_pd(
                  &a[3],
                  _mm_add_pd(_mm_add_pd(_mm_mul_pd(r1, _mm_set1_pd(b_a[1])),
                                        _mm_mul_pd(r2, _mm_set1_pd(b_b[1]))),
                             _mm_add_pd(r, _mm_mul_pd(r4, _mm_set1_pd(c[1])))));
              a[5] = (b_a[1] * t + b_b[1] * b_b[2]) + c[1] * c[2];
              lo = (t + b_b[2]) + c[2];
              widths[2] = lo;
              b_first[2] += absxk * lo / 4.0;
              r1 = _mm_loadu_pd(&b_a[0]);
              r2 = _mm_loadu_pd(&b_b[0]);
              r4 = _mm_loadu_pd(&c[0]);
              _mm_storeu_pd(
                  &a[6],
                  _mm_add_pd(_mm_add_pd(_mm_mul_pd(r1, _mm_set1_pd(t)),
                                        _mm_mul_pd(r2, _mm_set1_pd(b_b[2]))),
                             _mm_add_pd(r, _mm_mul_pd(r4, _mm_set1_pd(c[2])))));
              a[8] = (t * t + b_b[2] * b_b[2]) + c[2] * c[2];
              r1 = _mm_loadu_pd(&widths[0]);
              _mm_storeu_pd(&S[0], _mm_mul_pd(r1, _mm_set1_pd(widths[0])));
              S[2] = widths[0] * lo;
              r1 = _mm_loadu_pd(&widths[0]);
              _mm_storeu_pd(&S[3], _mm_mul_pd(r1, _mm_set1_pd(widths[1])));
              S[5] = widths[1] * lo;
              r1 = _mm_loadu_pd(&widths[0]);
              _mm_storeu_pd(&S[6], _mm_mul_pd(r1, _mm_set1_pd(lo)));
              S[8] = lo * lo;
              r1 = _mm_loadu_pd(&a[0]);
              r2 = _mm_loadu_pd(&S[0]);
              r4 = _mm_loadu_pd(&water.inertia_O[0]);
              r5 = _mm_set1_pd(hi);
              _mm_storeu_pd(&water.inertia_O[0],
                            _mm_add_pd(r4, _mm_mul_pd(r5, _mm_add_pd(r1, r2))));
              r1 = _mm_loadu_pd(&a[2]);
              r2 = _mm_loadu_pd(&S[2]);
              r4 = _mm_loadu_pd(&water.inertia_O[2]);
              _mm_storeu_pd(&water.inertia_O[2],
                            _mm_add_pd(r4, _mm_mul_pd(r5, _mm_add_pd(r1, r2))));
              r1 = _mm_loadu_pd(&a[4]);
              r2 = _mm_loadu_pd(&S[4]);
              r4 = _mm_loadu_pd(&water.inertia_O[4]);
              _mm_storeu_pd(&water.inertia_O[4],
                            _mm_add_pd(r4, _mm_mul_pd(r5, _mm_add_pd(r1, r2))));
              r1 = _mm_loadu_pd(&a[6]);
              r2 = _mm_loadu_pd(&S[6]);
              r4 = _mm_loadu_pd(&water.inertia_O[6]);
              _mm_storeu_pd(&water.inertia_O[6],
                            _mm_add_pd(r4, _mm_mul_pd(r5, _mm_add_pd(r1, r2))));
              water.inertia_O[8] += hi * (a[8] + S[8]);
            }
          }
        }
        //  Reflection identities of the centred axis-aligned box: when the
        //  plane normal has a zero component, every odd moment in that
        //  coordinate is analytically zero. Apply this before translating to
        //  the actual cabin centre; offset cabins and nonzero transverse slopes
        //  retain their moments. 归一化到状态给定体积，消除二分求根末位误差。
        for (idx = 0; idx < 3; idx++) {
          if (normal[idx] == 0.0) {
            b_first[idx] = 0.0;
            if (idx != 0) {
              water.inertia_O[idx] = 0.0;
              water.inertia_O[3 * idx] = 0.0;
            }
            if (idx != 1) {
              water.inertia_O[idx + 3] = 0.0;
              water.inertia_O[3 * idx + 1] = 0.0;
            }
            if (idx != 2) {
              water.inertia_O[idx + 6] = 0.0;
              water.inertia_O[3 * idx + 2] = 0.0;
            }
          }
          t = b_first[idx] * volume / total;
          b_first[idx] = t;
          water.center_b[idx] = P_flood.geometry.center_b[idx] + t / volume;
        }
        __m128d r6;
        r1 = _mm_loadu_pd(&water.inertia_O[0]);
        r2 = _mm_set1_pd(volume);
        r3 = _mm_set1_pd(total);
        r4 = _mm_loadu_pd(&P_flood.geometry.center_b[0]);
        _mm_storeu_pd(
            &S[0],
            _mm_add_pd(_mm_div_pd(_mm_mul_pd(r1, r2), r3),
                       _mm_add_pd(r, _mm_mul_pd(r4, _mm_set1_pd(b_first[0])))));
        r1 = _mm_loadu_pd(&b_first[0]);
        r5 = _mm_set1_pd(P_flood.geometry.center_b[0]);
        _mm_storeu_pd(&b[0], _mm_mul_pd(r1, r5));
        r6 = _mm_loadu_pd(&P_flood.geometry.center_b[0]);
        _mm_storeu_pd(&a[0], _mm_mul_pd(r6, r5));
        S[2] = water.inertia_O[2] * volume / total +
               b_first[0] * P_flood.geometry.center_b[2];
        b[2] = P_flood.geometry.center_b[0] * b_first[2];
        a[2] = P_flood.geometry.center_b[0] * P_flood.geometry.center_b[2];
        r1 = _mm_loadu_pd(&water.inertia_O[3]);
        _mm_storeu_pd(
            &S[3],
            _mm_add_pd(_mm_div_pd(_mm_mul_pd(r1, r2), r3),
                       _mm_add_pd(r, _mm_mul_pd(r4, _mm_set1_pd(b_first[1])))));
        r1 = _mm_loadu_pd(&b_first[0]);
        r5 = _mm_set1_pd(P_flood.geometry.center_b[1]);
        _mm_storeu_pd(&b[3], _mm_mul_pd(r1, r5));
        _mm_storeu_pd(&a[3], _mm_mul_pd(r6, r5));
        S[5] = water.inertia_O[5] * volume / total +
               b_first[1] * P_flood.geometry.center_b[2];
        b[5] = P_flood.geometry.center_b[1] * b_first[2];
        a[5] = P_flood.geometry.center_b[1] * P_flood.geometry.center_b[2];
        r1 = _mm_loadu_pd(&water.inertia_O[6]);
        _mm_storeu_pd(
            &S[6],
            _mm_add_pd(_mm_div_pd(_mm_mul_pd(r1, r2), r3),
                       _mm_add_pd(r, _mm_mul_pd(r4, _mm_set1_pd(b_first[2])))));
        r1 = _mm_loadu_pd(&b_first[0]);
        r = _mm_set1_pd(P_flood.geometry.center_b[2]);
        _mm_storeu_pd(&b[6], _mm_mul_pd(r1, r));
        _mm_storeu_pd(&a[6], _mm_mul_pd(r6, r));
        absxk = P_flood.geometry.center_b[2] * b_first[2];
        S[8] = water.inertia_O[8] * volume / total + absxk;
        b[8] = absxk;
        a[8] = P_flood.geometry.center_b[2] * P_flood.geometry.center_b[2];
        r = _mm_loadu_pd(&S[0]);
        r1 = _mm_loadu_pd(&b[0]);
        r3 = _mm_loadu_pd(&a[0]);
        _mm_storeu_pd(&water.inertia_O[0],
                      _mm_add_pd(_mm_add_pd(r, r1), _mm_mul_pd(r2, r3)));
        r = _mm_loadu_pd(&S[2]);
        r1 = _mm_loadu_pd(&b[2]);
        r3 = _mm_loadu_pd(&a[2]);
        _mm_storeu_pd(&water.inertia_O[2],
                      _mm_add_pd(_mm_add_pd(r, r1), _mm_mul_pd(r2, r3)));
        r = _mm_loadu_pd(&S[4]);
        r1 = _mm_loadu_pd(&b[4]);
        r3 = _mm_loadu_pd(&a[4]);
        _mm_storeu_pd(&water.inertia_O[4],
                      _mm_add_pd(_mm_add_pd(r, r1), _mm_mul_pd(r2, r3)));
        r = _mm_loadu_pd(&S[6]);
        r1 = _mm_loadu_pd(&b[6]);
        r3 = _mm_loadu_pd(&a[6]);
        _mm_storeu_pd(&water.inertia_O[6],
                      _mm_add_pd(_mm_add_pd(r, r1), _mm_mul_pd(r2, r3)));
        water.inertia_O[8] = (S[8] + absxk) + volume * a[8];
        hi = (water.inertia_O[0] + water.inertia_O[4]) + water.inertia_O[8];
        for (i = 0; i < 9; i++) {
          water.inertia_O[i] = P_env_rho * (hi * static_cast<real_T>(iv[i]) -
                                            water.inertia_O[i]);
        }
        water.surface_level_b =
            cut + ((normal[0] * P_flood.geometry.center_b[0] +
                    normal[1] * P_flood.geometry.center_b[1]) +
                   normal[2] * P_flood.geometry.center_b[2]);
      }
    }
    if (guard1) {
      cut = volume / (P_flood.geometry.dimensions_m[0] *
                      P_flood.geometry.dimensions_m[1]);
      if (volume >= P_flood.capacity_m3) {
        cut = P_flood.geometry.dimensions_m[2];
        water.center_b[0] = P_flood.geometry.center_b[0];
        water.center_b[1] = P_flood.geometry.center_b[1];
        water.center_b[2] = P_flood.geometry.center_b[2];
      } else {
        water.center_b[0] = P_flood.geometry.center_b[0];
        water.center_b[1] = P_flood.geometry.center_b[1];
        water.center_b[2] = P_flood.geometry.center_b[2] +
                            muDoubleScalarSign(normal[2]) *
                                (P_flood.geometry.dimensions_m[2] - cut) / 2.0;
      }
      lo = P_env_rho * volume;
      hi = lo / 12.0;
      absxk = cut * cut;
      scale =
          P_flood.geometry.dimensions_m[1] * P_flood.geometry.dimensions_m[1];
      total =
          P_flood.geometry.dimensions_m[0] * P_flood.geometry.dimensions_m[0];
      std::memset(&water.inertia_C[0], 0, 9U * sizeof(real_T));
      water.inertia_C[0] = scale + absxk;
      water.inertia_C[4] = total + absxk;
      water.inertia_C[8] = total + scale;
      absxk = (water.center_b[0] * water.center_b[0] +
               water.center_b[1] * water.center_b[1]) +
              water.center_b[2] * water.center_b[2];
      std::copy(&water.inertia_C[0], &water.inertia_C[9], &b[0]);
      for (i = 0; i < 3; i++) {
        S[3 * i] = absxk * static_cast<real_T>(iv[3 * i]) -
                   water.center_b[0] * water.center_b[i];
        idx = 3 * i + 1;
        S[idx] = absxk * static_cast<real_T>(iv[idx]) -
                 water.center_b[1] * water.center_b[i];
        idx = 3 * i + 2;
        S[idx] = absxk * static_cast<real_T>(iv[idx]) -
                 water.center_b[2] * water.center_b[i];
      }
      r = _mm_loadu_pd(&b[0]);
      r1 = _mm_loadu_pd(&S[0]);
      r2 = _mm_set1_pd(hi);
      r3 = _mm_set1_pd(lo);
      _mm_storeu_pd(&water.inertia_O[0],
                    _mm_add_pd(_mm_mul_pd(r2, r), _mm_mul_pd(r3, r1)));
      r = _mm_loadu_pd(&b[2]);
      r1 = _mm_loadu_pd(&S[2]);
      _mm_storeu_pd(&water.inertia_O[2],
                    _mm_add_pd(_mm_mul_pd(r2, r), _mm_mul_pd(r3, r1)));
      r = _mm_loadu_pd(&b[4]);
      r1 = _mm_loadu_pd(&S[4]);
      _mm_storeu_pd(&water.inertia_O[4],
                    _mm_add_pd(_mm_mul_pd(r2, r), _mm_mul_pd(r3, r1)));
      r = _mm_loadu_pd(&b[6]);
      r1 = _mm_loadu_pd(&S[6]);
      _mm_storeu_pd(&water.inertia_O[6],
                    _mm_add_pd(_mm_mul_pd(r2, r), _mm_mul_pd(r3, r1)));
      water.inertia_O[8] = hi * b[8] + lo * S[8];
      if (volume >= P_flood.capacity_m3) {
        b_first[0] =
            muDoubleScalarAbs(normal[0]) * P_flood.geometry.dimensions_m[0];
        b_first[1] =
            muDoubleScalarAbs(normal[1]) * P_flood.geometry.dimensions_m[1];
        b_first[2] =
            muDoubleScalarAbs(normal[2]) * P_flood.geometry.dimensions_m[2];
        water.surface_level_b = ((normal[0] * P_flood.geometry.center_b[0] +
                                  normal[1] * P_flood.geometry.center_b[1]) +
                                 normal[2] * P_flood.geometry.center_b[2]) -
                                coder::d_sumColumnB(b_first) / 2.0;
      } else {
        water.surface_level_b = (((normal[0] * P_flood.geometry.center_b[0] +
                                   normal[1] * P_flood.geometry.center_b[1]) +
                                  normal[2] * P_flood.geometry.center_b[2]) +
                                 P_flood.geometry.dimensions_m[2] / 2.0) -
                                cut;
      }
    }
  }
  scale = P_env_rho * volume;
  water.geometric_center_b[0] = water.center_b[0];
  water.geometric_center_b[1] = water.center_b[1];
  water.geometric_center_b[2] = water.center_b[2];
  absxk = (water.center_b[0] * water.center_b[0] +
           water.center_b[1] * water.center_b[1]) +
          water.center_b[2] * water.center_b[2];
  for (i = 0; i < 3; i++) {
    S[3 * i] = absxk * static_cast<real_T>(iv[3 * i]) -
               water.center_b[0] * water.center_b[i];
    idx = 3 * i + 1;
    S[idx] = absxk * static_cast<real_T>(iv[idx]) -
             water.center_b[1] * water.center_b[i];
    idx = 3 * i + 2;
    S[idx] = absxk * static_cast<real_T>(iv[idx]) -
             water.center_b[2] * water.center_b[i];
  }
  r = _mm_loadu_pd(&S[0]);
  r1 = _mm_loadu_pd(&water.inertia_O[0]);
  r2 = _mm_set1_pd(scale);
  r = _mm_sub_pd(r1, _mm_mul_pd(r2, r));
  _mm_storeu_pd(&S[0], r);
  _mm_storeu_pd(&water.inertia_C[0], r);
  r = _mm_loadu_pd(&S[2]);
  r1 = _mm_loadu_pd(&water.inertia_O[2]);
  r = _mm_sub_pd(r1, _mm_mul_pd(r2, r));
  _mm_storeu_pd(&S[2], r);
  _mm_storeu_pd(&water.inertia_C[2], r);
  r = _mm_loadu_pd(&S[4]);
  r1 = _mm_loadu_pd(&water.inertia_O[4]);
  r = _mm_sub_pd(r1, _mm_mul_pd(r2, r));
  _mm_storeu_pd(&S[4], r);
  _mm_storeu_pd(&water.inertia_C[4], r);
  r = _mm_loadu_pd(&S[6]);
  r1 = _mm_loadu_pd(&water.inertia_O[6]);
  r = _mm_sub_pd(r1, _mm_mul_pd(r2, r));
  _mm_storeu_pd(&S[6], r);
  _mm_storeu_pd(&water.inertia_C[6], r);
  water.inertia_C[8] = water.inertia_O[8] - scale * S[8];
  if (P_flood.preserve_dry_cg && (scale > 0.0)) {
    water.center_b[0] = target[0];
    water.center_b[1] = target[1];
    water.center_b[2] = target[2];
    absxk =
        (target[0] * target[0] + target[1] * target[1]) + target[2] * target[2];
    std::copy(&water.inertia_C[0], &water.inertia_C[9], &b[0]);
    for (i = 0; i < 3; i++) {
      S[3 * i] = absxk * static_cast<real_T>(iv[3 * i]) - target[0] * target[i];
      idx = 3 * i + 1;
      S[idx] = absxk * static_cast<real_T>(iv[idx]) - target[1] * target[i];
      idx = 3 * i + 2;
      S[idx] = absxk * static_cast<real_T>(iv[idx]) - target[2] * target[i];
    }
    r = _mm_loadu_pd(&S[0]);
    r1 = _mm_loadu_pd(&b[0]);
    _mm_storeu_pd(&water.inertia_O[0], _mm_add_pd(r1, _mm_mul_pd(r2, r)));
    r = _mm_loadu_pd(&S[2]);
    r1 = _mm_loadu_pd(&b[2]);
    _mm_storeu_pd(&water.inertia_O[2], _mm_add_pd(r1, _mm_mul_pd(r2, r)));
    r = _mm_loadu_pd(&S[4]);
    r1 = _mm_loadu_pd(&b[4]);
    _mm_storeu_pd(&water.inertia_O[4], _mm_add_pd(r1, _mm_mul_pd(r2, r)));
    r = _mm_loadu_pd(&S[6]);
    r1 = _mm_loadu_pd(&b[6]);
    _mm_storeu_pd(&water.inertia_O[6], _mm_add_pd(r1, _mm_mul_pd(r2, r)));
    water.inertia_O[8] = b[8] + scale * S[8];
  }
  for (i = 0; i < 3; i++) {
    S[3 * i] = (water.inertia_O[3 * i] + water.inertia_O[i]) / 2.0;
    idx = 3 * i + 1;
    S[idx] = (water.inertia_O[idx] + water.inertia_O[i + 3]) / 2.0;
    idx = 3 * i + 2;
    S[idx] = (water.inertia_O[idx] + water.inertia_O[i + 6]) / 2.0;
  }
  std::copy(&S[0], &S[9], &water.inertia_O[0]);
  S[0] = 0.0;
  S[4] = 0.0;
  S[8] = 0.0;
  for (b_i = 0; b_i < 3; b_i++) {
    widths[b_i] = scale * water.center_b[b_i];
    water.M[6 * b_i] = scale * static_cast<real_T>(iv[3 * b_i]);
    water.M[6 * b_i + 1] = scale * static_cast<real_T>(iv[3 * b_i + 1]);
    water.M[6 * b_i + 2] = scale * static_cast<real_T>(iv[3 * b_i + 2]);
  }
  S[3] = -widths[2];
  S[6] = widths[1];
  S[1] = widths[2];
  S[7] = -widths[0];
  S[2] = -widths[1];
  S[5] = widths[0];
  water.volume_m3 = volume;
  water.mass_kg = scale;
  water.preserve_dry_cg = P_flood.preserve_dry_cg;
  r = _mm_loadu_pd(&S[0]);
  r1 = _mm_set1_pd(-1.0);
  _mm_storeu_pd(&water.M[18], _mm_mul_pd(r, r1));
  _mm_storeu_pd(&water.M[3], r);
  r = _mm_loadu_pd(&water.inertia_O[0]);
  _mm_storeu_pd(&water.M[21], r);
  water.M[20] = widths[1];
  water.M[5] = -widths[1];
  water.M[23] = water.inertia_O[2];
  water.normal_b[0] = normal[0];
  r = _mm_loadu_pd(&S[3]);
  _mm_storeu_pd(&water.M[24], _mm_mul_pd(r, r1));
  _mm_storeu_pd(&water.M[9], r);
  r = _mm_loadu_pd(&water.inertia_O[3]);
  _mm_storeu_pd(&water.M[27], r);
  water.M[26] = -widths[0];
  water.M[11] = widths[0];
  water.M[29] = water.inertia_O[5];
  water.normal_b[1] = normal[1];
  r = _mm_loadu_pd(&S[6]);
  _mm_storeu_pd(&water.M[30], _mm_mul_pd(r, r1));
  _mm_storeu_pd(&water.M[15], r);
  r = _mm_loadu_pd(&water.inertia_O[6]);
  _mm_storeu_pd(&water.M[33], r);
  water.M[32] = -0.0;
  water.M[17] = 0.0;
  water.M[35] = water.inertia_O[8];
  water.normal_b[2] = normal[2];
  for (i = 0; i < 39; i++) {
    water.source[i] = P_flood.source[i];
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (rhs_flood_mass_properties.cpp)
