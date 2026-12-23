//
// auv_rhs_numeric_compiled.cpp
//
// Code generation for function 'auv_rhs_numeric_compiled'
//

// Include files
#include "auv_rhs_numeric_compiled.h"
#include "auv_geometry_compiled.h"
#include "auv_main_force_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "auv_rhs_unpack_parameters.h"
#include "auv_struts_compiled.h"
#include "chol.h"
#include "mldivide.h"
#include "norm.h"
#include "rhs_6dof_matrices.h"
#include "rhs_flood_mass_properties.h"
#include "rhs_flood_system.h"
#include "rhs_force_propellers.h"
#include "rhs_force_rudders.h"
#include "rhs_force_side_wings.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include "omp.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void auv_rhs_numeric_compiled(const real_T state[14], const real_T values[27],
                              const real_T parameters[1728], real_T b_time,
                              const real_T geometric[7], real_T f_data[],
                              int32_T f_size[1], real_T tau[6], real_T M[36])
{
  static const int8_T b_iv[18]{0, 0, 0, 0, 0, 0, 0, 0, 0,
                               1, 0, 0, 0, 1, 0, 0, 0, 1};
  __m128d r;
  __m128d r1;
  __m128d r2;
  coder::array<real_T, 2U> a__1;
  coder::array<real_T, 1U> a__2;
  cc_struct_T P_transition;
  cell_wrap_14 r4;
  cell_wrap_14 r5;
  hc_struct_T w;
  jc_struct_T b_expl_temp;
  tc_struct_T P;
  uc_struct_T c_expl_temp;
  xb_struct_T expl_temp;
  real_T Dloc[36];
  real_T Pk[36];
  real_T c_Pk[36];
  real_T c_P[33];
  real_T masses[11];
  real_T R[9];
  real_T a_R[9];
  real_T b_a[9];
  real_T b_Pk[6];
  real_T b_tau[6];
  real_T d_expl_temp[6];
  real_T positions[6];
  real_T F[3];
  real_T Fw[3];
  real_T b_F[3];
  real_T b_P[3];
  real_T d_P[3];
  real_T q[2];
  real_T R_tmp;
  real_T R_tmp_tmp;
  real_T a;
  real_T b_R_tmp;
  real_T b_R_tmp_tmp;
  real_T c_R_tmp;
  real_T c_R_tmp_tmp;
  real_T d;
  real_T d1;
  real_T d_R_tmp;
  real_T d_R_tmp_tmp;
  real_T e_R_tmp;
  real_T f_R_tmp;
  real_T force;
  real_T g_R_tmp;
  real_T h_R_tmp;
  real_T half;
  real_T m;
  int32_T k;
  int32_T n;
  int8_T i1;
  int8_T i2;
  int8_T i3;
  boolean_T P_surface_foil_strip_enable;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  auv_rhs_unpack_parameters(parameters, P);
  expl_temp.foil_incidence_deg[0] = values[4];
  expl_temp.main_flap_deg[0] = values[13];
  expl_temp.foil_incidence_deg[1] = values[5];
  expl_temp.main_flap_deg[1] = values[14];
  expl_temp.foil_incidence_deg[2] = values[6];
  expl_temp.main_flap_deg[2] = values[15];
  expl_temp.foil_incidence_deg[3] = values[7];
  expl_temp.main_flap_deg[3] = values[16];
  P.transition.fold_rate_f = values[23];
  P.transition.fold_rate_r = values[24];
  P.transition.fold_accel_f = values[25];
  P.transition.fold_accel_r = values[26];
  P_transition = P.transition;
  m = muDoubleScalarCos(state[5]);
  R_tmp_tmp = muDoubleScalarSin(state[4]);
  b_R_tmp_tmp = muDoubleScalarCos(state[3]);
  half = muDoubleScalarSin(state[5]);
  c_R_tmp_tmp = muDoubleScalarSin(state[3]);
  d_R_tmp_tmp = muDoubleScalarCos(state[4]);
  R_tmp = m * d_R_tmp_tmp;
  R[0] = R_tmp;
  b_R_tmp = m * R_tmp_tmp;
  c_R_tmp = b_R_tmp * c_R_tmp_tmp - half * b_R_tmp_tmp;
  R[3] = c_R_tmp;
  b_R_tmp = b_R_tmp * b_R_tmp_tmp + half * c_R_tmp_tmp;
  R[6] = b_R_tmp;
  d_R_tmp = half * d_R_tmp_tmp;
  R[1] = d_R_tmp;
  e_R_tmp = half * R_tmp_tmp;
  f_R_tmp = e_R_tmp * c_R_tmp_tmp + m * b_R_tmp_tmp;
  R[4] = f_R_tmp;
  e_R_tmp = e_R_tmp * b_R_tmp_tmp - m * c_R_tmp_tmp;
  R[7] = e_R_tmp;
  R[2] = -R_tmp_tmp;
  g_R_tmp = d_R_tmp_tmp * c_R_tmp_tmp;
  R[5] = g_R_tmp;
  h_R_tmp = d_R_tmp_tmp * b_R_tmp_tmp;
  R[8] = h_R_tmp;
  q[0] = 0.017453292519943295 * values[0];
  q[1] = 0.017453292519943295 * values[1];
  P.evaluation.context.fold_rates[0] = values[23];
  P.evaluation.context.fold_rates[1] = values[24];
  for (k = 0; k < 2; k++) {
    expl_temp.side_wing_rotation_deg[k] = values[k + 17];
    d = muDoubleScalarMin(muDoubleScalarMax(P.evaluation.context.fold_rates[k],
                                            -P.transition.fold_rate_limit),
                          P.transition.fold_rate_limit);
    P.evaluation.context.fold_rates[k] = d;
    a = q[k];
    if (((a <= P.fold.delta_min) && (d < 0.0)) ||
        ((a >= P.fold.delta_max) && (d > 0.0))) {
      P.evaluation.context.fold_rates[k] = 0.0;
    }
  }
  P_transition.fold_rate_f = P.evaluation.context.fold_rates[0];
  P_transition.fold_rate_r = P.evaluation.context.fold_rates[1];
  for (k = 0; k < 6; k++) {
    P.evaluation.context.nu_r[k] = state[k + 6];
  }
  for (int32_T i{0}; i < 3; i++) {
    P.evaluation.context.nu_r[i] =
        state[i + 6] -
        ((R[3 * i] * P.env.current_n[0] + R[3 * i + 1] * P.env.current_n[1]) +
         R[3 * i + 2] * P.env.current_n[2]);
  }
  std::copy(&R[0], &R[9], &a_R[0]);
  auv_geometry_compiled(
      values[0], values[1], expl_temp.side_wing_rotation_deg,
      P.geom.main_wing_installation_deg, P.geom.front.hinge_b,
      P.geom.front.secondary_hinge_b, P.geom.front.arm.L,
      P.geom.front.arm.zero_angle, P.geom.front.wing.half_span,
      P.geom.front.wing.offset_tip_b, P.geom.front.wing.offset_tip_local,
      P.geom.front.wing.chord_follows_arm, P.geom.rear.hinge_b,
      P.geom.rear.secondary_hinge_b, P.geom.rear.arm.L,
      P.geom.rear.arm.zero_angle, P.geom.rear.wing,
      P.geom.prop.offset_rear_tip_b, P.geom.prop.offset_rear_tip_local,
      P.midwing.mount_angle, P.midwing.position_port_b,
      P.midwing.position_starboard_b, P.midwing.root_port_b,
      P.midwing.fixed_incidence_port, P.midwing.root_starboard_b,
      P.midwing.fixed_incidence_starboard, P.midwing.rotation,
      P.fixed_prop.offset_from_folding_b, P.rudder, P_transition,
      P.evaluation.context.geometry);
  P.evaluation.context.normal[0] = -R_tmp_tmp;
  P.evaluation.context.normal[1] = g_R_tmp;
  P.evaluation.context.normal[2] = h_R_tmp;
  q[0] = P.evaluation.context.fold_rates[0];
  q[1] = P.evaluation.context.fold_rates[1];
  for (k = 0; k < 6; k++) {
    P.evaluation.context.nu[k] = state[k + 6];
    P.evaluation.environment.geometric_wrench_b[k] = geometric[k];
  }
  P.evaluation.environment.immersion = geometric[6];
  std::copy(&R[0], &R[9], &P.evaluation.context.R[0]);
  b_P[0] = P.evaluation.context.normal[0];
  b_P[1] = P.evaluation.context.normal[1];
  b_P[2] = P.evaluation.context.normal[2];
  rhs_flood_mass_properties(
      P.env.rho, P.geom.main_wing_installation_deg, P.geom.front.hinge_b,
      P.geom.front.secondary_hinge_b, P.geom.front.arm.L,
      P.geom.front.arm.zero_angle, P.geom.front.wing.half_span,
      P.geom.front.wing.offset_tip_b, P.geom.front.wing.offset_tip_local,
      P.geom.front.wing.chord_follows_arm, P.geom.rear.hinge_b,
      P.geom.rear.secondary_hinge_b, P.geom.rear.arm.L,
      P.geom.rear.arm.zero_angle, P.geom.rear.wing,
      P.geom.prop.offset_rear_tip_b, P.geom.prop.offset_rear_tip_local,
      P.mass.hull, P.mass.front_arm, P.mass.front_wing, P.mass.rear_arm,
      P.mass.rear_wing, P.mass.prop, P.mass.hull_cg_b, P.midwing, P.fixed_prop,
      P.rudder, P.transition, P.flood, state[12], b_P, values[0], values[1],
      expl_temp.side_wing_rotation_deg, w);
  rhs_flood_system(state, values[0], values[1],
                   expl_temp.side_wing_rotation_deg, values[19], values[20],
                   values[21], values[22], P, b_time, w, b_expl_temp);
  a = w.mass_kg * P.env.g;
  d = a * -R_tmp_tmp;
  Fw[0] = d;
  P.evaluation.environment.buoyancy_tau[0] = geometric[0] + d;
  d = a * g_R_tmp;
  Fw[1] = d;
  P.evaluation.environment.buoyancy_tau[1] = geometric[1] + d;
  d = a * h_R_tmp;
  P.evaluation.environment.buoyancy_tau[2] = geometric[2] + d;
  b_P[0] = w.center_b[1] * d - Fw[1] * w.center_b[2];
  b_P[1] = Fw[0] * w.center_b[2] - w.center_b[0] * d;
  b_P[2] = w.center_b[0] * Fw[1] - Fw[0] * w.center_b[1];
  P.evaluation.environment.water.mass_kg = w.mass_kg;
  r = _mm_loadu_pd(&b_P[0]);
  _mm_storeu_pd(&P.evaluation.environment.buoyancy_tau[3],
                _mm_add_pd(_mm_loadu_pd(&geometric[3]), r));
  r = _mm_loadu_pd(&w.center_b[0]);
  _mm_storeu_pd(&P.evaluation.environment.water.center_b[0], r);
  P.evaluation.environment.buoyancy_tau[5] = b_P[2] + geometric[5];
  P.evaluation.environment.water.center_b[2] = w.center_b[2];
  std::copy(&w.inertia_O[0], &w.inertia_O[9],
            &P.evaluation.environment.water.inertia_O[0]);
  for (k = 0; k < 6; k++) {
    P.evaluation.environment.momentum_wrench_b[k] =
        b_expl_temp.momentum_wrench_b[k];
  }
  std::copy(&b_expl_temp.water_mass_matrix_rate[0],
            &b_expl_temp.water_mass_matrix_rate[36],
            &P.evaluation.environment.water_mass_matrix_rate[0]);
  std::copy(&b_expl_temp.water_mass_configuration_rate[0],
            &b_expl_temp.water_mass_configuration_rate[36],
            &P.evaluation.environment.water_mass_configuration_rate[0]);
  P.evaluation.environment.volume_rate_m3_s = b_expl_temp.volume_rate_m3_s;
  P.evaluation.environment.air_content_rate_m3_s =
      b_expl_temp.air_content_rate_m3_s;
  //  代表的力：干艇重力及其力矩，各模态持续存在。
  //  包含内容：干艇部件重量，作用于当前实际构型的干艇重心，力矩关于O。
  //  舱水重量由有效浮力脚本计一次；完整质量矩阵仍包含舱水惯性。
  //  参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
  //  所需参数：P.env.g [m/s^2]；P.mass.*
  //  各部件质量[kg]、重心[m]与惯量[kg*m^2]。
  //  所需参数：P.geom.*、P.midwing.*、P.fixed_prop.*、P.piston.*
  //  几何安装位置，与MRB共用。 所需参数：P.transition.fold_rate_f/r
  //  [rad/s]、P.fold.* 构型限位。
  //  输入：state姿态；command实际收放角/翼片角[deg]。不读取舱水或mode门控。
  //  输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
  //  MASS_PROPERTIES 计算整艇质量、重心、惯量和刚体质量矩阵。
  //  各部件局部惯量经旋转和平行轴定理换算到固定艇体原点 Ob。
  //  可选water来自统一舱水质量属性模型；旧活塞不额外增加质量。
  //  不传water的机构惯性反作用内部调用仍只处理原固定/收放部件。
  //  此文件只计算惯性，排水体积与浮心在独立浮力文件计算。
  masses[0] = P.mass.hull;
  masses[1] = P.mass.front_arm;
  masses[2] = P.mass.front_wing;
  masses[3] = P.mass.rear_arm;
  masses[4] = P.mass.rear_wing;
  masses[5] = P.mass.prop;
  masses[6] = P.midwing.mass_each;
  masses[7] = P.midwing.mass_each;
  masses[8] = 0.0;
  masses[9] = 0.0;
  masses[10] = P.fixed_prop.mass_kg;
  m = coder::sumColumnB(masses);
  b_P[2] = m * P.env.g;
  //  代表的力：前后浮力调节活塞的等效浮力及其力矩。
  //  包含内容：两个活塞随行程变化的准静态向上调节力，以及各自安装点产生的力矩。
  //  调用状态：已接入；艇身STL体积出水率达到阈值后本项归零，不读取mode或通气口。
  //  前后浮力调节活塞机构：按有效行程缩减原准静态标定的最大力，不增加质量或冲击惯性。
  //  参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
  //  所需参数：P.piston.stroke_max_m [m]、max_force_N
  //  [N]；front_position_b/rear_position_b [m]。
  //  所需参数：P.piston.emerged_fraction_cutoff
  //  [-]；P.buoy.*用于原STL几何出水率。
  //  输入：state位姿；command.piston_front_m/piston_rear_m
  //  [m]，行程不因出水重置。
  //  输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
  Fw[0] = -R_tmp_tmp;
  Fw[1] = g_R_tmp;
  Fw[2] = h_R_tmp;
  half = static_cast<real_T>(1.0 - geometric[6] <
                             P.piston.emerged_fraction_cutoff) *
         P.piston.max_force_N;
  force = half *
          muDoubleScalarMin(muDoubleScalarMax(values[11], 0.0),
                            P.piston.stroke_max_m) /
          P.piston.stroke_max_m;
  r = _mm_loadu_pd(&Fw[0]);
  for (k = 0; k < 3; k++) {
    F[k] = (R[3 * k] * 0.0 + R[3 * k + 1] * 0.0) + R[3 * k + 2] * b_P[2];
    d = P.piston.front_position_b[k];
    positions[k] = d;
    a = P.piston.rear_position_b[k];
    positions[k + 3] = a;
    d1 = -force * Fw[k];
    b_F[k] = d1;
    b_tau[k] = d1;
    c_P[k] = P.mass.hull_cg_b[k];
    c_P[k + 3] = P.evaluation.context.geometry.r_fa[k];
    c_P[k + 6] = P.evaluation.context.geometry.r_fw[k];
    c_P[k + 9] = P.evaluation.context.geometry.r_ra[k];
    c_P[k + 12] = P.evaluation.context.geometry.r_rw[k];
    c_P[k + 15] = P.evaluation.context.geometry.r_prop[k];
    c_P[k + 18] = P.evaluation.context.geometry.r_mid_port[k];
    c_P[k + 21] = P.evaluation.context.geometry.r_mid_starboard[k];
    c_P[k + 24] = d;
    c_P[k + 27] = a;
    c_P[k + 30] = P.evaluation.context.geometry.r_fixed_prop[k];
    d = 0.0;
    for (int32_T i{0}; i < 11; i++) {
      d += c_P[k + 3 * i] * masses[i];
    }
    Fw[k] = d / m;
  }
  __m128d r3;
  b_tau[3] = positions[1] * b_F[2] - b_F[1] * positions[2];
  b_tau[4] = b_F[0] * positions[2] - positions[0] * b_F[2];
  b_tau[5] = positions[0] * b_F[1] - b_F[0] * positions[1];
  force = half *
          muDoubleScalarMin(muDoubleScalarMax(values[12], 0.0),
                            P.piston.stroke_max_m) /
          P.piston.stroke_max_m;
  m = b_tau[3];
  half = b_tau[4];
  a = b_tau[5];
  r = _mm_mul_pd(_mm_set1_pd(-force), r);
  _mm_storeu_pd(&b_F[0], r);
  r1 = _mm_loadu_pd(&b_tau[0]);
  _mm_storeu_pd(&b_tau[0], _mm_add_pd(r1, r));
  d = -force * h_R_tmp;
  b_tau[2] += d;
  b_tau[3] = m + (d * positions[4] - b_F[1] * positions[5]);
  b_tau[4] = half + (b_F[0] * positions[5] - d * positions[3]);
  b_tau[5] = a + (b_F[1] * positions[3] - b_F[0] * positions[4]);
  rhs_force_propellers(state, values[2], values[8], P.env.rho,
                       P.geom.prop.length, P.geom.prop.housing_diameter,
                       P.geom.prop.diameter, P.fixed_prop, P.surface, P.prop,
                       P.prop_loss, P.transition, P.buoy, P.wave, P.evaluation,
                       b_time, positions);
  tau[0] = F[0];
  tau[1] = F[1];
  tau[2] = F[2];
  tau[3] = Fw[1] * F[2] - F[1] * Fw[2];
  tau[4] = F[0] * Fw[2] - Fw[0] * F[2];
  tau[5] = Fw[0] * F[1] - F[0] * Fw[1];
  r = _mm_loadu_pd(&P.evaluation.environment.buoyancy_tau[0]);
  r1 = _mm_loadu_pd(&tau[0]);
  r2 = _mm_loadu_pd(&b_tau[0]);
  r3 = _mm_loadu_pd(&positions[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(_mm_add_pd(_mm_add_pd(r, r1), r2), r3));
  r = _mm_loadu_pd(&P.evaluation.environment.buoyancy_tau[2]);
  r1 = _mm_loadu_pd(&tau[2]);
  r2 = _mm_loadu_pd(&b_tau[2]);
  r3 = _mm_loadu_pd(&positions[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(_mm_add_pd(_mm_add_pd(r, r1), r2), r3));
  r = _mm_loadu_pd(&P.evaluation.environment.buoyancy_tau[4]);
  r1 = _mm_loadu_pd(&tau[4]);
  r2 = _mm_loadu_pd(&b_tau[4]);
  r3 = _mm_loadu_pd(&positions[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(_mm_add_pd(_mm_add_pd(r, r1), r2), r3));
  //  代表的力：艇体水动力阻尼及可选方向导数力与力矩。
  //  包含内容：艇体局部六自由度线性/二次阻尼，以及可选的横向力Y和偏航力矩N方向导数项。
  //  调用状态：已接入外部载荷汇总；翼面、连杆和推进舱阻力在各自机构脚本计算。
  //  艇体水阻：V12局部阻尼及可选方向导数，不含翼/杆/推进舱重复阻力。
  //  参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
  //  所需参数：P.hydro.Dlin_diag、Dquad_diag：艇体局部六自由度线性/二次阻尼系数，SI单位。
  //  所需参数：P.hydro.hull_damping_fraction [-]、hull_damping_reference_b
  //  [m，除Z平移外]。 Z向局部来流及力矩统一使用P.geom.hull.center_b
  //  [m]作为投影面积形心的工程近似。
  //  所需参数：P.hydro.directional_enable、directional_matrix
  //  [SI]、directional_reference_speed [m/s]。 所需参数：P.env.current_n
  //  [m/s]；浮力脚本所需P.buoy.*、P.geom.lateral_symmetry_enable、P.env.rho/g。
  //  输入：state位姿/速度；command.mode及构型。
  //  输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
  //  HULL_DAMPING_MATRIX 仅将艇体局部粘性阻尼平移到固定原点 Ob。
  //  翼面/支柱/电机使用显式受力，不再复制整艇系数生成其阻尼矩阵。
  //  局部参考点固定，不随配重目标/舱内水质量改变；系数仍需 CFD/PMM 标定。
  for (int32_T i{0}; i < 3; i++) {
    Pk[6 * i] = iv[3 * i];
    Pk[6 * i + 1] = iv[3 * i + 1];
    Pk[6 * i + 2] = iv[3 * i + 2];
  }
  Pk[18] = -0.0;
  Pk[24] = P.hydro.hull_damping_reference_b[2];
  Pk[30] = -P.hydro.hull_damping_reference_b[1];
  Pk[19] = -P.hydro.hull_damping_reference_b[2];
  Pk[25] = -0.0;
  Pk[31] = P.hydro.hull_damping_reference_b[0];
  for (int32_T i{0}; i < 6; i++) {
    Pk[6 * i + 3] = b_iv[3 * i];
    Pk[6 * i + 4] = b_iv[3 * i + 1];
    Pk[6 * i + 5] = b_iv[3 * i + 2];
  }
  //  只修正Z平移阻力这一行；X/Y和直接转动阻尼保持原定义。
  //  同一行同时用于速度与载荷平移，保证nu'*tau=-nu_local'*Dloc*nu_local<=0。
  Pk[20] = P.geom.hull.center_b[1];
  Pk[26] = -P.geom.hull.center_b[0];
  Pk[32] = 0.0;
  for (k = 0; k < 6; k++) {
    d = 0.0;
    for (int32_T i{0}; i < 6; i++) {
      d += Pk[k + 6 * i] * P.evaluation.context.nu_r[i];
    }
    b_Pk[k] =
        P.hydro.hull_damping_fraction *
        (P.hydro.Dlin_diag[k] + P.hydro.Dquad_diag[k] * muDoubleScalarAbs(d));
  }
  std::memset(&Dloc[0], 0, 36U * sizeof(real_T));
  a = muDoubleScalarMin(muDoubleScalarMax(geometric[6], 0.0), 1.0);
  for (k = 0; k < 6; k++) {
    Dloc[k + 6 * k] = b_Pk[k];
    positions[k] = 0.0;
  }
  if (P.hydro.directional_enable) {
    m = muDoubleScalarAbs(P.evaluation.context.nu_r[0]);
    half = muDoubleScalarMax(P.hydro.directional_reference_speed, 1.0E-6);
    positions[1] =
        (P.hydro.directional_matrix[0] * P.evaluation.context.nu_r[1] +
         P.hydro.directional_matrix[2] * P.evaluation.context.nu_r[5]) *
        m / half * geometric[6];
    positions[5] =
        (P.hydro.directional_matrix[1] * P.evaluation.context.nu_r[1] +
         P.hydro.directional_matrix[3] * P.evaluation.context.nu_r[5]) *
        m / half * geometric[6];
  }
  for (int32_T i{0}; i < 6; i++) {
    for (n = 0; n < 6; n++) {
      d = 0.0;
      for (k = 0; k < 6; k++) {
        d += Pk[k + 6 * i] * Dloc[k + 6 * n];
      }
      c_Pk[i + 6 * n] = d;
    }
  }
  for (int32_T i{0}; i < 6; i++) {
    for (n = 0; n < 6; n++) {
      d = 0.0;
      for (k = 0; k < 6; k++) {
        d += c_Pk[i + 6 * k] * Pk[k + 6 * n];
      }
      Dloc[i + 6 * n] = d;
    }
  }
  for (int32_T i{0}; i <= 34; i += 2) {
    r = _mm_loadu_pd(&Dloc[i]);
    _mm_storeu_pd(&Dloc[i],
                  _mm_mul_pd(_mm_mul_pd(_mm_set1_pd(a), r), _mm_set1_pd(-1.0)));
  }
  for (int32_T i{0}; i < 6; i++) {
    d = 0.0;
    for (n = 0; n < 6; n++) {
      d += Dloc[i + 6 * n] * P.evaluation.context.nu_r[n];
    }
    tau[i] += d + positions[i];
  }
  auv_struts_compiled(
      &state[0], P.main_parameters.geom.front.arm,
      P.main_parameters.geom.rear.arm, P.main_parameters.env.rho,
      P.main_parameters.buoy.waterline_depth, P.main_parameters.surface.enable,
      P.main_parameters.transition.strut_drag_enable,
      P.main_parameters.transition.stowed_shield_enable,
      P.main_parameters.transition.strut_CD_axial,
      P.main_parameters.transition.strut_CD_normal_y,
      P.main_parameters.transition.strut_CD_normal_z,
      P.main_parameters.transition.strut_area_scale,
      P.main_parameters.fold.delta_min, P.main_parameters.fold.delta_max,
      P.evaluation.context.nu, P.evaluation.context.nu_r,
      P.evaluation.context.geometry, positions);
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&positions[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&positions[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&positions[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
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
  P_surface_foil_strip_enable =
      ((!(coder::b_norm(&P.evaluation.context.nu[3]) *
              muDoubleScalarHypot(P.geom.midwing.chord, P.geom.midwing.span) /
              2.0 >
          P.surface.c_foil_strip_velocity_variation *
              muDoubleScalarMax(coder::b_norm(&P.evaluation.context.nu_r[0]),
                                P.hydro.min_speed))) &&
       P.surface.foil_strip_enable);
  positions[0] = P.evaluation.context.geometry.r_mid_port[0];
  positions[3] = P.evaluation.context.geometry.r_mid_starboard[0];
  positions[1] = P.evaluation.context.geometry.r_mid_port[1];
  positions[4] = P.evaluation.context.geometry.r_mid_starboard[1];
  positions[2] = P.evaluation.context.geometry.r_mid_port[2];
  positions[5] = P.evaluation.context.geometry.r_mid_starboard[2];
  std::copy(&P.evaluation.context.geometry.R_mid_port[0],
            &P.evaluation.context.geometry.R_mid_port[9], &r4.f1[0]);
  std::copy(&P.evaluation.context.geometry.R_mid_starboard[0],
            &P.evaluation.context.geometry.R_mid_starboard[9], &r5.f1[0]);
  force = (state[2] + ((P.evaluation.context.normal[0] *
                            P.evaluation.context.geometry.r_mid_port[0] +
                        P.evaluation.context.normal[1] *
                            P.evaluation.context.geometry.r_mid_port[1]) +
                       P.evaluation.context.normal[2] *
                           P.evaluation.context.geometry.r_mid_port[2])) -
          P.buoy.waterline_depth;
  if (P.surface.foil_integration_enable) {
    std::copy(&r4.f1[0], &r4.f1[9], &R[0]);
    Fw[0] = P.evaluation.context.normal[0];
    Fw[1] = P.evaluation.context.normal[1];
    Fw[2] = P.evaluation.context.normal[2];
    //  Use the same coordinate convention for normalization and load
    //  quadrature.
    if (P.evaluation.context.geometry.r_mid_port[1] > 0.0) {
      for (int32_T i{0}; i < 3; i++) {
        i1 = iv1[i];
        i2 = iv1[i + 3];
        i3 = iv1[i + 6];
        for (n = 0; n < 3; n++) {
          b_a[i + 3 * n] = (static_cast<real_T>(i1) * r4.f1[3 * n] +
                            static_cast<real_T>(i2) * r4.f1[3 * n + 1]) +
                           static_cast<real_T>(i3) * r4.f1[3 * n + 2];
        }
        d = b_a[i];
        a = b_a[i + 3];
        d1 = b_a[i + 6];
        m = 0.0;
        for (n = 0; n < 3; n++) {
          k = i + 3 * n;
          R[k] = (d * static_cast<real_T>(iv1[3 * n]) +
                  a * static_cast<real_T>(iv1[3 * n + 1])) +
                 d1 * static_cast<real_T>(iv1[3 * n + 2]);
          m += static_cast<real_T>(iv1[k]) * P.evaluation.context.normal[n];
        }
        Fw[i] = m;
      }
    }
    half = auv_foil_surface_quadrature(
        P.geom.midwing.span, P.geom.midwing.chord, P.geom.midwing.thickness, R,
        Fw, force, P.surface.enable, P_surface_foil_strip_enable,
        P.surface.foil_quadrature_subdivisions, a__1, a__2);

    //  V12旋转包络投影浸没率；不计算载荷。
  } else if (!P.surface.enable) {
    half = 1.0;
  } else {
    Fw[0] = -R_tmp_tmp;
    Fw[1] = g_R_tmp;
    Fw[2] = h_R_tmp;
    m = 0.0;
    for (k = 0; k < 3; k++) {
      F[k] = muDoubleScalarAbs(
          (-R_tmp_tmp * r4.f1[3 * k] + g_R_tmp * r4.f1[3 * k + 1]) +
          h_R_tmp * r4.f1[3 * k + 2]);
      m += Fw[k] * positions[k];
    }
    b_F[0] = F[0] * P.geom.midwing.chord;
    b_F[1] = F[1] * P.geom.midwing.span;
    b_F[2] = F[2] * P.geom.midwing.thickness;
    half = 0.5 * coder::d_sumColumnB(b_F);
    half = muDoubleScalarMin(
        muDoubleScalarMax((((state[2] + m) - P.buoy.waterline_depth) + half) /
                              muDoubleScalarMax(2.0 * half, 1.0E-6),
                          0.0),
        1.0);
  }
  F[0] = P.evaluation.context.nu_r[0];
  F[1] = P.evaluation.context.nu_r[1];
  F[2] = P.evaluation.context.nu_r[2];
  b_F[0] = P.evaluation.context.nu[3];
  b_F[1] = P.evaluation.context.nu[4];
  b_F[2] = P.evaluation.context.nu[5];
  b_P[0] = positions[0];
  b_P[1] = positions[1];
  b_P[2] = positions[2];
  d_P[0] = P.evaluation.context.normal[0];
  d_P[1] = P.evaluation.context.normal[1];
  d_P[2] = P.evaluation.context.normal[2];
  foil_wrench(F, b_F, b_P, r4.f1, P.geom.midwing.span, P.geom.midwing.chord,
              P.geom.midwing.thickness, P.midwing.area_each,
              P.midwing.area_each_user_override, half, P.surface.enable,
              P_surface_foil_strip_enable,
              P.surface.foil_quadrature_subdivisions, P.execution.side_hydro,
              P.execution.side_parameters, force, d_P, b_Pk, Fw);
  for (k = 0; k < 6; k++) {
    b_tau[k] = b_Pk[k];
  }
  force = (state[2] + ((P.evaluation.context.normal[0] *
                            P.evaluation.context.geometry.r_mid_starboard[0] +
                        P.evaluation.context.normal[1] *
                            P.evaluation.context.geometry.r_mid_starboard[1]) +
                       P.evaluation.context.normal[2] *
                           P.evaluation.context.geometry.r_mid_starboard[2])) -
          P.buoy.waterline_depth;
  if (P.surface.foil_integration_enable) {
    std::copy(&r5.f1[0], &r5.f1[9], &R[0]);
    Fw[0] = P.evaluation.context.normal[0];
    Fw[1] = P.evaluation.context.normal[1];
    Fw[2] = P.evaluation.context.normal[2];
    //  Use the same coordinate convention for normalization and load
    //  quadrature.
    if (P.evaluation.context.geometry.r_mid_starboard[1] > 0.0) {
      for (int32_T i{0}; i < 3; i++) {
        i1 = iv1[i];
        i2 = iv1[i + 3];
        i3 = iv1[i + 6];
        for (n = 0; n < 3; n++) {
          b_a[i + 3 * n] = (static_cast<real_T>(i1) * r5.f1[3 * n] +
                            static_cast<real_T>(i2) * r5.f1[3 * n + 1]) +
                           static_cast<real_T>(i3) * r5.f1[3 * n + 2];
        }
        d = b_a[i];
        a = b_a[i + 3];
        d1 = b_a[i + 6];
        m = 0.0;
        for (n = 0; n < 3; n++) {
          k = i + 3 * n;
          R[k] = (d * static_cast<real_T>(iv1[3 * n]) +
                  a * static_cast<real_T>(iv1[3 * n + 1])) +
                 d1 * static_cast<real_T>(iv1[3 * n + 2]);
          m += static_cast<real_T>(iv1[k]) * P.evaluation.context.normal[n];
        }
        Fw[i] = m;
      }
    }
    half = auv_foil_surface_quadrature(
        P.geom.midwing.span, P.geom.midwing.chord, P.geom.midwing.thickness, R,
        Fw, force, P.surface.enable, P_surface_foil_strip_enable,
        P.surface.foil_quadrature_subdivisions, a__1, a__2);

    //  V12旋转包络投影浸没率；不计算载荷。
  } else if (!P.surface.enable) {
    half = 1.0;
  } else {
    Fw[0] = -R_tmp_tmp;
    Fw[1] = g_R_tmp;
    Fw[2] = h_R_tmp;
    m = 0.0;
    for (k = 0; k < 3; k++) {
      F[k] = muDoubleScalarAbs(
          (-R_tmp_tmp * r5.f1[3 * k] + g_R_tmp * r5.f1[3 * k + 1]) +
          h_R_tmp * r5.f1[3 * k + 2]);
      m += Fw[k] * positions[k + 3];
    }
    b_F[0] = F[0] * P.geom.midwing.chord;
    b_F[1] = F[1] * P.geom.midwing.span;
    b_F[2] = F[2] * P.geom.midwing.thickness;
    half = 0.5 * coder::d_sumColumnB(b_F);
    half = muDoubleScalarMin(
        muDoubleScalarMax((((state[2] + m) - P.buoy.waterline_depth) + half) /
                              muDoubleScalarMax(2.0 * half, 1.0E-6),
                          0.0),
        1.0);
  }
  b_P[0] = P.evaluation.context.nu_r[0];
  b_P[1] = P.evaluation.context.nu_r[1];
  b_P[2] = P.evaluation.context.nu_r[2];
  F[0] = P.evaluation.context.nu[3];
  F[1] = P.evaluation.context.nu[4];
  F[2] = P.evaluation.context.nu[5];
  b_F[0] = P.evaluation.context.normal[0];
  b_F[1] = P.evaluation.context.normal[1];
  b_F[2] = P.evaluation.context.normal[2];
  foil_wrench(b_P, F, &positions[3], r5.f1, P.geom.midwing.span,
              P.geom.midwing.chord, P.geom.midwing.thickness,
              P.midwing.area_each, P.midwing.area_each_user_override, half,
              P.surface.enable, P_surface_foil_strip_enable,
              P.surface.foil_quadrature_subdivisions, P.execution.side_hydro,
              P.execution.side_parameters, force, b_F, b_Pk, Fw);
  r = _mm_loadu_pd(&b_tau[0]);
  r1 = _mm_loadu_pd(&b_Pk[0]);
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&b_tau[0], r);
  r1 = _mm_loadu_pd(&tau[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r1, r));
  r = _mm_loadu_pd(&b_tau[2]);
  r1 = _mm_loadu_pd(&b_Pk[2]);
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&b_tau[2], r);
  r1 = _mm_loadu_pd(&tau[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r1, r));
  r = _mm_loadu_pd(&b_tau[4]);
  r1 = _mm_loadu_pd(&b_Pk[4]);
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&b_tau[4], r);
  r1 = _mm_loadu_pd(&tau[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r1, r));
  auv_main_force_compiled(
      &state[0], expl_temp.main_flap_deg,
      P.main_parameters.geom.front.wing.span,
      P.main_parameters.geom.front.wing.chord,
      P.main_parameters.geom.front.wing.area_each,
      P.main_parameters.geom.front.wing.thickness,
      P.main_parameters.geom.front.wing.chord_follows_arm,
      P.main_parameters.geom.rear.wing.span,
      P.main_parameters.geom.rear.wing.chord,
      P.main_parameters.geom.rear.wing.area_each,
      P.main_parameters.geom.rear.wing.thickness,
      P.main_parameters.geom.rear.wing.chord_follows_arm,
      P.main_parameters.main_wings, P.main_parameters.env,
      P.main_parameters.buoy, P.main_parameters.surface, P.main_parameters.wave,
      b_time, a_R, P.evaluation.context.nu, P.evaluation.context.nu_r,
      P.evaluation.context.geometry, P.evaluation.context.normal, q, positions);
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&positions[0]);
  r2 = _mm_loadu_pd(&b_expl_temp.momentum_wrench_b[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(_mm_add_pd(r, r1), r2));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&positions[2]);
  r2 = _mm_loadu_pd(&b_expl_temp.momentum_wrench_b[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(_mm_add_pd(r, r1), r2));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&positions[4]);
  r2 = _mm_loadu_pd(&b_expl_temp.momentum_wrench_b[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(_mm_add_pd(r, r1), r2));
  rhs_force_rudders(state, values[0], values[1], values[3], values[10], P,
                    positions);
  //  代表的力：露出水面艇体的空气阻力及其力矩。
  //  包含内容：按艇体露出比例计算的等效空气阻力，以及阻力作用点产生的力矩。
  //  调用状态：已接入外部载荷汇总；沿用V12绝对速度模型，尚无独立风速输入。
  //  露出艇体空气阻力：沿用V12。
  //  参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
  //  所需参数：P.air.enable、CD [-]、reference_area [m^2]、position_b
  //  [m]；P.env.rho_air [kg/m^3]。
  //  所需参数：P.buoy.*及基础浮力脚本所需环境参数：使用同一STL浸没率计算露出比例。
  //  输入：state位姿与绝对速度（V12不含风速模型）；command.mode。
  //  输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&positions[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r2 = _mm_set1_pd(0.0);
  _mm_storeu_pd(&b_tau[0], r2);
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&positions[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  _mm_storeu_pd(&b_tau[2], r2);
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&positions[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
  _mm_storeu_pd(&b_tau[4], r2);
  if (P.air.enable) {
    m = P.air.reference_area * muDoubleScalarMax(1.0 - geometric[6], 0.0);
    //  AXIAL_DRAG_WRENCH 用等效迎流面积计算支柱、电机包络或空气阻力。
    Fw[0] = state[6] +
            (P.air.position_b[2] * state[10] - P.air.position_b[1] * state[11]);
    Fw[1] = state[7] +
            (P.air.position_b[0] * state[11] - P.air.position_b[2] * state[9]);
    Fw[2] = state[8] +
            (P.air.position_b[1] * state[9] - P.air.position_b[0] * state[10]);
    half = coder::b_norm(Fw);
    if ((m <= 0.0) || (half < 1.0E-9)) {
      for (k = 0; k < 6; k++) {
        b_tau[k] = 0.0;
      }
    } else {
      a = -0.5 * P.env.rho_air * P.air.CD * m * half;
      r = _mm_loadu_pd(&Fw[0]);
      r = _mm_mul_pd(_mm_set1_pd(a), r);
      _mm_storeu_pd(&Fw[0], r);
      _mm_storeu_pd(&b_tau[0], r);
      d = a * Fw[2];
      b_tau[2] = d;
      b_tau[3] = P.air.position_b[1] * d - Fw[1] * P.air.position_b[2];
      b_tau[4] = Fw[0] * P.air.position_b[2] - P.air.position_b[0] * d;
      b_tau[5] = P.air.position_b[0] * Fw[1] - Fw[0] * P.air.position_b[1];
    }
  }
  //  代表的力：用户指定的外部试验力与力矩。
  //  包含内容：直接输入关于固定原点O的六维艇体系载荷[X;Y;Z;K;M;N]。
  //  调用状态：已接入外部载荷汇总；默认零，不额外计算安装点力臂。
  //  V12外部试验载荷端口，默认全零。
  //  参数汇总：model/auv_parameters.m；本文件不设置物理参数默认值。
  //  所需参数：P.test.external_wrench_b [N;N;N;N*m;N*m;N*m]，已关于固定原点O。
  //  输入：state/command/time未使用。
  //  输出：tau=[X;Y;Z;K;M;N]，艇体系、关于固定原点O，单位N和N*m。
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&b_tau[0]);
  r2 = _mm_loadu_pd(&P.test.external_wrench_b[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(_mm_add_pd(r, r1), r2));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&b_tau[2]);
  r2 = _mm_loadu_pd(&P.test.external_wrench_b[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(_mm_add_pd(r, r1), r2));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&b_tau[4]);
  r2 = _mm_loadu_pd(&P.test.external_wrench_b[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(_mm_add_pd(r, r1), r2));
  expl_temp.pump_rear_enable = values[22];
  expl_temp.pump_front_enable = values[21];
  expl_temp.pump_rear = values[20];
  expl_temp.pump_front = values[19];
  expl_temp.piston_rear_m = values[12];
  expl_temp.piston_front_m = values[11];
  expl_temp.glide_rudder_deg = values[10];
  expl_temp.glide_deploy = values[9];
  expl_temp.fixed_prop_rpm = values[8];
  expl_temp.rudder_deg = values[3];
  expl_temp.folding_prop_rpm = values[2];
  expl_temp.fold_rear_deg = values[1];
  expl_temp.fold_front_deg = values[0];
  rhs_6dof_matrices(
      state, expl_temp, P.env.current_n, P.geom.hull.L, P.geom.hull.W,
      P.geom.hull.H, P.geom.hull.center_b, P.geom.main_wing_installation_deg,
      P.geom.lateral_symmetry_enable, P.geom.front.hinge_b,
      P.geom.front.secondary_hinge_b, P.geom.front.arm, P.geom.front.wing,
      P.geom.rear, P.geom.prop, P.geom.midwing, P.mass, P.midwing, P.fixed_prop,
      P.piston, P.rudder, P.fold, P.transition, P.flood, P.added_parameters,
      P.evaluation, c_expl_temp);
  std::copy(&c_expl_temp.M[0], &c_expl_temp.M[36], &M[0]);
  std::copy(&c_expl_temp.M[0], &c_expl_temp.M[36], &Pk[0]);
  coder::internal::chol(Pk, n);
  //  Quaternion integration remains well defined at Euler singularities.
  if (muDoubleScalarAbs(d_R_tmp_tmp) < 1.0E-10) {
    Fw[0] = rtNaN;
    Fw[1] = rtNaN;
    Fw[2] = rtNaN;
  } else {
    half = muDoubleScalarTan(state[4]);
    R[0] = 1.0;
    R[3] = c_R_tmp_tmp * half;
    R[6] = b_R_tmp_tmp * half;
    R[1] = 0.0;
    R[4] = b_R_tmp_tmp;
    R[7] = -c_R_tmp_tmp;
    R[2] = 0.0;
    R[5] = c_R_tmp_tmp / d_R_tmp_tmp;
    R[8] = b_R_tmp_tmp / d_R_tmp_tmp;
    d = state[9];
    a = state[10];
    d1 = state[11];
    r = _mm_loadu_pd(&R[0]);
    r = _mm_mul_pd(r, _mm_set1_pd(d));
    r1 = _mm_loadu_pd(&R[3]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(a));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&R[6]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
    r = _mm_add_pd(r, r1);
    _mm_storeu_pd(&Fw[0], r);
    Fw[2] = (R[2] * d + R[5] * a) + R[8] * d1;
  }
  for (int32_T i{0}; i <= 34; i += 2) {
    r = _mm_loadu_pd(&c_expl_temp.MA_dot[i]);
    _mm_storeu_pd(&Dloc[i], _mm_mul_pd(r, _mm_set1_pd(-1.0)));
  }
  b_tau[0] = -(c_expl_temp.current_b[2] * state[10] -
               c_expl_temp.current_b[1] * state[11]);
  b_tau[1] = -(c_expl_temp.current_b[0] * state[11] -
               c_expl_temp.current_b[2] * state[9]);
  b_tau[2] = -(c_expl_temp.current_b[1] * state[9] -
               c_expl_temp.current_b[0] * state[10]);
  b_tau[3] = 0.0;
  b_tau[4] = 0.0;
  b_tau[5] = 0.0;
  for (int32_T i{0}; i < 6; i++) {
    d = 0.0;
    a = 0.0;
    for (n = 0; n < 6; n++) {
      k = i + 6 * n;
      d += Dloc[k] * c_expl_temp.nu_r[n];
      a += c_expl_temp.MA[k] * b_tau[n];
    }
    d_expl_temp[i] = a;
    b_Pk[i] = c_expl_temp.tau_joint[i] + d;
  }
  for (int32_T i{0}; i <= 34; i += 2) {
    r = _mm_loadu_pd(&b_expl_temp.water_mass_configuration_rate[i]);
    _mm_storeu_pd(&Dloc[i], _mm_mul_pd(r, _mm_set1_pd(-1.0)));
  }
  for (int32_T i{0}; i < 6; i++) {
    d = 0.0;
    a = 0.0;
    d1 = 0.0;
    for (n = 0; n < 6; n++) {
      k = i + 6 * n;
      m = state[n + 6];
      d += Dloc[k] * m;
      d1 += c_expl_temp.CRB[k] * m;
      a += c_expl_temp.CA[k] * c_expl_temp.nu_r[n];
    }
    d = ((tau[i] + ((b_Pk[i] + d_expl_temp[i]) + d)) - d1) - a;
    b_Pk[i] = d;
    positions[i] = d;
  }
  coder::mldivide(M, positions);
  R[0] = R_tmp;
  R[3] = c_R_tmp;
  R[6] = b_R_tmp;
  R[1] = d_R_tmp;
  R[4] = f_R_tmp;
  R[7] = e_R_tmp;
  R[2] = -R_tmp_tmp;
  R[5] = g_R_tmp;
  R[8] = h_R_tmp;
  f_size[0] = 12;
  d = state[6];
  a = state[7];
  d1 = state[8];
  r = _mm_loadu_pd(&R[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&R[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(a));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&R[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&f_data[0], r);
  r = _mm_loadu_pd(&Fw[0]);
  _mm_storeu_pd(&f_data[3], r);
  f_data[2] = (R[2] * d + R[5] * a) + R[8] * d1;
  f_data[5] = Fw[2];
  for (int32_T i{0}; i < 6; i++) {
    f_data[i + 6] = positions[i];
  }
  if (P.flood.enable) {
    f_size[0] = 14;
    f_data[12] = b_expl_temp.volume_rate_m3_s;
    f_data[13] = b_expl_temp.air_content_rate_m3_s;
  }
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

emlrtCTX emlrtGetRootTLSGlobal()
{
  return emlrtRootTLSGlobal;
}

void emlrtLockerFunction(EmlrtLockeeFunction aLockee, emlrtConstCTX aTLS,
                         void *aData)
{
  omp_set_lock(&emlrtLockGlobal);
  emlrtCallLockeeFunction(aLockee, aTLS, aData);
  omp_unset_lock(&emlrtLockGlobal);
}

// End of code generation (auv_rhs_numeric_compiled.cpp)
