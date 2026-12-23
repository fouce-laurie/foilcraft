//
// _coder_auv_struts_compiled_api.cpp
//
// Code generation for function '_coder_auv_struts_compiled_api'
//

// Include files
#include "_coder_auv_struts_compiled_api.h"
#include "auv_struts_compiled.h"
#include "auv_struts_compiled_data.h"
#include "auv_struts_compiled_types.h"
#include "rt_nonfinite.h"
#include "coder_bounded_array.h"

// Function Declarations
static real_T b_emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId);

static void b_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               char_T ret_data[], int32_T ret_size[2]);

static void b_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[4]);

static boolean_T c_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void c_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2]);

static struct4_T d_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void d_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[9]);

static void e_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId,
                               boolean_T y[4]);

static real_T (*emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId))[12];

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct12_T &y);

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct0_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct0_T &y);

static real_T (*emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier))[12];

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct2_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct3_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct5_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct1_T &y);

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct15_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct15_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct16_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct7_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId,
                             char_T y_data[], int32_T y_size[2]);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct8_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, real_T y[3]);

static const mxArray *emlrt_marshallOut(real_T u[6]);

static const mxArray *emlrt_marshallOut(const struct17_T &u);

static struct6_T f_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void f_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[6]);

static struct9_T g_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void g_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2]);

static struct10_T h_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static void h_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[3]);

static void i_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[4]);

static struct11_T i_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static void j_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[2]);

static struct13_T j_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static struct14_T k_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static void k_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[9]);

static void l_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId,
                               boolean_T y[2]);

static real_T (*m_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[12];

static void m_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[6]);

static real_T n_emlrt_marshallIn(const mxArray *src,
                                 const emlrtMsgIdentifier *msgId);

static void n_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[2]);

static boolean_T o_emlrt_marshallIn(const mxArray *src,
                                    const emlrtMsgIdentifier *msgId);

static void p_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               boolean_T ret[4]);

static void q_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               boolean_T ret[2]);

// Function Definitions
static void b_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[4])
{
  i_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static real_T b_emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId)
{
  real_T y;
  y = n_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static void b_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               char_T ret_data[], int32_T ret_size[2])
{
  static const int32_T dims[2]{1, 16};
  boolean_T bv[2]{false, true};
  emlrtCheckVsBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "char", false, 2U,
                            (const void *)&dims[0], &bv[0], &ret_size[0]);
  emlrtImportArrayR2015b(emlrtRootTLSGlobal, src, &ret_data[0], 1, false);
  emlrtDestroyArray(&src);
}

static boolean_T c_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  boolean_T y;
  y = o_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static void c_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2])
{
  j_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static struct4_T d_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[4]{"L", "W", "H", "zero_angle"};
  emlrtMsgIdentifier thisId;
  struct4_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 4,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "L";
  y.L = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "L")),
      &thisId);
  thisId.fIdentifier = "W";
  y.W = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "W")),
      &thisId);
  thisId.fIdentifier = "H";
  y.H = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "H")),
      &thisId);
  thisId.fIdentifier = "zero_angle";
  y.zero_angle =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 3, "zero_angle")),
                         &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void d_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[9])
{
  k_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static void e_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId,
                               boolean_T y[4])
{
  p_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct0_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[8]{"geom",       "main_wings", "env",
                                     "buoy",       "surface",    "wave",
                                     "transition", "fold"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 8,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "geom";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "geom")),
      &thisId, y.geom);
  thisId.fIdentifier = "main_wings";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                                  "main_wings")),
                   &thisId, y.main_wings);
  thisId.fIdentifier = "env";
  y.env = g_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "env")),
      &thisId);
  thisId.fIdentifier = "buoy";
  y.buoy = h_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "buoy")),
      &thisId);
  thisId.fIdentifier = "surface";
  y.surface = i_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "surface")),
      &thisId);
  thisId.fIdentifier = "wave";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5, "wave")),
      &thisId, y.wave);
  thisId.fIdentifier = "transition";
  y.transition =
      j_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 6, "transition")),
                         &thisId);
  thisId.fIdentifier = "fold";
  y.fold = k_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7, "fold")),
      &thisId);
  emlrtDestroyArray(&u);
}

static real_T (*emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier))[12]
{
  emlrtMsgIdentifier thisId;
  real_T(*y)[12];
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static real_T (*emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId))[12]
{
  real_T(*y)[12];
  y = m_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct12_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[7]{"height_m",        "period_s",
                                     "wavelength_m",    "direction_n",
                                     "phase0_rad",      "reference_position_n",
                                     "reference_time_s"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 7,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "height_m";
  y.height_m = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "height_m")),
      &thisId);
  thisId.fIdentifier = "period_s";
  y.period_s = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "period_s")),
      &thisId);
  thisId.fIdentifier = "wavelength_m";
  y.wavelength_m =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 2, "wavelength_m")),
                         &thisId);
  thisId.fIdentifier = "direction_n";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3,
                                                  "direction_n")),
                   &thisId, y.direction_n);
  thisId.fIdentifier = "phase0_rad";
  y.phase0_rad =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 4, "phase0_rad")),
                         &thisId);
  thisId.fIdentifier = "reference_position_n";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                  "reference_position_n")),
                   &thisId, y.reference_position_n);
  thisId.fIdentifier = "reference_time_s";
  y.reference_time_s =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 6, "reference_time_s")),
                         &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct0_T &y)
{
  emlrtMsgIdentifier thisId;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId, y);
  emlrtDestroyArray(&b_nullptr);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct5_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[23]{"enable",
                                      "reference_speed_m_s",
                                      "min_speed_m_s",
                                      "integration",
                                      "alpha_zero_rad",
                                      "alpha_limit_rad",
                                      "CL_limit",
                                      "CD0",
                                      "CD90",
                                      "lift_slope_scale",
                                      "oswald_efficiency",
                                      "flap_chord_ratio",
                                      "flap_span_ratio",
                                      "flap_efficiency",
                                      "quarter_chord_offset_c",
                                      "CM0",
                                      "CM_delta_per_rad",
                                      "span_drag_coefficient",
                                      "near_full_hc",
                                      "deep_full_hc",
                                      "report_hc_range",
                                      "flap",
                                      "near"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 23,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "enable";
  e_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "enable")),
      &thisId, y.enable);
  thisId.fIdentifier = "reference_speed_m_s";
  y.reference_speed_m_s = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                     "reference_speed_m_s")),
      &thisId);
  thisId.fIdentifier = "min_speed_m_s";
  y.min_speed_m_s =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 2, "min_speed_m_s")),
                         &thisId);
  thisId.fIdentifier = "integration";
  y.integration =
      f_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 3, "integration")),
                         &thisId);
  thisId.fIdentifier = "alpha_zero_rad";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4,
                                                    "alpha_zero_rad")),
                     &thisId, y.alpha_zero_rad);
  thisId.fIdentifier = "alpha_limit_rad";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                    "alpha_limit_rad")),
                     &thisId, y.alpha_limit_rad);
  thisId.fIdentifier = "CL_limit";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6, "CL_limit")),
      &thisId, y.CL_limit);
  thisId.fIdentifier = "CD0";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7, "CD0")),
      &thisId, y.CD0);
  thisId.fIdentifier = "CD90";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8, "CD90")),
      &thisId, y.CD90);
  thisId.fIdentifier = "lift_slope_scale";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9,
                                                    "lift_slope_scale")),
                     &thisId, y.lift_slope_scale);
  thisId.fIdentifier = "oswald_efficiency";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    10, "oswald_efficiency")),
                     &thisId, y.oswald_efficiency);
  thisId.fIdentifier = "flap_chord_ratio";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    11, "flap_chord_ratio")),
                     &thisId, y.flap_chord_ratio);
  thisId.fIdentifier = "flap_span_ratio";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    12, "flap_span_ratio")),
                     &thisId, y.flap_span_ratio);
  thisId.fIdentifier = "flap_efficiency";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    13, "flap_efficiency")),
                     &thisId, y.flap_efficiency);
  thisId.fIdentifier = "quarter_chord_offset_c";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 14,
                                     "quarter_chord_offset_c")),
      &thisId, y.quarter_chord_offset_c);
  thisId.fIdentifier = "CM0";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 15, "CM0")),
      &thisId, y.CM0);
  thisId.fIdentifier = "CM_delta_per_rad";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    16, "CM_delta_per_rad")),
                     &thisId, y.CM_delta_per_rad);
  thisId.fIdentifier = "span_drag_coefficient";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 17,
                                     "span_drag_coefficient")),
      &thisId, y.span_drag_coefficient);
  thisId.fIdentifier = "near_full_hc";
  y.near_full_hc =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 18, "near_full_hc")),
                         &thisId);
  thisId.fIdentifier = "deep_full_hc";
  y.deep_full_hc =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 19, "deep_full_hc")),
                         &thisId);
  thisId.fIdentifier = "report_hc_range";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    20, "report_hc_range")),
                     &thisId, y.report_hc_range);
  thisId.fIdentifier = "flap";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 21, "flap")),
      &thisId, y.flap);
  thisId.fIdentifier = "near";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 22, "near")),
      &thisId, y.near);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct1_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[2]{"front", "rear"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 2,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "front";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "front")),
      &thisId, y.front);
  thisId.fIdentifier = "rear";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "rear")),
      &thisId, y.rear);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct2_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[2]{"wing", "arm"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 2,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "wing";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "wing")),
      &thisId, y.wing);
  thisId.fIdentifier = "arm";
  y.arm = d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "arm")),
      &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct3_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[11]{"span",
                                      "chord",
                                      "area_each",
                                      "area_each_user_override",
                                      "thickness",
                                      "half_span",
                                      "offset_tip_b",
                                      "offset_tip_local",
                                      "reference_center_b",
                                      "cad_original_chord",
                                      "chord_follows_arm"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 11,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "span";
  y.span = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "span")),
      &thisId);
  thisId.fIdentifier = "chord";
  y.chord = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "chord")),
      &thisId);
  thisId.fIdentifier = "area_each";
  y.area_each = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "area_each")),
      &thisId);
  thisId.fIdentifier = "area_each_user_override";
  y.area_each_user_override = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3,
                                     "area_each_user_override")),
      &thisId);
  thisId.fIdentifier = "thickness";
  y.thickness = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "thickness")),
      &thisId);
  thisId.fIdentifier = "half_span";
  y.half_span = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5, "half_span")),
      &thisId);
  thisId.fIdentifier = "offset_tip_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6,
                                                  "offset_tip_b")),
                   &thisId, y.offset_tip_b);
  thisId.fIdentifier = "offset_tip_local";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7,
                                                  "offset_tip_local")),
                   &thisId, y.offset_tip_local);
  thisId.fIdentifier = "reference_center_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8,
                                                  "reference_center_b")),
                   &thisId, y.reference_center_b);
  thisId.fIdentifier = "cad_original_chord";
  y.cad_original_chord = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9,
                                     "cad_original_chord")),
      &thisId);
  thisId.fIdentifier = "chord_follows_arm";
  y.chord_follows_arm = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 10,
                                     "chord_follows_arm")),
      &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct15_T &y)
{
  emlrtMsgIdentifier thisId;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId, y);
  emlrtDestroyArray(&b_nullptr);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct15_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[6]{"R",        "nu",     "nu_r",
                                     "geometry", "normal", "fold_rates"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 6,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "R";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "R")),
      &thisId, y.R);
  thisId.fIdentifier = "nu";
  f_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "nu")),
      &thisId, y.nu);
  thisId.fIdentifier = "nu_r";
  f_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "nu_r")),
      &thisId, y.nu_r);
  thisId.fIdentifier = "geometry";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "geometry")),
      &thisId, y.geometry);
  thisId.fIdentifier = "normal";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "normal")),
      &thisId, y.normal);
  thisId.fIdentifier = "fold_rates";
  g_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                    "fold_rates")),
                     &thisId, y.fold_rates);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct16_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[48]{"R_f_arm",
                                      "R_r_arm",
                                      "R_wf",
                                      "R_wr",
                                      "R_prop",
                                      "front_hinge_b",
                                      "rear_hinge_b",
                                      "r_fa",
                                      "rdot_fa",
                                      "r_fwl",
                                      "r_fwr",
                                      "rdot_fwl",
                                      "rdot_fwr",
                                      "r_fw",
                                      "R_wfl",
                                      "R_wfr",
                                      "r_ra",
                                      "rdot_ra",
                                      "r_rwl",
                                      "r_rwr",
                                      "rdot_rwl",
                                      "rdot_rwr",
                                      "r_rw",
                                      "R_wrl",
                                      "R_wrr",
                                      "r_prop",
                                      "rdot_prop",
                                      "r_rudder",
                                      "rdot_rudder",
                                      "r_mid_port",
                                      "r_mid_starboard",
                                      "mid_port_root_b",
                                      "mid_starboard_root_b",
                                      "side_wing_rotation_deg",
                                      "side_wing_rotation_requested_deg",
                                      "side_wing_rotation_limited",
                                      "R_mid_port",
                                      "R_mid_starboard",
                                      "front_secondary_hinge_b",
                                      "rear_secondary_hinge_b",
                                      "front_rod_tip_b",
                                      "rear_rod_tip_b",
                                      "front_secondary_tip_b",
                                      "rear_secondary_tip_b",
                                      "fixed_prop_mount_b",
                                      "r_fixed_prop",
                                      "R_fixed_prop",
                                      "rdot_fixed_prop"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 48,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "R_f_arm";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "R_f_arm")),
      &thisId, y.R_f_arm);
  thisId.fIdentifier = "R_r_arm";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "R_r_arm")),
      &thisId, y.R_r_arm);
  thisId.fIdentifier = "R_wf";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "R_wf")),
      &thisId, y.R_wf);
  thisId.fIdentifier = "R_wr";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "R_wr")),
      &thisId, y.R_wr);
  thisId.fIdentifier = "R_prop";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "R_prop")),
      &thisId, y.R_prop);
  thisId.fIdentifier = "front_hinge_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                  "front_hinge_b")),
                   &thisId, y.front_hinge_b);
  thisId.fIdentifier = "rear_hinge_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6,
                                                  "rear_hinge_b")),
                   &thisId, y.rear_hinge_b);
  thisId.fIdentifier = "r_fa";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7, "r_fa")),
      &thisId, y.r_fa);
  thisId.fIdentifier = "rdot_fa";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8, "rdot_fa")),
      &thisId, y.rdot_fa);
  thisId.fIdentifier = "r_fwl";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9, "r_fwl")),
      &thisId, y.r_fwl);
  thisId.fIdentifier = "r_fwr";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 10, "r_fwr")),
      &thisId, y.r_fwr);
  thisId.fIdentifier = "rdot_fwl";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 11, "rdot_fwl")),
      &thisId, y.rdot_fwl);
  thisId.fIdentifier = "rdot_fwr";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 12, "rdot_fwr")),
      &thisId, y.rdot_fwr);
  thisId.fIdentifier = "r_fw";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 13, "r_fw")),
      &thisId, y.r_fw);
  thisId.fIdentifier = "R_wfl";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 14, "R_wfl")),
      &thisId, y.R_wfl);
  thisId.fIdentifier = "R_wfr";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 15, "R_wfr")),
      &thisId, y.R_wfr);
  thisId.fIdentifier = "r_ra";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 16, "r_ra")),
      &thisId, y.r_ra);
  thisId.fIdentifier = "rdot_ra";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 17, "rdot_ra")),
      &thisId, y.rdot_ra);
  thisId.fIdentifier = "r_rwl";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 18, "r_rwl")),
      &thisId, y.r_rwl);
  thisId.fIdentifier = "r_rwr";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 19, "r_rwr")),
      &thisId, y.r_rwr);
  thisId.fIdentifier = "rdot_rwl";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 20, "rdot_rwl")),
      &thisId, y.rdot_rwl);
  thisId.fIdentifier = "rdot_rwr";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 21, "rdot_rwr")),
      &thisId, y.rdot_rwr);
  thisId.fIdentifier = "r_rw";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 22, "r_rw")),
      &thisId, y.r_rw);
  thisId.fIdentifier = "R_wrl";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 23, "R_wrl")),
      &thisId, y.R_wrl);
  thisId.fIdentifier = "R_wrr";
  d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 24, "R_wrr")),
      &thisId, y.R_wrr);
  thisId.fIdentifier = "r_prop";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 25, "r_prop")),
      &thisId, y.r_prop);
  thisId.fIdentifier = "rdot_prop";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 26,
                                                  "rdot_prop")),
                   &thisId, y.rdot_prop);
  thisId.fIdentifier = "r_rudder";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 27, "r_rudder")),
      &thisId, y.r_rudder);
  thisId.fIdentifier = "rdot_rudder";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 28,
                                                  "rdot_rudder")),
                   &thisId, y.rdot_rudder);
  thisId.fIdentifier = "r_mid_port";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 29,
                                                  "r_mid_port")),
                   &thisId, y.r_mid_port);
  thisId.fIdentifier = "r_mid_starboard";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 30,
                                                  "r_mid_starboard")),
                   &thisId, y.r_mid_starboard);
  thisId.fIdentifier = "mid_port_root_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 31,
                                                  "mid_port_root_b")),
                   &thisId, y.mid_port_root_b);
  thisId.fIdentifier = "mid_starboard_root_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 32,
                                                  "mid_starboard_root_b")),
                   &thisId, y.mid_starboard_root_b);
  thisId.fIdentifier = "side_wing_rotation_deg";
  g_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 33,
                                     "side_wing_rotation_deg")),
      &thisId, y.side_wing_rotation_deg);
  thisId.fIdentifier = "side_wing_rotation_requested_deg";
  g_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 34,
                                     "side_wing_rotation_requested_deg")),
      &thisId, y.c_side_wing_rotation_requested_);
  thisId.fIdentifier = "side_wing_rotation_limited";
  l_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 35,
                                     "side_wing_rotation_limited")),
      &thisId, y.side_wing_rotation_limited);
  thisId.fIdentifier = "R_mid_port";
  d_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    36, "R_mid_port")),
                     &thisId, y.R_mid_port);
  thisId.fIdentifier = "R_mid_starboard";
  d_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    37, "R_mid_starboard")),
                     &thisId, y.R_mid_starboard);
  thisId.fIdentifier = "front_secondary_hinge_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 38,
                                                  "front_secondary_hinge_b")),
                   &thisId, y.front_secondary_hinge_b);
  thisId.fIdentifier = "rear_secondary_hinge_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 39,
                                                  "rear_secondary_hinge_b")),
                   &thisId, y.rear_secondary_hinge_b);
  thisId.fIdentifier = "front_rod_tip_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 40,
                                                  "front_rod_tip_b")),
                   &thisId, y.front_rod_tip_b);
  thisId.fIdentifier = "rear_rod_tip_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 41,
                                                  "rear_rod_tip_b")),
                   &thisId, y.rear_rod_tip_b);
  thisId.fIdentifier = "front_secondary_tip_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 42,
                                                  "front_secondary_tip_b")),
                   &thisId, y.front_secondary_tip_b);
  thisId.fIdentifier = "rear_secondary_tip_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 43,
                                                  "rear_secondary_tip_b")),
                   &thisId, y.rear_secondary_tip_b);
  thisId.fIdentifier = "fixed_prop_mount_b";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 44,
                                                  "fixed_prop_mount_b")),
                   &thisId, y.fixed_prop_mount_b);
  thisId.fIdentifier = "r_fixed_prop";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 45,
                                                  "r_fixed_prop")),
                   &thisId, y.r_fixed_prop);
  thisId.fIdentifier = "R_fixed_prop";
  d_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    46, "R_fixed_prop")),
                     &thisId, y.R_fixed_prop);
  thisId.fIdentifier = "rdot_fixed_prop";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 47,
                                                  "rdot_fixed_prop")),
                   &thisId, y.rdot_fixed_prop);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct7_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[6]{"input_mode",    "amplitude_deg",
                                     "frequency_hz",  "phase_deg",
                                     "time_origin_s", "limit_deg"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 6,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "input_mode";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                                  "input_mode")),
                   &thisId, y.input_mode.data, y.input_mode.size);
  thisId.fIdentifier = "amplitude_deg";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                                    "amplitude_deg")),
                     &thisId, y.amplitude_deg);
  thisId.fIdentifier = "frequency_hz";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                                    "frequency_hz")),
                     &thisId, y.frequency_hz);
  thisId.fIdentifier = "phase_deg";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "phase_deg")),
      &thisId, y.phase_deg);
  thisId.fIdentifier = "time_origin_s";
  y.time_origin_s =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 4, "time_origin_s")),
                         &thisId);
  thisId.fIdentifier = "limit_deg";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5, "limit_deg")),
      &thisId, y.limit_deg);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId,
                             char_T y_data[], int32_T y_size[2])
{
  b_emlrt_marshallIn(emlrtAlias(u), parentId, y_data, y_size);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct8_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[13]{
      "lift_scale", "drag_scale", "mean_CL_offset", "mean_CD_offset",
      "gain_Lf",    "gain_Df",    "phase_Lf_rad",   "phase_Df_rad",
      "gain_Lw",    "gain_Dw",    "phase_Lw_rad",   "phase_Dw_rad",
      "calibrated"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 13,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "lift_scale";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                                    "lift_scale")),
                     &thisId, y.lift_scale);
  thisId.fIdentifier = "drag_scale";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                                    "drag_scale")),
                     &thisId, y.drag_scale);
  thisId.fIdentifier = "mean_CL_offset";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                                    "mean_CL_offset")),
                     &thisId, y.mean_CL_offset);
  thisId.fIdentifier = "mean_CD_offset";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3,
                                                    "mean_CD_offset")),
                     &thisId, y.mean_CD_offset);
  thisId.fIdentifier = "gain_Lf";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "gain_Lf")),
      &thisId, y.gain_Lf);
  thisId.fIdentifier = "gain_Df";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5, "gain_Df")),
      &thisId, y.gain_Df);
  thisId.fIdentifier = "phase_Lf_rad";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6,
                                                    "phase_Lf_rad")),
                     &thisId, y.phase_Lf_rad);
  thisId.fIdentifier = "phase_Df_rad";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7,
                                                    "phase_Df_rad")),
                     &thisId, y.phase_Df_rad);
  thisId.fIdentifier = "gain_Lw";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8, "gain_Lw")),
      &thisId, y.gain_Lw);
  thisId.fIdentifier = "gain_Dw";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9, "gain_Dw")),
      &thisId, y.gain_Dw);
  thisId.fIdentifier = "phase_Lw_rad";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    10, "phase_Lw_rad")),
                     &thisId, y.phase_Lw_rad);
  thisId.fIdentifier = "phase_Dw_rad";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    11, "phase_Dw_rad")),
                     &thisId, y.phase_Dw_rad);
  thisId.fIdentifier = "calibrated";
  y.calibrated =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 12, "calibrated")),
                         &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, real_T y[3])
{
  h_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static const mxArray *emlrt_marshallOut(real_T u[6])
{
  static const int32_T i{0};
  static const int32_T i1{6};
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i, mxDOUBLE_CLASS, mxREAL);
  emlrtMxSetData((mxArray *)m, &u[0]);
  emlrtSetDimensions((mxArray *)m, &i1, 1);
  emlrtAssign(&y, m);
  return y;
}

static const mxArray *emlrt_marshallOut(const struct17_T &u)
{
  static const int32_T iv1[2]{1, 13};
  static const int32_T iv2[2]{1, 15};
  static const int32_T iv3[2]{1, 12};
  static const int32_T iv4[2]{1, 14};
  static const int32_T iv5[2]{6, 4};
  static const int32_T iv6[2]{1, 4};
  static const char_T *sv[3]{"part_names", "wrenches_b", "exposed_fraction"};
  const mxArray *b_y;
  const mxArray *c_y;
  const mxArray *d_y;
  const mxArray *e_y;
  const mxArray *f_y;
  const mxArray *g_y;
  const mxArray *h_y;
  const mxArray *m;
  const mxArray *y;
  real_T *pData;
  int32_T iv[2];
  int32_T i;
  y = nullptr;
  emlrtAssign(&y, emlrtCreateStructMatrix(1, 1, 3, (const char_T **)&sv[0]));
  b_y = nullptr;
  iv[0] = 1;
  iv[1] = 4;
  emlrtAssign(&b_y, emlrtCreateCellArrayR2014a(2, &iv[0]));
  c_y = nullptr;
  m = emlrtCreateCharArray(2, &iv1[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 13, m, &u.part_names.f1[0]);
  emlrtAssign(&c_y, m);
  emlrtSetCell(b_y, 0, c_y);
  d_y = nullptr;
  m = emlrtCreateCharArray(2, &iv2[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 15, m, &u.part_names.f2[0]);
  emlrtAssign(&d_y, m);
  emlrtSetCell(b_y, 1, d_y);
  e_y = nullptr;
  m = emlrtCreateCharArray(2, &iv3[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 12, m, &u.part_names.f3[0]);
  emlrtAssign(&e_y, m);
  emlrtSetCell(b_y, 2, e_y);
  f_y = nullptr;
  m = emlrtCreateCharArray(2, &iv4[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 14, m, &u.part_names.f4[0]);
  emlrtAssign(&f_y, m);
  emlrtSetCell(b_y, 3, f_y);
  emlrtSetFieldR2017b(y, 0, "part_names", b_y, 0);
  g_y = nullptr;
  m = emlrtCreateNumericArray(2, (const void *)&iv5[0], mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  i = 0;
  for (int32_T b_i{0}; b_i < 4; b_i++) {
    for (int32_T c_i{0}; c_i < 6; c_i++) {
      pData[i + c_i] = u.wrenches_b[c_i + 6 * b_i];
    }
    i += 6;
  }
  emlrtAssign(&g_y, m);
  emlrtSetFieldR2017b(y, 0, "wrenches_b", g_y, 1);
  h_y = nullptr;
  m = emlrtCreateNumericArray(2, (const void *)&iv6[0], mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u.exposed_fraction[0];
  pData[1] = u.exposed_fraction[1];
  pData[2] = u.exposed_fraction[2];
  pData[3] = u.exposed_fraction[3];
  emlrtAssign(&h_y, m);
  emlrtSetFieldR2017b(y, 0, "exposed_fraction", h_y, 2);
  return y;
}

static struct6_T f_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[4]{"velocity_variation_limit", "strip_enable",
                                     "chord_subdivisions", "span_subdivisions"};
  emlrtMsgIdentifier thisId;
  struct6_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 4,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "velocity_variation_limit";
  y.velocity_variation_limit = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                     "velocity_variation_limit")),
      &thisId);
  thisId.fIdentifier = "strip_enable";
  y.strip_enable =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 1, "strip_enable")),
                         &thisId);
  thisId.fIdentifier = "chord_subdivisions";
  y.chord_subdivisions = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                     "chord_subdivisions")),
      &thisId);
  thisId.fIdentifier = "span_subdivisions";
  y.span_subdivisions =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 3, "span_subdivisions")),
                         &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void f_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[6])
{
  m_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static struct9_T g_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"rho"};
  emlrtMsgIdentifier thisId;
  struct9_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "rho";
  y.rho = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "rho")),
      &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void g_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2])
{
  n_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static struct10_T h_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"waterline_depth"};
  emlrtMsgIdentifier thisId;
  struct10_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "waterline_depth";
  y.waterline_depth =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 0, "waterline_depth")),
                         &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void h_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[3])
{
  static const int32_T dims{3};
  real_T(*r)[3];
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                          (const void *)&dims);
  r = (real_T(*)[3])emlrtMxGetData(src);
  ret[0] = (*r)[0];
  ret[1] = (*r)[1];
  ret[2] = (*r)[2];
  emlrtDestroyArray(&src);
}

static void i_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[4])
{
  static const int32_T dims{4};
  real_T(*r)[4];
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                          (const void *)&dims);
  r = (real_T(*)[4])emlrtMxGetData(src);
  ret[0] = (*r)[0];
  ret[1] = (*r)[1];
  ret[2] = (*r)[2];
  ret[3] = (*r)[3];
  emlrtDestroyArray(&src);
}

static struct11_T i_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"enable"};
  emlrtMsgIdentifier thisId;
  struct11_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "enable";
  y.enable = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "enable")),
      &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static struct13_T j_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[6]{
      "strut_drag_enable", "stowed_shield_enable", "strut_CD_axial",
      "strut_CD_normal_y", "strut_CD_normal_z",    "strut_area_scale"};
  emlrtMsgIdentifier thisId;
  struct13_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 6,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "strut_drag_enable";
  y.strut_drag_enable =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 0, "strut_drag_enable")),
                         &thisId);
  thisId.fIdentifier = "stowed_shield_enable";
  y.stowed_shield_enable = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                     "stowed_shield_enable")),
      &thisId);
  thisId.fIdentifier = "strut_CD_axial";
  y.strut_CD_axial =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 2, "strut_CD_axial")),
                         &thisId);
  thisId.fIdentifier = "strut_CD_normal_y";
  y.strut_CD_normal_y =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 3, "strut_CD_normal_y")),
                         &thisId);
  thisId.fIdentifier = "strut_CD_normal_z";
  y.strut_CD_normal_z =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 4, "strut_CD_normal_z")),
                         &thisId);
  thisId.fIdentifier = "strut_area_scale";
  y.strut_area_scale =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 5, "strut_area_scale")),
                         &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void j_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[2])
{
  static const int32_T dims[2]{1, 2};
  real_T(*r)[2];
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 2U,
                          (const void *)&dims[0]);
  r = (real_T(*)[2])emlrtMxGetData(src);
  ret[0] = (*r)[0];
  ret[1] = (*r)[1];
  emlrtDestroyArray(&src);
}

static struct14_T k_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[2]{"delta_min", "delta_max"};
  emlrtMsgIdentifier thisId;
  struct14_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 2,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "delta_min";
  y.delta_min = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "delta_min")),
      &thisId);
  thisId.fIdentifier = "delta_max";
  y.delta_max = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "delta_max")),
      &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void k_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[9])
{
  static const int32_T dims[2]{3, 3};
  real_T(*r)[9];
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 2U,
                          (const void *)&dims[0]);
  r = (real_T(*)[9])emlrtMxGetData(src);
  for (int32_T i{0}; i < 9; i++) {
    ret[i] = (*r)[i];
  }
  emlrtDestroyArray(&src);
}

static void l_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId,
                               boolean_T y[2])
{
  q_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static real_T (*m_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[12]
{
  static const int32_T dims{12};
  real_T(*ret)[12];
  int32_T i;
  boolean_T b{false};
  emlrtCheckVsBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                            (const void *)&dims, &b, &i);
  ret = (real_T(*)[12])emlrtMxGetData(src);
  emlrtDestroyArray(&src);
  return ret;
}

static void m_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[6])
{
  static const int32_T dims{6};
  real_T(*r)[6];
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                          (const void *)&dims);
  r = (real_T(*)[6])emlrtMxGetData(src);
  for (int32_T i{0}; i < 6; i++) {
    ret[i] = (*r)[i];
  }
  emlrtDestroyArray(&src);
}

static real_T n_emlrt_marshallIn(const mxArray *src,
                                 const emlrtMsgIdentifier *msgId)
{
  static const int32_T dims{0};
  real_T ret;
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 0U,
                          (const void *)&dims);
  ret = *static_cast<real_T *>(emlrtMxGetData(src));
  emlrtDestroyArray(&src);
  return ret;
}

static void n_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[2])
{
  static const int32_T dims{2};
  real_T(*r)[2];
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "double", false, 1U,
                          (const void *)&dims);
  r = (real_T(*)[2])emlrtMxGetData(src);
  ret[0] = (*r)[0];
  ret[1] = (*r)[1];
  emlrtDestroyArray(&src);
}

static boolean_T o_emlrt_marshallIn(const mxArray *src,
                                    const emlrtMsgIdentifier *msgId)
{
  static const int32_T dims{0};
  boolean_T ret;
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "logical", false, 0U,
                          (const void *)&dims);
  ret = *emlrtMxGetLogicals(src);
  emlrtDestroyArray(&src);
  return ret;
}

static void p_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               boolean_T ret[4])
{
  static const int32_T dims{4};
  boolean_T(*r)[4];
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "logical", false, 1U,
                          (const void *)&dims);
  r = (boolean_T(*)[4])emlrtMxGetLogicals(src);
  ret[0] = (*r)[0];
  ret[1] = (*r)[1];
  ret[2] = (*r)[2];
  ret[3] = (*r)[3];
  emlrtDestroyArray(&src);
}

static void q_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               boolean_T ret[2])
{
  static const int32_T dims{2};
  boolean_T(*r)[2];
  emlrtCheckBuiltInR2012b(emlrtRootTLSGlobal, msgId, src, "logical", false, 1U,
                          (const void *)&dims);
  r = (boolean_T(*)[2])emlrtMxGetLogicals(src);
  ret[0] = (*r)[0];
  ret[1] = (*r)[1];
  emlrtDestroyArray(&src);
}

void auv_struts_compiled_api(const mxArray *const prhs[3], int32_T nlhs,
                             const mxArray *plhs[2])
{
  struct0_T P;
  struct15_T a;
  struct17_T detail;
  real_T(*state)[12];
  real_T(*tau)[6];
  tau = (real_T(*)[6])mxMalloc(sizeof(real_T[6]));
  // Marshall function inputs
  state = emlrt_marshallIn(emlrtAlias(prhs[0]), "state");
  emlrt_marshallIn(emlrtAliasP(prhs[1]), "P", P);
  emlrt_marshallIn(emlrtAliasP(prhs[2]), "a", a);
  // Invoke the target function
  auv_struts_compiled(*state, &P, &a, *tau, &detail);
  // Marshall function outputs
  plhs[0] = emlrt_marshallOut(*tau);
  if (nlhs > 1) {
    plhs[1] = emlrt_marshallOut(detail);
  }
}

// End of code generation (_coder_auv_struts_compiled_api.cpp)
