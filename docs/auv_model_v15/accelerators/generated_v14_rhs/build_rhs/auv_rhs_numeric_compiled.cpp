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
#include "rhs_6dof_matrices.h"
#include "rhs_cabin_longitudinal.h"
#include "rhs_flood_mass_properties.h"
#include "rhs_flood_system.h"
#include "rhs_force_propellers.h"
#include "rhs_force_rudders.h"
#include "rhs_force_side_wings.h"
#include "rhs_rigid_body_matrix.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include "omp.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void auv_rhs_numeric_compiled(const real_T state_data[],
                              const int32_T state_size[1],
                              const real_T values[27],
                              const real_T parameters[1821], real_T b_time,
                              const real_T geometric[7], real_T f_data[],
                              int32_T f_size[1], real_T tau[6], real_T M[36])
{
  static const int8_T b_iv[18]{0, 0, 0, 0, 0, 0, 0, 0, 0,
                               1, 0, 0, 0, 1, 0, 0, 0, 1};
  __m128d r;
  __m128d r1;
  __m128d r2;
  __m128d r3;
  bd_struct_T P;
  cd_struct_T c_expl_temp;
  dc_struct_T expl_temp;
  ic_struct_T P_transition;
  nc_struct_T w;
  oc_struct_T m;
  pc_struct_T b_expl_temp;
  tc_struct_T e_expl_temp;
  real_T Pk[36];
  real_T b_Pk[36];
  real_T b_d[36];
  real_T tau_tmp[12];
  real_T R_tmp[9];
  real_T a_nu[6];
  real_T d_expl_temp[6];
  real_T nd[6];
  real_T nu[6];
  real_T state[6];
  real_T F[3];
  real_T b_P[3];
  real_T normal[3];
  real_T q[2];
  real_T R_tmp_tmp;
  real_T V;
  real_T absxk;
  real_T b_R_tmp_tmp;
  real_T c_R_tmp_tmp;
  real_T d;
  real_T d1;
  real_T d2;
  real_T d3;
  real_T d4;
  real_T d5;
  real_T d6;
  real_T d7;
  real_T d_R_tmp_tmp;
  real_T force;
  real_T mixing;
  real_T t;
  int32_T i;
  int32_T n;
  int8_T b_iv1[6];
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
  force = muDoubleScalarCos(state_data[5]);
  R_tmp_tmp = muDoubleScalarSin(state_data[4]);
  b_R_tmp_tmp = muDoubleScalarCos(state_data[3]);
  mixing = muDoubleScalarSin(state_data[5]);
  c_R_tmp_tmp = muDoubleScalarSin(state_data[3]);
  d_R_tmp_tmp = muDoubleScalarCos(state_data[4]);
  d = force * d_R_tmp_tmp;
  P.evaluation.context.R[0] = d;
  d1 = force * R_tmp_tmp;
  d2 = d1 * c_R_tmp_tmp - mixing * b_R_tmp_tmp;
  P.evaluation.context.R[3] = d2;
  d1 = d1 * b_R_tmp_tmp + mixing * c_R_tmp_tmp;
  P.evaluation.context.R[6] = d1;
  d3 = mixing * d_R_tmp_tmp;
  P.evaluation.context.R[1] = d3;
  d4 = mixing * R_tmp_tmp;
  d5 = d4 * c_R_tmp_tmp + force * b_R_tmp_tmp;
  P.evaluation.context.R[4] = d5;
  d4 = d4 * b_R_tmp_tmp - force * c_R_tmp_tmp;
  P.evaluation.context.R[7] = d4;
  P.evaluation.context.R[2] = -R_tmp_tmp;
  d6 = d_R_tmp_tmp * c_R_tmp_tmp;
  P.evaluation.context.R[5] = d6;
  d7 = d_R_tmp_tmp * b_R_tmp_tmp;
  P.evaluation.context.R[8] = d7;
  q[0] = 0.017453292519943295 * values[0];
  q[1] = 0.017453292519943295 * values[1];
  P.evaluation.context.fold_rates[0] = values[23];
  P.evaluation.context.fold_rates[1] = values[24];
  for (int32_T k{0}; k < 2; k++) {
    expl_temp.side_wing_rotation_deg[k] = values[k + 17];
    V = muDoubleScalarMin(muDoubleScalarMax(P.evaluation.context.fold_rates[k],
                                            -P.transition.fold_rate_limit),
                          P.transition.fold_rate_limit);
    P.evaluation.context.fold_rates[k] = V;
    mixing = q[k];
    if (((mixing <= P.fold.delta_min) && (V < 0.0)) ||
        ((mixing >= P.fold.delta_max) && (V > 0.0))) {
      P.evaluation.context.fold_rates[k] = 0.0;
    }
  }
  P_transition.fold_rate_f = P.evaluation.context.fold_rates[0];
  P_transition.fold_rate_r = P.evaluation.context.fold_rates[1];
  for (int32_T k{0}; k < 6; k++) {
    mixing = state_data[k + 6];
    nu[k] = mixing;
    P.evaluation.context.nu_r[k] = mixing;
  }
  for (i = 0; i < 3; i++) {
    P.evaluation.context.nu_r[i] =
        nu[i] - ((P.evaluation.context.R[3 * i] * P.env.current_n[0] +
                  P.evaluation.context.R[3 * i + 1] * P.env.current_n[1]) +
                 P.evaluation.context.R[3 * i + 2] * P.env.current_n[2]);
  }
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
  P.evaluation.context.normal[1] = d6;
  P.evaluation.context.normal[2] = d7;
  q[0] = P.evaluation.context.fold_rates[0];
  q[1] = P.evaluation.context.fold_rates[1];
  P.evaluation.environment.immersion = geometric[6];
  for (int32_T k{0}; k < 6; k++) {
    V = nu[k];
    a_nu[k] = V;
    P.evaluation.environment.geometric_wrench_b[k] = geometric[k];
    P.evaluation.context.nu[k] = V;
  }
  b_P[0] = P.evaluation.context.normal[0];
  b_P[1] = P.evaluation.context.normal[1];
  b_P[2] = P.evaluation.context.normal[2];
  rhs_flood_mass_properties(
      state_data, state_size[0], P.env.rho, P.env.g,
      P.geom.main_wing_installation_deg, P.geom.front.hinge_b,
      P.geom.front.secondary_hinge_b, P.geom.front.arm.L,
      P.geom.front.arm.zero_angle, P.geom.front.wing.half_span,
      P.geom.front.wing.offset_tip_b, P.geom.front.wing.offset_tip_local,
      P.geom.front.wing.chord_follows_arm, P.geom.rear.hinge_b,
      P.geom.rear.secondary_hinge_b, P.geom.rear.arm.L,
      P.geom.rear.arm.zero_angle, P.geom.rear.wing,
      P.geom.prop.offset_rear_tip_b, P.geom.prop.offset_rear_tip_local,
      P.mass.hull, P.mass.front_arm, P.mass.front_wing, P.mass.rear_arm,
      P.mass.rear_wing, P.mass.prop, P.mass.hull_cg_b, P.midwing, P.fixed_prop,
      P.rudder, P.transition, P.flood, state_data[12], b_P, values[0],
      values[1], expl_temp.side_wing_rotation_deg, w);
  rhs_flood_system(state_data, state_size[0], values[0], values[1],
                   expl_temp.side_wing_rotation_deg, values[19], values[20],
                   values[21], values[22], P, b_time, w, b_expl_temp);
  absxk = w.mass_kg * P.env.g;
  V = absxk * -R_tmp_tmp;
  b_P[0] = V;
  P.evaluation.environment.buoyancy_tau[0] = geometric[0] + V;
  V = absxk * d6;
  b_P[1] = V;
  P.evaluation.environment.buoyancy_tau[1] = geometric[1] + V;
  V = absxk * d7;
  P.evaluation.environment.buoyancy_tau[2] = geometric[2] + V;
  normal[0] = w.center_b[1] * V - b_P[1] * w.center_b[2];
  normal[1] = b_P[0] * w.center_b[2] - w.center_b[0] * V;
  normal[2] = w.center_b[0] * b_P[1] - b_P[0] * w.center_b[1];
  P.evaluation.environment.water.mass_kg = w.mass_kg;
  r = _mm_loadu_pd(&normal[0]);
  _mm_storeu_pd(&P.evaluation.environment.buoyancy_tau[3],
                _mm_add_pd(_mm_loadu_pd(&geometric[3]), r));
  r = _mm_loadu_pd(&w.center_b[0]);
  _mm_storeu_pd(&P.evaluation.environment.water.center_b[0], r);
  P.evaluation.environment.buoyancy_tau[5] = normal[2] + geometric[5];
  P.evaluation.environment.water.center_b[2] = w.center_b[2];
  std::copy(&w.inertia_O[0], &w.inertia_O[9],
            &P.evaluation.environment.water.inertia_O[0]);
  for (int32_T k{0}; k < 6; k++) {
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
  rhs_rigid_body_matrix(P.evaluation.context.geometry, P, Pk, m);
  normal[2] = m.mass_total * P.env.g;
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
  for (i = 0; i < 3; i++) {
    b_P[i] = (P.evaluation.context.R[3 * i] * 0.0 +
              P.evaluation.context.R[3 * i + 1] * 0.0) +
             P.evaluation.context.R[3 * i + 2] * normal[2];
    nd[i] = P.piston.front_position_b[i];
    nd[i + 3] = P.piston.rear_position_b[i];
  }
  normal[0] = -R_tmp_tmp;
  normal[1] = d6;
  normal[2] = d7;
  for (i = 0; i < 6; i++) {
    nu[i] = nd[i];
  }
  mixing = static_cast<real_T>(1.0 - geometric[6] <
                               P.piston.emerged_fraction_cutoff) *
           P.piston.max_force_N;
  force = mixing *
          muDoubleScalarMin(muDoubleScalarMax(values[11], 0.0),
                            P.piston.stroke_max_m) /
          P.piston.stroke_max_m;
  r = _mm_loadu_pd(&normal[0]);
  r = _mm_mul_pd(_mm_set1_pd(-force), r);
  _mm_storeu_pd(&F[0], r);
  _mm_storeu_pd(&nd[0], r);
  V = -force * d7;
  nd[2] = V;
  nd[3] = nu[1] * V - F[1] * nu[2];
  nd[4] = F[0] * nu[2] - nu[0] * V;
  nd[5] = nu[0] * F[1] - F[0] * nu[1];
  force = mixing *
          muDoubleScalarMin(muDoubleScalarMax(values[12], 0.0),
                            P.piston.stroke_max_m) /
          P.piston.stroke_max_m;
  mixing = nd[3];
  absxk = nd[4];
  t = nd[5];
  r = _mm_loadu_pd(&normal[0]);
  r = _mm_mul_pd(_mm_set1_pd(-force), r);
  _mm_storeu_pd(&F[0], r);
  r1 = _mm_loadu_pd(&nd[0]);
  _mm_storeu_pd(&nd[0], _mm_add_pd(r1, r));
  V = -force * d7;
  nd[2] += V;
  nd[3] = mixing + (V * nu[4] - F[1] * nu[5]);
  nd[4] = absxk + (F[0] * nu[5] - V * nu[3]);
  nd[5] = t + (F[1] * nu[3] - F[0] * nu[4]);
  rhs_force_propellers(state_data, values[2], values[8], P.env.rho,
                       P.geom.prop.length, P.geom.prop.housing_diameter,
                       P.geom.prop.diameter, P.fixed_prop, P.surface, P.prop,
                       P.prop_loss, P.transition, P.buoy, P.wave, P.evaluation,
                       b_time, nu);
  tau[3] = ((P.evaluation.environment.buoyancy_tau[3] +
             (m.center_of_gravity_b[1] * b_P[2] -
              b_P[1] * m.center_of_gravity_b[2])) +
            nd[3]) +
           nu[3];
  tau[4] = ((P.evaluation.environment.buoyancy_tau[4] +
             (b_P[0] * m.center_of_gravity_b[2] -
              m.center_of_gravity_b[0] * b_P[2])) +
            nd[4]) +
           nu[4];
  tau[5] = ((P.evaluation.environment.buoyancy_tau[5] +
             (m.center_of_gravity_b[0] * b_P[1] -
              b_P[0] * m.center_of_gravity_b[1])) +
            nd[5]) +
           nu[5];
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
  for (int32_T k{0}; k < 3; k++) {
    tau[k] =
        ((P.evaluation.environment.buoyancy_tau[k] + b_P[k]) + nd[k]) + nu[k];
    Pk[6 * k] = iv[3 * k];
    Pk[6 * k + 1] = iv[3 * k + 1];
    Pk[6 * k + 2] = iv[3 * k + 2];
  }
  Pk[18] = -0.0;
  Pk[24] = P.hydro.hull_damping_reference_b[2];
  Pk[30] = -P.hydro.hull_damping_reference_b[1];
  Pk[19] = -P.hydro.hull_damping_reference_b[2];
  Pk[25] = -0.0;
  Pk[31] = P.hydro.hull_damping_reference_b[0];
  for (i = 0; i < 6; i++) {
    Pk[6 * i + 3] = b_iv[3 * i];
    Pk[6 * i + 4] = b_iv[3 * i + 1];
    Pk[6 * i + 5] = b_iv[3 * i + 2];
  }
  //  只修正Z平移阻力这一行；X/Y和直接转动阻尼保持原定义。
  //  同一行同时用于速度与载荷平移，保证nu'*tau=-nu_local'*Dloc*nu_local<=0。
  Pk[20] = P.geom.hull.center_b[1];
  Pk[26] = -P.geom.hull.center_b[0];
  Pk[32] = 0.0;
  absxk = muDoubleScalarMin(muDoubleScalarMax(geometric[6], 0.0), 1.0);
  for (int32_T k{0}; k < 6; k++) {
    V = 0.0;
    for (i = 0; i < 6; i++) {
      V += Pk[k + 6 * i] * P.evaluation.context.nu_r[i];
    }
    nd[k] = muDoubleScalarAbs(V);
    nu[k] = 0.0;
  }
  if (P.hydro.directional_enable) {
    force = muDoubleScalarAbs(P.evaluation.context.nu_r[0]);
    mixing = muDoubleScalarMax(P.hydro.directional_reference_speed, 1.0E-6);
    nu[1] = (P.hydro.directional_matrix[0] * P.evaluation.context.nu_r[1] +
             P.hydro.directional_matrix[2] * P.evaluation.context.nu_r[5]) *
            force / mixing * geometric[6];
    nu[5] = (P.hydro.directional_matrix[1] * P.evaluation.context.nu_r[1] +
             P.hydro.directional_matrix[3] * P.evaluation.context.nu_r[5]) *
            force / mixing * geometric[6];
  }
  r = _mm_loadu_pd(&P.hydro.Dquad_diag[0]);
  r1 = _mm_loadu_pd(&nd[0]);
  r2 = _mm_loadu_pd(&P.hydro.Dlin_diag[0]);
  r3 = _mm_set1_pd(P.hydro.hull_damping_fraction);
  _mm_storeu_pd(&nd[0], _mm_mul_pd(r3, _mm_add_pd(r2, _mm_mul_pd(r, r1))));
  r = _mm_loadu_pd(&P.hydro.Dquad_diag[2]);
  r1 = _mm_loadu_pd(&nd[2]);
  r2 = _mm_loadu_pd(&P.hydro.Dlin_diag[2]);
  _mm_storeu_pd(&nd[2], _mm_mul_pd(r3, _mm_add_pd(r2, _mm_mul_pd(r, r1))));
  r = _mm_loadu_pd(&P.hydro.Dquad_diag[4]);
  r1 = _mm_loadu_pd(&nd[4]);
  r2 = _mm_loadu_pd(&P.hydro.Dlin_diag[4]);
  _mm_storeu_pd(&nd[4], _mm_mul_pd(r3, _mm_add_pd(r2, _mm_mul_pd(r, r1))));
  std::memset(&b_d[0], 0, 36U * sizeof(real_T));
  for (int32_T k{0}; k < 6; k++) {
    b_d[k + 6 * k] = nd[k];
  }
  for (i = 0; i < 6; i++) {
    for (int32_T k{0}; k < 6; k++) {
      V = 0.0;
      for (n = 0; n < 6; n++) {
        V += Pk[n + 6 * i] * b_d[n + 6 * k];
      }
      b_Pk[i + 6 * k] = V;
    }
  }
  for (i = 0; i < 6; i++) {
    for (int32_T k{0}; k < 6; k++) {
      V = 0.0;
      for (n = 0; n < 6; n++) {
        V += b_Pk[i + 6 * n] * Pk[n + 6 * k];
      }
      b_d[i + 6 * k] = V;
    }
  }
  for (i = 0; i <= 34; i += 2) {
    r = _mm_loadu_pd(&b_d[i]);
    _mm_storeu_pd(&b_d[i], _mm_mul_pd(_mm_mul_pd(_mm_set1_pd(absxk), r),
                                      _mm_set1_pd(-1.0)));
  }
  for (i = 0; i < 6; i++) {
    V = 0.0;
    for (int32_T k{0}; k < 6; k++) {
      V += b_d[i + 6 * k] * P.evaluation.context.nu_r[k];
    }
    tau[i] += V + nu[i];
  }
  std::copy(&state_data[0], &state_data[12], &tau_tmp[0]);
  auv_struts_compiled(
      tau_tmp, P.main_parameters.geom.front.arm,
      P.main_parameters.geom.rear.arm, P.main_parameters.env.rho,
      P.main_parameters.buoy.waterline_depth, P.main_parameters.surface.enable,
      P.main_parameters.transition.strut_drag_enable,
      P.main_parameters.transition.stowed_shield_enable,
      P.main_parameters.transition.strut_CD_axial,
      P.main_parameters.transition.strut_CD_normal_y,
      P.main_parameters.transition.strut_CD_normal_z,
      P.main_parameters.transition.strut_area_scale,
      P.main_parameters.fold.delta_min, P.main_parameters.fold.delta_max, a_nu,
      P.evaluation.context.nu_r, P.evaluation.context.geometry, nu);
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&nu[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&nu[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&nu[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
  rhs_force_side_wings(state_data, P.geom.midwing.span, P.geom.midwing.chord,
                       P.geom.midwing.thickness, P.midwing.area_each,
                       P.midwing.area_each_user_override, P.hydro.min_speed,
                       P.surface.enable, P.surface.foil_integration_enable,
                       P.surface.c_foil_strip_velocity_variation,
                       P.surface.foil_strip_enable,
                       P.surface.foil_quadrature_subdivisions,
                       P.buoy.waterline_depth, P.execution.side_hydro,
                       P.execution.side_parameters, P.evaluation.context, nu);
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&nu[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&nu[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&nu[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
  auv_main_force_compiled(
      tau_tmp, expl_temp.main_flap_deg, P.main_parameters.geom.front.wing.span,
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
      b_time, P.evaluation.context.R, a_nu, P.evaluation.context.nu_r,
      P.evaluation.context.geometry, P.evaluation.context.normal, q, nu);
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&nu[0]);
  r2 = _mm_loadu_pd(&b_expl_temp.momentum_wrench_b[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(_mm_add_pd(r, r1), r2));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&nu[2]);
  r2 = _mm_loadu_pd(&b_expl_temp.momentum_wrench_b[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(_mm_add_pd(r, r1), r2));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&nu[4]);
  r2 = _mm_loadu_pd(&b_expl_temp.momentum_wrench_b[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(_mm_add_pd(r, r1), r2));
  rhs_force_rudders(state_data, values[0], values[1], values[3], values[10], P,
                    nu);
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
  r1 = _mm_loadu_pd(&nu[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r2 = _mm_set1_pd(0.0);
  _mm_storeu_pd(&nd[0], r2);
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&nu[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  _mm_storeu_pd(&nd[2], r2);
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&nu[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
  _mm_storeu_pd(&nd[4], r2);
  if (P.air.enable) {
    mixing = P.air.reference_area * muDoubleScalarMax(1.0 - geometric[6], 0.0);
    //  AXIAL_DRAG_WRENCH 用等效迎流面积计算支柱、电机包络或空气阻力。
    b_P[0] = state_data[6] + (P.air.position_b[2] * state_data[10] -
                              P.air.position_b[1] * state_data[11]);
    b_P[1] = state_data[7] + (P.air.position_b[0] * state_data[11] -
                              P.air.position_b[2] * state_data[9]);
    b_P[2] = state_data[8] + (P.air.position_b[1] * state_data[9] -
                              P.air.position_b[0] * state_data[10]);
    force = 3.3121686421112381E-170;
    absxk = muDoubleScalarAbs(b_P[0]);
    if (absxk > 3.3121686421112381E-170) {
      V = 1.0;
      force = absxk;
    } else {
      t = absxk / 3.3121686421112381E-170;
      V = t * t;
    }
    absxk = muDoubleScalarAbs(b_P[1]);
    if (absxk > force) {
      t = force / absxk;
      V = V * t * t + 1.0;
      force = absxk;
    } else {
      t = absxk / force;
      V += t * t;
    }
    absxk = muDoubleScalarAbs(b_P[2]);
    if (absxk > force) {
      t = force / absxk;
      V = V * t * t + 1.0;
      force = absxk;
    } else {
      t = absxk / force;
      V += t * t;
    }
    V = force * muDoubleScalarSqrt(V);
    if ((mixing <= 0.0) || (V < 1.0E-9)) {
      for (int32_T k{0}; k < 6; k++) {
        nd[k] = 0.0;
      }
    } else {
      absxk = -0.5 * P.env.rho_air * P.air.CD * mixing * V;
      r = _mm_loadu_pd(&b_P[0]);
      r = _mm_mul_pd(_mm_set1_pd(absxk), r);
      _mm_storeu_pd(&b_P[0], r);
      _mm_storeu_pd(&nd[0], r);
      V = absxk * b_P[2];
      nd[2] = V;
      nd[3] = P.air.position_b[1] * V - b_P[1] * P.air.position_b[2];
      nd[4] = b_P[0] * P.air.position_b[2] - P.air.position_b[0] * V;
      nd[5] = P.air.position_b[0] * b_P[1] - b_P[0] * P.air.position_b[1];
    }
  }
  //  外载荷：原艇体系试验端口，加惯性系竖直方向的零均值持续小扰动。
  //  扰动作用于当前构型干艇重心；力矩关于O计一次，不直接修改状态或绘图数据。
  //  默认舱水保持干艇重心时，扰动也通过整艇重心，不额外施加绕重心力偶。
  //  参数与开关统一见P.test.vertical_disturbance；不随干湿/起滑状态切换。
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&nd[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&P.test.external_wrench_b[0]);
  _mm_storeu_pd(&nd[0], r);
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&nd[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&P.test.external_wrench_b[2]);
  _mm_storeu_pd(&nd[2], r);
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&nd[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&P.test.external_wrench_b[4]);
  _mm_storeu_pd(&nd[4], r);
  if (P.test.vertical_disturbance.enable &&
      (P.test.vertical_disturbance.amplitude_N > 0.0)) {
    absxk =
        P.test.vertical_disturbance.amplitude_N *
        muDoubleScalarSin(
            6.2831853071795862 * b_time / P.test.vertical_disturbance.period_s +
            0.017453292519943295 * P.test.vertical_disturbance.phase_deg);
    rhs_rigid_body_matrix(P.evaluation.context.geometry, P, Pk, m);
    V = absxk * P.evaluation.context.R[2];
    b_P[0] = V;
    nd[0] = P.test.external_wrench_b[0] + V;
    V = absxk * P.evaluation.context.R[5];
    b_P[1] = V;
    nd[1] = P.test.external_wrench_b[1] + V;
    V = absxk * P.evaluation.context.R[8];
    nd[2] = P.test.external_wrench_b[2] + V;
    nd[3] = P.test.external_wrench_b[3] +
            (m.center_of_gravity_b[1] * V - b_P[1] * m.center_of_gravity_b[2]);
    nd[4] = P.test.external_wrench_b[4] +
            (b_P[0] * m.center_of_gravity_b[2] - m.center_of_gravity_b[0] * V);
    nd[5] = P.test.external_wrench_b[5] + (m.center_of_gravity_b[0] * b_P[1] -
                                           b_P[0] * m.center_of_gravity_b[1]);
  }
  r = _mm_loadu_pd(&tau[0]);
  r1 = _mm_loadu_pd(&nd[0]);
  _mm_storeu_pd(&tau[0], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[2]);
  r1 = _mm_loadu_pd(&nd[2]);
  _mm_storeu_pd(&tau[2], _mm_add_pd(r, r1));
  r = _mm_loadu_pd(&tau[4]);
  r1 = _mm_loadu_pd(&nd[4]);
  _mm_storeu_pd(&tau[4], _mm_add_pd(r, r1));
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
      state_data, expl_temp, P.env.current_n, P.geom.hull.L, P.geom.hull.W,
      P.geom.hull.H, P.geom.hull.center_b, P.geom.main_wing_installation_deg,
      P.geom.lateral_symmetry_enable, P.geom.front.hinge_b,
      P.geom.front.secondary_hinge_b, P.geom.front.arm, P.geom.front.wing,
      P.geom.rear, P.geom.prop, P.geom.midwing, P.mass, P.midwing, P.fixed_prop,
      P.piston, P.rudder, P.fold, P.transition, P.flood, P.added_parameters,
      P.evaluation, c_expl_temp);
  std::copy(&c_expl_temp.M[0], &c_expl_temp.M[36], &M[0]);
  std::copy(&c_expl_temp.M[0], &c_expl_temp.M[36], &Pk[0]);
  coder::internal::chol(Pk, n);
  for (i = 0; i < 6; i++) {
    b_iv1[i] = static_cast<int8_T>(i + 7);
  }
  for (i = 0; i <= 34; i += 2) {
    r = _mm_loadu_pd(&c_expl_temp.MA_dot[i]);
    _mm_storeu_pd(&b_d[i], _mm_mul_pd(r, _mm_set1_pd(-1.0)));
  }
  a_nu[0] = -(c_expl_temp.current_b[2] * state_data[10] -
              c_expl_temp.current_b[1] * state_data[11]);
  a_nu[1] = -(c_expl_temp.current_b[0] * state_data[11] -
              c_expl_temp.current_b[2] * state_data[9]);
  a_nu[2] = -(c_expl_temp.current_b[1] * state_data[9] -
              c_expl_temp.current_b[0] * state_data[10]);
  a_nu[3] = 0.0;
  a_nu[4] = 0.0;
  a_nu[5] = 0.0;
  for (i = 0; i < 6; i++) {
    V = 0.0;
    mixing = 0.0;
    for (int32_T k{0}; k < 6; k++) {
      n = i + 6 * k;
      V += b_d[n] * c_expl_temp.nu_r[k];
      mixing += c_expl_temp.MA[n] * a_nu[k];
    }
    d_expl_temp[i] = mixing;
    nu[i] = c_expl_temp.tau_joint[i] + V;
  }
  for (i = 0; i <= 34; i += 2) {
    r = _mm_loadu_pd(&b_expl_temp.water_mass_configuration_rate[i]);
    _mm_storeu_pd(&b_d[i], _mm_mul_pd(r, _mm_set1_pd(-1.0)));
  }
  for (i = 0; i < 6; i++) {
    mixing = state_data[b_iv1[i] - 1];
    a_nu[i] = mixing;
    state[i] = mixing;
  }
  for (i = 0; i < 6; i++) {
    V = 0.0;
    mixing = 0.0;
    force = 0.0;
    for (int32_T k{0}; k < 6; k++) {
      n = i + 6 * k;
      V += b_d[n] * a_nu[k];
      force += c_expl_temp.CRB[n] * state[k];
      mixing += c_expl_temp.CA[n] * c_expl_temp.nu_r[k];
    }
    nu[i] = ((tau[i] + ((nu[i] + d_expl_temp[i]) + V)) - force) - mixing;
  }
  P.evaluation.context.fold_rates[0] = 0.0;
  P.evaluation.context.fold_rates[1] = 0.0;
  if (P.flood.internal.enable) {
    //  Newton equations of all water/body particles + one relative coordinate.
    //  For fixed volume the resulting 7x7 inertia is symmetric positive
    //  definite. Schur elimination uses the existing 6x6 solve, including when
    //  modal mass=0.
    b_rhs_cabin_longitudinal(
        state_data, state_size[0], P.env.rho, P.env.g, P.flood.internal.enable,
        P.flood.internal.slosh_enable, P.flood.internal.reference_center_b,
        P.flood.internal.damping_ratio, P.flood.internal.maximum_mass_fraction,
        P.flood.internal.fill_blend_fraction,
        P.flood.internal.minimum_frequency_rad_s,
        P.flood.internal.travel_fraction, P.flood.internal.stop_frequency_rad_s,
        P.flood.geometry.dimensions_m, P.flood.capacity_m3, e_expl_temp);
    mixing = 0.0;
    if (b_expl_temp.volume_rate_m3_s > 0.0) {
      //  Incoming water is assumed initially at rest relative to the tank. This
      //  dissipative mixing closure is distinct from a complete inlet CV model.
      mixing = b_expl_temp.volume_rate_m3_s /
               muDoubleScalarMax(state_data[12], P.flood.volume_tolerance_m3) *
               e_expl_temp.modal_velocity_m_s;
    }
    //  Generalized kinetic energy is .5*nu'*M*nu + mu*v*b'*nu + .5*mu*v^2.
    //  The last term also represents internal flow with zero centroid motion as
    //  the map saturates. Its positive metric avoids dividing by a vanishing
    //  map derivative; it is modal inertia, never added to the vessel mass.
    t = ((e_expl_temp.coordinate_jacobian *
              (P.env.g * P.evaluation.context.R[2] -
               (((e_expl_temp.center_b[1] * state_data[9] -
                  e_expl_temp.center_b[0] * state_data[10]) *
                     state_data[10] -
                 (e_expl_temp.center_b[0] * state_data[11] -
                  e_expl_temp.center_b[2] * state_data[9]) *
                     state_data[11]) +
                (state_data[8] * state_data[10] -
                 state_data[7] * state_data[11]))) -
          e_expl_temp.restoring_acceleration) -
         e_expl_temp.damping_acceleration) -
        mixing;
    if (e_expl_temp.mass_kg == 0.0) {
      t = -(P.flood.internal.inactive_return_rad_s *
            P.flood.internal.inactive_return_rad_s) *
              e_expl_temp.modal_coordinate_m -
          2.0 * P.flood.internal.inactive_return_rad_s *
              e_expl_temp.modal_velocity_m_s;
    }
    absxk = 2.0 * e_expl_temp.mass_kg;
    mixing = 0.0 * e_expl_temp.relative_velocity_m_s;
    normal[0] = absxk * (mixing * state_data[10] - mixing * state_data[11]);
    mixing *= state_data[9];
    normal[1] =
        absxk * (e_expl_temp.relative_velocity_m_s * state_data[11] - mixing);
    normal[2] =
        absxk * (mixing - e_expl_temp.relative_velocity_m_s * state_data[10]);
    force = e_expl_temp.coordinate_curvature_per_m *
            e_expl_temp.modal_velocity_m_s * e_expl_temp.modal_velocity_m_s;
    for (i = 0; i < 6; i++) {
      r = _mm_loadu_pd(&e_expl_temp.coupling_axis[0]);
      r1 = _mm_set1_pd(e_expl_temp.coupling_axis[i]);
      _mm_storeu_pd(&Pk[6 * i], _mm_mul_pd(r, r1));
      r = _mm_loadu_pd(&e_expl_temp.coupling_axis[2]);
      _mm_storeu_pd(&Pk[6 * i + 2], _mm_mul_pd(r, r1));
      r = _mm_loadu_pd(&e_expl_temp.coupling_axis[4]);
      _mm_storeu_pd(&Pk[6 * i + 4], _mm_mul_pd(r, r1));
    }
    for (i = 0; i <= 34; i += 2) {
      r = _mm_loadu_pd(&Pk[i]);
      r1 = _mm_loadu_pd(&M[i]);
      _mm_storeu_pd(
          &Pk[i],
          _mm_sub_pd(r1, _mm_mul_pd(_mm_set1_pd(e_expl_temp.mass_kg), r)));
    }
    for (i = 0; i < 6; i++) {
      for (int32_T k{0}; k < 6; k++) {
        n = k + 6 * i;
        b_Pk[n] = (Pk[n] + Pk[i + 6 * k]) / 2.0;
      }
    }
    __m128d r4;
    r = _mm_loadu_pd(&nu[0]);
    r1 = _mm_loadu_pd(&normal[0]);
    r2 = _mm_loadu_pd(&e_expl_temp.coupling_axis[0]);
    r3 = _mm_loadu_pd(&e_expl_temp.physical_axis[0]);
    r4 = _mm_set1_pd(e_expl_temp.mass_kg);
    _mm_storeu_pd(
        &nd[0],
        _mm_sub_pd(_mm_sub_pd(_mm_sub_pd(r, r1),
                              _mm_mul_pd(_mm_mul_pd(r4, r2), _mm_set1_pd(t))),
                   _mm_mul_pd(_mm_mul_pd(r4, r3), _mm_set1_pd(force))));
    nd[2] = ((nu[2] - normal[2]) -
             e_expl_temp.mass_kg * e_expl_temp.coupling_axis[2] * t) -
            e_expl_temp.mass_kg * e_expl_temp.physical_axis[2] * force;
    nd[3] = ((nu[3] - (e_expl_temp.center_b[1] * normal[2] -
                       normal[1] * e_expl_temp.center_b[2])) -
             e_expl_temp.mass_kg * e_expl_temp.coupling_axis[3] * t) -
            e_expl_temp.mass_kg * e_expl_temp.physical_axis[3] * force;
    nd[4] = ((nu[4] - (normal[0] * e_expl_temp.center_b[2] -
                       e_expl_temp.center_b[0] * normal[2])) -
             e_expl_temp.mass_kg * e_expl_temp.coupling_axis[4] * t) -
            e_expl_temp.mass_kg * e_expl_temp.physical_axis[4] * force;
    nd[5] = ((nu[5] - (e_expl_temp.center_b[0] * normal[1] -
                       normal[0] * e_expl_temp.center_b[1])) -
             e_expl_temp.mass_kg * e_expl_temp.coupling_axis[5] * t) -
            e_expl_temp.mass_kg * e_expl_temp.physical_axis[5] * force;
    coder::mldivide(b_Pk, nd);
    force = 0.0;
    for (i = 0; i < 6; i++) {
      force += e_expl_temp.coupling_axis[i] * nd[i];
    }
    force = t - force;
    if (e_expl_temp.mass_kg == 0.0) {
      force = t;
    }
    P.evaluation.context.fold_rates[0] = e_expl_temp.modal_velocity_m_s;
    P.evaluation.context.fold_rates[1] = force;
  } else {
    for (int32_T k{0}; k < 6; k++) {
      nd[k] = nu[k];
    }
    coder::mldivide(M, nd);
  }
  //  Quaternion integration remains well defined at Euler singularities.
  if (muDoubleScalarAbs(d_R_tmp_tmp) < 1.0E-10) {
    b_P[0] = rtNaN;
    b_P[1] = rtNaN;
    b_P[2] = rtNaN;
  } else {
    force = muDoubleScalarTan(state_data[4]);
    R_tmp[0] = 1.0;
    R_tmp[3] = c_R_tmp_tmp * force;
    R_tmp[6] = b_R_tmp_tmp * force;
    R_tmp[1] = 0.0;
    R_tmp[4] = b_R_tmp_tmp;
    R_tmp[7] = -c_R_tmp_tmp;
    R_tmp[2] = 0.0;
    R_tmp[5] = c_R_tmp_tmp / d_R_tmp_tmp;
    R_tmp[8] = b_R_tmp_tmp / d_R_tmp_tmp;
    V = state_data[9];
    mixing = state_data[10];
    force = state_data[11];
    r = _mm_loadu_pd(&R_tmp[0]);
    r = _mm_mul_pd(r, _mm_set1_pd(V));
    r1 = _mm_loadu_pd(&R_tmp[3]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(mixing));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&R_tmp[6]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(force));
    r = _mm_add_pd(r, r1);
    _mm_storeu_pd(&b_P[0], r);
    b_P[2] = (R_tmp[2] * V + R_tmp[5] * mixing) + R_tmp[8] * force;
  }
  R_tmp[0] = d;
  R_tmp[3] = d2;
  R_tmp[6] = d1;
  R_tmp[1] = d3;
  R_tmp[4] = d5;
  R_tmp[7] = d4;
  R_tmp[2] = -R_tmp_tmp;
  R_tmp[5] = d6;
  R_tmp[8] = d7;
  f_size[0] = 12;
  d = state_data[6];
  d1 = state_data[7];
  d2 = state_data[8];
  r = _mm_loadu_pd(&R_tmp[0]);
  r = _mm_mul_pd(r, _mm_set1_pd(d));
  r1 = _mm_loadu_pd(&R_tmp[3]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d1));
  r = _mm_add_pd(r, r1);
  r1 = _mm_loadu_pd(&R_tmp[6]);
  r1 = _mm_mul_pd(r1, _mm_set1_pd(d2));
  r = _mm_add_pd(r, r1);
  _mm_storeu_pd(&f_data[0], r);
  r = _mm_loadu_pd(&b_P[0]);
  _mm_storeu_pd(&f_data[3], r);
  f_data[2] = (R_tmp[2] * d + R_tmp[5] * d1) + R_tmp[8] * d2;
  f_data[5] = b_P[2];
  for (i = 0; i < 6; i++) {
    f_data[i + 6] = nd[i];
  }
  if (P.flood.enable) {
    f_size[0] = 14;
    f_data[12] = b_expl_temp.volume_rate_m3_s;
    f_data[13] = b_expl_temp.air_content_rate_m3_s;
  }
  if (P.flood.internal.enable) {
    i = f_size[0];
    f_size[0] += 4;
    f_data[i] = P.evaluation.context.fold_rates[0];
    f_data[i + 2] = b_expl_temp.pump_flow_rates_m3_s2[0];
    f_data[i + 1] = P.evaluation.context.fold_rates[1];
    f_data[i + 3] = b_expl_temp.pump_flow_rates_m3_s2[1];
  }
  if (P.flood.two_phase.enable) {
    i = f_size[0];
    f_size[0] += 4;
    f_data[i] = b_expl_temp.pump_two_phase_rate[0];
    f_data[i + 1] = b_expl_temp.pump_two_phase_rate[1];
    f_data[i + 2] = b_expl_temp.pump_two_phase_rate[2];
    f_data[i + 3] = b_expl_temp.pump_two_phase_rate[3];
  }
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
