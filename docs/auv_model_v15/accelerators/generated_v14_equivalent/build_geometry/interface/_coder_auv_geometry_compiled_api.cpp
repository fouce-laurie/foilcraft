//
// _coder_auv_geometry_compiled_api.cpp
//
// Code generation for function '_coder_auv_geometry_compiled_api'
//

// Include files
#include "_coder_auv_geometry_compiled_api.h"
#include "auv_geometry_compiled.h"
#include "auv_geometry_compiled_data.h"
#include "auv_geometry_compiled_types.h"
#include "rt_nonfinite.h"

// Function Declarations
static void b_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2]);

static real_T b_emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId);

static const mxArray *b_emlrt_marshallOut(const real_T u[3]);

static struct3_T c_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void c_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[3]);

static void d_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[4]);

static boolean_T d_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static struct5_T e_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void e_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[2]);

static struct0_T emlrt_marshallIn(const mxArray *b_nullptr,
                                  const char_T *identifier);

static struct0_T emlrt_marshallIn(const mxArray *u,
                                  const emlrtMsgIdentifier *parentId);

static void emlrt_marshallIn(const mxArray *b_nullptr, const char_T *identifier,
                             struct1_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct1_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct2_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, real_T y[4]);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct4_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct6_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct7_T &y);

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct9_T &y);

static const mxArray *emlrt_marshallOut(const struct14_T &u);

static const mxArray *emlrt_marshallOut(const real_T u[9]);

static struct8_T f_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId);

static void f_emlrt_marshallIn(const mxArray *src,
                               const emlrtMsgIdentifier *msgId, real_T ret[3]);

static struct10_T g_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static struct11_T h_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static struct12_T i_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static struct13_T j_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId);

static real_T k_emlrt_marshallIn(const mxArray *src,
                                 const emlrtMsgIdentifier *msgId);

static boolean_T l_emlrt_marshallIn(const mxArray *src,
                                    const emlrtMsgIdentifier *msgId);

// Function Definitions
static void b_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[2])
{
  e_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static real_T b_emlrt_marshallIn(const mxArray *u,
                                 const emlrtMsgIdentifier *parentId)
{
  real_T y;
  y = k_emlrt_marshallIn(emlrtAlias(u), parentId);
  emlrtDestroyArray(&u);
  return y;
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

static struct3_T c_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[4]{"L", "W", "H", "center_b"};
  emlrtMsgIdentifier thisId;
  struct3_T y;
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
  thisId.fIdentifier = "center_b";
  c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "center_b")),
      &thisId, y.center_b);
  emlrtDestroyArray(&u);
  return y;
}

static void c_emlrt_marshallIn(const mxArray *u,
                               const emlrtMsgIdentifier *parentId, real_T y[3])
{
  f_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static void d_emlrt_marshallIn(const mxArray *src,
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

static boolean_T d_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  boolean_T y;
  y = l_emlrt_marshallIn(emlrtAlias(u), parentId);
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

static void e_emlrt_marshallIn(const mxArray *src,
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

static struct0_T emlrt_marshallIn(const mxArray *b_nullptr,
                                  const char_T *identifier)
{
  emlrtMsgIdentifier thisId;
  struct0_T y;
  thisId.fIdentifier = const_cast<const char_T *>(identifier);
  thisId.fParent = nullptr;
  thisId.bParentIsCell = false;
  y = emlrt_marshallIn(emlrtAlias(b_nullptr), &thisId);
  emlrtDestroyArray(&b_nullptr);
  return y;
}

static struct0_T emlrt_marshallIn(const mxArray *u,
                                  const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[4]{"fold_front_deg", "fold_rear_deg",
                                     "foil_incidence_deg",
                                     "side_wing_rotation_deg"};
  emlrtMsgIdentifier thisId;
  struct0_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 4,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "fold_front_deg";
  y.fold_front_deg =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 0, "fold_front_deg")),
                         &thisId);
  thisId.fIdentifier = "fold_rear_deg";
  y.fold_rear_deg =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 1, "fold_rear_deg")),
                         &thisId);
  thisId.fIdentifier = "foil_incidence_deg";
  emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                                  "foil_incidence_deg")),
                   &thisId, y.foil_incidence_deg);
  thisId.fIdentifier = "side_wing_rotation_deg";
  b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3,
                                                    "side_wing_rotation_deg")),
                     &thisId, y.side_wing_rotation_deg);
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

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct1_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[5]{"geom", "midwing", "fixed_prop", "rudder",
                                     "transition"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 5,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "geom";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "geom")),
      &thisId, y.geom);
  thisId.fIdentifier = "midwing";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "midwing")),
      &thisId, y.midwing);
  thisId.fIdentifier = "fixed_prop";
  y.fixed_prop =
      h_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 2, "fixed_prop")),
                         &thisId);
  thisId.fIdentifier = "rudder";
  y.rudder = i_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "rudder")),
      &thisId);
  thisId.fIdentifier = "transition";
  y.transition =
      j_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 4, "transition")),
                         &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct2_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[7]{"hull",
                                     "main_wing_installation_deg",
                                     "lateral_symmetry_enable",
                                     "front",
                                     "rear",
                                     "prop",
                                     "midwing"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 7,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "hull";
  y.hull = c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "hull")),
      &thisId);
  thisId.fIdentifier = "main_wing_installation_deg";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                     "main_wing_installation_deg")),
      &thisId, y.main_wing_installation_deg);
  thisId.fIdentifier = "lateral_symmetry_enable";
  y.lateral_symmetry_enable = d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                     "lateral_symmetry_enable")),
      &thisId);
  thisId.fIdentifier = "front";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "front")),
      &thisId, y.front);
  thisId.fIdentifier = "rear";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "rear")),
      &thisId, y.rear);
  thisId.fIdentifier = "prop";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5, "prop")),
      &thisId, y.prop);
  thisId.fIdentifier = "midwing";
  y.midwing = f_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6, "midwing")),
      &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, real_T y[4])
{
  d_emlrt_marshallIn(emlrtAlias(u), parentId, y);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct4_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[4]{"hinge_b", "secondary_hinge_b", "arm",
                                     "wing"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 4,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "hinge_b";
  c_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "hinge_b")),
      &thisId, y.hinge_b);
  thisId.fIdentifier = "secondary_hinge_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                                    "secondary_hinge_b")),
                     &thisId, y.secondary_hinge_b);
  thisId.fIdentifier = "arm";
  y.arm = e_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "arm")),
      &thisId);
  thisId.fIdentifier = "wing";
  emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "wing")),
      &thisId, y.wing);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct6_T &y)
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
  y.area_each_user_override = d_emlrt_marshallIn(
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
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6,
                                                    "offset_tip_b")),
                     &thisId, y.offset_tip_b);
  thisId.fIdentifier = "offset_tip_local";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7,
                                                    "offset_tip_local")),
                     &thisId, y.offset_tip_local);
  thisId.fIdentifier = "reference_center_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8,
                                                    "reference_center_b")),
                     &thisId, y.reference_center_b);
  thisId.fIdentifier = "cad_original_chord";
  y.cad_original_chord = b_emlrt_marshallIn(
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
                             const emlrtMsgIdentifier *parentId, struct7_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[5]{"offset_rear_tip_b",
                                     "offset_rear_tip_local", "length",
                                     "housing_diameter", "diameter"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 5,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "offset_rear_tip_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                                    "offset_rear_tip_b")),
                     &thisId, y.offset_rear_tip_b);
  thisId.fIdentifier = "offset_rear_tip_local";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                                    "offset_rear_tip_local")),
                     &thisId, y.offset_rear_tip_local);
  thisId.fIdentifier = "length";
  y.length = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "length")),
      &thisId);
  thisId.fIdentifier = "housing_diameter";
  y.housing_diameter =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(
                             emlrtRootTLSGlobal, u, 0, 3, "housing_diameter")),
                         &thisId);
  thisId.fIdentifier = "diameter";
  y.diameter = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4, "diameter")),
      &thisId);
  emlrtDestroyArray(&u);
}

static void emlrt_marshallIn(const mxArray *u,
                             const emlrtMsgIdentifier *parentId, struct9_T &y)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[11]{"mount_angle",
                                      "position_port_b",
                                      "position_starboard_b",
                                      "root_port_b",
                                      "fixed_incidence_port",
                                      "root_starboard_b",
                                      "fixed_incidence_starboard",
                                      "rotation",
                                      "mass_each",
                                      "area_each",
                                      "area_each_user_override"};
  emlrtMsgIdentifier thisId;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 11,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "mount_angle";
  y.mount_angle =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 0, "mount_angle")),
                         &thisId);
  thisId.fIdentifier = "position_port_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1,
                                                    "position_port_b")),
                     &thisId, y.position_port_b);
  thisId.fIdentifier = "position_starboard_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2,
                                                    "position_starboard_b")),
                     &thisId, y.position_starboard_b);
  thisId.fIdentifier = "root_port_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3,
                                                    "root_port_b")),
                     &thisId, y.root_port_b);
  thisId.fIdentifier = "fixed_incidence_port";
  y.fixed_incidence_port = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 4,
                                     "fixed_incidence_port")),
      &thisId);
  thisId.fIdentifier = "root_starboard_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 5,
                                                    "root_starboard_b")),
                     &thisId, y.root_starboard_b);
  thisId.fIdentifier = "fixed_incidence_starboard";
  y.fixed_incidence_starboard = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 6,
                                     "fixed_incidence_starboard")),
      &thisId);
  thisId.fIdentifier = "rotation";
  y.rotation = g_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 7, "rotation")),
      &thisId);
  thisId.fIdentifier = "mass_each";
  y.mass_each = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 8, "mass_each")),
      &thisId);
  thisId.fIdentifier = "area_each";
  y.area_each = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 9, "area_each")),
      &thisId);
  thisId.fIdentifier = "area_each_user_override";
  y.area_each_user_override = d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 10,
                                     "area_each_user_override")),
      &thisId);
  emlrtDestroyArray(&u);
}

static const mxArray *emlrt_marshallOut(const struct14_T &u)
{
  static const int32_T i{2};
  static const int32_T i1{2};
  static const int32_T i2{2};
  static const char_T *sv[48]{"R_f_arm",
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
  const mxArray *b_y;
  const mxArray *c_y;
  const mxArray *d_y;
  const mxArray *m;
  const mxArray *y;
  real_T *pData;
  y = nullptr;
  emlrtAssign(&y, emlrtCreateStructMatrix(1, 1, 48, (const char_T **)&sv[0]));
  emlrtSetFieldR2017b(y, 0, "R_f_arm", emlrt_marshallOut(u.R_f_arm), 0);
  emlrtSetFieldR2017b(y, 0, "R_r_arm", emlrt_marshallOut(u.R_r_arm), 1);
  emlrtSetFieldR2017b(y, 0, "R_wf", emlrt_marshallOut(u.R_wf), 2);
  emlrtSetFieldR2017b(y, 0, "R_wr", emlrt_marshallOut(u.R_wr), 3);
  emlrtSetFieldR2017b(y, 0, "R_prop", emlrt_marshallOut(u.R_prop), 4);
  emlrtSetFieldR2017b(y, 0, "front_hinge_b",
                      b_emlrt_marshallOut(u.front_hinge_b), 5);
  emlrtSetFieldR2017b(y, 0, "rear_hinge_b", b_emlrt_marshallOut(u.rear_hinge_b),
                      6);
  emlrtSetFieldR2017b(y, 0, "r_fa", b_emlrt_marshallOut(u.r_fa), 7);
  emlrtSetFieldR2017b(y, 0, "rdot_fa", b_emlrt_marshallOut(u.rdot_fa), 8);
  emlrtSetFieldR2017b(y, 0, "r_fwl", b_emlrt_marshallOut(u.r_fwl), 9);
  emlrtSetFieldR2017b(y, 0, "r_fwr", b_emlrt_marshallOut(u.r_fwr), 10);
  emlrtSetFieldR2017b(y, 0, "rdot_fwl", b_emlrt_marshallOut(u.rdot_fwl), 11);
  emlrtSetFieldR2017b(y, 0, "rdot_fwr", b_emlrt_marshallOut(u.rdot_fwr), 12);
  emlrtSetFieldR2017b(y, 0, "r_fw", b_emlrt_marshallOut(u.r_fw), 13);
  emlrtSetFieldR2017b(y, 0, "R_wfl", emlrt_marshallOut(u.R_wfl), 14);
  emlrtSetFieldR2017b(y, 0, "R_wfr", emlrt_marshallOut(u.R_wfr), 15);
  emlrtSetFieldR2017b(y, 0, "r_ra", b_emlrt_marshallOut(u.r_ra), 16);
  emlrtSetFieldR2017b(y, 0, "rdot_ra", b_emlrt_marshallOut(u.rdot_ra), 17);
  emlrtSetFieldR2017b(y, 0, "r_rwl", b_emlrt_marshallOut(u.r_rwl), 18);
  emlrtSetFieldR2017b(y, 0, "r_rwr", b_emlrt_marshallOut(u.r_rwr), 19);
  emlrtSetFieldR2017b(y, 0, "rdot_rwl", b_emlrt_marshallOut(u.rdot_rwl), 20);
  emlrtSetFieldR2017b(y, 0, "rdot_rwr", b_emlrt_marshallOut(u.rdot_rwr), 21);
  emlrtSetFieldR2017b(y, 0, "r_rw", b_emlrt_marshallOut(u.r_rw), 22);
  emlrtSetFieldR2017b(y, 0, "R_wrl", emlrt_marshallOut(u.R_wrl), 23);
  emlrtSetFieldR2017b(y, 0, "R_wrr", emlrt_marshallOut(u.R_wrr), 24);
  emlrtSetFieldR2017b(y, 0, "r_prop", b_emlrt_marshallOut(u.r_prop), 25);
  emlrtSetFieldR2017b(y, 0, "rdot_prop", b_emlrt_marshallOut(u.rdot_prop), 26);
  emlrtSetFieldR2017b(y, 0, "r_rudder", b_emlrt_marshallOut(u.r_rudder), 27);
  emlrtSetFieldR2017b(y, 0, "rdot_rudder", b_emlrt_marshallOut(u.rdot_rudder),
                      28);
  emlrtSetFieldR2017b(y, 0, "r_mid_port", b_emlrt_marshallOut(u.r_mid_port),
                      29);
  emlrtSetFieldR2017b(y, 0, "r_mid_starboard",
                      b_emlrt_marshallOut(u.r_mid_starboard), 30);
  emlrtSetFieldR2017b(y, 0, "mid_port_root_b",
                      b_emlrt_marshallOut(u.mid_port_root_b), 31);
  emlrtSetFieldR2017b(y, 0, "mid_starboard_root_b",
                      b_emlrt_marshallOut(u.mid_starboard_root_b), 32);
  b_y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u.side_wing_rotation_deg[0];
  pData[1] = u.side_wing_rotation_deg[1];
  emlrtAssign(&b_y, m);
  emlrtSetFieldR2017b(y, 0, "side_wing_rotation_deg", b_y, 33);
  c_y = nullptr;
  m = emlrtCreateNumericArray(1, (const void *)&i1, mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  pData[0] = u.c_side_wing_rotation_requested_[0];
  pData[1] = u.c_side_wing_rotation_requested_[1];
  emlrtAssign(&c_y, m);
  emlrtSetFieldR2017b(y, 0, "side_wing_rotation_requested_deg", c_y, 34);
  d_y = nullptr;
  m = emlrtCreateLogicalArray(1, &i2);
  emlrtInitLogicalArray(2, m, &u.side_wing_rotation_limited[0]);
  emlrtAssign(&d_y, m);
  emlrtSetFieldR2017b(y, 0, "side_wing_rotation_limited", d_y, 35);
  emlrtSetFieldR2017b(y, 0, "R_mid_port", emlrt_marshallOut(u.R_mid_port), 36);
  emlrtSetFieldR2017b(y, 0, "R_mid_starboard",
                      emlrt_marshallOut(u.R_mid_starboard), 37);
  emlrtSetFieldR2017b(y, 0, "front_secondary_hinge_b",
                      b_emlrt_marshallOut(u.front_secondary_hinge_b), 38);
  emlrtSetFieldR2017b(y, 0, "rear_secondary_hinge_b",
                      b_emlrt_marshallOut(u.rear_secondary_hinge_b), 39);
  emlrtSetFieldR2017b(y, 0, "front_rod_tip_b",
                      b_emlrt_marshallOut(u.front_rod_tip_b), 40);
  emlrtSetFieldR2017b(y, 0, "rear_rod_tip_b",
                      b_emlrt_marshallOut(u.rear_rod_tip_b), 41);
  emlrtSetFieldR2017b(y, 0, "front_secondary_tip_b",
                      b_emlrt_marshallOut(u.front_secondary_tip_b), 42);
  emlrtSetFieldR2017b(y, 0, "rear_secondary_tip_b",
                      b_emlrt_marshallOut(u.rear_secondary_tip_b), 43);
  emlrtSetFieldR2017b(y, 0, "fixed_prop_mount_b",
                      b_emlrt_marshallOut(u.fixed_prop_mount_b), 44);
  emlrtSetFieldR2017b(y, 0, "r_fixed_prop", b_emlrt_marshallOut(u.r_fixed_prop),
                      45);
  emlrtSetFieldR2017b(y, 0, "R_fixed_prop", emlrt_marshallOut(u.R_fixed_prop),
                      46);
  emlrtSetFieldR2017b(y, 0, "rdot_fixed_prop",
                      b_emlrt_marshallOut(u.rdot_fixed_prop), 47);
  return y;
}

static const mxArray *emlrt_marshallOut(const real_T u[9])
{
  static const int32_T iv[2]{3, 3};
  const mxArray *m;
  const mxArray *y;
  real_T *pData;
  int32_T i;
  y = nullptr;
  m = emlrtCreateNumericArray(2, (const void *)&iv[0], mxDOUBLE_CLASS, mxREAL);
  pData = emlrtMxGetPr(m);
  i = 0;
  for (int32_T b_i{0}; b_i < 3; b_i++) {
    pData[i] = u[3 * b_i];
    pData[i + 1] = u[3 * b_i + 1];
    pData[i + 2] = u[3 * b_i + 2];
    i += 3;
  }
  emlrtAssign(&y, m);
  return y;
}

static struct8_T f_emlrt_marshallIn(const mxArray *u,
                                    const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[3]{"span", "chord", "thickness"};
  emlrtMsgIdentifier thisId;
  struct8_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 3,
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
  thisId.fIdentifier = "thickness";
  y.thickness = b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "thickness")),
      &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static void f_emlrt_marshallIn(const mxArray *src,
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

static struct10_T g_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[4]{"enable", "trim_deg", "min_deg",
                                     "max_deg"};
  emlrtMsgIdentifier thisId;
  struct10_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 4,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "enable";
  y.enable = d_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0, "enable")),
      &thisId);
  thisId.fIdentifier = "trim_deg";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 1, "trim_deg")),
      &thisId, y.trim_deg);
  thisId.fIdentifier = "min_deg";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 2, "min_deg")),
      &thisId, y.min_deg);
  thisId.fIdentifier = "max_deg";
  b_emlrt_marshallIn(
      emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 3, "max_deg")),
      &thisId, y.max_deg);
  emlrtDestroyArray(&u);
  return y;
}

static struct11_T h_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"offset_from_folding_b"};
  emlrtMsgIdentifier thisId;
  struct11_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "offset_from_folding_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                                    "offset_from_folding_b")),
                     &thisId, y.offset_from_folding_b);
  emlrtDestroyArray(&u);
  return y;
}

static struct12_T i_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames{"position_b"};
  emlrtMsgIdentifier thisId;
  struct12_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 1,
                         (const char_T **)&fieldNames, 0U, (const void *)&dims);
  thisId.fIdentifier = "position_b";
  c_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u, 0, 0,
                                                    "position_b")),
                     &thisId, y.position_b);
  emlrtDestroyArray(&u);
  return y;
}

static struct13_T j_emlrt_marshallIn(const mxArray *u,
                                     const emlrtMsgIdentifier *parentId)
{
  static const int32_T dims{0};
  static const char_T *fieldNames[2]{"fold_rate_f", "fold_rate_r"};
  emlrtMsgIdentifier thisId;
  struct13_T y;
  thisId.fParent = parentId;
  thisId.bParentIsCell = false;
  emlrtCheckStructR2012b(emlrtRootTLSGlobal, parentId, u, 2,
                         (const char_T **)&fieldNames[0], 0U,
                         (const void *)&dims);
  thisId.fIdentifier = "fold_rate_f";
  y.fold_rate_f =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 0, "fold_rate_f")),
                         &thisId);
  thisId.fIdentifier = "fold_rate_r";
  y.fold_rate_r =
      b_emlrt_marshallIn(emlrtAlias(emlrtGetFieldR2017b(emlrtRootTLSGlobal, u,
                                                        0, 1, "fold_rate_r")),
                         &thisId);
  emlrtDestroyArray(&u);
  return y;
}

static real_T k_emlrt_marshallIn(const mxArray *src,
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

static boolean_T l_emlrt_marshallIn(const mxArray *src,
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

void auv_geometry_compiled_api(const mxArray *const prhs[2],
                               const mxArray **plhs)
{
  struct0_T command;
  struct14_T r;
  struct1_T P;
  // Marshall function inputs
  command = emlrt_marshallIn(emlrtAliasP(prhs[0]), "command");
  emlrt_marshallIn(emlrtAliasP(prhs[1]), "P", P);
  // Invoke the target function
  // Marshall function outputs
  auv_geometry_compiled(&command, &P, &r);
  *plhs = emlrt_marshallOut(r);
}

// End of code generation (_coder_auv_geometry_compiled_api.cpp)
