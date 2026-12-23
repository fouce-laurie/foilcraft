//
// _coder_auv_main_detail_compiled_api.cpp
//
// Code generation for function '_coder_auv_main_detail_compiled_api'
//

// Include files
#include "_coder_auv_main_detail_compiled_api.h"
#include "auv_main_detail_compiled.h"
#include "auv_main_detail_compiled_data.h"
#include "auv_main_detail_compiled_types.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include "coder_bounded_array.h"

// Function Declarations
static struct0_T b_emlrt_marshallIn(const mxArray *b_nullptr,
                                    const char_T *identifier);

static struct0_T b_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void b_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               char_T ret_data[], int32_T ret_size[2]);

static void b_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[3]);

static const mxArray *b_emlrt_marshallOut(const real_T u[3]);

static const mxArray *b_emlrt_marshallOut(const coder::array<real_T, 2U> &u);

static void c_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2]);

static real_T c_emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId);

static real_T c_emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier);

static const mxArray *c_emlrt_marshallOut(const coder::array<real_T, 2U> &u);

static void d_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[9]);

static boolean_T d_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static struct5_T e_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void e_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[6]);

static real_T (*emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier))[12];

static real_T (*emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId))[12];

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct1_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct1_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct2_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct3_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct4_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct6_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct17_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct16_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct8_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId,
                             char_T y_data[], int32_T y_size[2]);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct9_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, real_T y[4]);

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct16_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct13_T &y);

static const mxArray *emlrt_marshallOut(const struct20_T &u);

static const mxArray *emlrt_marshallOut(const struct18_T &u);

static const mxArray *emlrt_marshallOut(const struct21_T &u);

static const mxArray *emlrt_marshallOut(const coder::array<real_T, 2U> &u);

static const mxArray *emlrt_marshallOut(real_T u[6]);

static void f_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId,
                               boolean_T y[4]);

static struct7_T g_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void g_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2]);

static struct10_T h_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static void h_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[4]);

static void i_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[3]);

static struct11_T i_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static void j_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[2]);

static struct12_T j_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static struct14_T k_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static void k_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[9]);

static void l_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[6]);

static struct15_T l_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static void m_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId,
                               boolean_T y[2]);

static real_T (*n_emlrt_marshallIn(const mxArray *src,
                                   const emlrtMsgIdentifier *msgId))[12];

static void n_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[2]);

static real_T o_emlrt_marshallIn(const mxArray *src,
                                 const emlrtMsgIdentifier *msgId);

static boolean_T p_emlrt_marshallIn(const mxArray *src,
                                    const emlrtMsgIdentifier *msgId);

static void q_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               boolean_T ret[4]);

static void r_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId,
                               boolean_T ret[2]);

// Function Definitions
static void b_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[3])
{
  i_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static struct0_T b_emlrt_marshallIn(const mxArray *b_nullptr,
                                    const char_T *identifier)
{
  emlrtMsgIdentifier thisId;
  struct0_T y;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = b_emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static struct0_T b_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"main_flap_deg"};
  emlrtMsgIdentifier thisId;
  struct0_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "main_flap_deg";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                                  "main_flap_deg")),
                   &thisId, y.main_flap_deg);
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

static const mxArray *b_emlrt_marshallOut(const real_T u[3])
{
  static const int32_T i{3};
  const mxArray *m;
  const mxArray *y;
  real_T *pData;
  y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u[0];
  pData[1] = u[1];
  pData[2] = u[2];
  emlrtAssign(&y, m);
  return y;
}

static const mxArray *b_emlrt_marshallOut(const coder::array<real_T, 2U> &u)
{
  const mxArray *m;
  const mxArray *y;
  real_T *pData;
  int32_T iv[2];
  int32_T i;
  y = nullptr;
  iv[0] = 1;
  iv[1] = u.size(1);
  m = emlrtCreateNumericArray(2, &iv[0], mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  i = 0;
  for (int32_T b_i{0}; b_i < u.size(1); b_i++) {
    pData[i] = u[b_i];
    i++;
  }
  emlrtAssign(&y, m);
  return y;
}

static void c_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2])
{
  j_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static real_T c_emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId)
{
  real_T y;
  y = o_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static real_T c_emlrt_marshallIn(const mxArray *b_nullptr,
                                 const char_T *identifier)
{
  emlrtMsgIdentifier thisId;
  real_T y;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = c_emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static const mxArray *c_emlrt_marshallOut(const coder::array<real_T, 2U> &u)
{
  const mxArray *m;
  const mxArray *y;
  real_T *pData;
  int32_T iv[2];
  int32_T i;
  y = nullptr;
  iv[0] = 2;
  iv[1] = u.size(1);
  m = emlrtCreateNumericArray(2, &iv[0], mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  i = 0;
  for (int32_T b_i{0}; b_i < u.size(1); b_i++) {
    pData[i] = u[2 * b_i];
    pData[i + 1] = u[2 * b_i + 1];
    i += 2;
  }
  emlrtAssign(&y, m);
  return y;
}

static void d_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[9])
{
  k_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static boolean_T d_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  boolean_T y;
  y = p_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static struct5_T e_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[4]{"L", "W", "H", "zero_angle"};
  emlrtMsgIdentifier thisId;
  struct5_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 4,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "L";
  y.L = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "L")),
      &thisId);
  thisId.fIdentifier = "W";
  y.W = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "W")),
      &thisId);
  thisId.fIdentifier = "H";
  y.H = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "H")),
      &thisId);
  thisId.fIdentifier = "zero_angle";
  y.zero_angle =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 3, "zero_angle")),
                         &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void e_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[6])
{
  l_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct1_T &y)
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
  y.env = h_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "env")),
      &thisId);
  thisId.fIdentifier = "buoy";
  y.buoy = i_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "buoy")),
      &thisId);
  thisId.fIdentifier = "surface";
  y.surface = j_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "surface")),
      &thisId);
  thisId.fIdentifier = "wave";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5, "wave")),
      &thisId, y.wave);
  thisId.fIdentifier = "transition";
  y.transition =
      k_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 6, "transition")),
                         &thisId);
  thisId.fIdentifier = "fold";
  y.fold = l_emlrt_marshallIn(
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
  y = n_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
}

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct1_T &y)
{
  emlrtMsgIdentifier thisId;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId, y);
  emlrtDestroyArray(&b_nullptr);
}

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct16_T &y)
{
  emlrtMsgIdentifier thisId;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId, y);
  emlrtDestroyArray(&b_nullptr);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct2_T &y)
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
                             const emlrtMsgIdentifier *parentId, struct3_T &y)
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
  y.arm = e_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "arm")),
      &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct4_T &y)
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
  y.span = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "span")),
      &thisId);
  thisId.fIdentifier = "chord";
  y.chord = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "chord")),
      &thisId);
  thisId.fIdentifier = "area_each";
  y.area_each = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "area_each")),
      &thisId);
  thisId.fIdentifier = "area_each_user_override";
  y.area_each_user_override = d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3,
                                     "area_each_user_override")),
      &thisId);
  thisId.fIdentifier = "thickness";
  y.thickness = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "thickness")),
      &thisId);
  thisId.fIdentifier = "half_span";
  y.half_span = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5, "half_span")),
      &thisId);
  thisId.fIdentifier = "offset_tip_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6,
                                                    "offset_tip_b")),
                     &thisId, y.offset_tip_b);
  thisId.fIdentifier = "offset_tip_local";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7,
                                                    "offset_tip_local")),
                     &thisId, y.offset_tip_local);
  thisId.fIdentifier = "reference_center_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8,
                                                    "reference_center_b")),
                     &thisId, y.reference_center_b);
  thisId.fIdentifier = "cad_original_chord";
  y.cad_original_chord = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9,
                                     "cad_original_chord")),
      &thisId);
  thisId.fIdentifier = "chord_follows_arm";
  y.chord_follows_arm = d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 10,
                                     "chord_follows_arm")),
      &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct6_T &y)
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
  f_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "enable")),
      &thisId, y.enable);
  thisId.fIdentifier = "reference_speed_m_s";
  y.reference_speed_m_s = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                     "reference_speed_m_s")),
      &thisId);
  thisId.fIdentifier = "min_speed_m_s";
  y.min_speed_m_s =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 2, "min_speed_m_s")),
                         &thisId);
  thisId.fIdentifier = "integration";
  y.integration =
      g_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 3, "integration")),
                         &thisId);
  thisId.fIdentifier = "alpha_zero_rad";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4,
                                                  "alpha_zero_rad")),
                   &thisId, y.alpha_zero_rad);
  thisId.fIdentifier = "alpha_limit_rad";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                  "alpha_limit_rad")),
                   &thisId, y.alpha_limit_rad);
  thisId.fIdentifier = "CL_limit";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6, "CL_limit")),
      &thisId, y.CL_limit);
  thisId.fIdentifier = "CD0";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7, "CD0")),
      &thisId, y.CD0);
  thisId.fIdentifier = "CD90";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8, "CD90")),
      &thisId, y.CD90);
  thisId.fIdentifier = "lift_slope_scale";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9,
                                                  "lift_slope_scale")),
                   &thisId, y.lift_slope_scale);
  thisId.fIdentifier = "oswald_efficiency";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 10,
                                                  "oswald_efficiency")),
                   &thisId, y.oswald_efficiency);
  thisId.fIdentifier = "flap_chord_ratio";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 11,
                                                  "flap_chord_ratio")),
                   &thisId, y.flap_chord_ratio);
  thisId.fIdentifier = "flap_span_ratio";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 12,
                                                  "flap_span_ratio")),
                   &thisId, y.flap_span_ratio);
  thisId.fIdentifier = "flap_efficiency";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 13,
                                                  "flap_efficiency")),
                   &thisId, y.flap_efficiency);
  thisId.fIdentifier = "quarter_chord_offset_c";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 14,
                                                  "quarter_chord_offset_c")),
                   &thisId, y.quarter_chord_offset_c);
  thisId.fIdentifier = "CM0";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 15, "CM0")),
      &thisId, y.CM0);
  thisId.fIdentifier = "CM_delta_per_rad";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 16,
                                                  "CM_delta_per_rad")),
                   &thisId, y.CM_delta_per_rad);
  thisId.fIdentifier = "span_drag_coefficient";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 17,
                                                  "span_drag_coefficient")),
                   &thisId, y.span_drag_coefficient);
  thisId.fIdentifier = "near_full_hc";
  y.near_full_hc =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 18, "near_full_hc")),
                         &thisId);
  thisId.fIdentifier = "deep_full_hc";
  y.deep_full_hc =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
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
                             const emlrtMsgIdentifier *parentId, struct17_T &y)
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
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                    "front_hinge_b")),
                     &thisId, y.front_hinge_b);
  thisId.fIdentifier = "rear_hinge_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6,
                                                    "rear_hinge_b")),
                     &thisId, y.rear_hinge_b);
  thisId.fIdentifier = "r_fa";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7, "r_fa")),
      &thisId, y.r_fa);
  thisId.fIdentifier = "rdot_fa";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8, "rdot_fa")),
      &thisId, y.rdot_fa);
  thisId.fIdentifier = "r_fwl";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9, "r_fwl")),
      &thisId, y.r_fwl);
  thisId.fIdentifier = "r_fwr";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 10, "r_fwr")),
      &thisId, y.r_fwr);
  thisId.fIdentifier = "rdot_fwl";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 11, "rdot_fwl")),
      &thisId, y.rdot_fwl);
  thisId.fIdentifier = "rdot_fwr";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 12, "rdot_fwr")),
      &thisId, y.rdot_fwr);
  thisId.fIdentifier = "r_fw";
  b_emlrt_marshallIn(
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
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 16, "r_ra")),
      &thisId, y.r_ra);
  thisId.fIdentifier = "rdot_ra";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 17, "rdot_ra")),
      &thisId, y.rdot_ra);
  thisId.fIdentifier = "r_rwl";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 18, "r_rwl")),
      &thisId, y.r_rwl);
  thisId.fIdentifier = "r_rwr";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 19, "r_rwr")),
      &thisId, y.r_rwr);
  thisId.fIdentifier = "rdot_rwl";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 20, "rdot_rwl")),
      &thisId, y.rdot_rwl);
  thisId.fIdentifier = "rdot_rwr";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 21, "rdot_rwr")),
      &thisId, y.rdot_rwr);
  thisId.fIdentifier = "r_rw";
  b_emlrt_marshallIn(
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
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 25, "r_prop")),
      &thisId, y.r_prop);
  thisId.fIdentifier = "rdot_prop";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    26, "rdot_prop")),
                     &thisId, y.rdot_prop);
  thisId.fIdentifier = "r_rudder";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 27, "r_rudder")),
      &thisId, y.r_rudder);
  thisId.fIdentifier = "rdot_rudder";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    28, "rdot_rudder")),
                     &thisId, y.rdot_rudder);
  thisId.fIdentifier = "r_mid_port";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    29, "r_mid_port")),
                     &thisId, y.r_mid_port);
  thisId.fIdentifier = "r_mid_starboard";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    30, "r_mid_starboard")),
                     &thisId, y.r_mid_starboard);
  thisId.fIdentifier = "mid_port_root_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    31, "mid_port_root_b")),
                     &thisId, y.mid_port_root_b);
  thisId.fIdentifier = "mid_starboard_root_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                         emlrtRootTLSGlobal, u, 0, 32, "mid_starboard_root_b")),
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
  m_emlrt_marshallIn(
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
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 38,
                                     "front_secondary_hinge_b")),
      &thisId, y.front_secondary_hinge_b);
  thisId.fIdentifier = "rear_secondary_hinge_b";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 39,
                                     "rear_secondary_hinge_b")),
      &thisId, y.rear_secondary_hinge_b);
  thisId.fIdentifier = "front_rod_tip_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    40, "front_rod_tip_b")),
                     &thisId, y.front_rod_tip_b);
  thisId.fIdentifier = "rear_rod_tip_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    41, "rear_rod_tip_b")),
                     &thisId, y.rear_rod_tip_b);
  thisId.fIdentifier = "front_secondary_tip_b";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 42,
                                     "front_secondary_tip_b")),
      &thisId, y.front_secondary_tip_b);
  thisId.fIdentifier = "rear_secondary_tip_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                         emlrtRootTLSGlobal, u, 0, 43, "rear_secondary_tip_b")),
                     &thisId, y.rear_secondary_tip_b);
  thisId.fIdentifier = "fixed_prop_mount_b";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    44, "fixed_prop_mount_b")),
                     &thisId, y.fixed_prop_mount_b);
  thisId.fIdentifier = "r_fixed_prop";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    45, "r_fixed_prop")),
                     &thisId, y.r_fixed_prop);
  thisId.fIdentifier = "R_fixed_prop";
  d_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    46, "R_fixed_prop")),
                     &thisId, y.R_fixed_prop);
  thisId.fIdentifier = "rdot_fixed_prop";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0,
                                                    47, "rdot_fixed_prop")),
                     &thisId, y.rdot_fixed_prop);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct8_T &y)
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
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                                  "amplitude_deg")),
                   &thisId, y.amplitude_deg);
  thisId.fIdentifier = "frequency_hz";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                                  "frequency_hz")),
                   &thisId, y.frequency_hz);
  thisId.fIdentifier = "phase_deg";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "phase_deg")),
      &thisId, y.phase_deg);
  thisId.fIdentifier = "time_origin_s";
  y.time_origin_s =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 4, "time_origin_s")),
                         &thisId);
  thisId.fIdentifier = "limit_deg";
  emlrt_marshallIn(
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
                             const emlrtMsgIdentifier *parentId, struct9_T &y)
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
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                                  "lift_scale")),
                   &thisId, y.lift_scale);
  thisId.fIdentifier = "drag_scale";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                                  "drag_scale")),
                   &thisId, y.drag_scale);
  thisId.fIdentifier = "mean_CL_offset";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                                  "mean_CL_offset")),
                   &thisId, y.mean_CL_offset);
  thisId.fIdentifier = "mean_CD_offset";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3,
                                                  "mean_CD_offset")),
                   &thisId, y.mean_CD_offset);
  thisId.fIdentifier = "gain_Lf";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "gain_Lf")),
      &thisId, y.gain_Lf);
  thisId.fIdentifier = "gain_Df";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5, "gain_Df")),
      &thisId, y.gain_Df);
  thisId.fIdentifier = "phase_Lf_rad";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6,
                                                  "phase_Lf_rad")),
                   &thisId, y.phase_Lf_rad);
  thisId.fIdentifier = "phase_Df_rad";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7,
                                                  "phase_Df_rad")),
                   &thisId, y.phase_Df_rad);
  thisId.fIdentifier = "gain_Lw";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8, "gain_Lw")),
      &thisId, y.gain_Lw);
  thisId.fIdentifier = "gain_Dw";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9, "gain_Dw")),
      &thisId, y.gain_Dw);
  thisId.fIdentifier = "phase_Lw_rad";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 10,
                                                  "phase_Lw_rad")),
                   &thisId, y.phase_Lw_rad);
  thisId.fIdentifier = "phase_Dw_rad";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 11,
                                                  "phase_Dw_rad")),
                   &thisId, y.phase_Dw_rad);
  thisId.fIdentifier = "calibrated";
  y.calibrated =
      d_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 12, "calibrated")),
                         &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, real_T y[4])
{
  h_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct16_T &y)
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
  e_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "nu")),
      &thisId, y.nu);
  thisId.fIdentifier = "nu_r";
  e_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "nu_r")),
      &thisId, y.nu_r);
  thisId.fIdentifier = "geometry";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "geometry")),
      &thisId, y.geometry);
  thisId.fIdentifier = "normal";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "normal")),
      &thisId, y.normal);
  thisId.fIdentifier = "fold_rates";
  g_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                    "fold_rates")),
                     &thisId, y.fold_rates);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct13_T &y)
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
  y.height_m = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "height_m")),
      &thisId);
  thisId.fIdentifier = "period_s";
  y.period_s = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "period_s")),
      &thisId);
  thisId.fIdentifier = "wavelength_m";
  y.wavelength_m =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 2, "wavelength_m")),
                         &thisId);
  thisId.fIdentifier = "direction_n";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3,
                                                    "direction_n")),
                     &thisId, y.direction_n);
  thisId.fIdentifier = "phase0_rad";
  y.phase0_rad =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 4, "phase0_rad")),
                         &thisId);
  thisId.fIdentifier = "reference_position_n";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                    "reference_position_n")),
                     &thisId, y.reference_position_n);
  thisId.fIdentifier = "reference_time_s";
  y.reference_time_s =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 6, "reference_time_s")),
                         &thisId);
  emlrtDestroyArray(&u);
}

static const mxArray *emlrt_marshallOut(const struct20_T &u)
{
  static const int32_T i{6};
  static const int32_T i1{2};
  static const int32_T i2{2};
  static const int32_T i3{2};
  static const char_T *sv[46]{"wrench_b",
                              "force_b",
                              "intrinsic_moment_b",
                              "position_b",
                              "lift_N",
                              "drag_N",
                              "force_moment_b",
                              "distributed_moment_b",
                              "depth_m",
                              "h_over_c",
                              "wet_fraction",
                              "wet_area_m2",
                              "wet_load_fraction",
                              "near_weight",
                              "deep_weight",
                              "speed_m_s",
                              "alpha_rad",
                              "delta_rad",
                              "delta_mean_rad",
                              "delta_amplitude_rad",
                              "aspect_ratio",
                              "lift_slope_per_rad",
                              "flap_effectiveness",
                              "CL_mean_near",
                              "CD_mean_near",
                              "near_flap_response",
                              "near_wave_response",
                              "deep_wave_response",
                              "CL_near",
                              "CD_near",
                              "CL_deep",
                              "CD_deep",
                              "wave_phase_rad",
                              "encounter_omega_rad_s",
                              "near_force_b",
                              "deep_force_b",
                              "empirical_fallback",
                              "partial_immersion_unvalidated",
                              "outside_report_depth",
                              "provisional_parameters",
                              "near_data_marked_calibrated",
                              "reference_speed_m_s",
                              "integration_points",
                              "load_evaluation_points",
                              "wet_geometry",
                              "quadrature"};
  static const char_T *sv1[18]{"positions_b",
                               "area_weights",
                               "load_weights",
                               "forces_b",
                               "intrinsic_moments_b",
                               "depth_m",
                               "h_over_c",
                               "near_weight",
                               "deep_weight",
                               "speed_m_s",
                               "alpha_rad",
                               "wave_phase_rad",
                               "CL_near",
                               "CD_near",
                               "CL_deep",
                               "CD_deep",
                               "near_wave_response",
                               "deep_wave_response"};
  const mxArray *ab_y;
  const mxArray *b_y;
  const mxArray *bb_y;
  const mxArray *c_y;
  const mxArray *cb_y;
  const mxArray *d_y;
  const mxArray *db_y;
  const mxArray *e_y;
  const mxArray *eb_y;
  const mxArray *f_y;
  const mxArray *fb_y;
  const mxArray *g_y;
  const mxArray *gb_y;
  const mxArray *h_y;
  const mxArray *hb_y;
  const mxArray *i_y;
  const mxArray *ib_y;
  const mxArray *j_y;
  const mxArray *jb_y;
  const mxArray *k_y;
  const mxArray *kb_y;
  const mxArray *l_y;
  const mxArray *lb_y;
  const mxArray *m;
  const mxArray *m_y;
  const mxArray *mb_y;
  const mxArray *n_y;
  const mxArray *nb_y;
  const mxArray *o_y;
  const mxArray *p_y;
  const mxArray *q_y;
  const mxArray *r_y;
  const mxArray *s_y;
  const mxArray *t_y;
  const mxArray *u_y;
  const mxArray *v_y;
  const mxArray *w_y;
  const mxArray *x_y;
  const mxArray *y;
  const mxArray *y_y;
  real_T *pData;
  y = nullptr;
  emlrtAssign(&y, emlrtCreateStructMatrix(1, 1, 46, (const char_T **)&sv[0]));
  b_y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  for (int32_T b_i{0}; b_i < 6; b_i++) {
    pData[b_i] = u.wrench_b[b_i];
  }
  emlrtAssign(&b_y, m);
  emlrtSetFieldR2017b(y, 0, "wrench_b", b_y, 0);
  emlrtSetFieldR2017b(y, 0, "force_b", b_emlrt_marshallOut(u.force_b), 1);
  emlrtSetFieldR2017b(y, 0, "intrinsic_moment_b",
                      b_emlrt_marshallOut(u.intrinsic_moment_b), 2);
  emlrtSetFieldR2017b(y, 0, "position_b", b_emlrt_marshallOut(u.position_b), 3);
  c_y = nullptr;
  m = emlrtCreateDoubleScalar(u.lift_N);
  emlrtAssign(&c_y, m);
  emlrtSetFieldR2017b(y, 0, "lift_N", c_y, 4);
  d_y = nullptr;
  m = emlrtCreateDoubleScalar(u.drag_N);
  emlrtAssign(&d_y, m);
  emlrtSetFieldR2017b(y, 0, "drag_N", d_y, 5);
  emlrtSetFieldR2017b(y, 0, "force_moment_b",
                      b_emlrt_marshallOut(u.force_moment_b), 6);
  emlrtSetFieldR2017b(y, 0, "distributed_moment_b",
                      b_emlrt_marshallOut(u.distributed_moment_b), 7);
  e_y = nullptr;
  m = emlrtCreateDoubleScalar(u.depth_m);
  emlrtAssign(&e_y, m);
  emlrtSetFieldR2017b(y, 0, "depth_m", e_y, 8);
  f_y = nullptr;
  m = emlrtCreateDoubleScalar(u.h_over_c);
  emlrtAssign(&f_y, m);
  emlrtSetFieldR2017b(y, 0, "h_over_c", f_y, 9);
  g_y = nullptr;
  m = emlrtCreateDoubleScalar(u.wet_fraction);
  emlrtAssign(&g_y, m);
  emlrtSetFieldR2017b(y, 0, "wet_fraction", g_y, 10);
  h_y = nullptr;
  m = emlrtCreateDoubleScalar(u.wet_area_m2);
  emlrtAssign(&h_y, m);
  emlrtSetFieldR2017b(y, 0, "wet_area_m2", h_y, 11);
  i_y = nullptr;
  m = emlrtCreateDoubleScalar(u.wet_load_fraction);
  emlrtAssign(&i_y, m);
  emlrtSetFieldR2017b(y, 0, "wet_load_fraction", i_y, 12);
  j_y = nullptr;
  m = emlrtCreateDoubleScalar(u.near_weight);
  emlrtAssign(&j_y, m);
  emlrtSetFieldR2017b(y, 0, "near_weight", j_y, 13);
  k_y = nullptr;
  m = emlrtCreateDoubleScalar(u.deep_weight);
  emlrtAssign(&k_y, m);
  emlrtSetFieldR2017b(y, 0, "deep_weight", k_y, 14);
  l_y = nullptr;
  m = emlrtCreateDoubleScalar(u.speed_m_s);
  emlrtAssign(&l_y, m);
  emlrtSetFieldR2017b(y, 0, "speed_m_s", l_y, 15);
  m_y = nullptr;
  m = emlrtCreateDoubleScalar(u.alpha_rad);
  emlrtAssign(&m_y, m);
  emlrtSetFieldR2017b(y, 0, "alpha_rad", m_y, 16);
  n_y = nullptr;
  m = emlrtCreateDoubleScalar(u.delta_rad);
  emlrtAssign(&n_y, m);
  emlrtSetFieldR2017b(y, 0, "delta_rad", n_y, 17);
  o_y = nullptr;
  m = emlrtCreateDoubleScalar(u.delta_mean_rad);
  emlrtAssign(&o_y, m);
  emlrtSetFieldR2017b(y, 0, "delta_mean_rad", o_y, 18);
  p_y = nullptr;
  m = emlrtCreateDoubleScalar(u.delta_amplitude_rad);
  emlrtAssign(&p_y, m);
  emlrtSetFieldR2017b(y, 0, "delta_amplitude_rad", p_y, 19);
  q_y = nullptr;
  m = emlrtCreateDoubleScalar(u.aspect_ratio);
  emlrtAssign(&q_y, m);
  emlrtSetFieldR2017b(y, 0, "aspect_ratio", q_y, 20);
  r_y = nullptr;
  m = emlrtCreateDoubleScalar(u.lift_slope_per_rad);
  emlrtAssign(&r_y, m);
  emlrtSetFieldR2017b(y, 0, "lift_slope_per_rad", r_y, 21);
  s_y = nullptr;
  m = emlrtCreateDoubleScalar(u.flap_effectiveness);
  emlrtAssign(&s_y, m);
  emlrtSetFieldR2017b(y, 0, "flap_effectiveness", s_y, 22);
  t_y = nullptr;
  m = emlrtCreateDoubleScalar(u.CL_mean_near);
  emlrtAssign(&t_y, m);
  emlrtSetFieldR2017b(y, 0, "CL_mean_near", t_y, 23);
  u_y = nullptr;
  m = emlrtCreateDoubleScalar(u.CD_mean_near);
  emlrtAssign(&u_y, m);
  emlrtSetFieldR2017b(y, 0, "CD_mean_near", u_y, 24);
  v_y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i1, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u.near_flap_response[0];
  pData[1] = u.near_flap_response[1];
  emlrtAssign(&v_y, m);
  emlrtSetFieldR2017b(y, 0, "near_flap_response", v_y, 25);
  w_y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i2, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u.near_wave_response[0];
  pData[1] = u.near_wave_response[1];
  emlrtAssign(&w_y, m);
  emlrtSetFieldR2017b(y, 0, "near_wave_response", w_y, 26);
  x_y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i3, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u.deep_wave_response[0];
  pData[1] = u.deep_wave_response[1];
  emlrtAssign(&x_y, m);
  emlrtSetFieldR2017b(y, 0, "deep_wave_response", x_y, 27);
  y_y = nullptr;
  m = emlrtCreateDoubleScalar(u.CL_near);
  emlrtAssign(&y_y, m);
  emlrtSetFieldR2017b(y, 0, "CL_near", y_y, 28);
  ab_y = nullptr;
  m = emlrtCreateDoubleScalar(u.CD_near);
  emlrtAssign(&ab_y, m);
  emlrtSetFieldR2017b(y, 0, "CD_near", ab_y, 29);
  bb_y = nullptr;
  m = emlrtCreateDoubleScalar(u.CL_deep);
  emlrtAssign(&bb_y, m);
  emlrtSetFieldR2017b(y, 0, "CL_deep", bb_y, 30);
  cb_y = nullptr;
  m = emlrtCreateDoubleScalar(u.CD_deep);
  emlrtAssign(&cb_y, m);
  emlrtSetFieldR2017b(y, 0, "CD_deep", cb_y, 31);
  db_y = nullptr;
  m = emlrtCreateDoubleScalar(u.wave_phase_rad);
  emlrtAssign(&db_y, m);
  emlrtSetFieldR2017b(y, 0, "wave_phase_rad", db_y, 32);
  eb_y = nullptr;
  m = emlrtCreateDoubleScalar(u.encounter_omega_rad_s);
  emlrtAssign(&eb_y, m);
  emlrtSetFieldR2017b(y, 0, "encounter_omega_rad_s", eb_y, 33);
  emlrtSetFieldR2017b(y, 0, "near_force_b", b_emlrt_marshallOut(u.near_force_b),
                      34);
  emlrtSetFieldR2017b(y, 0, "deep_force_b", b_emlrt_marshallOut(u.deep_force_b),
                      35);
  fb_y = nullptr;
  m = emlrtCreateLogicalScalar(u.empirical_fallback);
  emlrtAssign(&fb_y, m);
  emlrtSetFieldR2017b(y, 0, "empirical_fallback", fb_y, 36);
  gb_y = nullptr;
  m = emlrtCreateLogicalScalar(u.partial_immersion_unvalidated);
  emlrtAssign(&gb_y, m);
  emlrtSetFieldR2017b(y, 0, "partial_immersion_unvalidated", gb_y, 37);
  hb_y = nullptr;
  m = emlrtCreateLogicalScalar(u.outside_report_depth);
  emlrtAssign(&hb_y, m);
  emlrtSetFieldR2017b(y, 0, "outside_report_depth", hb_y, 38);
  ib_y = nullptr;
  m = emlrtCreateLogicalScalar(u.provisional_parameters);
  emlrtAssign(&ib_y, m);
  emlrtSetFieldR2017b(y, 0, "provisional_parameters", ib_y, 39);
  jb_y = nullptr;
  m = emlrtCreateLogicalScalar(u.near_data_marked_calibrated);
  emlrtAssign(&jb_y, m);
  emlrtSetFieldR2017b(y, 0, "near_data_marked_calibrated", jb_y, 40);
  kb_y = nullptr;
  m = emlrtCreateDoubleScalar(u.reference_speed_m_s);
  emlrtAssign(&kb_y, m);
  emlrtSetFieldR2017b(y, 0, "reference_speed_m_s", kb_y, 41);
  lb_y = nullptr;
  m = emlrtCreateDoubleScalar(u.integration_points);
  emlrtAssign(&lb_y, m);
  emlrtSetFieldR2017b(y, 0, "integration_points", lb_y, 42);
  mb_y = nullptr;
  m = emlrtCreateDoubleScalar(u.load_evaluation_points);
  emlrtAssign(&mb_y, m);
  emlrtSetFieldR2017b(y, 0, "load_evaluation_points", mb_y, 43);
  emlrtSetFieldR2017b(y, 0, "wet_geometry", emlrt_marshallOut(u.wet_geometry),
                      44);
  nb_y = nullptr;
  emlrtAssign(&nb_y,
              emlrtCreateStructMatrix(1, 1, 18, (const char_T **)&sv1[0]));
  emlrtSetFieldR2017b(nb_y, 0, "positions_b",
                      emlrt_marshallOut(u.quadrature.positions_b), 0);
  emlrtSetFieldR2017b(nb_y, 0, "area_weights",
                      b_emlrt_marshallOut(u.quadrature.area_weights), 1);
  emlrtSetFieldR2017b(nb_y, 0, "load_weights",
                      b_emlrt_marshallOut(u.quadrature.load_weights), 2);
  emlrtSetFieldR2017b(nb_y, 0, "forces_b",
                      emlrt_marshallOut(u.quadrature.forces_b), 3);
  emlrtSetFieldR2017b(nb_y, 0, "intrinsic_moments_b",
                      emlrt_marshallOut(u.quadrature.intrinsic_moments_b), 4);
  emlrtSetFieldR2017b(nb_y, 0, "depth_m",
                      b_emlrt_marshallOut(u.quadrature.depth_m), 5);
  emlrtSetFieldR2017b(nb_y, 0, "h_over_c",
                      b_emlrt_marshallOut(u.quadrature.h_over_c), 6);
  emlrtSetFieldR2017b(nb_y, 0, "near_weight",
                      b_emlrt_marshallOut(u.quadrature.near_weight), 7);
  emlrtSetFieldR2017b(nb_y, 0, "deep_weight",
                      b_emlrt_marshallOut(u.quadrature.deep_weight), 8);
  emlrtSetFieldR2017b(nb_y, 0, "speed_m_s",
                      b_emlrt_marshallOut(u.quadrature.speed_m_s), 9);
  emlrtSetFieldR2017b(nb_y, 0, "alpha_rad",
                      b_emlrt_marshallOut(u.quadrature.alpha_rad), 10);
  emlrtSetFieldR2017b(nb_y, 0, "wave_phase_rad",
                      b_emlrt_marshallOut(u.quadrature.wave_phase_rad), 11);
  emlrtSetFieldR2017b(nb_y, 0, "CL_near",
                      b_emlrt_marshallOut(u.quadrature.CL_near), 12);
  emlrtSetFieldR2017b(nb_y, 0, "CD_near",
                      b_emlrt_marshallOut(u.quadrature.CD_near), 13);
  emlrtSetFieldR2017b(nb_y, 0, "CL_deep",
                      b_emlrt_marshallOut(u.quadrature.CL_deep), 14);
  emlrtSetFieldR2017b(nb_y, 0, "CD_deep",
                      b_emlrt_marshallOut(u.quadrature.CD_deep), 15);
  emlrtSetFieldR2017b(nb_y, 0, "near_wave_response",
                      c_emlrt_marshallOut(u.quadrature.near_wave_response), 16);
  emlrtSetFieldR2017b(nb_y, 0, "deep_wave_response",
                      c_emlrt_marshallOut(u.quadrature.deep_wave_response), 17);
  emlrtSetFieldR2017b(y, 0, "quadrature", nb_y, 45);
  return y;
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

static const mxArray *emlrt_marshallOut(const struct21_T &u)
{
  static const int32_T i{2};
  static const int32_T i1{2};
  static const char_T *sv[8]{
      "wet_fraction",         "wet_load_fraction",
      "wet_centroid_local_m", "load_centroid_local_m",
      "shallowest_depth_m",   "deepest_depth_m",
      "chord_load_power",     "wave_surface_linearized_per_cell"};
  const mxArray *b_y;
  const mxArray *c_y;
  const mxArray *d_y;
  const mxArray *e_y;
  const mxArray *f_y;
  const mxArray *g_y;
  const mxArray *h_y;
  const mxArray *i_y;
  const mxArray *m;
  const mxArray *y;
  real_T *pData;
  y = nullptr;
  emlrtAssign(&y, emlrtCreateStructMatrix(1, 1, 8, (const char_T **)&sv[0]));
  b_y = nullptr;
  m = emlrtCreateDoubleScalar(u.wet_fraction);
  emlrtAssign(&b_y, m);
  emlrtSetFieldR2017b(y, 0, "wet_fraction", b_y, 0);
  c_y = nullptr;
  m = emlrtCreateDoubleScalar(u.wet_load_fraction);
  emlrtAssign(&c_y, m);
  emlrtSetFieldR2017b(y, 0, "wet_load_fraction", c_y, 1);
  d_y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u.wet_centroid_local_m[0];
  pData[1] = u.wet_centroid_local_m[1];
  emlrtAssign(&d_y, m);
  emlrtSetFieldR2017b(y, 0, "wet_centroid_local_m", d_y, 2);
  e_y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i1, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u.load_centroid_local_m[0];
  pData[1] = u.load_centroid_local_m[1];
  emlrtAssign(&e_y, m);
  emlrtSetFieldR2017b(y, 0, "load_centroid_local_m", e_y, 3);
  f_y = nullptr;
  m = emlrtCreateDoubleScalar(u.shallowest_depth_m);
  emlrtAssign(&f_y, m);
  emlrtSetFieldR2017b(y, 0, "shallowest_depth_m", f_y, 4);
  g_y = nullptr;
  m = emlrtCreateDoubleScalar(u.deepest_depth_m);
  emlrtAssign(&g_y, m);
  emlrtSetFieldR2017b(y, 0, "deepest_depth_m", g_y, 5);
  h_y = nullptr;
  m = emlrtCreateDoubleScalar(u.chord_load_power);
  emlrtAssign(&h_y, m);
  emlrtSetFieldR2017b(y, 0, "chord_load_power", h_y, 6);
  i_y = nullptr;
  m = emlrtCreateLogicalScalar(u.c_wave_surface_linearized_per_c);
  emlrtAssign(&i_y, m);
  emlrtSetFieldR2017b(y, 0, "wave_surface_linearized_per_cell", i_y, 7);
  return y;
}

static const mxArray *emlrt_marshallOut(const coder::array<real_T, 2U> &u)
{
  const mxArray *m;
  const mxArray *y;
  real_T *pData;
  int32_T iv[2];
  int32_T i;
  y = nullptr;
  iv[0] = 3;
  iv[1] = u.size(1);
  m = emlrtCreateNumericArray(2, &iv[0], mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  i = 0;
  for (int32_T b_i{0}; b_i < u.size(1); b_i++) {
    pData[i] = u[3 * b_i];
    pData[i + 1] = u[3 * b_i + 1];
    pData[i + 2] = u[3 * b_i + 2];
    i += 3;
  }
  emlrtAssign(&y, m);
  return y;
}

static const mxArray *emlrt_marshallOut(const struct18_T &u)
{
  static const int32_T iv[2]{1, 23};
  static const int32_T iv1[2]{1, 20};
  static const char_T *sv1[4]{"front_port", "front_starboard", "rear_port",
                              "rear_starboard"};
  static const char_T *sv[3]{"status", "integration", "wings"};
  const mxArray *b_y;
  const mxArray *c_y;
  const mxArray *d_y;
  const mxArray *m;
  const mxArray *y;
  y = nullptr;
  emlrtAssign(&y, emlrtCreateStructMatrix(1, 1, 3, (const char_T **)&sv[0]));
  b_y = nullptr;
  m = emlrtCreateCharArray(2, &iv[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 23, m, &u.status[0]);
  emlrtAssign(&b_y, m);
  emlrtSetFieldR2017b(y, 0, "status", b_y, 0);
  c_y = nullptr;
  m = emlrtCreateCharArray(2, &iv1[0]);
  emlrtInitCharArrayR2013a(emlrtRootTLSGlobal, 20, m, &u.integration[0]);
  emlrtAssign(&c_y, m);
  emlrtSetFieldR2017b(y, 0, "integration", c_y, 1);
  d_y = nullptr;
  emlrtAssign(&d_y, emlrtCreateStructMatrix(1, 1, 4, (const char_T **)&sv1[0]));
  emlrtSetFieldR2017b(d_y, 0, "front_port",
                      emlrt_marshallOut(u.wings.front_port), 0);
  emlrtSetFieldR2017b(d_y, 0, "front_starboard",
                      emlrt_marshallOut(u.wings.front_starboard), 1);
  emlrtSetFieldR2017b(d_y, 0, "rear_port", emlrt_marshallOut(u.wings.rear_port),
                      2);
  emlrtSetFieldR2017b(d_y, 0, "rear_starboard",
                      emlrt_marshallOut(u.wings.rear_starboard), 3);
  emlrtSetFieldR2017b(y, 0, "wings", d_y, 2);
  return y;
}

static void f_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId,
                               boolean_T y[4])
{
  q_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static struct7_T g_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[4]{"velocity_variation_limit", "strip_enable",
                                     "chord_subdivisions", "span_subdivisions"};
  emlrtMsgIdentifier thisId;
  struct7_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 4,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "velocity_variation_limit";
  y.velocity_variation_limit = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                     "velocity_variation_limit")),
      &thisId);
  thisId.fIdentifier = "strip_enable";
  y.strip_enable =
      d_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 1, "strip_enable")),
                         &thisId);
  thisId.fIdentifier = "chord_subdivisions";
  y.chord_subdivisions = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                     "chord_subdivisions")),
      &thisId);
  thisId.fIdentifier = "span_subdivisions";
  y.span_subdivisions =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 3, "span_subdivisions")),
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

static void h_emlrt_marshallIn(const mxArray *src,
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

static struct10_T h_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"rho"};
  emlrtMsgIdentifier thisId;
  struct10_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "rho";
  y.rho = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "rho")),
      &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void i_emlrt_marshallIn(const mxArray *src,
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

static struct11_T i_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"waterline_depth"};
  emlrtMsgIdentifier thisId;
  struct11_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "waterline_depth";
  y.waterline_depth =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 0, "waterline_depth")),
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

static struct12_T j_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"enable"};
  emlrtMsgIdentifier thisId;
  struct12_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "enable";
  y.enable = d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "enable")),
      &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static struct14_T k_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[6]{
      "strut_drag_enable", "stowed_shield_enable", "strut_CD_axial",
      "strut_CD_normal_y", "strut_CD_normal_z",    "strut_area_scale"};
  emlrtMsgIdentifier thisId;
  struct14_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 6,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "strut_drag_enable";
  y.strut_drag_enable =
      d_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 0, "strut_drag_enable")),
                         &thisId);
  thisId.fIdentifier = "stowed_shield_enable";
  y.stowed_shield_enable = d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                     "stowed_shield_enable")),
      &thisId);
  thisId.fIdentifier = "strut_CD_axial";
  y.strut_CD_axial =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 2, "strut_CD_axial")),
                         &thisId);
  thisId.fIdentifier = "strut_CD_normal_y";
  y.strut_CD_normal_y =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 3, "strut_CD_normal_y")),
                         &thisId);
  thisId.fIdentifier = "strut_CD_normal_z";
  y.strut_CD_normal_z =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 4, "strut_CD_normal_z")),
                         &thisId);
  thisId.fIdentifier = "strut_area_scale";
  y.strut_area_scale =
      c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 5, "strut_area_scale")),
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

static void l_emlrt_marshallIn(const mxArray *src,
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

static struct15_T l_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[2]{"delta_min", "delta_max"};
  emlrtMsgIdentifier thisId;
  struct15_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 2,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "delta_min";
  y.delta_min = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "delta_min")),
      &thisId);
  thisId.fIdentifier = "delta_max";
  y.delta_max = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "delta_max")),
      &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void m_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId,
                               boolean_T y[2])
{
  r_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static real_T (*n_emlrt_marshallIn(const mxArray *src,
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

static real_T o_emlrt_marshallIn(const mxArray *src,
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

static boolean_T p_emlrt_marshallIn(const mxArray *src,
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

static void q_emlrt_marshallIn(const mxArray *src,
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

static void r_emlrt_marshallIn(const mxArray *src,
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

void auv_main_detail_compiled_api(const mxArray *const prhs[5], int32_T nlhs,
                                  const mxArray *plhs[2])
{
  struct0_T command;
  struct16_T a;
  struct18_T detail;
  struct1_T P;
  real_T(*state)[12];
  real_T(*tau)[6];
  real_T b_time;
  tau = (real_T(*)[6])mxMalloc(sizeof(real_T[6]));
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  // Marshall function inputs
  state = emlrt_marshallIn(emlrtAlias(prhs[0]), "state");
  command = b_emlrt_marshallIn(emlrtAliasP(prhs[1]), "command");
  emlrt_marshallIn(emlrtAliasP(prhs[2]), "P", P);
  b_time = c_emlrt_marshallIn(emlrtAliasP(prhs[3]), "time");
  emlrt_marshallIn(emlrtAliasP(prhs[4]), "a", a);
  // Invoke the target function
  auv_main_detail_compiled(*state, &command, &P, b_time, &a, *tau, &detail);
  // Marshall function outputs
  plhs[0] = emlrt_marshallOut(*tau);
  if (nlhs > 1) {
    plhs[1] = emlrt_marshallOut(detail);
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

// End of code generation (_coder_auv_main_detail_compiled_api.cpp)
