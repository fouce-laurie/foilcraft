//
// rhs_flood_system.cpp
//
// Code generation for function 'rhs_flood_system'
//

// Include files
#include "rhs_flood_system.h"
#include "all.h"
#include "any1.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "auv_wave_compiled.h"
#include "norm.h"
#include "rhs_cabin_longitudinal.h"
#include "rhs_cabin_matrix_rate.h"
#include "rhs_flood_mass_properties.h"
#include "rhs_pump_inertia.h"
#include "rhs_pump_two_phase.h"
#include "rt_nonfinite.h"
#include "sum.h"
#include "sumMatrixIncludeNaN.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void rhs_flood_system(const real_T state_data[], int32_T state_size,
                      real_T command_fold_front_deg,
                      real_T command_fold_rear_deg,
                      const real_T command_side_wing_rotation_deg[2],
                      real_T command_pump_front, real_T command_pump_rear,
                      real_T command_pump_front_enable,
                      real_T command_pump_rear_enable, const bd_struct_T &P,
                      real_T b_time, const nc_struct_T &w, pc_struct_T &f)
{
  static const char_T b_cv[8]{'d', 'i', 's', 'a', 'b', 'l', 'e', 'd'};
  ec_struct_T c_expl_temp;
  real_T configuration_rate[36];
  real_T c_out[3];
  real_T expl_temp[3];
  real_T gas_force[3];
  real_T controls[2];
  real_T gas_out[2];
  real_T qrate[2];
  real_T exchange;
  real_T f_tmp_tmp;
  real_T h;
  real_T inside_head;
  real_T inside_wet;
  real_T slosh_displacement;
  real_T width;
  //  同一灌排水机构的流量/边界/动量闭合，不依赖整艇mode标签。
  //  参数：P.flood.*（总参数4.3节），P.env.rho/rho_air/g，P.wave.*，P.buoy.waterline_depth。
  //  水下满舱无气：不可压缩补水Qtop=sum(Qpump)，不因开泵而凭空产生空腔。
  //  上口露出后可补气；再次浸没时用等温困气+孔口进水/排水/冒泡的低阶近似。
  //  新模式用暂定等效压头/惯量计算流量动态，旧模式为直接有效流量；尚无实测扬程曲线/汽蚀模型。
  //  仅上口自身动量暂忽略；两泵实际排水即计喷流，不乘顶部口空气接触比例。
  //  通气气量连续推进，压力由当前气量和气相容积计算，不因露出而重置。
  //  吸口默认采用准静态液面；two_phase.slosh_surface_gain可加入待标定的纵向模态液面增量。
  //  质量随水量更新；新模式内部运动联立求解，旧模式保留姿态水形导数，均不单加M_V*Vdot*nu。
  f.water = w;
  f.volume_rate_m3_s = 0.0;
  f.air_content_rate_m3_s = 0.0;
  f.top_flow_m3_s = 0.0;
  gas_out[0] = 0.0;
  f.pump_flow_rates_m3_s2[0] = 0.0;
  f.pump_back_pressure_Pa[0] = 0.0;
  f.pump_inertance_Pa_s2_m3[0] = 0.0;
  f.pump_pressure_drive_Pa[0] = 0.0;
  f.pump_flows_m3_s[0] = 0.0;
  gas_out[1] = 0.0;
  f.pump_flow_rates_m3_s2[1] = 0.0;
  f.pump_back_pressure_Pa[1] = 0.0;
  f.pump_inertance_Pa_s2_m3[1] = 0.0;
  f.pump_pressure_drive_Pa[1] = 0.0;
  f.pump_flows_m3_s[1] = 0.0;
  std::memset(&f.pump_wrenches_b[0], 0, 12U * sizeof(real_T));
  for (int32_T i{0}; i < 6; i++) {
    f.top_wrench_b[i] = 0.0;
    f.momentum_wrench_b[i] = 0.0;
  }
  std::memset(&configuration_rate[0], 0, 36U * sizeof(real_T));
  std::memset(&f.water_mass_matrix_rate[0], 0, 36U * sizeof(real_T));
  std::memset(&f.water_mass_configuration_rate[0], 0, 36U * sizeof(real_T));
  f.water_available = false;
  f.pump_enabled[0] = (command_pump_front_enable != 0.0);
  f.pump_enabled[1] = (command_pump_rear_enable != 0.0);
  f.vent_air_fraction = 0.0;
  f.pump_jet_weight = 0.0;
  f.top_momentum_ignored = true;
  f_tmp_tmp = P.flood.atmosphere_pressure_Pa;
  f.air_pressure_Pa = P.flood.atmosphere_pressure_Pa;
  f.vent_wet_fraction = 0.0;
  f.pump_available[0] = false;
  f.pump_running[0] = false;
  f.pickup_wet_fraction[0] = 0.0;
  f.pump_available[1] = false;
  f.pump_running[1] = false;
  f.pickup_wet_fraction[1] = 0.0;
  f.vent_depth_m = 0.0;
  for (int32_T i{0}; i < 8; i++) {
    f.status[i] = b_cv[i];
  }
  f.pump_air_flows_m3_s[0] = 0.0;
  f.pump_air_content_out_m3_s[0] = 0.0;
  f.pump_air_fraction[0] = 0.0;
  f.pump_gas_memory[0] = 0.0;
  f.pump_priming[0] = 1.0;
  f.pump_head_multiplier[0] = 1.0;
  f.pump_gas_locked[0] = false;
  f.pump_air_flows_m3_s[1] = 0.0;
  f.pump_air_content_out_m3_s[1] = 0.0;
  f.pump_air_fraction[1] = 0.0;
  f.pump_gas_memory[1] = 0.0;
  f.pump_priming[1] = 1.0;
  f.pump_head_multiplier[1] = 1.0;
  f.pump_gas_locked[1] = false;
  f.pump_two_phase_rate[0] = 0.0;
  f.pump_two_phase_rate[1] = 0.0;
  f.pump_two_phase_rate[2] = 0.0;
  f.pump_two_phase_rate[3] = 0.0;
  std::memset(&f.pump_gas_wrenches_b[0], 0, 12U * sizeof(real_T));
  if (P.flood.enable) {
    __m128d r;
    __m128d r1;
    __m128d r2;
    real_T b_dv[6];
    real_T A;
    real_T air_rate;
    real_T area;
    real_T d;
    real_T depth;
    real_T p_external;
    real_T p_external_tmp;
    real_T pair;
    real_T top;
    real_T lower_flow[2];
    real_T lower_sum;
    real_T v_rate;
    real_T wet;
    boolean_T b_P[2];
    boolean_T b_expl_temp;
    air_rate = P.flood.capacity_m3 - w.volume_m3;
    A = muDoubleScalarMax(state_data[13], 0.0);
    r = _mm_loadu_pd(&state_data[0]);
    _mm_storeu_pd(&c_out[0], r);
    r1 = _mm_loadu_pd(&P.evaluation.context.R[0]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(P.flood.vent.position_b[0]));
    r2 = _mm_loadu_pd(&P.evaluation.context.R[3]);
    r2 = _mm_mul_pd(r2, _mm_set1_pd(P.flood.vent.position_b[1]));
    r1 = _mm_add_pd(r1, r2);
    r2 = _mm_loadu_pd(&P.evaluation.context.R[6]);
    r2 = _mm_mul_pd(r2, _mm_set1_pd(P.flood.vent.position_b[2]));
    r1 = _mm_add_pd(r1, r2);
    r = _mm_add_pd(r, r1);
    _mm_storeu_pd(&gas_force[0], r);
    d = state_data[2];
    c_out[2] = d;
    gas_force[2] =
        d + ((P.flood.vent.position_b[0] * P.evaluation.context.R[2] +
              P.flood.vent.position_b[1] * P.evaluation.context.R[5]) +
             P.flood.vent.position_b[2] * P.evaluation.context.R[8]);
    auv_wave_compiled(gas_force, b_time, P.buoy.waterline_depth,
                      P.wave.height_m, P.wave.period_s, P.wave.wavelength_m,
                      P.wave.direction_n, P.wave.phase0_rad,
                      P.wave.reference_position_n, P.wave.reference_time_s,
                      width, inside_head, h, inside_wet, slosh_displacement,
                      exchange, expl_temp);
    h = (P.evaluation.context.normal[0] * P.flood.vent.position_b[0] +
         P.evaluation.context.normal[1] * P.flood.vent.position_b[1]) +
        P.evaluation.context.normal[2] * P.flood.vent.position_b[2];
    width =
        (P.evaluation.context.normal[0] * P.flood.vent.outward_normal_b[0] +
         P.evaluation.context.normal[1] * P.flood.vent.outward_normal_b[1]) +
        P.evaluation.context.normal[2] * P.flood.vent.outward_normal_b[2];
    depth = (state_data[2] + h) - inside_wet;
    width = muDoubleScalarMax(
        P.flood.vent.diameter_m *
            muDoubleScalarSqrt(muDoubleScalarMax(0.0, 1.0 - width * width)),
        P.flood.vent.boundary_width_m);
    wet = muDoubleScalarMin(muDoubleScalarMax(depth / width + 0.5, 0.0), 1.0);
    inside_head = h - w.surface_level_b;
    inside_wet = muDoubleScalarMin(
        muDoubleScalarMax(inside_head / width + 0.5, 0.0), 1.0);
    exchange = P.flood.vent.diameter_m / 2.0;
    area = 3.1415926535897931 * (exchange * exchange);
    if ((air_rate <= P.flood.volume_tolerance_m3) &&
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
              muDoubleScalarMax(air_rate, P.flood.volume_tolerance_m3);
    }
    pair = muDoubleScalarMax(width, 0.0);
    p_external_tmp = P.env.rho * P.env.g;
    p_external = P.flood.atmosphere_pressure_Pa +
                 p_external_tmp * muDoubleScalarMax(depth, 0.0);
    width = p_external -
            (pair + p_external_tmp * muDoubleScalarMax(inside_head, 0.0));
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
    slosh_displacement = 0.0;
    if (P.flood.internal.enable &&
        (P.flood.two_phase.slosh_surface_gain != 0.0)) {
      tc_struct_T r3;
      b_rhs_cabin_longitudinal(
          state_data, state_size, P.env.rho, P.env.g, P.flood.internal.enable,
          P.flood.internal.slosh_enable, P.flood.internal.reference_center_b,
          P.flood.internal.damping_ratio,
          P.flood.internal.maximum_mass_fraction,
          P.flood.internal.fill_blend_fraction,
          P.flood.internal.minimum_frequency_rad_s,
          P.flood.internal.travel_fraction,
          P.flood.internal.stop_frequency_rad_s, P.flood.geometry.dimensions_m,
          P.flood.capacity_m3, r3);
      slosh_displacement = r3.displacement_m;
    }
    for (int32_T i{0}; i < 2; i++) {
      width = P.flood.pumps.pickup_positions_b[3 * i];
      h = ((P.evaluation.context.normal[0] * width +
            P.evaluation.context.normal[1] *
                P.flood.pumps.pickup_positions_b[3 * i + 1]) +
           P.evaluation.context.normal[2] *
               P.flood.pumps.pickup_positions_b[3 * i + 2]) -
          w.surface_level_b;
      if (P.flood.two_phase.enable) {
        h -= P.flood.two_phase.slosh_surface_gain * slosh_displacement *
             (width - P.flood.geometry.center_b[0]) /
             P.flood.geometry.dimensions_m[0];
      }
      d = muDoubleScalarMin(
          muDoubleScalarMax(h / P.flood.pumps.pickup_diameters_m[i] + 0.5, 0.0),
          1.0);
      f.pickup_wet_fraction[i] = d;
      if (P.flood.internal.enable && P.flood.internal.flow_enable) {
        f.pump_flows_m3_s[i] = muDoubleScalarMax(state_data[i + 16], 0.0) * d;
      } else {
        f.pump_flows_m3_s[i] = static_cast<real_T>(f.pump_enabled[i]) *
                               controls[i] * P.flood.pumps.rated_flow_m3_s[i] *
                               d;
      }
    }
    rhs_pump_two_phase(
        state_data, P.env.rho, P.env.rho_air, P.flood.two_phase.enable,
        P.flood.two_phase.background_air_fraction,
        P.flood.two_phase.lock_fraction, P.flood.two_phase.recovery_fraction,
        P.flood.two_phase.head_exponent, P.flood.two_phase.ingestion_time_s,
        P.flood.two_phase.purge_time_s, P.flood.two_phase.loss_time_s,
        P.flood.two_phase.reprime_time_s, P.flood.two_phase.reprime_enable,
        P.flood.two_phase.gas_head_scale,
        P.flood.two_phase.minimum_inertance_fraction,
        P.flood.atmosphere_pressure_Pa, P.flood.volume_tolerance_m3, controls,
        f.pump_enabled, f.pickup_wet_fraction, pair, c_expl_temp);
    if (c_expl_temp.enabled) {
      f.pump_flows_m3_s[0] = muDoubleScalarMax(state_data[16], 0.0) *
                             c_expl_temp.water_fraction[0] *
                             c_expl_temp.liquid_delivery_factor[0];
      f.pump_air_fraction[0] = c_expl_temp.inlet_air_fraction[0];
      f.pump_gas_memory[0] = c_expl_temp.gas_memory[0];
      f.pump_priming[0] = c_expl_temp.priming[0];
      f.pump_head_multiplier[0] = c_expl_temp.head_multiplier[0];
      f.pump_gas_locked[0] = c_expl_temp.gas_locked[0];
      f.pump_flows_m3_s[1] = muDoubleScalarMax(state_data[17], 0.0) *
                             c_expl_temp.water_fraction[1] *
                             c_expl_temp.liquid_delivery_factor[1];
      f.pump_air_fraction[1] = c_expl_temp.inlet_air_fraction[1];
      f.pump_gas_memory[1] = c_expl_temp.gas_memory[1];
      f.pump_priming[1] = c_expl_temp.priming[1];
      f.pump_head_multiplier[1] = c_expl_temp.head_multiplier[1];
      f.pump_gas_locked[1] = c_expl_temp.gas_locked[1];
      f.pump_two_phase_rate[0] = c_expl_temp.state_rate[0];
      f.pump_two_phase_rate[1] = c_expl_temp.state_rate[1];
      f.pump_two_phase_rate[2] = c_expl_temp.state_rate[2];
      f.pump_two_phase_rate[3] = c_expl_temp.state_rate[3];
    }
    if (w.volume_m3 <= P.flood.volume_tolerance_m3) {
      f.pump_flows_m3_s[0] = 0.0;
      f.pump_flows_m3_s[1] = 0.0;
    }
    //  上口完全浸没且满水时，泵抽多少水就补多少；压力亏损由泵/开口承担。
    //  有效流量已假定泵能克服所需压头；实际泵选型必须以扬程曲线校核。
    if (b_expl_temp && (wet >= 1.0)) {
      top = coder::sumColumnB(f.pump_flows_m3_s);
      v_rate = 0.0;
      air_rate = 0.0;
      exchange =
          top / muDoubleScalarMax(P.flood.vent.discharge_coefficient * area,
                                  2.2204460492503131E-16);
      pair = p_external - P.env.rho / 2.0 * (exchange * exchange);
    } else {
      //  用户边界：上口全浸时只能补水/循环，不能靠泵净排空；部分露出时净排水最多为空气接触比例*泵流量。
      //  这是小阶边界闭合，不表示已辨识泵扬程或两相交换压损。
      if (wet > 0.0) {
        top =
            muDoubleScalarMax(top, wet * coder::sumColumnB(f.pump_flows_m3_s));
      }
      width = coder::sumColumnB(f.pump_flows_m3_s);
      top = muDoubleScalarMin(top, width + air_rate / P.flood.flow_guard_s);
      width += muDoubleScalarMax(-top, 0.0);
      h = w.volume_m3 / P.flood.flow_guard_s + muDoubleScalarMax(top, 0.0);
      if (width > h) {
        width = h / width;
        r = _mm_loadu_pd(&f.pump_flows_m3_s[0]);
        _mm_storeu_pd(&f.pump_flows_m3_s[0], _mm_mul_pd(r, _mm_set1_pd(width)));
        if (top < 0.0) {
          top *= width;
        }
      }
      // Passive lower sea inlets.  The V15 reference model currently uses a
      // simple fixed orifice approximation until port geometry is measured.
      // Ports are placed at +/-0.35 cabin length, at the equivalent cabin
      // bottom, with 50 mm diameter and Cd=0.62.
      lower_sum = 0.0;
      for (int32_T j{0}; j < 2; j++) {
        real_T port_x = P.flood.geometry.center_b[0] +
                        ((j == 0) ? -0.35 : 0.35) *
                            P.flood.geometry.dimensions_m[0];
        real_T port_z = P.flood.geometry.center_b[2] +
                        0.5 * P.flood.geometry.dimensions_m[2];
        real_T port_depth = state_data[2] +
                            P.evaluation.context.normal[0] * port_x +
                            P.evaluation.context.normal[1] *
                                P.flood.geometry.center_b[1] +
                            P.evaluation.context.normal[2] * port_z;
        real_T port_head = P.evaluation.context.normal[0] * port_x +
                           P.evaluation.context.normal[1] *
                               P.flood.geometry.center_b[1] +
                           P.evaluation.context.normal[2] * port_z -
                           w.surface_level_b;
        real_T port_wet = muDoubleScalarMin(
            muDoubleScalarMax(0.5 + port_depth / 0.05, 0.0), 1.0);
        real_T dp = P.flood.atmosphere_pressure_Pa +
                    P.env.rho * P.env.g * muDoubleScalarMax(port_depth, 0.0) -
                    (pair + P.env.rho * P.env.g *
                               muDoubleScalarMax(port_head, 0.0));
        if (!f.pump_enabled[0] && !f.pump_enabled[1] && (port_wet > 0.0) &&
            (muDoubleScalarAbs(dp) > P.flood.pressure_tolerance_Pa)) {
          lower_flow[j] = (dp >= 0.0 ? 1.0 : -1.0) * 0.62 *
                          (3.1415926535897931 * 0.025 * 0.025) * port_wet *
                          muDoubleScalarSqrt(2.0 * muDoubleScalarAbs(dp) /
                                             P.env.rho);
        } else {
          lower_flow[j] = 0.0;
        }
        lower_sum += lower_flow[j];
      }
      v_rate = top + lower_sum - coder::sumColumnB(f.pump_flows_m3_s);
      v_rate = muDoubleScalarMin(
          muDoubleScalarMax(v_rate, -w.volume_m3 / P.flood.flow_guard_s),
          (P.flood.capacity_m3 - w.volume_m3) / P.flood.flow_guard_s);
      if (1.0 - wet > 0.0) {
        //  连续低阶通气：有限排水补气+气量松弛，不瞬时重写A或压力。
        width =
            -v_rate + (1.0 - wet) * (air_rate - A) / P.flood.air_relaxation_s;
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
      air_rate = muDoubleScalarMax(width, -A / P.flood.flow_guard_s);
    }
    if (P.flood.internal.enable && P.flood.internal.flow_enable) {
      rhs_pump_inertia(
          state_data, P.env.rho, P.env.g, P.env.rho_air,
          P.flood.internal.pump_head_m, P.flood.internal.pump_response_s,
          P.flood.internal.pump_linear_loss_fraction,
          P.flood.internal.dry_flow_decay_s, P.flood.two_phase,
          P.flood.capacity_m3, P.flood.atmosphere_pressure_Pa,
          P.flood.volume_tolerance_m3, P.flood.vent, P.flood.pumps,
          P.buoy.waterline_depth, P.wave, controls, f.pump_enabled,
          f.pickup_wet_fraction, pair, P.evaluation.context.normal,
          w.surface_level_b, b_time, qrate, f.pump_inertance_Pa_s2_m3,
          f.pump_pressure_drive_Pa, f.pump_back_pressure_Pa);
      //  Availability clipping removes hydraulic momentum memory as the supply
      //  vanishes; it never turns a dry pickup into a water source.
      for (int32_T i{0}; i < 2; i++) {
        width = muDoubleScalarMax(state_data[i + 16], 0.0);
        if ((!c_expl_temp.enabled) && (f.pump_flows_m3_s[i] < width)) {
          qrate[i] = muDoubleScalarMin(qrate[i],
                                       (f.pump_flows_m3_s[i] - width) /
                                           P.flood.internal.dry_flow_decay_s);
        }
        f.pump_flow_rates_m3_s2[i] = qrate[i];
      }
    }
    //  Pumped gas removes cabin air at inlet pressure; convert its volume to
    //  the outlet pressure isothermally. Memory states do not store extra fluid
    //  mass.
    controls[0] = 0.0;
    controls[1] = 0.0;
    if (c_expl_temp.enabled) {
      qrate[0] = muDoubleScalarMax(state_data[16], 0.0) *
                 c_expl_temp.inlet_air_fraction[0] * pair /
                 P.flood.atmosphere_pressure_Pa;
      qrate[1] = muDoubleScalarMax(state_data[17], 0.0) *
                 c_expl_temp.inlet_air_fraction[1] * pair /
                 P.flood.atmosphere_pressure_Pa;
      h = muDoubleScalarMax(A / P.flood.flow_guard_s + air_rate, 0.0);
      width = coder::sumColumnB(qrate);
      if (width > h) {
        r = _mm_loadu_pd(&qrate[0]);
        _mm_storeu_pd(
            &qrate[0],
            _mm_mul_pd(r, _mm_set1_pd(h / muDoubleScalarMax(
                                              width, 2.2204460492503131E-16))));
      }
      air_rate -= coder::sumColumnB(qrate);
      for (int32_T i{0}; i < 2; i++) {
        r = _mm_loadu_pd(&P.evaluation.context.R[0]);
        r = _mm_mul_pd(r, _mm_set1_pd(P.flood.pumps.outlet_positions_b[3 * i]));
        r1 = _mm_loadu_pd(&P.evaluation.context.R[3]);
        r1 = _mm_mul_pd(
            r1, _mm_set1_pd(P.flood.pumps.outlet_positions_b[3 * i + 1]));
        r = _mm_add_pd(r, r1);
        r1 = _mm_loadu_pd(&P.evaluation.context.R[6]);
        r1 = _mm_mul_pd(
            r1, _mm_set1_pd(P.flood.pumps.outlet_positions_b[3 * i + 2]));
        r = _mm_add_pd(r, r1);
        r1 = _mm_loadu_pd(&c_out[0]);
        r = _mm_add_pd(r1, r);
        _mm_storeu_pd(&gas_force[0], r);
        gas_force[2] =
            c_out[2] + ((P.evaluation.context.R[2] *
                             P.flood.pumps.outlet_positions_b[3 * i] +
                         P.evaluation.context.R[5] *
                             P.flood.pumps.outlet_positions_b[3 * i + 1]) +
                        P.evaluation.context.R[8] *
                            P.flood.pumps.outlet_positions_b[3 * i + 2]);
        auv_wave_compiled(gas_force, b_time, P.buoy.waterline_depth,
                          P.wave.height_m, P.wave.period_s, P.wave.wavelength_m,
                          P.wave.direction_n, P.wave.phase0_rad,
                          P.wave.reference_position_n, P.wave.reference_time_s,
                          width, inside_head, h, inside_wet, slosh_displacement,
                          exchange, expl_temp);
        d = f_tmp_tmp +
            p_external_tmp *
                muDoubleScalarMax(
                    (state_data[2] +
                     ((P.evaluation.context.normal[0] *
                           P.flood.pumps.outlet_positions_b[3 * i] +
                       P.evaluation.context.normal[1] *
                           P.flood.pumps.outlet_positions_b[3 * i + 1]) +
                      P.evaluation.context.normal[2] *
                          P.flood.pumps.outlet_positions_b[3 * i + 2])) -
                        inside_wet,
                    0.0);
        controls[i] = d;
        gas_out[i] = qrate[i] * f_tmp_tmp / d;
      }
      f.pump_air_flows_m3_s[0] = gas_out[0];
      f.pump_air_content_out_m3_s[0] = qrate[0];
      f.pump_air_flows_m3_s[1] = gas_out[1];
      f.pump_air_content_out_m3_s[1] = qrate[1];
    }
    //  只保留双泵出口的相对水射流反作用；上口仅参与水量/气量，外载荷恒为0。
    //  不按mode、外部排口湿度关泵；无水/吸口干燥只抑制实际Q，不重写启停指令。
    exchange = P.flood.pumps.outlet_diameters_m[0] / 2.0;
    h = 3.1415926535897931 * (exchange * exchange);
    width = 0.0;
    if (P.flood.two_phase.gas_jet_enable) {
      width = gas_out[0];
    }
    inside_head = f.pump_flows_m3_s[0] + width;
    exchange = -P.env.rho * f.pump_flows_m3_s[0];
    width *= -P.env.rho_air * controls[0] / P.flood.atmosphere_pressure_Pa;
    r = _mm_div_pd(
        _mm_mul_pd(_mm_loadu_pd(&P.flood.pumps.outlet_directions_b[0]),
                   _mm_set1_pd(inside_head)),
        _mm_set1_pd(h));
    r1 = _mm_mul_pd(_mm_set1_pd(width), r);
    _mm_storeu_pd(&gas_force[0], r1);
    r = _mm_add_pd(_mm_mul_pd(_mm_set1_pd(exchange), r), r1);
    _mm_storeu_pd(&c_out[0], r);
    _mm_storeu_pd(&f.pump_gas_wrenches_b[0], r1);
    _mm_storeu_pd(&f.pump_wrenches_b[0], r);
    d = P.flood.pumps.outlet_directions_b[2] * inside_head / h;
    width *= d;
    d = exchange * d + width;
    f.pump_gas_wrenches_b[2] = width;
    f.pump_wrenches_b[2] = d;
    f.pump_gas_wrenches_b[3] =
        P.flood.pumps.outlet_positions_b[1] * width -
        gas_force[1] * P.flood.pumps.outlet_positions_b[2];
    f.pump_gas_wrenches_b[4] =
        gas_force[0] * P.flood.pumps.outlet_positions_b[2] -
        P.flood.pumps.outlet_positions_b[0] * width;
    f.pump_gas_wrenches_b[5] =
        P.flood.pumps.outlet_positions_b[0] * gas_force[1] -
        gas_force[0] * P.flood.pumps.outlet_positions_b[1];
    f.pump_wrenches_b[3] = P.flood.pumps.outlet_positions_b[1] * d -
                           c_out[1] * P.flood.pumps.outlet_positions_b[2];
    f.pump_wrenches_b[4] = c_out[0] * P.flood.pumps.outlet_positions_b[2] -
                           P.flood.pumps.outlet_positions_b[0] * d;
    f.pump_wrenches_b[5] = P.flood.pumps.outlet_positions_b[0] * c_out[1] -
                           c_out[0] * P.flood.pumps.outlet_positions_b[1];
    exchange = P.flood.pumps.outlet_diameters_m[1] / 2.0;
    h = 3.1415926535897931 * (exchange * exchange);
    width = 0.0;
    if (P.flood.two_phase.gas_jet_enable) {
      width = gas_out[1];
    }
    inside_head = f.pump_flows_m3_s[1] + width;
    exchange = -P.env.rho * f.pump_flows_m3_s[1];
    width *= -P.env.rho_air * controls[1] / P.flood.atmosphere_pressure_Pa;
    r = _mm_div_pd(
        _mm_mul_pd(_mm_loadu_pd(&P.flood.pumps.outlet_directions_b[3]),
                   _mm_set1_pd(inside_head)),
        _mm_set1_pd(h));
    r1 = _mm_mul_pd(_mm_set1_pd(width), r);
    _mm_storeu_pd(&gas_force[0], r1);
    r = _mm_add_pd(_mm_mul_pd(_mm_set1_pd(exchange), r), r1);
    _mm_storeu_pd(&c_out[0], r);
    _mm_storeu_pd(&f.pump_gas_wrenches_b[6], r1);
    _mm_storeu_pd(&f.pump_wrenches_b[6], r);
    d = P.flood.pumps.outlet_directions_b[5] * inside_head / h;
    width *= d;
    d = exchange * d + width;
    f.pump_gas_wrenches_b[8] = width;
    f.pump_wrenches_b[8] = d;
    f.pump_gas_wrenches_b[9] =
        P.flood.pumps.outlet_positions_b[4] * width -
        gas_force[1] * P.flood.pumps.outlet_positions_b[5];
    f.pump_gas_wrenches_b[10] =
        gas_force[0] * P.flood.pumps.outlet_positions_b[5] -
        P.flood.pumps.outlet_positions_b[3] * width;
    f.pump_gas_wrenches_b[11] =
        gas_force[1] * P.flood.pumps.outlet_positions_b[3] -
        gas_force[0] * P.flood.pumps.outlet_positions_b[4];
    f.pump_wrenches_b[9] = P.flood.pumps.outlet_positions_b[4] * d -
                           c_out[1] * P.flood.pumps.outlet_positions_b[5];
    f.pump_wrenches_b[10] = c_out[0] * P.flood.pumps.outlet_positions_b[5] -
                            P.flood.pumps.outlet_positions_b[3] * d;
    f.pump_wrenches_b[11] = c_out[1] * P.flood.pumps.outlet_positions_b[3] -
                            c_out[0] * P.flood.pumps.outlet_positions_b[4];
    //  水形随水量和艇体姿态变化的全导数；转动使艇体系重力方向变化。
    c_out[0] = -(P.evaluation.context.normal[2] * P.evaluation.context.nu[4] -
                 P.evaluation.context.normal[1] * P.evaluation.context.nu[5]);
    c_out[1] = -(P.evaluation.context.normal[0] * P.evaluation.context.nu[5] -
                 P.evaluation.context.normal[2] * P.evaluation.context.nu[3]);
    c_out[2] = -(P.evaluation.context.normal[1] * P.evaluation.context.nu[3] -
                 P.evaluation.context.normal[0] * P.evaluation.context.nu[4]);
    width = 57.295779513082323 *
            (P.flood.mass_rate_fd_s * P.evaluation.context.fold_rates[0]);
    exchange = command_fold_front_deg + width;
    h = 57.295779513082323 *
        (P.flood.mass_rate_fd_s * P.evaluation.context.fold_rates[1]);
    inside_wet = command_fold_rear_deg + h;
    slosh_displacement = command_fold_front_deg - width;
    h = command_fold_rear_deg - h;
    width = P.flood.mass_rate_fd_s * v_rate;
    inside_head = w.volume_m3 + width;
    width = w.volume_m3 - width;
    //  满/空舱的水形惯量与重力方向无关；水量及等效中心均不变时，原差分严格为零。
    if (((w.volume_m3 == 0.0) || (w.volume_m3 == P.flood.capacity_m3)) &&
        (v_rate == 0.0)) {
      if (!w.preserve_dry_cg) {
        b_expl_temp = true;
      } else {
        b_P[0] = (P.evaluation.context.fold_rates[0] == 0.0);
        b_P[1] = (P.evaluation.context.fold_rates[1] == 0.0);
        if (coder::all(b_P)) {
          b_expl_temp = true;
        } else {
          b_expl_temp = false;
        }
      }
    } else {
      b_expl_temp = false;
    }
    if (P.flood.internal.enable) {
      rhs_cabin_matrix_rate(
          state_data, state_size, P.env.rho, P.env.g, P.flood.internal.enable,
          P.flood.internal.slosh_enable, P.flood.internal.reference_center_b,
          P.flood.internal.damping_ratio,
          P.flood.internal.maximum_mass_fraction,
          P.flood.internal.fill_blend_fraction,
          P.flood.internal.minimum_frequency_rad_s,
          P.flood.internal.travel_fraction,
          P.flood.internal.stop_frequency_rad_s, P.flood.geometry.dimensions_m,
          P.flood.capacity_m3, P.flood.mass_rate_fd_s, v_rate,
          f.water_mass_matrix_rate);
      //  Longitudinal mass motion is solved jointly with body acceleration. Its
      //  convective terms are supplied once by auv_cabin_coupled_solve.
    } else if (b_expl_temp) {
      std::memset(&f.water_mass_matrix_rate[0], 0, 36U * sizeof(real_T));
    } else {
      nc_struct_T d_expl_temp;
      nc_struct_T e_expl_temp;
      real_T b_gas_force[3];
      boolean_T guard1;
      r = _mm_loadu_pd(&c_out[0]);
      r1 = _mm_set1_pd(P.flood.mass_rate_fd_s);
      r = _mm_mul_pd(r1, r);
      _mm_storeu_pd(&gas_force[0], r);
      _mm_storeu_pd(
          &expl_temp[0],
          _mm_add_pd(_mm_loadu_pd(&P.evaluation.context.normal[0]), r));
      d = P.flood.mass_rate_fd_s * c_out[2];
      gas_force[2] = d;
      expl_temp[2] = P.evaluation.context.normal[2] + d;
      b_gas_force[0] = expl_temp[0];
      b_gas_force[1] = expl_temp[1];
      b_gas_force[2] = expl_temp[2];
      rhs_flood_mass_properties(
          state_data, state_size, P.env.rho, P.env.g,
          P.geom.main_wing_installation_deg, P.geom.front.hinge_b,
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
          muDoubleScalarMin(muDoubleScalarMax(inside_head, 0.0),
                            P.flood.capacity_m3),
          b_gas_force, exchange, inside_wet, command_side_wing_rotation_deg,
          d_expl_temp);
      r = _mm_loadu_pd(&gas_force[0]);
      _mm_storeu_pd(
          &gas_force[0],
          _mm_sub_pd(_mm_loadu_pd(&P.evaluation.context.normal[0]), r));
      gas_force[2] = P.evaluation.context.normal[2] - gas_force[2];
      b_gas_force[0] = gas_force[0];
      b_gas_force[1] = gas_force[1];
      b_gas_force[2] = gas_force[2];
      rhs_flood_mass_properties(
          state_data, state_size, P.env.rho, P.env.g,
          P.geom.main_wing_installation_deg, P.geom.front.hinge_b,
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
          b_gas_force, slosh_displacement, h, command_side_wing_rotation_deg,
          e_expl_temp);
      if ((width < 0.0) || (width > P.flood.capacity_m3)) {
        for (int32_T i{0}; i <= 34; i += 2) {
          r = _mm_loadu_pd(&d_expl_temp.M[i]);
          _mm_storeu_pd(&f.water_mass_matrix_rate[i],
                        _mm_div_pd(_mm_sub_pd(r, _mm_loadu_pd(&w.M[i])), r1));
        }
      } else if ((inside_head < 0.0) || (inside_head > P.flood.capacity_m3)) {
        for (int32_T i{0}; i <= 34; i += 2) {
          r = _mm_loadu_pd(&e_expl_temp.M[i]);
          _mm_storeu_pd(&f.water_mass_matrix_rate[i],
                        _mm_div_pd(_mm_sub_pd(_mm_loadu_pd(&w.M[i]), r), r1));
        }
      } else {
        d = 2.0 * P.flood.mass_rate_fd_s;
        for (int32_T i{0}; i <= 34; i += 2) {
          r = _mm_loadu_pd(&d_expl_temp.M[i]);
          r1 = _mm_loadu_pd(&e_expl_temp.M[i]);
          _mm_storeu_pd(&f.water_mass_matrix_rate[i],
                        _mm_div_pd(_mm_sub_pd(r, r1), _mm_set1_pd(d)));
        }
      }
      //  完整导数仍供诊断；简化动力学使用固定V下姿态水形及收放等效中心变化的导数。
      guard1 = false;
      if (coder::b_norm(c_out) > 0.0) {
        guard1 = true;
      } else if (w.preserve_dry_cg) {
        b_P[0] = (P.evaluation.context.fold_rates[0] != 0.0);
        b_P[1] = (P.evaluation.context.fold_rates[1] != 0.0);
        if (coder::any(b_P)) {
          guard1 = true;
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
              state_data, state_size, P.env.rho, P.env.g,
              P.geom.main_wing_installation_deg, P.geom.front.hinge_b,
              P.geom.front.secondary_hinge_b, P.geom.front.arm.L,
              P.geom.front.arm.zero_angle, P.geom.front.wing.half_span,
              P.geom.front.wing.offset_tip_b,
              P.geom.front.wing.offset_tip_local,
              P.geom.front.wing.chord_follows_arm, P.geom.rear.hinge_b,
              P.geom.rear.secondary_hinge_b, P.geom.rear.arm.L,
              P.geom.rear.arm.zero_angle, P.geom.rear.wing,
              P.geom.prop.offset_rear_tip_b, P.geom.prop.offset_rear_tip_local,
              P.mass.hull, P.mass.front_arm, P.mass.front_wing, P.mass.rear_arm,
              P.mass.rear_wing, P.mass.prop, P.mass.hull_cg_b, P.midwing,
              P.fixed_prop, P.rudder, P.transition, P.flood, w.volume_m3,
              expl_temp, exchange, inside_wet, command_side_wing_rotation_deg,
              d_expl_temp);
          rhs_flood_mass_properties(
              state_data, state_size, P.env.rho, P.env.g,
              P.geom.main_wing_installation_deg, P.geom.front.hinge_b,
              P.geom.front.secondary_hinge_b, P.geom.front.arm.L,
              P.geom.front.arm.zero_angle, P.geom.front.wing.half_span,
              P.geom.front.wing.offset_tip_b,
              P.geom.front.wing.offset_tip_local,
              P.geom.front.wing.chord_follows_arm, P.geom.rear.hinge_b,
              P.geom.rear.secondary_hinge_b, P.geom.rear.arm.L,
              P.geom.rear.arm.zero_angle, P.geom.rear.wing,
              P.geom.prop.offset_rear_tip_b, P.geom.prop.offset_rear_tip_local,
              P.mass.hull, P.mass.front_arm, P.mass.front_wing, P.mass.rear_arm,
              P.mass.rear_wing, P.mass.prop, P.mass.hull_cg_b, P.midwing,
              P.fixed_prop, P.rudder, P.transition, P.flood, w.volume_m3,
              gas_force, slosh_displacement, h, command_side_wing_rotation_deg,
              e_expl_temp);
          d = 2.0 * P.flood.mass_rate_fd_s;
          for (int32_T i{0}; i <= 34; i += 2) {
            r = _mm_loadu_pd(&d_expl_temp.M[i]);
            r1 = _mm_loadu_pd(&e_expl_temp.M[i]);
            _mm_storeu_pd(&configuration_rate[i],
                          _mm_div_pd(_mm_sub_pd(r, r1), _mm_set1_pd(d)));
          }
        }
      }
    }
    f.volume_rate_m3_s = v_rate;
    f.air_content_rate_m3_s = air_rate;
    f.top_flow_m3_s = top;
    coder::sum(f.pump_wrenches_b, b_dv);
    for (int32_T i{0}; i < 6; i++) {
      f.top_wrench_b[i] = 0.0;
      f.momentum_wrench_b[i] = b_dv[i];
    }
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
    f.pump_running[0] = ((f.pump_flows_m3_s[0] > 0.0) || (gas_out[0] > 0.0));
    f.pump_available[1] = (b_expl_temp && (f.pickup_wet_fraction[1] > 0.0));
    f.pump_running[1] = ((f.pump_flows_m3_s[1] > 0.0) || (gas_out[1] > 0.0));
  }
}

// End of code generation (rhs_flood_system.cpp)
