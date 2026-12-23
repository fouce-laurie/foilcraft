//
// rhs_flood_system.cpp
//
// Code generation for function 'rhs_flood_system'
//

// Include files
#include "rhs_flood_system.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "auv_wave_compiled.h"
#include "rhs_flood_mass_properties.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void rhs_flood_system(const real_T state[14], real_T command_fold_front_deg,
                      real_T command_fold_rear_deg,
                      const real_T command_side_wing_rotation_deg[2],
                      real_T command_pump_front, real_T command_pump_rear,
                      real_T command_pump_front_enable,
                      real_T command_pump_rear_enable, const tc_struct_T &P,
                      real_T b_time, const hc_struct_T &w, jc_struct_T &f)
{
  static const char_T b_cv[8]{'d', 'i', 's', 'a', 'b', 'l', 'e', 'd'};
  real_T configuration_rate[36];
  real_T expl_temp[3];
  real_T force[3];
  real_T plus_tmp[3];
  real_T controls[2];
  real_T available;
  real_T exchange;
  real_T inside_head;
  real_T scale;
  real_T t;
  real_T width;
  int32_T i;
  boolean_T enabled[2];
  //  同一灌排水机构的流量/边界/动量闭合，不依赖整艇mode标签。
  //  参数：P.flood.*（总参数4.3节），P.env.rho/rho_air/g，P.wave.*，P.buoy.waterline_depth。
  //  水下满舱无气：不可压缩补水Qtop=sum(Qpump)，不因开泵而凭空产生空腔。
  //  上口露出后可补气；再次浸没时用等温困气+孔口进水/排水/冒泡的低阶近似。
  //  泵采用暂定有效流量，尚无扬程曲线、汽蚀、两相阻塞和吸水管路模型。
  //  仅上口自身动量暂忽略；两泵实际排水即计喷流，不乘顶部口空气接触比例。
  //  通气气量连续推进，压力由当前气量和气相容积计算，不因露出而重置。
  //  吸口含水只用准静态液面，不读取动态晃荡状态。
  //  质量随水量更新；惯性导数保留固定水量下的水形及等效中心构型变化，不再单独保留M_V*Vdot*nu。
  f.water = w;
  f.volume_rate_m3_s = 0.0;
  f.air_content_rate_m3_s = 0.0;
  f.top_flow_m3_s = 0.0;
  f.pump_flows_m3_s[0] = 0.0;
  f.pump_flows_m3_s[1] = 0.0;
  std::memset(&f.pump_wrenches_b[0], 0, 12U * sizeof(real_T));
  for (i = 0; i < 6; i++) {
    f.top_wrench_b[i] = 0.0;
    f.momentum_wrench_b[i] = 0.0;
  }
  std::memset(&configuration_rate[0], 0, 36U * sizeof(real_T));
  std::memset(&f.water_mass_matrix_rate[0], 0, 36U * sizeof(real_T));
  std::memset(&f.water_mass_configuration_rate[0], 0, 36U * sizeof(real_T));
  f.water_available = false;
  enabled[0] = (command_pump_front_enable != 0.0);
  enabled[1] = (command_pump_rear_enable != 0.0);
  f.vent_air_fraction = 0.0;
  f.pump_jet_weight = 0.0;
  f.top_momentum_ignored = true;
  f.air_pressure_Pa = P.flood.atmosphere_pressure_Pa;
  f.vent_wet_fraction = 0.0;
  f.pump_available[0] = false;
  f.pump_running[0] = false;
  f.pump_enabled[0] = enabled[0];
  f.pickup_wet_fraction[0] = 0.0;
  f.pump_available[1] = false;
  f.pump_running[1] = false;
  f.pump_enabled[1] = enabled[1];
  f.pickup_wet_fraction[1] = 0.0;
  f.vent_depth_m = 0.0;
  for (i = 0; i < 8; i++) {
    f.status[i] = b_cv[i];
  }
  if (P.flood.enable) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    hc_struct_T c_expl_temp;
    hc_struct_T d_expl_temp;
    real_T A;
    real_T air_void_tmp;
    real_T area;
    real_T depth;
    real_T inside_wet;
    real_T p_external;
    real_T pair;
    real_T top;
    real_T v_rate;
    real_T wet;
    boolean_T b_expl_temp;
    boolean_T exitg1;
    boolean_T guard1;
    boolean_T guard2;
    air_void_tmp = P.flood.capacity_m3 - w.volume_m3;
    A = muDoubleScalarMax(state[13], 0.0);
    r = _mm_loadu_pd(&P.evaluation.context.R[0]);
    r = _mm_mul_pd(r, _mm_set1_pd(P.flood.vent.position_b[0]));
    r1 = _mm_loadu_pd(&P.evaluation.context.R[3]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(P.flood.vent.position_b[1]));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&P.evaluation.context.R[6]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(P.flood.vent.position_b[2]));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&state[0]);
    r = _mm_add_pd(r1, r);
    _mm_storeu_pd(&force[0], r);
    force[2] =
        state[2] + ((P.flood.vent.position_b[0] * P.evaluation.context.R[2] +
                     P.flood.vent.position_b[1] * P.evaluation.context.R[5]) +
                    P.flood.vent.position_b[2] * P.evaluation.context.R[8]);
    auv_wave_compiled(force, b_time, P.buoy.waterline_depth, P.wave.height_m,
                      P.wave.period_s, P.wave.wavelength_m, P.wave.direction_n,
                      P.wave.phase0_rad, P.wave.reference_position_n,
                      P.wave.reference_time_s, width, available, scale,
                      exchange, t, inside_head, expl_temp);
    available = (P.evaluation.context.normal[0] * P.flood.vent.position_b[0] +
                 P.evaluation.context.normal[1] * P.flood.vent.position_b[1]) +
                P.evaluation.context.normal[2] * P.flood.vent.position_b[2];
    width =
        (P.evaluation.context.normal[0] * P.flood.vent.outward_normal_b[0] +
         P.evaluation.context.normal[1] * P.flood.vent.outward_normal_b[1]) +
        P.evaluation.context.normal[2] * P.flood.vent.outward_normal_b[2];
    depth = (state[2] + available) - exchange;
    width = muDoubleScalarMax(
        P.flood.vent.diameter_m *
            muDoubleScalarSqrt(muDoubleScalarMax(0.0, 1.0 - width * width)),
        P.flood.vent.boundary_width_m);
    wet = muDoubleScalarMin(muDoubleScalarMax(depth / width + 0.5, 0.0), 1.0);
    inside_head = available - w.surface_level_b;
    inside_wet = muDoubleScalarMin(
        muDoubleScalarMax(inside_head / width + 0.5, 0.0), 1.0);
    available = P.flood.vent.diameter_m / 2.0;
    area = 3.1415926535897931 * (available * available);
    if ((air_void_tmp <= P.flood.volume_tolerance_m3) &&
        (A <= P.flood.volume_tolerance_m3)) {
      b_expl_temp = true;
    } else {
      b_expl_temp = false;
    }
    //  露出前后均由同一气量求压；满舱无气相单独处理，避免除零。
    if (b_expl_temp) {
      width = P.flood.atmosphere_pressure_Pa;
    } else {
      width = P.flood.atmosphere_pressure_Pa * A /
              muDoubleScalarMax(air_void_tmp, P.flood.volume_tolerance_m3);
    }
    pair = muDoubleScalarMax(width, 0.0);
    width = P.env.rho * P.env.g;
    p_external =
        P.flood.atmosphere_pressure_Pa + width * muDoubleScalarMax(depth, 0.0);
    width = p_external - (pair + width * muDoubleScalarMax(inside_head, 0.0));
    if (muDoubleScalarAbs(width) < P.flood.pressure_tolerance_Pa) {
      width = 0.0;
    }
    if (width >= 0.0) {
      top = P.flood.vent.discharge_coefficient * area * wet *
            muDoubleScalarSqrt(2.0 * width / P.env.rho);
    } else {
      top = -P.flood.vent.discharge_coefficient * area * inside_wet *
            muDoubleScalarSqrt(-2.0 * width / P.env.rho);
    }
    //  上口内部连通气相时，保留水入/气出逆向交换的经验闭合；否则单压差孔口会人为困住顶端空气。
    exchange = P.flood.vent.counterflow_scale *
               P.flood.vent.discharge_coefficient * area * wet *
               (1.0 - inside_wet) *
               muDoubleScalarSqrt(2.0 * P.env.g *
                                  muDoubleScalarMax(-inside_head, 0.0));
    top += exchange;
    controls[0] = command_pump_front;
    controls[1] = command_pump_rear;
    for (i = 0; i < 2; i++) {
      t = muDoubleScalarMin(
          muDoubleScalarMax(
              (((P.evaluation.context.normal[0] *
                     P.flood.pumps.pickup_positions_b[3 * i] +
                 P.evaluation.context.normal[1] *
                     P.flood.pumps.pickup_positions_b[3 * i + 1]) +
                P.evaluation.context.normal[2] *
                    P.flood.pumps.pickup_positions_b[3 * i + 2]) -
               w.surface_level_b) /
                      P.flood.pumps.pickup_diameters_m[i] +
                  0.5,
              0.0),
          1.0);
      f.pickup_wet_fraction[i] = t;
      f.pump_flows_m3_s[i] = static_cast<real_T>(enabled[i]) * controls[i] *
                             P.flood.pumps.rated_flow_m3_s[i] * t;
    }
    if (w.volume_m3 <= P.flood.volume_tolerance_m3) {
      f.pump_flows_m3_s[0] = 0.0;
      f.pump_flows_m3_s[1] = 0.0;
    }
    //  上口完全浸没且满水时，泵抽多少水就补多少；压力亏损由泵/开口承担。
    //  有效流量已假定泵能克服所需压头；实际泵选型必须以扬程曲线校核。
    if (b_expl_temp && (wet >= 1.0)) {
      top = coder::b_sumColumnB(f.pump_flows_m3_s);
      v_rate = 0.0;
      f.air_content_rate_m3_s = 0.0;
      available =
          top / muDoubleScalarMax(P.flood.vent.discharge_coefficient * area,
                                  2.2204460492503131E-16);
      pair = p_external - P.env.rho / 2.0 * (available * available);
    } else {
      //  用户边界：上口全浸时只能补水/循环，不能靠泵净排空；部分露出时净排水最多为空气接触比例*泵流量。
      //  这是小阶边界闭合，不表示已辨识泵扬程或两相交换压损。
      if (wet > 0.0) {
        top = muDoubleScalarMax(top,
                                wet * coder::b_sumColumnB(f.pump_flows_m3_s));
      }
      width = coder::b_sumColumnB(f.pump_flows_m3_s);
      top = muDoubleScalarMin(top, width + air_void_tmp / P.flood.flow_guard_s);
      width += muDoubleScalarMax(-top, 0.0);
      available =
          w.volume_m3 / P.flood.flow_guard_s + muDoubleScalarMax(top, 0.0);
      if (width > available) {
        scale = available / width;
        r = _mm_loadu_pd(&f.pump_flows_m3_s[0]);
        _mm_storeu_pd(&f.pump_flows_m3_s[0], _mm_mul_pd(r, _mm_set1_pd(scale)));
        if (top < 0.0) {
          top *= scale;
        }
      }
      v_rate = top - coder::b_sumColumnB(f.pump_flows_m3_s);
      if (1.0 - wet > 0.0) {
        //  连续低阶通气：有限排水补气+气量松弛，不瞬时重写A或压力。
        width = -v_rate +
                (1.0 - wet) * (air_void_tmp - A) / P.flood.air_relaxation_s;
      } else {
        width = -muDoubleScalarMin(
            (P.flood.vent.discharge_coefficient * area * wet *
                 (1.0 - inside_wet) *
                 muDoubleScalarSqrt(
                     2.0 *
                     muDoubleScalarMax((pair - p_external) -
                                           P.flood.pressure_tolerance_Pa,
                                       0.0) /
                     P.env.rho_air) +
             exchange) *
                pair / P.flood.atmosphere_pressure_Pa,
            A / P.flood.flow_guard_s);
      }
      f.air_content_rate_m3_s =
          muDoubleScalarMax(width, -A / P.flood.flow_guard_s);
    }
    //  只保留双泵出口的相对水射流反作用；上口仅参与水量/气量，外载荷恒为0。
    //  不按mode、外部排口湿度关泵；无水/吸口干燥只抑制实际Q，不重写启停指令。
    available = P.flood.pumps.outlet_diameters_m[0] / 2.0;
    width = 3.1415926535897931 * (available * available);
    available = -P.env.rho * f.pump_flows_m3_s[0];
    r = _mm_mul_pd(
        _mm_set1_pd(available),
        _mm_div_pd(
            _mm_mul_pd(_mm_loadu_pd(&P.flood.pumps.outlet_directions_b[0]),
                       _mm_set1_pd(f.pump_flows_m3_s[0])),
            _mm_set1_pd(width)));
    _mm_storeu_pd(&force[0], r);
    _mm_storeu_pd(&f.pump_wrenches_b[0], r);
    t = available *
        (f.pump_flows_m3_s[0] * P.flood.pumps.outlet_directions_b[2] / width);
    f.pump_wrenches_b[2] = t;
    f.pump_wrenches_b[3] = P.flood.pumps.outlet_positions_b[1] * t -
                           force[1] * P.flood.pumps.outlet_positions_b[2];
    f.pump_wrenches_b[4] = force[0] * P.flood.pumps.outlet_positions_b[2] -
                           P.flood.pumps.outlet_positions_b[0] * t;
    f.pump_wrenches_b[5] = P.flood.pumps.outlet_positions_b[0] * force[1] -
                           force[0] * P.flood.pumps.outlet_positions_b[1];
    available = P.flood.pumps.outlet_diameters_m[1] / 2.0;
    width = 3.1415926535897931 * (available * available);
    available = -P.env.rho * f.pump_flows_m3_s[1];
    r = _mm_mul_pd(
        _mm_set1_pd(available),
        _mm_div_pd(
            _mm_mul_pd(_mm_loadu_pd(&P.flood.pumps.outlet_directions_b[3]),
                       _mm_set1_pd(f.pump_flows_m3_s[1])),
            _mm_set1_pd(width)));
    _mm_storeu_pd(&force[0], r);
    _mm_storeu_pd(&f.pump_wrenches_b[6], r);
    t = available *
        (f.pump_flows_m3_s[1] * P.flood.pumps.outlet_directions_b[5] / width);
    f.pump_wrenches_b[8] = t;
    f.pump_wrenches_b[9] = P.flood.pumps.outlet_positions_b[4] * t -
                           force[1] * P.flood.pumps.outlet_positions_b[5];
    f.pump_wrenches_b[10] = force[0] * P.flood.pumps.outlet_positions_b[5] -
                            P.flood.pumps.outlet_positions_b[3] * t;
    f.pump_wrenches_b[11] = force[1] * P.flood.pumps.outlet_positions_b[3] -
                            force[0] * P.flood.pumps.outlet_positions_b[4];
    //  水形随水量和艇体姿态变化的全导数；转动使艇体系重力方向变化。
    force[0] = -(P.evaluation.context.normal[2] * P.evaluation.context.nu[4] -
                 P.evaluation.context.normal[1] * P.evaluation.context.nu[5]);
    force[1] = -(P.evaluation.context.normal[0] * P.evaluation.context.nu[5] -
                 P.evaluation.context.normal[2] * P.evaluation.context.nu[3]);
    force[2] = -(P.evaluation.context.normal[1] * P.evaluation.context.nu[3] -
                 P.evaluation.context.normal[0] * P.evaluation.context.nu[4]);
    width = 57.295779513082323 *
            (P.flood.mass_rate_fd_s * P.evaluation.context.fold_rates[0]);
    area = command_fold_front_deg + width;
    available = 57.295779513082323 *
                (P.flood.mass_rate_fd_s * P.evaluation.context.fold_rates[1]);
    p_external = command_fold_rear_deg + available;
    exchange = command_fold_front_deg - width;
    available = command_fold_rear_deg - available;
    width = P.flood.mass_rate_fd_s * v_rate;
    scale = w.volume_m3 + width;
    width = w.volume_m3 - width;
    //  满/空舱的水形惯量与重力方向无关；水量及等效中心均不变时，原差分严格为零。
    guard1 = false;
    guard2 = false;
    if (((w.volume_m3 == 0.0) || (w.volume_m3 == P.flood.capacity_m3)) &&
        (v_rate == 0.0)) {
      if (!w.preserve_dry_cg) {
        std::memset(&f.water_mass_matrix_rate[0], 0, 36U * sizeof(real_T));
      } else {
        enabled[0] = (P.evaluation.context.fold_rates[0] == 0.0);
        enabled[1] = (P.evaluation.context.fold_rates[1] == 0.0);
        b_expl_temp = true;
        i = 0;
        exitg1 = false;
        while ((!exitg1) && (i < 2)) {
          if (!enabled[i]) {
            b_expl_temp = false;
            exitg1 = true;
          } else {
            i++;
          }
        }
        if (b_expl_temp) {
          std::memset(&f.water_mass_matrix_rate[0], 0, 36U * sizeof(real_T));
        } else {
          guard2 = true;
        }
      }
    } else {
      guard2 = true;
    }
    if (guard2) {
      real_T e_expl_temp[3];
      r = _mm_loadu_pd(&force[0]);
      r1 = _mm_set1_pd(P.flood.mass_rate_fd_s);
      r = _mm_mul_pd(r1, r);
      _mm_storeu_pd(&expl_temp[0], r);
      _mm_storeu_pd(
          &plus_tmp[0],
          _mm_add_pd(_mm_loadu_pd(&P.evaluation.context.normal[0]), r));
      t = P.flood.mass_rate_fd_s * force[2];
      expl_temp[2] = t;
      plus_tmp[2] = P.evaluation.context.normal[2] + t;
      e_expl_temp[0] = plus_tmp[0];
      e_expl_temp[1] = plus_tmp[1];
      e_expl_temp[2] = plus_tmp[2];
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
          P.mass.rear_wing, P.mass.prop, P.mass.hull_cg_b, P.midwing,
          P.fixed_prop, P.rudder, P.transition, P.flood,
          muDoubleScalarMin(muDoubleScalarMax(scale, 0.0), P.flood.capacity_m3),
          e_expl_temp, area, p_external, command_side_wing_rotation_deg,
          c_expl_temp);
      r = _mm_loadu_pd(&expl_temp[0]);
      _mm_storeu_pd(
          &expl_temp[0],
          _mm_sub_pd(_mm_loadu_pd(&P.evaluation.context.normal[0]), r));
      expl_temp[2] = P.evaluation.context.normal[2] - expl_temp[2];
      e_expl_temp[0] = expl_temp[0];
      e_expl_temp[1] = expl_temp[1];
      e_expl_temp[2] = expl_temp[2];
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
          P.mass.rear_wing, P.mass.prop, P.mass.hull_cg_b, P.midwing,
          P.fixed_prop, P.rudder, P.transition, P.flood,
          muDoubleScalarMin(muDoubleScalarMax(width, 0.0), P.flood.capacity_m3),
          e_expl_temp, exchange, available, command_side_wing_rotation_deg,
          d_expl_temp);
      if ((width < 0.0) || (width > P.flood.capacity_m3)) {
        for (i = 0; i <= 34; i += 2) {
          r = _mm_loadu_pd(&c_expl_temp.M[i]);
          _mm_storeu_pd(&f.water_mass_matrix_rate[i],
                        _mm_div_pd(_mm_sub_pd(r, _mm_loadu_pd(&w.M[i])), r1));
        }
      } else if ((scale < 0.0) || (scale > P.flood.capacity_m3)) {
        for (i = 0; i <= 34; i += 2) {
          r = _mm_loadu_pd(&d_expl_temp.M[i]);
          _mm_storeu_pd(&f.water_mass_matrix_rate[i],
                        _mm_div_pd(_mm_sub_pd(_mm_loadu_pd(&w.M[i]), r), r1));
        }
      } else {
        t = 2.0 * P.flood.mass_rate_fd_s;
        for (i = 0; i <= 34; i += 2) {
          r = _mm_loadu_pd(&c_expl_temp.M[i]);
          r1 = _mm_loadu_pd(&d_expl_temp.M[i]);
          _mm_storeu_pd(&f.water_mass_matrix_rate[i],
                        _mm_div_pd(_mm_sub_pd(r, r1), _mm_set1_pd(t)));
        }
      }
      //  完整导数仍供诊断；简化动力学使用固定V下姿态水形及收放等效中心变化的导数。
      scale = 3.3121686421112381E-170;
      width = muDoubleScalarAbs(force[0]);
      if (width > 3.3121686421112381E-170) {
        inside_head = 1.0;
        scale = width;
      } else {
        t = width / 3.3121686421112381E-170;
        inside_head = t * t;
      }
      width = muDoubleScalarAbs(force[1]);
      if (width > scale) {
        t = scale / width;
        inside_head = inside_head * t * t + 1.0;
        scale = width;
      } else {
        t = width / scale;
        inside_head += t * t;
      }
      width = muDoubleScalarAbs(force[2]);
      if (width > scale) {
        t = scale / width;
        inside_head = inside_head * t * t + 1.0;
        scale = width;
      } else {
        t = width / scale;
        inside_head += t * t;
      }
      inside_head = scale * muDoubleScalarSqrt(inside_head);
      if (inside_head > 0.0) {
        guard1 = true;
      } else if (w.preserve_dry_cg) {
        enabled[0] = (P.evaluation.context.fold_rates[0] != 0.0);
        enabled[1] = (P.evaluation.context.fold_rates[1] != 0.0);
        b_expl_temp = false;
        i = 0;
        exitg1 = false;
        while ((!exitg1) && (i < 2)) {
          if (enabled[i]) {
            b_expl_temp = true;
            exitg1 = true;
          } else {
            i++;
          }
        }
        if (b_expl_temp) {
          guard1 = true;
        }
      }
    }
    if (guard1) {
      if (v_rate == 0.0) {
        //  Same V, normals and commands as plus/minus above: reuse exact
        //  result.
        std::copy(&f.water_mass_matrix_rate[0], &f.water_mass_matrix_rate[36],
                  &configuration_rate[0]);
      } else {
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
            P.mass.rear_wing, P.mass.prop, P.mass.hull_cg_b, P.midwing,
            P.fixed_prop, P.rudder, P.transition, P.flood, w.volume_m3,
            plus_tmp, area, p_external, command_side_wing_rotation_deg,
            c_expl_temp);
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
            P.mass.rear_wing, P.mass.prop, P.mass.hull_cg_b, P.midwing,
            P.fixed_prop, P.rudder, P.transition, P.flood, w.volume_m3,
            expl_temp, exchange, available, command_side_wing_rotation_deg,
            d_expl_temp);
        t = 2.0 * P.flood.mass_rate_fd_s;
        for (i = 0; i <= 34; i += 2) {
          r = _mm_loadu_pd(&c_expl_temp.M[i]);
          r1 = _mm_loadu_pd(&d_expl_temp.M[i]);
          _mm_storeu_pd(&configuration_rate[i],
                        _mm_div_pd(_mm_sub_pd(r, r1), _mm_set1_pd(t)));
        }
      }
    }
    f.volume_rate_m3_s = v_rate;
    f.top_flow_m3_s = top;
    r = _mm_set1_pd(0.0);
    _mm_storeu_pd(&f.top_wrench_b[0], r);
    r1 = _mm_loadu_pd(&f.pump_wrenches_b[0]);
    r2 = _mm_loadu_pd(&f.pump_wrenches_b[6]);
    _mm_storeu_pd(&f.momentum_wrench_b[0], _mm_add_pd(r1, r2));
    _mm_storeu_pd(&f.top_wrench_b[2], r);
    r1 = _mm_loadu_pd(&f.pump_wrenches_b[2]);
    r2 = _mm_loadu_pd(&f.pump_wrenches_b[8]);
    _mm_storeu_pd(&f.momentum_wrench_b[2], _mm_add_pd(r1, r2));
    _mm_storeu_pd(&f.top_wrench_b[4], r);
    r1 = _mm_loadu_pd(&f.pump_wrenches_b[4]);
    r2 = _mm_loadu_pd(&f.pump_wrenches_b[10]);
    _mm_storeu_pd(&f.momentum_wrench_b[4], _mm_add_pd(r1, r2));
    std::copy(&configuration_rate[0], &configuration_rate[36],
              &f.water_mass_configuration_rate[0]);
    f.air_pressure_Pa = pair;
    f.vent_wet_fraction = wet;
    f.vent_air_fraction = 1.0 - wet;
    f.pump_jet_weight = 1.0;
    f.vent_depth_m = depth;
    f.water_available = (w.volume_m3 > P.flood.volume_tolerance_m3);
    b_expl_temp = (w.volume_m3 > P.flood.volume_tolerance_m3);
    f.pump_available[0] = (b_expl_temp && (f.pickup_wet_fraction[0] > 0.0));
    f.pump_running[0] = (f.pump_flows_m3_s[0] > 0.0);
    f.pump_available[1] = (b_expl_temp && (f.pickup_wet_fraction[1] > 0.0));
    f.pump_running[1] = (f.pump_flows_m3_s[1] > 0.0);
  }
}

// End of code generation (rhs_flood_system.cpp)
