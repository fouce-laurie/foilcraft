//
// rhs_cabin_matrix_rate.cpp
//
// Code generation for function 'rhs_cabin_matrix_rate'
//

// Include files
#include "rhs_cabin_matrix_rate.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rhs_cabin_longitudinal.h"
#include "rhs_cabin_mass_matrix.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include <algorithm>
#include <emmintrin.h>

// Function Definitions
void rhs_cabin_matrix_rate(const real_T state_data[], int32_T state_size,
                           real_T P_env_rho, real_T P_env_g,
                           boolean_T P_flood_internal_enable,
                           boolean_T P_flood_internal_slosh_enable,
                           const real_T c_P_flood_internal_reference_ce[3],
                           real_T P_flood_internal_damping_ratio,
                           real_T c_P_flood_internal_maximum_mass,
                           real_T c_P_flood_internal_fill_blend_f,
                           real_T c_P_flood_internal_minimum_freq,
                           real_T c_P_flood_internal_travel_fract,
                           real_T c_P_flood_internal_stop_frequen,
                           const real_T P_flood_geometry_dimensions_m[3],
                           real_T P_flood_capacity_m3,
                           real_T P_flood_mass_rate_fd_s, real_T volume_rate,
                           real_T rate[36])
{
  tc_struct_T expl_temp;
  real_T b_dv[36];
  real_T minus_data[22];
  real_T plus_data[22];
  real_T plus_tmp;
  real_T vm;
  real_T vp;
  //  Diagnostic total water inertia derivative without re-clipping the tank.
  if (state_size - 1 >= 0) {
    std::copy(&state_data[0], &state_data[state_size], &plus_data[0]);
    std::copy(&state_data[0], &state_data[state_size], &minus_data[0]);
  }
  vm = P_flood_mass_rate_fd_s * volume_rate;
  vp = muDoubleScalarMin(muDoubleScalarMax(state_data[12] + vm, 0.0),
                         P_flood_capacity_m3);
  vm = muDoubleScalarMin(muDoubleScalarMax(state_data[12] - vm, 0.0),
                         P_flood_capacity_m3);
  plus_tmp = P_flood_mass_rate_fd_s * state_data[15];
  plus_data[14] = state_data[14] + plus_tmp;
  minus_data[14] = state_data[14] - plus_tmp;
  rhs_cabin_longitudinal(
      plus_data, state_size, P_env_rho, P_env_g, P_flood_internal_enable,
      P_flood_internal_slosh_enable, c_P_flood_internal_reference_ce,
      P_flood_internal_damping_ratio, c_P_flood_internal_maximum_mass,
      c_P_flood_internal_fill_blend_f, c_P_flood_internal_minimum_freq,
      c_P_flood_internal_travel_fract, c_P_flood_internal_stop_frequen,
      P_flood_geometry_dimensions_m, P_flood_capacity_m3, vp, expl_temp);
  rhs_cabin_mass_matrix(vp, P_env_rho, P_flood_geometry_dimensions_m,
                        expl_temp.mass_kg, expl_temp.displacement_m,
                        expl_temp.reference_center_b, expl_temp.center_b, rate);
  rhs_cabin_longitudinal(
      minus_data, state_size, P_env_rho, P_env_g, P_flood_internal_enable,
      P_flood_internal_slosh_enable, c_P_flood_internal_reference_ce,
      P_flood_internal_damping_ratio, c_P_flood_internal_maximum_mass,
      c_P_flood_internal_fill_blend_f, c_P_flood_internal_minimum_freq,
      c_P_flood_internal_travel_fract, c_P_flood_internal_stop_frequen,
      P_flood_geometry_dimensions_m, P_flood_capacity_m3, vm, expl_temp);
  rhs_cabin_mass_matrix(vm, P_env_rho, P_flood_geometry_dimensions_m,
                        expl_temp.mass_kg, expl_temp.displacement_m,
                        expl_temp.reference_center_b, expl_temp.center_b, b_dv);
  vm = 2.0 * P_flood_mass_rate_fd_s;
  for (int32_T i{0}; i <= 34; i += 2) {
    __m128d r;
    __m128d r1;
    r = _mm_loadu_pd(&rate[i]);
    r1 = _mm_loadu_pd(&b_dv[i]);
    _mm_storeu_pd(&rate[i], _mm_div_pd(_mm_sub_pd(r, r1), _mm_set1_pd(vm)));
  }
}

// End of code generation (rhs_cabin_matrix_rate.cpp)
