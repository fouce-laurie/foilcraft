//
// rhs_pump_two_phase.h
//
// Code generation for function 'rhs_pump_two_phase'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "emlrt.h"
#include "mex.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Type Declarations
struct ec_struct_T;

// Function Declarations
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
                        ec_struct_T &phase);

// End of code generation (rhs_pump_two_phase.h)
