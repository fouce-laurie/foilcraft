//
// rhs_pump_inertia.cpp
//
// Code generation for function 'rhs_pump_inertia'
//

// Include files
#include "rhs_pump_inertia.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "auv_wave_compiled.h"
#include "rhs_pump_two_phase.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "mwmathutil.h"
#include <emmintrin.h>

// Function Definitions
void rhs_pump_inertia(
    const real_T state_data[], real_T P_env_rho, real_T P_env_g,
    real_T P_env_rho_air, const real_T P_flood_internal_pump_head_m[2],
    const real_T c_P_flood_internal_pump_respons[2],
    real_T c_P_flood_internal_pump_linear_,
    real_T c_P_flood_internal_dry_flow_dec,
    const cb_struct_T &P_flood_two_phase, real_T P_flood_capacity_m3,
    real_T P_flood_atmosphere_pressure_Pa, real_T P_flood_volume_tolerance_m3,
    const eb_struct_T &P_flood_vent, const jc_struct_T &P_flood_pumps,
    real_T P_buoy_waterline_depth, const kb_struct_T &P_wave,
    const real_T controls[2], const boolean_T enabled[2],
    const real_T pickup_wet[2], real_T pair, const real_T normal[3],
    real_T level, real_T b_time, real_T rate[2],
    real_T detail_inertance_Pa_s2_m3[2], real_T detail_pressure_drive_Pa[2],
    real_T detail_back_pressure_Pa[2])
{
  ec_struct_T expl_temp;
  real_T c_R_tmp[9];
  real_T state[3];
  real_T q[2];
  real_T R_tmp;
  real_T R_tmp_tmp;
  real_T b_R_tmp;
  real_T d;
  real_T loss;
  real_T nominal;
  real_T suction_weight;
  real_T u;
  real_T x_tmp;
  boolean_T phase_enabled;
  //  Siddall-inspired unsteady water inertia with a provisional equivalent pump
  //  pressure/loss curve. Effective inertia includes unresolved motor response.
  //  This is NOT the compressed-gas model and does not resolve pipe-wall loads.
  rhs_pump_two_phase(
      state_data, P_env_rho, P_env_rho_air, P_flood_two_phase.enable,
      P_flood_two_phase.background_air_fraction,
      P_flood_two_phase.lock_fraction, P_flood_two_phase.recovery_fraction,
      P_flood_two_phase.head_exponent, P_flood_two_phase.ingestion_time_s,
      P_flood_two_phase.purge_time_s, P_flood_two_phase.loss_time_s,
      P_flood_two_phase.reprime_time_s, P_flood_two_phase.reprime_enable,
      P_flood_two_phase.gas_head_scale,
      P_flood_two_phase.minimum_inertance_fraction,
      P_flood_atmosphere_pressure_Pa, P_flood_volume_tolerance_m3, controls,
      enabled, pickup_wet, pair, expl_temp);
  phase_enabled = expl_temp.enabled;
  q[0] = muDoubleScalarMax(state_data[16], 0.0);
  q[1] = muDoubleScalarMax(state_data[17], 0.0);
  u = muDoubleScalarCos(state_data[5]);
  suction_weight = muDoubleScalarSin(state_data[4]);
  nominal = muDoubleScalarCos(state_data[3]);
  R_tmp = muDoubleScalarSin(state_data[5]);
  loss = muDoubleScalarSin(state_data[3]);
  b_R_tmp = muDoubleScalarCos(state_data[4]);
  c_R_tmp[0] = u * b_R_tmp;
  R_tmp_tmp = u * suction_weight;
  c_R_tmp[3] = R_tmp_tmp * loss - R_tmp * nominal;
  c_R_tmp[6] = R_tmp_tmp * nominal + R_tmp * loss;
  c_R_tmp[1] = R_tmp * b_R_tmp;
  R_tmp_tmp = R_tmp * suction_weight;
  c_R_tmp[4] = R_tmp_tmp * loss + u * nominal;
  c_R_tmp[7] = R_tmp_tmp * nominal - u * loss;
  c_R_tmp[2] = -suction_weight;
  c_R_tmp[5] = b_R_tmp * loss;
  c_R_tmp[8] = b_R_tmp * nominal;
  x_tmp = P_env_rho * P_env_g;
  d = state_data[12];
  for (int32_T j{0}; j < 2; j++) {
    __m128d r;
    __m128d r1;
    real_T b_expl_temp[3];
    real_T d1;
    real_T d2;
    real_T d3;
    d1 = P_flood_pumps.outlet_positions_b[3 * j];
    d2 = P_flood_pumps.outlet_positions_b[3 * j + 1];
    d3 = P_flood_pumps.outlet_positions_b[3 * j + 2];
    r = _mm_loadu_pd(&c_R_tmp[0]);
    r = _mm_mul_pd(r, _mm_set1_pd(d1));
    r1 = _mm_loadu_pd(&c_R_tmp[3]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(d2));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&c_R_tmp[6]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(d3));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&state_data[0]);
    r = _mm_add_pd(r1, r);
    _mm_storeu_pd(&state[0], r);
    state[2] =
        state_data[2] + ((c_R_tmp[2] * d1 + c_R_tmp[5] * d2) + c_R_tmp[8] * d3);
    auv_wave_compiled(state, b_time, P_buoy_waterline_depth, P_wave.height_m,
                      P_wave.period_s, P_wave.wavelength_m, P_wave.direction_n,
                      P_wave.phase0_rad, P_wave.reference_position_n,
                      P_wave.reference_time_s, suction_weight, R_tmp, b_R_tmp,
                      nominal, R_tmp_tmp, u, b_expl_temp);
    u = (normal[0] * d1 + normal[1] * d2) + normal[2] * d3;
    suction_weight = 1.0;
    if (phase_enabled) {
      suction_weight = expl_temp.water_fraction[j];
    }
    u = ((P_flood_atmosphere_pressure_Pa +
          x_tmp * muDoubleScalarMax((state_data[2] + u) - nominal, 0.0)) -
         pair) -
        suction_weight * P_env_rho * P_env_g *
            muDoubleScalarMax(u - level, 0.0);
    //  Fully flooded open circulation: the depth head cancels. The top opening
    //  loss remains; using atmospheric cabin pressure here creates a false
    //  head.
    if ((P_flood_capacity_m3 - d <= P_flood_volume_tolerance_m3) &&
        (state_data[13] <= P_flood_volume_tolerance_m3)) {
      u = P_flood_vent.diameter_m / 2.0;
      u = coder::sumColumnB(q) /
          muDoubleScalarMax(P_flood_vent.discharge_coefficient *
                                (3.1415926535897931 * (u * u)),
                            2.2204460492503131E-16);
      u = P_env_rho / 2.0 * (u * u);
    }
    d1 = muDoubleScalarMax(u, 0.0);
    detail_back_pressure_Pa[j] = d1;
    nominal = x_tmp * P_flood_internal_pump_head_m[j];
    d2 = P_flood_pumps.rated_flow_m3_s[j];
    R_tmp = muDoubleScalarMax(d2, 2.2204460492503131E-16);
    u = q[j] / R_tmp;
    suction_weight = static_cast<real_T>(enabled[j]) * controls[j];
    d3 = nominal * (c_P_flood_internal_pump_linear_ * suction_weight +
                    (1.0 - c_P_flood_internal_pump_linear_) *
                        (suction_weight * suction_weight));
    detail_pressure_drive_Pa[j] = d3;
    loss = nominal * (c_P_flood_internal_pump_linear_ * u +
                      (1.0 - c_P_flood_internal_pump_linear_) * u * u);
    suction_weight = nominal / R_tmp * (2.0 - c_P_flood_internal_pump_linear_) *
                     c_P_flood_internal_pump_respons[j];
    detail_inertance_Pa_s2_m3[j] = suction_weight;
    if (phase_enabled) {
      d3 *= expl_temp.head_multiplier[j];
      detail_pressure_drive_Pa[j] = d3;
      loss *= expl_temp.loss_multiplier[j];
      suction_weight *= expl_temp.inertia_multiplier[j];
      detail_inertance_Pa_s2_m3[j] = suction_weight;
    }
    //  Nonreturn-flow relaxation bounds also keep intermediate RK4 stages on
    //  the admissible side during a sudden increase in back pressure.
    u = -q[j] / c_P_flood_internal_dry_flow_dec;
    d1 = muDoubleScalarMax(
        ((d3 - d1) - loss) /
            muDoubleScalarMax(suction_weight, 2.2204460492503131E-16),
        u);
    rate[j] = d1;
    if ((q[j] <= 0.0) && (d1 < 0.0)) {
      rate[j] = 0.0;
    }
    if (((!phase_enabled) &&
         ((d <= P_flood_volume_tolerance_m3) || (pickup_wet[j] <= 0.0))) ||
        (d2 == 0.0)) {
      rate[j] = u;
    }
  }
}

// End of code generation (rhs_pump_inertia.cpp)
