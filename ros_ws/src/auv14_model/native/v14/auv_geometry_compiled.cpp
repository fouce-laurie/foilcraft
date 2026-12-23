//
// auv_geometry_compiled.cpp
//
// Code generation for function 'auv_geometry_compiled'
//

// Include files
#include "auv_geometry_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Declarations
static void orient_main_wings(qc_struct_T &geom, const real_T a[4]);

// Function Definitions
static void orient_main_wings(qc_struct_T &geom, const real_T a[4])
{
  real_T b_c[9];
  real_T b_geom[9];
  real_T c;
  real_T d;
  real_T s;
  c = muDoubleScalarCos(a[0]);
  s = muDoubleScalarSin(a[0]);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = s;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -s;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (int32_T i{0}; i < 3; i++) {
    for (int32_T i1{0}; i1 < 3; i1++) {
      geom.R_wfl[i + 3 * i1] =
          (geom.R_wf[i] * b_c[3 * i1] + geom.R_wf[i + 3] * b_c[3 * i1 + 1]) +
          geom.R_wf[i + 6] * b_c[3 * i1 + 2];
    }
  }
  c = muDoubleScalarCos(a[1]);
  s = muDoubleScalarSin(a[1]);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = s;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -s;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (int32_T i{0}; i < 3; i++) {
    for (int32_T i1{0}; i1 < 3; i1++) {
      geom.R_wfr[i + 3 * i1] =
          (geom.R_wf[i] * b_c[3 * i1] + geom.R_wf[i + 3] * b_c[3 * i1 + 1]) +
          geom.R_wf[i + 6] * b_c[3 * i1 + 2];
    }
  }
  c = muDoubleScalarCos(a[2]);
  s = muDoubleScalarSin(a[2]);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = s;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -s;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (int32_T i{0}; i < 3; i++) {
    for (int32_T i1{0}; i1 < 3; i1++) {
      geom.R_wrl[i + 3 * i1] =
          (geom.R_wr[i] * b_c[3 * i1] + geom.R_wr[i + 3] * b_c[3 * i1 + 1]) +
          geom.R_wr[i + 6] * b_c[3 * i1 + 2];
    }
  }
  c = muDoubleScalarCos(a[3]);
  s = muDoubleScalarSin(a[3]);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = s;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -s;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (int32_T i{0}; i < 3; i++) {
    for (int32_T i1{0}; i1 < 3; i1++) {
      geom.R_wrr[i + 3 * i1] =
          (geom.R_wr[i] * b_c[3 * i1] + geom.R_wr[i + 3] * b_c[3 * i1 + 1]) +
          geom.R_wr[i + 6] * b_c[3 * i1 + 2];
    }
  }
  s = coder::b_sumColumnB(&a[0]) / 2.0;
  c = muDoubleScalarCos(s);
  s = muDoubleScalarSin(s);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = s;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -s;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (int32_T i{0}; i < 3; i++) {
    s = geom.R_wf[i];
    c = geom.R_wf[i + 3];
    d = geom.R_wf[i + 6];
    for (int32_T i1{0}; i1 < 3; i1++) {
      b_geom[i + 3 * i1] =
          (s * b_c[3 * i1] + c * b_c[3 * i1 + 1]) + d * b_c[3 * i1 + 2];
    }
  }
  std::copy(&b_geom[0], &b_geom[9], &geom.R_wf[0]);
  s = coder::b_sumColumnB(&a[2]) / 2.0;
  c = muDoubleScalarCos(s);
  s = muDoubleScalarSin(s);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = s;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -s;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (int32_T i{0}; i < 3; i++) {
    s = geom.R_wr[i];
    c = geom.R_wr[i + 3];
    d = geom.R_wr[i + 6];
    for (int32_T i1{0}; i1 < 3; i1++) {
      b_geom[i + 3 * i1] =
          (s * b_c[3 * i1] + c * b_c[3 * i1 + 1]) + d * b_c[3 * i1 + 2];
    }
  }
  std::copy(&b_geom[0], &b_geom[9], &geom.R_wr[0]);
}

void auv_geometry_compiled(
    real_T command_fold_front_deg, real_T command_fold_rear_deg,
    const real_T command_side_wing_rotation_deg[2],
    const real_T c_P_geom_main_wing_installation[4],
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
    const real_T c_P_geom_prop_offset_rear_tip_l[3],
    real_T P_midwing_mount_angle, const real_T P_midwing_position_port_b[3],
    const real_T P_midwing_position_starboard_b[3],
    const real_T P_midwing_root_port_b[3],
    real_T P_midwing_fixed_incidence_port,
    const real_T P_midwing_root_starboard_b[3],
    real_T c_P_midwing_fixed_incidence_sta, const m_struct_T P_midwing_rotation,
    const real_T c_P_fixed_prop_offset_from_fold[3], const s_struct_T &P_rudder,
    const cc_struct_T &P_transition, qc_struct_T &geom)
{
  __m128d r;
  __m128d r1;
  __m128d r2;
  real_T dRf[9];
  real_T dRr[9];
  real_T s[9];
  real_T b_dv[4];
  real_T front_local[3];
  real_T af;
  real_T ar;
  real_T b_c;
  real_T c;
  real_T c_tmp;
  real_T d;
  real_T d1;
  real_T d2;
  real_T dr;
  int32_T i;
  int32_T i1;
  int32_T i2;
  dr = 0.017453292519943295 * command_fold_rear_deg;
  af = 0.017453292519943295 * command_fold_front_deg +
       P_geom_front_arm_zero_angle;
  ar = dr + P_geom_rear_arm_zero_angle;
  c_tmp = muDoubleScalarCos(-af);
  af = muDoubleScalarSin(-af);
  geom.R_f_arm[0] = c_tmp;
  geom.R_f_arm[3] = 0.0;
  geom.R_f_arm[6] = af;
  geom.R_f_arm[2] = -af;
  geom.R_f_arm[5] = 0.0;
  geom.R_f_arm[8] = c_tmp;
  c = muDoubleScalarCos(ar);
  ar = muDoubleScalarSin(ar);
  dRf[0] = c;
  dRf[3] = 0.0;
  dRf[6] = ar;
  geom.R_f_arm[1] = 0.0;
  dRf[1] = 0.0;
  geom.R_f_arm[4] = 1.0;
  dRf[4] = 1.0;
  geom.R_f_arm[7] = 0.0;
  dRf[7] = 0.0;
  dRf[2] = -ar;
  dRf[5] = 0.0;
  dRf[8] = c;
  for (i = 0; i < 3; i++) {
    d = dRf[i];
    i1 = static_cast<int32_T>(dRf[i + 3]);
    d1 = dRf[i + 6];
    for (i2 = 0; i2 < 3; i2++) {
      geom.R_r_arm[i + 3 * i2] = (d * static_cast<real_T>(iv2[3 * i2]) +
                                  static_cast<real_T>(i1 * iv2[3 * i2 + 1])) +
                                 d1 * static_cast<real_T>(iv2[3 * i2 + 2]);
    }
  }
  af = -af * -P_transition.fold_rate_f;
  dRf[0] = af;
  b_c = 0.0 * -P_transition.fold_rate_f;
  dRf[3] = b_c;
  dRf[6] = c_tmp * -P_transition.fold_rate_f;
  dRf[2] = -c_tmp * -P_transition.fold_rate_f;
  dRf[5] = b_c;
  dRf[8] = af;
  af = -ar * P_transition.fold_rate_r;
  s[0] = af;
  ar = 0.0 * P_transition.fold_rate_r;
  s[3] = ar;
  s[6] = c * P_transition.fold_rate_r;
  dRf[1] = b_c;
  s[1] = ar;
  dRf[4] = b_c;
  s[4] = ar;
  dRf[7] = b_c;
  s[7] = ar;
  s[2] = -c * P_transition.fold_rate_r;
  s[5] = ar;
  s[8] = af;
  for (i = 0; i < 3; i++) {
    d = s[i];
    d1 = s[i + 3];
    d2 = s[i + 6];
    for (i1 = 0; i1 < 3; i1++) {
      dRr[i + 3 * i1] = (d * static_cast<real_T>(iv2[3 * i1]) +
                         d1 * static_cast<real_T>(iv2[3 * i1 + 1])) +
                        d2 * static_cast<real_T>(iv2[3 * i1 + 2]);
    }
  }
  if (c_P_geom_front_wing_chord_follo) {
    std::copy(&geom.R_f_arm[0], &geom.R_f_arm[9], &geom.R_wf[0]);
  } else {
    std::memset(&geom.R_wf[0], 0, 9U * sizeof(real_T));
    geom.R_wf[0] = 1.0;
    geom.R_wf[4] = 1.0;
    geom.R_wf[8] = 1.0;
  }
  if (P_geom_rear_wing.chord_follows_arm) {
    c = muDoubleScalarCos(dr);
    ar = muDoubleScalarSin(dr);
    geom.R_wr[0] = c;
    geom.R_wr[3] = 0.0;
    geom.R_wr[6] = ar;
    geom.R_wr[1] = 0.0;
    geom.R_wr[4] = 1.0;
    geom.R_wr[7] = 0.0;
    geom.R_wr[2] = -ar;
    geom.R_wr[5] = 0.0;
    geom.R_wr[8] = c;
  } else {
    std::memset(&geom.R_wr[0], 0, 9U * sizeof(real_T));
    geom.R_wr[0] = 1.0;
    geom.R_wr[4] = 1.0;
    geom.R_wr[8] = 1.0;
  }
  for (i = 0; i < 9; i++) {
    geom.R_prop[i] = iv[i];
  }
  d = P_geom_front_arm_L / 2.0;
  r = _mm_loadu_pd(&P_geom_front_hinge_b[0]);
  _mm_storeu_pd(&geom.front_hinge_b[0], r);
  r1 = _mm_loadu_pd(&P_geom_rear_hinge_b[0]);
  _mm_storeu_pd(&geom.rear_hinge_b[0], r1);
  r1 = _mm_loadu_pd(&dRf[0]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d));
  r2 = _mm_loadu_pd(&dRf[3]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r1 = _mm_add_pd(r1, r2);
  r2 = _mm_loadu_pd(&dRf[6]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r1 = _mm_add_pd(r1, r2);
  _mm_storeu_pd(&geom.rdot_fa[0], r1);
  r1 = _mm_loadu_pd(&geom.R_f_arm[0]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d));
  r2 = _mm_loadu_pd(&geom.R_f_arm[6]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r1 = _mm_add_pd(r1, r2);
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom.r_fa[0], r);
  d1 = P_geom_front_hinge_b[2];
  geom.front_hinge_b[2] = d1;
  geom.rear_hinge_b[2] = P_geom_rear_hinge_b[2];
  geom.rdot_fa[2] = (dRf[2] * d + dRf[5] * 0.0) + dRf[8] * 0.0;
  geom.r_fa[2] = d1 + (geom.R_f_arm[2] * d + geom.R_f_arm[8] * 0.0);
  front_local[0] = P_geom_front_arm_L + c_P_geom_front_wing_offset_tip_[0];
  d = front_local[0];
  d1 = c_P_geom_front_wing_offset_tip_[2];
  d2 = front_local[0];
  af = c_P_geom_front_wing_offset_tip_[2];
  for (i = 0; i < 3; i++) {
    b_c = geom.R_f_arm[i];
    i1 = static_cast<int32_T>(geom.R_f_arm[i + 3]);
    ar = geom.R_f_arm[i + 6];
    c = (P_geom_front_hinge_b[i] + (b_c * d + ar * d1)) +
        P_geom_front_wing_offset_tip_b[i];
    geom.r_fwl[i] =
        c +
        ((b_c * 0.0 + static_cast<real_T>(i1) * -P_geom_front_wing_half_span) +
         ar * 0.0);
    geom.r_fwr[i] =
        c +
        ((b_c * 0.0 + static_cast<real_T>(i1) * P_geom_front_wing_half_span) +
         ar * 0.0);
    geom.rdot_fwl[i] =
        (dRf[i] * d2 + dRf[i + 3] * (0.0 - P_geom_front_wing_half_span)) +
        dRf[i + 6] * af;
  }
  r = _mm_loadu_pd(&dRf[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&dRf[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(P_geom_front_wing_half_span));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&dRf[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom.rdot_fwr[0], r);
  r = _mm_loadu_pd(&geom.r_fwl[0]);
  r1 = _mm_loadu_pd(&geom.r_fwr[0]);
  r = _mm_add_pd(r, r1);
  r = _mm_mul_pd(_mm_set1_pd(0.5), r);
  _mm_storeu_pd(&geom.r_fw[0], r);
  geom.rdot_fwr[2] =
      (dRf[2] * d + dRf[5] * P_geom_front_wing_half_span) + dRf[8] * d1;
  geom.r_fw[2] = 0.5 * (geom.r_fwl[2] + geom.r_fwr[2]);
  for (i = 0; i < 9; i++) {
    geom.R_wfl[i] = geom.R_wf[i];
    geom.R_wfr[i] = geom.R_wf[i];
  }
  __m128d r3;
  __m128d r4;
  __m128d r5;
  d = P_geom_rear_arm_L / 2.0;
  r = _mm_loadu_pd(&dRr[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&dRr[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&dRr[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom.rdot_ra[0], r);
  r = _mm_loadu_pd(&geom.R_r_arm[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&geom.R_r_arm[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&geom.R_r_arm[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&P_geom_rear_hinge_b[0]);
  r = _mm_add_pd(r1, r);
  _mm_storeu_pd(&geom.r_ra[0], r);
  geom.rdot_ra[2] = (dRr[2] * d + dRr[5] * 0.0) + dRr[8] * 0.0;
  geom.r_ra[2] =
      P_geom_rear_hinge_b[2] +
      ((geom.R_r_arm[2] * d + geom.R_r_arm[5] * 0.0) + geom.R_r_arm[8] * 0.0);
  front_local[0] = P_geom_rear_arm_L + P_geom_rear_wing.offset_tip_local[0];
  d = front_local[0];
  d1 = P_geom_rear_wing.offset_tip_local[2];
  d2 = front_local[0];
  af = P_geom_rear_wing.offset_tip_local[2];
  r = _mm_loadu_pd(&geom.R_r_arm[0]);
  r1 = _mm_loadu_pd(&geom.R_r_arm[3]);
  r2 = _mm_loadu_pd(&geom.R_r_arm[6]);
  r3 = _mm_mul_pd(r, _mm_set1_pd(d));
  r4 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r3 = _mm_add_pd(r3, r4);
  r4 = _mm_mul_pd(r2, _mm_set1_pd(d1));
  r3 = _mm_add_pd(r3, r4);
  r4 = _mm_loadu_pd(&P_geom_rear_hinge_b[0]);
  r3 = _mm_add_pd(r4, r3);
  r4 = _mm_loadu_pd(&P_geom_rear_wing.offset_tip_b[0]);
  r3 = _mm_add_pd(r3, r4);
  r4 = _mm_mul_pd(r, _mm_set1_pd(0.0));
  r5 = _mm_mul_pd(r1, _mm_set1_pd(-P_geom_rear_wing.half_span));
  r4 = _mm_add_pd(r4, r5);
  r5 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r4 = _mm_add_pd(r4, r5);
  r4 = _mm_add_pd(r3, r4);
  _mm_storeu_pd(&geom.r_rwl[0], r4);
  r = _mm_mul_pd(r, _mm_set1_pd(0.0));
  r1 = _mm_mul_pd(r1, _mm_set1_pd(P_geom_rear_wing.half_span));
  r = _mm_add_pd(r, r1);
  r1 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r = _mm_add_pd(r3, r);
  _mm_storeu_pd(&geom.r_rwr[0], r);
  r = _mm_loadu_pd(&dRr[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d2));
  r1 = _mm_loadu_pd(&dRr[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0 - P_geom_rear_wing.half_span));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&dRr[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(af));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom.rdot_rwl[0], r);
  b_c = geom.R_r_arm[2];
  ar = geom.R_r_arm[5];
  c = geom.R_r_arm[8];
  c_tmp = (P_geom_rear_hinge_b[2] + ((b_c * d + ar * 0.0) + c * d1)) +
          P_geom_rear_wing.offset_tip_b[2];
  geom.r_rwl[2] =
      c_tmp + ((b_c * 0.0 + ar * -P_geom_rear_wing.half_span) + c * 0.0);
  geom.r_rwr[2] =
      c_tmp + ((b_c * 0.0 + ar * P_geom_rear_wing.half_span) + c * 0.0);
  geom.rdot_rwl[2] =
      (dRr[2] * d2 + dRr[5] * (0.0 - P_geom_rear_wing.half_span)) + dRr[8] * af;
  r = _mm_loadu_pd(&dRr[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&dRr[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(P_geom_rear_wing.half_span));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&dRr[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom.rdot_rwr[0], r);
  r = _mm_loadu_pd(&geom.r_rwl[0]);
  r1 = _mm_loadu_pd(&geom.r_rwr[0]);
  r = _mm_add_pd(r, r1);
  r = _mm_mul_pd(_mm_set1_pd(0.5), r);
  _mm_storeu_pd(&geom.r_rw[0], r);
  geom.rdot_rwr[2] =
      (dRr[2] * d + dRr[5] * P_geom_rear_wing.half_span) + dRr[8] * d1;
  geom.r_rw[2] = 0.5 * (geom.r_rwl[2] + geom.r_rwr[2]);
  for (i = 0; i < 9; i++) {
    geom.R_wrl[i] = geom.R_wr[i];
    geom.R_wrr[i] = geom.R_wr[i];
  }
  d = P_geom_rear_arm_L + c_P_geom_prop_offset_rear_tip_l[0];
  d1 = c_P_geom_prop_offset_rear_tip_l[2];
  r = _mm_loadu_pd(&dRr[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&dRr[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&dRr[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom.rdot_prop[0], r);
  r = _mm_loadu_pd(&geom.R_r_arm[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&geom.R_r_arm[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&geom.R_r_arm[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&P_geom_rear_hinge_b[0]);
  r = _mm_add_pd(r1, r);
  r1 = _mm_loadu_pd(&P_geom_prop_offset_rear_tip_b[0]);
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom.r_prop[0], r);
  r = _mm_loadu_pd(&P_rudder.position_b[0]);
  _mm_storeu_pd(&geom.r_rudder[0], r);
  _mm_storeu_pd(&geom.rdot_rudder[0], _mm_set1_pd(0.0));
  r = _mm_loadu_pd(&P_midwing_position_port_b[0]);
  _mm_storeu_pd(&geom.r_mid_port[0], r);
  r = _mm_loadu_pd(&P_midwing_position_starboard_b[0]);
  _mm_storeu_pd(&geom.r_mid_starboard[0], r);
  r = _mm_loadu_pd(&P_midwing_root_port_b[0]);
  _mm_storeu_pd(&geom.mid_port_root_b[0], r);
  r = _mm_loadu_pd(&P_midwing_root_starboard_b[0]);
  _mm_storeu_pd(&geom.mid_starboard_root_b[0], r);
  geom.rdot_prop[2] = (dRr[2] * d + dRr[5] * 0.0) + dRr[8] * d1;
  geom.r_prop[2] =
      (P_geom_rear_hinge_b[2] +
       ((geom.R_r_arm[2] * d + geom.R_r_arm[5] * 0.0) + geom.R_r_arm[8] * d1)) +
      P_geom_prop_offset_rear_tip_b[2];
  geom.r_rudder[2] = P_rudder.position_b[2];
  geom.rdot_rudder[2] = 0.0;
  geom.r_mid_port[2] = P_midwing_position_port_b[2];
  geom.r_mid_starboard[2] = P_midwing_position_starboard_b[2];
  geom.mid_port_root_b[2] = P_midwing_root_port_b[2];
  geom.mid_starboard_root_b[2] = P_midwing_root_starboard_b[2];
  _mm_storeu_pd(&geom.c_side_wing_rotation_requested_[0],
                _mm_add_pd(_mm_loadu_pd(&P_midwing_rotation.trim_deg[0]),
                           _mm_loadu_pd(&command_side_wing_rotation_deg[0])));
  _mm_storeu_pd(&geom.side_wing_rotation_deg[0], _mm_set1_pd(0.0));
  if (P_midwing_rotation.enable) {
    geom.side_wing_rotation_deg[0] = muDoubleScalarMin(
        muDoubleScalarMax(geom.c_side_wing_rotation_requested_[0],
                          P_midwing_rotation.min_deg[0]),
        P_midwing_rotation.max_deg[0]);
    geom.side_wing_rotation_deg[1] = muDoubleScalarMin(
        muDoubleScalarMax(geom.c_side_wing_rotation_requested_[1],
                          P_midwing_rotation.min_deg[1]),
        P_midwing_rotation.max_deg[1]);
  }
  geom.side_wing_rotation_limited[0] =
      (P_midwing_rotation.enable && (geom.side_wing_rotation_deg[0] !=
                                     geom.c_side_wing_rotation_requested_[0]));
  geom.side_wing_rotation_limited[1] =
      (P_midwing_rotation.enable && (geom.side_wing_rotation_deg[1] !=
                                     geom.c_side_wing_rotation_requested_[1]));
  //  原安装角仅在几何中叠加一次；绕现有参考点的局部展向轴转动，位置保持不变。
  c = muDoubleScalarCos(-P_midwing_mount_angle);
  ar = muDoubleScalarSin(-P_midwing_mount_angle);
  af = P_midwing_fixed_incidence_port +
       0.017453292519943295 * geom.side_wing_rotation_deg[0];
  b_c = muDoubleScalarCos(af);
  af = muDoubleScalarSin(af);
  s[1] = 0.0;
  s[4] = c;
  s[7] = -ar;
  s[2] = 0.0;
  s[5] = ar;
  s[8] = c;
  dRf[0] = b_c;
  dRf[3] = 0.0;
  dRf[6] = af;
  s[0] = 1.0;
  dRf[1] = 0.0;
  s[3] = 0.0;
  dRf[4] = 1.0;
  s[6] = 0.0;
  dRf[7] = 0.0;
  dRf[2] = -af;
  dRf[5] = 0.0;
  dRf[8] = b_c;
  for (i = 0; i < 3; i++) {
    i1 = static_cast<int32_T>(s[i]);
    d = s[i + 3];
    d1 = s[i + 6];
    for (i2 = 0; i2 < 3; i2++) {
      geom.R_mid_port[i + 3 * i2] =
          (static_cast<real_T>(i1) * dRf[3 * i2] + d * dRf[3 * i2 + 1]) +
          d1 * dRf[3 * i2 + 2];
    }
  }
  c = muDoubleScalarCos(P_midwing_mount_angle);
  ar = muDoubleScalarSin(P_midwing_mount_angle);
  af = c_P_midwing_fixed_incidence_sta +
       0.017453292519943295 * geom.side_wing_rotation_deg[1];
  b_c = muDoubleScalarCos(af);
  af = muDoubleScalarSin(af);
  s[1] = 0.0;
  s[4] = c;
  s[7] = -ar;
  s[2] = 0.0;
  s[5] = ar;
  s[8] = c;
  dRf[0] = b_c;
  dRf[3] = 0.0;
  dRf[6] = af;
  s[0] = 1.0;
  dRf[1] = 0.0;
  s[3] = 0.0;
  dRf[4] = 1.0;
  s[6] = 0.0;
  dRf[7] = 0.0;
  dRf[2] = -af;
  dRf[5] = 0.0;
  dRf[8] = b_c;
  front_local[0] = P_geom_front_arm_L;
  front_local[1] = 0.0;
  front_local[2] = 0.0;
  //  上下双尾推随原后机构同步平移，暂按平行纵向安装；上尾推保持在下尾推上方。
  for (int32_T b_i{0}; b_i < 3; b_i++) {
    d = P_geom_front_secondary_hinge_b[b_i];
    geom.front_secondary_hinge_b[b_i] = d;
    d1 = P_geom_rear_secondary_hinge_b[b_i];
    geom.rear_secondary_hinge_b[b_i] = d1;
    i = static_cast<int32_T>(s[b_i]);
    d2 = s[b_i + 3];
    af = s[b_i + 6];
    b_c = 0.0;
    for (i1 = 0; i1 < 3; i1++) {
      i2 = b_i + 3 * i1;
      geom.R_mid_starboard[i2] =
          (static_cast<real_T>(i) * dRf[3 * i1] + d2 * dRf[3 * i1 + 1]) +
          af * dRf[3 * i1 + 2];
      b_c += geom.R_f_arm[i2] * front_local[i1];
    }
    geom.front_rod_tip_b[b_i] = P_geom_front_hinge_b[b_i] + b_c;
    d2 = (geom.R_r_arm[b_i] * P_geom_rear_arm_L + geom.R_r_arm[b_i + 3] * 0.0) +
         geom.R_r_arm[b_i + 6] * 0.0;
    geom.rear_rod_tip_b[b_i] = P_geom_rear_hinge_b[b_i] + d2;
    geom.front_secondary_tip_b[b_i] = d + b_c;
    geom.rear_secondary_tip_b[b_i] = d1 + d2;
    d = geom.r_prop[b_i];
    geom.fixed_prop_mount_b[b_i] = d;
    geom.r_fixed_prop[b_i] = d + c_P_fixed_prop_offset_from_fold[b_i];
  }
  for (i = 0; i < 9; i++) {
    geom.R_fixed_prop[i] = iv[i];
  }
  geom.rdot_fixed_prop[0] = geom.rdot_prop[0];
  geom.rdot_fixed_prop[1] = geom.rdot_prop[1];
  geom.rdot_fixed_prop[2] = geom.rdot_prop[2];
  r = _mm_set1_pd(0.017453292519943295);
  _mm_storeu_pd(
      &b_dv[0],
      _mm_mul_pd(r, _mm_loadu_pd(&c_P_geom_main_wing_installation[0])));
  _mm_storeu_pd(
      &b_dv[2],
      _mm_mul_pd(r, _mm_loadu_pd(&c_P_geom_main_wing_installation[2])));
  orient_main_wings(geom, b_dv);
}

// End of code generation (auv_geometry_compiled.cpp)
