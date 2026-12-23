//
// auv_geometry_compiled.cpp
//
// Code generation for function 'auv_geometry_compiled'
//

// Include files
#include "auv_geometry_compiled.h"
#include "auv_geometry_compiled_types.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void auv_geometry_compiled(const struct0_T *command, const struct1_T *P,
                           struct14_T *geom)
{
  static const int8_T b[9]{-1, 0, 0, 0, 1, 0, 0, 0, -1};
  static const int8_T iv[9]{1, 0, 0, 0, 1, 0, 0, 0, 1};
  __m128d r;
  __m128d r1;
  __m128d r2;
  real_T b_c[9];
  real_T dRf[9];
  real_T dRr[9];
  real_T a[4];
  real_T front_local[3];
  real_T af;
  real_T ar;
  real_T c;
  real_T c_c;
  real_T c_tmp;
  real_T d;
  real_T d1;
  real_T d2;
  real_T dr;
  int32_T i;
  int32_T i1;
  int32_T i2;
  dr = 0.017453292519943295 * command->fold_rear_deg;
  af = 0.017453292519943295 * command->fold_front_deg +
       P->geom.front.arm.zero_angle;
  ar = dr + P->geom.rear.arm.zero_angle;
  c_tmp = muDoubleScalarCos(-af);
  af = muDoubleScalarSin(-af);
  geom->R_f_arm[0] = c_tmp;
  geom->R_f_arm[3] = 0.0;
  geom->R_f_arm[6] = af;
  geom->R_f_arm[2] = -af;
  geom->R_f_arm[5] = 0.0;
  geom->R_f_arm[8] = c_tmp;
  c = muDoubleScalarCos(ar);
  ar = muDoubleScalarSin(ar);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = ar;
  geom->R_f_arm[1] = 0.0;
  b_c[1] = 0.0;
  geom->R_f_arm[4] = 1.0;
  b_c[4] = 1.0;
  geom->R_f_arm[7] = 0.0;
  b_c[7] = 0.0;
  b_c[2] = -ar;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (i = 0; i < 3; i++) {
    d = b_c[i];
    i1 = static_cast<int32_T>(b_c[i + 3]);
    d1 = b_c[i + 6];
    for (i2 = 0; i2 < 3; i2++) {
      geom->R_r_arm[i + 3 * i2] = (d * static_cast<real_T>(b[3 * i2]) +
                                   static_cast<real_T>(i1 * b[3 * i2 + 1])) +
                                  d1 * static_cast<real_T>(b[3 * i2 + 2]);
    }
  }
  af = -af * -P->transition.fold_rate_f;
  dRf[0] = af;
  c_c = 0.0 * -P->transition.fold_rate_f;
  dRf[3] = c_c;
  dRf[6] = c_tmp * -P->transition.fold_rate_f;
  dRf[2] = -c_tmp * -P->transition.fold_rate_f;
  dRf[5] = c_c;
  dRf[8] = af;
  c_tmp = -ar * P->transition.fold_rate_r;
  b_c[0] = c_tmp;
  af = 0.0 * P->transition.fold_rate_r;
  b_c[3] = af;
  b_c[6] = c * P->transition.fold_rate_r;
  dRf[1] = c_c;
  b_c[1] = af;
  dRf[4] = c_c;
  b_c[4] = af;
  dRf[7] = c_c;
  b_c[7] = af;
  b_c[2] = -c * P->transition.fold_rate_r;
  b_c[5] = af;
  b_c[8] = c_tmp;
  for (i = 0; i < 3; i++) {
    d = b_c[i];
    d1 = b_c[i + 3];
    d2 = b_c[i + 6];
    for (i1 = 0; i1 < 3; i1++) {
      dRr[i + 3 * i1] = (d * static_cast<real_T>(b[3 * i1]) +
                         d1 * static_cast<real_T>(b[3 * i1 + 1])) +
                        d2 * static_cast<real_T>(b[3 * i1 + 2]);
    }
  }
  if (P->geom.front.wing.chord_follows_arm) {
    std::copy(&geom->R_f_arm[0], &geom->R_f_arm[9], &geom->R_wf[0]);
  } else {
    std::memset(&geom->R_wf[0], 0, 9U * sizeof(real_T));
    geom->R_wf[0] = 1.0;
    geom->R_wf[4] = 1.0;
    geom->R_wf[8] = 1.0;
  }
  if (P->geom.rear.wing.chord_follows_arm) {
    c = muDoubleScalarCos(dr);
    ar = muDoubleScalarSin(dr);
    geom->R_wr[0] = c;
    geom->R_wr[3] = 0.0;
    geom->R_wr[6] = ar;
    geom->R_wr[1] = 0.0;
    geom->R_wr[4] = 1.0;
    geom->R_wr[7] = 0.0;
    geom->R_wr[2] = -ar;
    geom->R_wr[5] = 0.0;
    geom->R_wr[8] = c;
  } else {
    std::memset(&geom->R_wr[0], 0, 9U * sizeof(real_T));
    geom->R_wr[0] = 1.0;
    geom->R_wr[4] = 1.0;
    geom->R_wr[8] = 1.0;
  }
  for (i = 0; i < 9; i++) {
    geom->R_prop[i] = iv[i];
  }
  d = P->geom.front.arm.L / 2.0;
  r = _mm_loadu_pd(&P->geom.front.hinge_b[0]);
  _mm_storeu_pd(&geom->front_hinge_b[0], r);
  r1 = _mm_loadu_pd(&P->geom.rear.hinge_b[0]);
  _mm_storeu_pd(&geom->rear_hinge_b[0], r1);
  r1 = _mm_loadu_pd(&dRf[0]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d));
  r2 = _mm_loadu_pd(&dRf[3]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r1 = _mm_add_pd(r1, r2);
  r2 = _mm_loadu_pd(&dRf[6]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r1 = _mm_add_pd(r1, r2);
  _mm_storeu_pd(&geom->rdot_fa[0], r1);
  r1 = _mm_loadu_pd(&geom->R_f_arm[0]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d));
  r2 = _mm_loadu_pd(&geom->R_f_arm[6]);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r1 = _mm_add_pd(r1, r2);
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom->r_fa[0], r);
  d1 = P->geom.front.hinge_b[2];
  geom->front_hinge_b[2] = d1;
  geom->rear_hinge_b[2] = P->geom.rear.hinge_b[2];
  geom->rdot_fa[2] = (dRf[2] * d + dRf[5] * 0.0) + dRf[8] * 0.0;
  geom->r_fa[2] = d1 + (geom->R_f_arm[2] * d + geom->R_f_arm[8] * 0.0);
  front_local[0] = P->geom.front.arm.L + P->geom.front.wing.offset_tip_local[0];
  af = P->geom.front.wing.half_span;
  d = front_local[0];
  d1 = P->geom.front.wing.offset_tip_local[2];
  d2 = front_local[0];
  c_c = P->geom.front.wing.offset_tip_local[2];
  for (i = 0; i < 3; i++) {
    ar = geom->R_f_arm[i];
    i1 = static_cast<int32_T>(geom->R_f_arm[i + 3]);
    c = geom->R_f_arm[i + 6];
    c_tmp = (P->geom.front.hinge_b[i] + (ar * d + c * d1)) +
            P->geom.front.wing.offset_tip_b[i];
    geom->r_fwl[i] =
        c_tmp + ((ar * 0.0 + static_cast<real_T>(i1) * -af) + c * 0.0);
    geom->r_fwr[i] =
        c_tmp + ((ar * 0.0 + static_cast<real_T>(i1) * af) + c * 0.0);
    geom->rdot_fwl[i] =
        (dRf[i] * d2 + dRf[i + 3] * (0.0 - af)) + dRf[i + 6] * c_c;
  }
  __m128d r3;
  __m128d r4;
  __m128d r5;
  d2 = P->geom.rear.arm.L / 2.0;
  r = _mm_loadu_pd(&geom->r_fwl[0]);
  r1 = _mm_loadu_pd(&geom->r_fwr[0]);
  r = _mm_add_pd(r, r1);
  r = _mm_mul_pd(_mm_set1_pd(0.5), r);
  _mm_storeu_pd(&geom->r_fw[0], r);
  r = _mm_loadu_pd(&dRf[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&dRf[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(af));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&dRf[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom->rdot_fwr[0], r);
  r = _mm_loadu_pd(&dRr[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d2));
  r1 = _mm_loadu_pd(&dRr[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&dRr[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom->rdot_ra[0], r);
  r = _mm_loadu_pd(&geom->R_r_arm[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d2));
  r1 = _mm_loadu_pd(&geom->R_r_arm[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&geom->R_r_arm[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&P->geom.rear.hinge_b[0]);
  r = _mm_add_pd(r1, r);
  _mm_storeu_pd(&geom->r_ra[0], r);
  geom->r_fw[2] = 0.5 * (geom->r_fwl[2] + geom->r_fwr[2]);
  geom->rdot_fwr[2] = (dRf[2] * d + dRf[5] * af) + dRf[8] * d1;
  geom->rdot_ra[2] = (dRr[2] * d2 + dRr[5] * 0.0) + dRr[8] * 0.0;
  geom->r_ra[2] = P->geom.rear.hinge_b[2] +
                  ((geom->R_r_arm[2] * d2 + geom->R_r_arm[5] * 0.0) +
                   geom->R_r_arm[8] * 0.0);
  front_local[0] = P->geom.rear.arm.L + P->geom.rear.wing.offset_tip_local[0];
  af = P->geom.rear.wing.half_span;
  d = front_local[0];
  d1 = P->geom.rear.wing.offset_tip_local[2];
  d2 = front_local[0];
  c_c = P->geom.rear.wing.offset_tip_local[2];
  r = _mm_loadu_pd(&geom->R_r_arm[0]);
  r1 = _mm_loadu_pd(&geom->R_r_arm[3]);
  r2 = _mm_loadu_pd(&geom->R_r_arm[6]);
  r3 = _mm_mul_pd(r, _mm_set1_pd(d));
  r4 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r3 = _mm_add_pd(r3, r4);
  r4 = _mm_mul_pd(r2, _mm_set1_pd(d1));
  r3 = _mm_add_pd(r3, r4);
  r4 = _mm_loadu_pd(&P->geom.rear.hinge_b[0]);
  r3 = _mm_add_pd(r4, r3);
  r4 = _mm_loadu_pd(&P->geom.rear.wing.offset_tip_b[0]);
  r3 = _mm_add_pd(r3, r4);
  r4 = _mm_mul_pd(r, _mm_set1_pd(0.0));
  r5 = _mm_mul_pd(r1, _mm_set1_pd(-af));
  r4 = _mm_add_pd(r4, r5);
  r5 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r4 = _mm_add_pd(r4, r5);
  r4 = _mm_add_pd(r3, r4);
  _mm_storeu_pd(&geom->r_rwl[0], r4);
  r = _mm_mul_pd(r, _mm_set1_pd(0.0));
  r1 = _mm_mul_pd(r1, _mm_set1_pd(af));
  r = _mm_add_pd(r, r1);
  r1 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r = _mm_add_pd(r3, r);
  _mm_storeu_pd(&geom->r_rwr[0], r);
  r = _mm_loadu_pd(&dRr[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d2));
  r1 = _mm_loadu_pd(&dRr[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0 - af));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&dRr[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(c_c));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom->rdot_rwl[0], r);
  ar = geom->R_r_arm[2];
  c = geom->R_r_arm[5];
  c_tmp = geom->R_r_arm[8];
  dr = (P->geom.rear.hinge_b[2] + ((ar * d + c * 0.0) + c_tmp * d1)) +
       P->geom.rear.wing.offset_tip_b[2];
  geom->r_rwl[2] = dr + ((ar * 0.0 + c * -af) + c_tmp * 0.0);
  geom->r_rwr[2] = dr + ((ar * 0.0 + c * af) + c_tmp * 0.0);
  geom->rdot_rwl[2] = (dRr[2] * d2 + dRr[5] * (0.0 - af)) + dRr[8] * c_c;
  d2 = P->geom.rear.arm.L + P->geom.prop.offset_rear_tip_local[0];
  c_c = P->geom.prop.offset_rear_tip_local[2];
  r = _mm_loadu_pd(&geom->r_rwl[0]);
  r1 = _mm_loadu_pd(&geom->r_rwr[0]);
  r = _mm_add_pd(r, r1);
  r = _mm_mul_pd(_mm_set1_pd(0.5), r);
  _mm_storeu_pd(&geom->r_rw[0], r);
  r = _mm_loadu_pd(&dRr[0]);
  r1 = _mm_mul_pd(r, _mm_set1_pd(d));
  r = _mm_mul_pd(r, _mm_set1_pd(d2));
  r2 = _mm_loadu_pd(&dRr[3]);
  r3 = _mm_mul_pd(r2, _mm_set1_pd(af));
  r1 = _mm_add_pd(r1, r3);
  r2 = _mm_mul_pd(r2, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r2);
  r2 = _mm_loadu_pd(&dRr[6]);
  r3 = _mm_mul_pd(r2, _mm_set1_pd(d1));
  r1 = _mm_add_pd(r1, r3);
  _mm_storeu_pd(&geom->rdot_rwr[0], r1);
  r1 = _mm_mul_pd(r2, _mm_set1_pd(c_c));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom->rdot_prop[0], r);
  r = _mm_loadu_pd(&geom->R_r_arm[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d2));
  r1 = _mm_loadu_pd(&geom->R_r_arm[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(0.0));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&geom->R_r_arm[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(c_c));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&P->geom.rear.hinge_b[0]);
  r = _mm_add_pd(r1, r);
  r1 = _mm_loadu_pd(&P->geom.prop.offset_rear_tip_b[0]);
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&geom->r_prop[0], r);
  r = _mm_loadu_pd(&P->rudder.position_b[0]);
  _mm_storeu_pd(&geom->r_rudder[0], r);
  _mm_storeu_pd(&geom->rdot_rudder[0], _mm_set1_pd(0.0));
  r = _mm_loadu_pd(&P->midwing.position_port_b[0]);
  _mm_storeu_pd(&geom->r_mid_port[0], r);
  r = _mm_loadu_pd(&P->midwing.position_starboard_b[0]);
  _mm_storeu_pd(&geom->r_mid_starboard[0], r);
  r = _mm_loadu_pd(&P->midwing.root_port_b[0]);
  _mm_storeu_pd(&geom->mid_port_root_b[0], r);
  r = _mm_loadu_pd(&P->midwing.root_starboard_b[0]);
  _mm_storeu_pd(&geom->mid_starboard_root_b[0], r);
  geom->r_rw[2] = 0.5 * (geom->r_rwl[2] + geom->r_rwr[2]);
  ar = dRr[2];
  c = ar * d;
  c_tmp = ar * d2;
  ar = dRr[5];
  c += ar * af;
  c_tmp += ar * 0.0;
  ar = dRr[8];
  c += ar * d1;
  geom->rdot_rwr[2] = c;
  c_tmp += ar * c_c;
  geom->rdot_prop[2] = c_tmp;
  geom->r_prop[2] = (P->geom.rear.hinge_b[2] +
                     ((geom->R_r_arm[2] * d2 + geom->R_r_arm[5] * 0.0) +
                      geom->R_r_arm[8] * c_c)) +
                    P->geom.prop.offset_rear_tip_b[2];
  geom->r_rudder[2] = P->rudder.position_b[2];
  geom->rdot_rudder[2] = 0.0;
  geom->r_mid_port[2] = P->midwing.position_port_b[2];
  geom->r_mid_starboard[2] = P->midwing.position_starboard_b[2];
  geom->mid_port_root_b[2] = P->midwing.root_port_b[2];
  geom->mid_starboard_root_b[2] = P->midwing.root_starboard_b[2];
  _mm_storeu_pd(&geom->c_side_wing_rotation_requested_[0],
                _mm_add_pd(_mm_loadu_pd(&P->midwing.rotation.trim_deg[0]),
                           _mm_loadu_pd(&command->side_wing_rotation_deg[0])));
  _mm_storeu_pd(&geom->side_wing_rotation_deg[0], _mm_set1_pd(0.0));
  if (P->midwing.rotation.enable) {
    geom->side_wing_rotation_deg[0] = muDoubleScalarMin(
        muDoubleScalarMax(geom->c_side_wing_rotation_requested_[0],
                          P->midwing.rotation.min_deg[0]),
        P->midwing.rotation.max_deg[0]);
    geom->side_wing_rotation_deg[1] = muDoubleScalarMin(
        muDoubleScalarMax(geom->c_side_wing_rotation_requested_[1],
                          P->midwing.rotation.min_deg[1]),
        P->midwing.rotation.max_deg[1]);
  }
  geom->side_wing_rotation_limited[0] =
      (P->midwing.rotation.enable &&
       (geom->side_wing_rotation_deg[0] !=
        geom->c_side_wing_rotation_requested_[0]));
  geom->side_wing_rotation_limited[1] =
      (P->midwing.rotation.enable &&
       (geom->side_wing_rotation_deg[1] !=
        geom->c_side_wing_rotation_requested_[1]));
  //  原安装角仅在几何中叠加一次；绕现有参考点的局部展向轴转动，位置保持不变。
  c = muDoubleScalarCos(-P->midwing.mount_angle);
  ar = muDoubleScalarSin(-P->midwing.mount_angle);
  af = P->midwing.fixed_incidence_port +
       0.017453292519943295 * geom->side_wing_rotation_deg[0];
  c_c = muDoubleScalarCos(af);
  af = muDoubleScalarSin(af);
  dRf[1] = 0.0;
  dRf[4] = c;
  dRf[7] = -ar;
  dRf[2] = 0.0;
  dRf[5] = ar;
  dRf[8] = c;
  b_c[0] = c_c;
  b_c[3] = 0.0;
  b_c[6] = af;
  dRf[0] = 1.0;
  b_c[1] = 0.0;
  dRf[3] = 0.0;
  b_c[4] = 1.0;
  dRf[6] = 0.0;
  b_c[7] = 0.0;
  b_c[2] = -af;
  b_c[5] = 0.0;
  b_c[8] = c_c;
  for (i = 0; i < 3; i++) {
    i1 = static_cast<int32_T>(dRf[i]);
    d = dRf[i + 3];
    d1 = dRf[i + 6];
    for (i2 = 0; i2 < 3; i2++) {
      geom->R_mid_port[i + 3 * i2] =
          (static_cast<real_T>(i1) * b_c[3 * i2] + d * b_c[3 * i2 + 1]) +
          d1 * b_c[3 * i2 + 2];
    }
  }
  c = muDoubleScalarCos(P->midwing.mount_angle);
  ar = muDoubleScalarSin(P->midwing.mount_angle);
  af = P->midwing.fixed_incidence_starboard +
       0.017453292519943295 * geom->side_wing_rotation_deg[1];
  c_c = muDoubleScalarCos(af);
  af = muDoubleScalarSin(af);
  dRf[1] = 0.0;
  dRf[4] = c;
  dRf[7] = -ar;
  dRf[2] = 0.0;
  dRf[5] = ar;
  dRf[8] = c;
  b_c[0] = c_c;
  b_c[3] = 0.0;
  b_c[6] = af;
  dRf[0] = 1.0;
  b_c[1] = 0.0;
  dRf[3] = 0.0;
  b_c[4] = 1.0;
  dRf[6] = 0.0;
  b_c[7] = 0.0;
  b_c[2] = -af;
  b_c[5] = 0.0;
  b_c[8] = c_c;
  front_local[0] = P->geom.front.arm.L;
  front_local[1] = 0.0;
  front_local[2] = 0.0;
  //  上下双尾推随原后机构同步平移，暂按平行纵向安装；上尾推保持在下尾推上方。
  for (int32_T b_i{0}; b_i < 3; b_i++) {
    d = P->geom.front.secondary_hinge_b[b_i];
    geom->front_secondary_hinge_b[b_i] = d;
    d1 = P->geom.rear.secondary_hinge_b[b_i];
    geom->rear_secondary_hinge_b[b_i] = d1;
    i = static_cast<int32_T>(dRf[b_i]);
    d2 = dRf[b_i + 3];
    c_c = dRf[b_i + 6];
    ar = 0.0;
    for (i1 = 0; i1 < 3; i1++) {
      i2 = b_i + 3 * i1;
      geom->R_mid_starboard[i2] =
          (static_cast<real_T>(i) * b_c[3 * i1] + d2 * b_c[3 * i1 + 1]) +
          c_c * b_c[3 * i1 + 2];
      ar += geom->R_f_arm[i2] * front_local[i1];
    }
    geom->front_rod_tip_b[b_i] = P->geom.front.hinge_b[b_i] + ar;
    d2 = (geom->R_r_arm[b_i] * P->geom.rear.arm.L +
          geom->R_r_arm[b_i + 3] * 0.0) +
         geom->R_r_arm[b_i + 6] * 0.0;
    geom->rear_rod_tip_b[b_i] = P->geom.rear.hinge_b[b_i] + d2;
    geom->front_secondary_tip_b[b_i] = d + ar;
    geom->rear_secondary_tip_b[b_i] = d1 + d2;
    d = geom->r_prop[b_i];
    geom->fixed_prop_mount_b[b_i] = d;
    geom->r_fixed_prop[b_i] = d + P->fixed_prop.offset_from_folding_b[b_i];
  }
  for (i = 0; i < 9; i++) {
    geom->R_fixed_prop[i] = iv[i];
  }
  geom->rdot_fixed_prop[0] = geom->rdot_prop[0];
  geom->rdot_fixed_prop[1] = geom->rdot_prop[1];
  geom->rdot_fixed_prop[2] = geom->rdot_prop[2];
  r = _mm_set1_pd(0.017453292519943295);
  _mm_storeu_pd(
      &a[0],
      _mm_mul_pd(r, _mm_loadu_pd(&P->geom.main_wing_installation_deg[0])));
  _mm_storeu_pd(
      &a[2],
      _mm_mul_pd(r, _mm_loadu_pd(&P->geom.main_wing_installation_deg[2])));
  c = muDoubleScalarCos(a[0]);
  ar = muDoubleScalarSin(a[0]);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = ar;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -ar;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (i = 0; i < 3; i++) {
    for (i1 = 0; i1 < 3; i1++) {
      geom->R_wfl[i + 3 * i1] =
          (geom->R_wf[i] * b_c[3 * i1] + geom->R_wf[i + 3] * b_c[3 * i1 + 1]) +
          geom->R_wf[i + 6] * b_c[3 * i1 + 2];
    }
  }
  c = muDoubleScalarCos(a[1]);
  ar = muDoubleScalarSin(a[1]);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = ar;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -ar;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (i = 0; i < 3; i++) {
    for (i1 = 0; i1 < 3; i1++) {
      geom->R_wfr[i + 3 * i1] =
          (geom->R_wf[i] * b_c[3 * i1] + geom->R_wf[i + 3] * b_c[3 * i1 + 1]) +
          geom->R_wf[i + 6] * b_c[3 * i1 + 2];
    }
  }
  c = muDoubleScalarCos(a[2]);
  ar = muDoubleScalarSin(a[2]);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = ar;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -ar;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (i = 0; i < 3; i++) {
    for (i1 = 0; i1 < 3; i1++) {
      geom->R_wrl[i + 3 * i1] =
          (geom->R_wr[i] * b_c[3 * i1] + geom->R_wr[i + 3] * b_c[3 * i1 + 1]) +
          geom->R_wr[i + 6] * b_c[3 * i1 + 2];
    }
  }
  c = muDoubleScalarCos(a[3]);
  ar = muDoubleScalarSin(a[3]);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = ar;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -ar;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (i = 0; i < 3; i++) {
    for (i1 = 0; i1 < 3; i1++) {
      geom->R_wrr[i + 3 * i1] =
          (geom->R_wr[i] * b_c[3 * i1] + geom->R_wr[i + 3] * b_c[3 * i1 + 1]) +
          geom->R_wr[i + 6] * b_c[3 * i1 + 2];
    }
  }
  af = coder::sumColumnB(&a[0]) / 2.0;
  c = muDoubleScalarCos(af);
  ar = muDoubleScalarSin(af);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = ar;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -ar;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (i = 0; i < 3; i++) {
    d = geom->R_wf[i];
    d1 = geom->R_wf[i + 3];
    d2 = geom->R_wf[i + 6];
    for (i1 = 0; i1 < 3; i1++) {
      dRf[i + 3 * i1] =
          (d * b_c[3 * i1] + d1 * b_c[3 * i1 + 1]) + d2 * b_c[3 * i1 + 2];
    }
  }
  std::copy(&dRf[0], &dRf[9], &geom->R_wf[0]);
  af = coder::sumColumnB(&a[2]) / 2.0;
  c = muDoubleScalarCos(af);
  ar = muDoubleScalarSin(af);
  b_c[0] = c;
  b_c[3] = 0.0;
  b_c[6] = ar;
  b_c[1] = 0.0;
  b_c[4] = 1.0;
  b_c[7] = 0.0;
  b_c[2] = -ar;
  b_c[5] = 0.0;
  b_c[8] = c;
  for (i = 0; i < 3; i++) {
    d = geom->R_wr[i];
    d1 = geom->R_wr[i + 3];
    d2 = geom->R_wr[i + 6];
    for (i1 = 0; i1 < 3; i1++) {
      dRf[i + 3 * i1] =
          (d * b_c[3 * i1] + d1 * b_c[3 * i1 + 1]) + d2 * b_c[3 * i1 + 2];
    }
  }
  std::copy(&dRf[0], &dRf[9], &geom->R_wr[0]);
}

// End of code generation (auv_geometry_compiled.cpp)
