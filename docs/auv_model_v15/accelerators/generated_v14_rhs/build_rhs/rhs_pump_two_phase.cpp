//
// rhs_pump_two_phase.cpp
//
// Code generation for function 'rhs_pump_two_phase'
//

// Include files
#include "rhs_pump_two_phase.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"

// Function Definitions
void rhs_pump_two_phase(const real_T state_data[], real_T P_env_rho,
                        real_T P_env_rho_air,
                        boolean_T P_flood_two_phase_enable,
                        const real_T c_P_flood_two_phase_background_[2],
                        const real_T P_flood_two_phase_lock_fraction[2],
                        const real_T c_P_flood_two_phase_recovery_fr[2],
                        const real_T P_flood_two_phase_head_exponent[2],
                        const real_T c_P_flood_two_phase_ingestion_t[2],
                        const real_T P_flood_two_phase_purge_time_s[2],
                        const real_T P_flood_two_phase_loss_time_s[2],
                        const real_T c_P_flood_two_phase_reprime_tim[2],
                        const boolean_T c_P_flood_two_phase_reprime_ena[2],
                        const real_T c_P_flood_two_phase_gas_head_sc[2],
                        real_T c_P_flood_two_phase_minimum_ine,
                        real_T P_flood_atmosphere_pressure_Pa,
                        real_T P_flood_volume_tolerance_m3,
                        const real_T controls[2], const boolean_T enabled[2],
                        const real_T pickup_wet[2], real_T pair,
                        ec_struct_T &phase)
{
  real_T active[2];
  real_T db[2];
  //  Empirical gas-exposure/priming memory, NOT a pump-cavity gas inventory.
  phase.enabled = P_flood_two_phase_enable;
  active[0] = static_cast<real_T>(enabled[0]) * controls[0];
  db[0] = 0.0;
  phase.inlet_air_fraction[0] = 0.0;
  phase.gas_memory[0] = 0.0;
  phase.priming[0] = 1.0;
  phase.head_multiplier[0] = 1.0;
  phase.loss_multiplier[0] = 1.0;
  phase.inertia_multiplier[0] = 1.0;
  active[1] = static_cast<real_T>(enabled[1]) * controls[1];
  db[1] = 0.0;
  phase.inlet_air_fraction[1] = 0.0;
  phase.gas_memory[1] = 0.0;
  phase.priming[1] = 1.0;
  phase.head_multiplier[1] = 1.0;
  phase.loss_multiplier[1] = 1.0;
  phase.inertia_multiplier[1] = 1.0;
  phase.state_rate[0] = 0.0;
  phase.state_rate[1] = 0.0;
  phase.state_rate[2] = 0.0;
  phase.state_rate[3] = 0.0;
  phase.water_fraction[0] = pickup_wet[0];
  phase.liquid_delivery_factor[0] = 1.0;
  phase.gas_locked[0] = false;
  phase.water_fraction[1] = pickup_wet[1];
  phase.liquid_delivery_factor[1] = 1.0;
  phase.gas_locked[1] = false;
  if (P_flood_two_phase_enable) {
    real_T alpha[2];
    real_T dp[2];
    real_T effective[2];
    real_T head[2];
    real_T b;
    real_T d;
    phase.gas_memory[0] =
        muDoubleScalarMin(muDoubleScalarMax(state_data[18], 0.0), 1.0);
    phase.priming[0] =
        muDoubleScalarMin(muDoubleScalarMax(state_data[20], 0.0), 1.0);
    d = pickup_wet[0] * (1.0 - c_P_flood_two_phase_background_[0]);
    phase.water_fraction[0] = d;
    alpha[0] = 1.0 - d;
    phase.gas_memory[1] =
        muDoubleScalarMin(muDoubleScalarMax(state_data[19], 0.0), 1.0);
    phase.priming[1] =
        muDoubleScalarMin(muDoubleScalarMax(state_data[21], 0.0), 1.0);
    d = pickup_wet[1] * (1.0 - c_P_flood_two_phase_background_[1]);
    phase.water_fraction[1] = d;
    alpha[1] = 1.0 - d;
    if (state_data[13] <= P_flood_volume_tolerance_m3) {
      alpha[0] = 0.0;
      alpha[1] = 0.0;
    }
    b = P_env_rho_air * muDoubleScalarMax(pair, 0.0) /
        P_flood_atmosphere_pressure_Pa / P_env_rho;
    for (int32_T j{0}; j < 2; j++) {
      real_T d1;
      real_T d2;
      real_T d3;
      d = alpha[j];
      d1 = phase.gas_memory[j];
      d2 = muDoubleScalarMax(d, d1);
      effective[j] = d2;
      d3 = P_flood_two_phase_lock_fraction[j];
      head[j] = muDoubleScalarPower(muDoubleScalarMax(1.0 - d2 / d3, 0.0),
                                    P_flood_two_phase_head_exponent[j]);
      dp[j] = 0.0;
      if (d >= d1) {
        db[j] = active[j] * (d - d1) / c_P_flood_two_phase_ingestion_t[j];
      } else if (c_P_flood_two_phase_reprime_ena[j]) {
        db[j] = active[j] * pickup_wet[j] * (d - d1) /
                P_flood_two_phase_purge_time_s[j];
      }
      if (d2 >= d3) {
        dp[j] =
            -active[j] * phase.priming[j] / P_flood_two_phase_loss_time_s[j];
      } else if ((d2 <= c_P_flood_two_phase_recovery_fr[j]) &&
                 (pickup_wet[j] >= 0.99) &&
                 c_P_flood_two_phase_reprime_ena[j]) {
        dp[j] = active[j] * (1.0 - phase.priming[j]) /
                c_P_flood_two_phase_reprime_tim[j];
      }
      phase.inlet_air_fraction[j] = d;
    }
    if (state_data[13] <= P_flood_volume_tolerance_m3) {
      phase.water_fraction[0] = pickup_wet[0];
      phase.water_fraction[1] = pickup_wet[1];
    }
    d = alpha[0] * b;
    phase.head_multiplier[0] =
        phase.water_fraction[0] * head[0] * phase.priming[0] +
        d * c_P_flood_two_phase_gas_head_sc[0];
    phase.liquid_delivery_factor[0] = head[0] * phase.priming[0];
    d += phase.water_fraction[0];
    d = muDoubleScalarMax(d, 2.2204460492503131E-16);
    phase.loss_multiplier[0] = d;
    phase.inertia_multiplier[0] =
        muDoubleScalarMax(d, c_P_flood_two_phase_minimum_ine);
    phase.state_rate[0] = db[0];
    phase.state_rate[2] = dp[0];
    phase.gas_locked[0] =
        ((effective[0] >= P_flood_two_phase_lock_fraction[0]) ||
         (phase.priming[0] < 0.1));
    d = alpha[1] * b;
    phase.head_multiplier[1] =
        phase.water_fraction[1] * head[1] * phase.priming[1] +
        d * c_P_flood_two_phase_gas_head_sc[1];
    phase.liquid_delivery_factor[1] = head[1] * phase.priming[1];
    d += phase.water_fraction[1];
    d = muDoubleScalarMax(d, 2.2204460492503131E-16);
    phase.loss_multiplier[1] = d;
    phase.inertia_multiplier[1] =
        muDoubleScalarMax(d, c_P_flood_two_phase_minimum_ine);
    phase.state_rate[1] = db[1];
    phase.state_rate[3] = dp[1];
    phase.gas_locked[1] =
        ((effective[1] >= P_flood_two_phase_lock_fraction[1]) ||
         (phase.priming[1] < 0.1));
  }
}

// End of code generation (rhs_pump_two_phase.cpp)
