//
// rhs_cabin_longitudinal.cpp
//
// Code generation for function 'rhs_cabin_longitudinal'
//

// Include files
#include "rhs_cabin_longitudinal.h"
#include "auv_rhs_numeric_compiled_internal_types.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include <emmintrin.h>

// Function Definitions
void b_rhs_cabin_longitudinal(const real_T state_data[], int32_T state_size,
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
                              real_T P_flood_capacity_m3, tc_struct_T &s)
{
  __m128d r;
  __m128d r1;
  real_T V;
  real_T b_s_tmp;
  real_T b_void;
  real_T cg_limit;
  real_T fill;
  real_T fraction;
  real_T gate;
  real_T h;
  real_T jacobian;
  real_T mu;
  real_T omega2;
  real_T physical;
  real_T q;
  real_T s_tmp;
  real_T v;
  real_T wet;
  boolean_T b;
  //  Reduced longitudinal free-surface mode, using the EXISTING cabin water
  //  mass. Li (2023) motivates moving internal mass; the spring/mode reduction
  //  is an engineering approximation, not an equation copied from that paper.
  V = muDoubleScalarMin(muDoubleScalarMax(state_data[12], 0.0),
                        P_flood_capacity_m3);
  h = V / (P_flood_geometry_dimensions_m[0] * P_flood_geometry_dimensions_m[1]);
  fill = V / P_flood_capacity_m3;
  wet = muDoubleScalarMin(
      muDoubleScalarMax(fill / c_P_flood_internal_fill_blend_f, 0.0), 1.0);
  wet = wet * wet * (3.0 - 2.0 * wet);
  b_void = muDoubleScalarMin(
      muDoubleScalarMax((1.0 - fill) / c_P_flood_internal_fill_blend_f, 0.0),
      1.0);
  b_void = b_void * b_void * (3.0 - 2.0 * b_void);
  if (P_flood_internal_enable && P_flood_internal_slosh_enable) {
    b = true;
  } else {
    b = false;
  }
  gate = static_cast<real_T>(b) * wet * b_void;
  wet = 3.1415926535897931 / P_flood_geometry_dimensions_m[0];
  b_void = muDoubleScalarTanh(wet * h);
  omega2 = muDoubleScalarMax(c_P_flood_internal_minimum_freq *
                                 c_P_flood_internal_minimum_freq,
                             P_env_g * wet * b_void);
  //  First longitudinal rectangular-tank modal mass. Near-empty/full taper is
  //  a numerical/physical transition approximation, not calibrated two-phase
  //  CFD.
  wet = P_env_rho * V;
  mu = wet *
       muDoubleScalarMin(
           8.0 * b_void /
               (31.006276680299816 *
                muDoubleScalarMax(h / P_flood_geometry_dimensions_m[0],
                                  1.0E-12)),
           c_P_flood_internal_maximum_mass) *
       gate;
  q = 0.0;
  v = 0.0;
  if (P_flood_internal_enable && (state_size >= 18)) {
    q = state_data[14];
    v = state_data[15];
  }
  //  q is a generalized mode coordinate, NOT a freely translating water mass.
  //  A rectangular tank filled by f cannot shift its water centroid by more
  //  than L*(1-f)/2. Apply a smooth map to the SAME mass in every gravity,
  //  inertia and relative-motion calculation, including arbitrary saved states.
  fraction = mu / muDoubleScalarMax(wet, 2.2204460492503131E-16);
  cg_limit = P_flood_geometry_dimensions_m[0] * (1.0 - fill) / 2.0;
  physical = 0.0;
  jacobian = 0.0;
  s.coordinate_curvature_per_m = 0.0;
  if (mu > 0.0) {
    real_T position_limit;
    position_limit = muDoubleScalarMin(c_P_flood_internal_travel_fract *
                                           P_flood_geometry_dimensions_m[0],
                                       cg_limit / fraction);
    wet = muDoubleScalarTanh(q / position_limit);
    jacobian = muDoubleScalarMax(0.0, 1.0 - wet * wet);
    physical = position_limit * wet;
    s.coordinate_curvature_per_m = -2.0 * wet * jacobian / position_limit;
  }
  s.reference_center_b[0] = c_P_flood_internal_reference_ce[0];
  s.reference_center_b[1] = c_P_flood_internal_reference_ce[1];
  s.reference_center_b[2] = c_P_flood_internal_reference_ce[2] +
                            (P_flood_geometry_dimensions_m[2] - h) / 2.0;
  s.center_b[0] = c_P_flood_internal_reference_ce[0] + physical;
  s.center_b[1] = c_P_flood_internal_reference_ce[1];
  s.center_b[2] = s.reference_center_b[2];
  s.physical_axis[0] = 1.0;
  s.physical_axis[1] = 0.0;
  s.physical_axis[2] = 0.0;
  s.physical_axis[3] = 0.0;
  s.physical_axis[4] = s.center_b[2];
  s.physical_axis[5] = -c_P_flood_internal_reference_ce[1];
  r = _mm_loadu_pd(&s.physical_axis[0]);
  r1 = _mm_set1_pd(jacobian);
  _mm_storeu_pd(&s.coupling_axis[0], _mm_mul_pd(r1, r));
  r = _mm_loadu_pd(&s.physical_axis[2]);
  _mm_storeu_pd(&s.coupling_axis[2], _mm_mul_pd(r1, r));
  r = _mm_loadu_pd(&s.physical_axis[4]);
  _mm_storeu_pd(&s.coupling_axis[4], _mm_mul_pd(r1, r));
  V = c_P_flood_internal_travel_fract * P_flood_geometry_dimensions_m[0];
  fill = muDoubleScalarMax(muDoubleScalarAbs(q) - V, 0.0);
  wet = fill / muDoubleScalarMax(V, 2.2204460492503131E-16);
  h = omega2 * q;
  s_tmp = c_P_flood_internal_stop_frequen * c_P_flood_internal_stop_frequen;
  b_s_tmp = muDoubleScalarMax(V * V, 2.2204460492503131E-16);
  s.restoring_acceleration = h + s_tmp * muDoubleScalarPower(fill, 3.0) /
                                     b_s_tmp * muDoubleScalarSign(q);
  b_void = muDoubleScalarSqrt(omega2);
  wet = 2.0 * P_flood_internal_damping_ratio * b_void * v +
        2.0 * c_P_flood_internal_stop_frequen * (wet * wet) * v;
  s.mass_kg = mu;
  s.displacement_m = physical;
  s.relative_velocity_m_s = jacobian * v;
  s.modal_coordinate_m = q;
  s.modal_velocity_m_s = v;
  s.coordinate_jacobian = jacobian;
  s.damping_acceleration = wet;
}

void rhs_cabin_longitudinal(const real_T state_data[], int32_T state_size,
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
                            real_T P_flood_capacity_m3, real_T volume,
                            tc_struct_T &s)
{
  __m128d r;
  __m128d r1;
  real_T V;
  real_T b_s_tmp;
  real_T b_void;
  real_T cg_limit;
  real_T fill;
  real_T fraction;
  real_T gate;
  real_T h;
  real_T jacobian;
  real_T mu;
  real_T omega2;
  real_T physical;
  real_T q;
  real_T s_tmp;
  real_T v;
  real_T wet;
  boolean_T b;
  //  Reduced longitudinal free-surface mode, using the EXISTING cabin water
  //  mass. Li (2023) motivates moving internal mass; the spring/mode reduction
  //  is an engineering approximation, not an equation copied from that paper.
  V = muDoubleScalarMin(muDoubleScalarMax(volume, 0.0), P_flood_capacity_m3);
  h = V / (P_flood_geometry_dimensions_m[0] * P_flood_geometry_dimensions_m[1]);
  fill = V / P_flood_capacity_m3;
  wet = muDoubleScalarMin(
      muDoubleScalarMax(fill / c_P_flood_internal_fill_blend_f, 0.0), 1.0);
  wet = wet * wet * (3.0 - 2.0 * wet);
  b_void = muDoubleScalarMin(
      muDoubleScalarMax((1.0 - fill) / c_P_flood_internal_fill_blend_f, 0.0),
      1.0);
  b_void = b_void * b_void * (3.0 - 2.0 * b_void);
  if (P_flood_internal_enable && P_flood_internal_slosh_enable) {
    b = true;
  } else {
    b = false;
  }
  gate = static_cast<real_T>(b) * wet * b_void;
  wet = 3.1415926535897931 / P_flood_geometry_dimensions_m[0];
  b_void = muDoubleScalarTanh(wet * h);
  omega2 = muDoubleScalarMax(c_P_flood_internal_minimum_freq *
                                 c_P_flood_internal_minimum_freq,
                             P_env_g * wet * b_void);
  //  First longitudinal rectangular-tank modal mass. Near-empty/full taper is
  //  a numerical/physical transition approximation, not calibrated two-phase
  //  CFD.
  wet = P_env_rho * V;
  mu = wet *
       muDoubleScalarMin(
           8.0 * b_void /
               (31.006276680299816 *
                muDoubleScalarMax(h / P_flood_geometry_dimensions_m[0],
                                  1.0E-12)),
           c_P_flood_internal_maximum_mass) *
       gate;
  q = 0.0;
  v = 0.0;
  if (P_flood_internal_enable && (state_size >= 18)) {
    q = state_data[14];
    v = state_data[15];
  }
  //  q is a generalized mode coordinate, NOT a freely translating water mass.
  //  A rectangular tank filled by f cannot shift its water centroid by more
  //  than L*(1-f)/2. Apply a smooth map to the SAME mass in every gravity,
  //  inertia and relative-motion calculation, including arbitrary saved states.
  fraction = mu / muDoubleScalarMax(wet, 2.2204460492503131E-16);
  cg_limit = P_flood_geometry_dimensions_m[0] * (1.0 - fill) / 2.0;
  physical = 0.0;
  jacobian = 0.0;
  s.coordinate_curvature_per_m = 0.0;
  if (mu > 0.0) {
    real_T position_limit;
    position_limit = muDoubleScalarMin(c_P_flood_internal_travel_fract *
                                           P_flood_geometry_dimensions_m[0],
                                       cg_limit / fraction);
    wet = muDoubleScalarTanh(q / position_limit);
    jacobian = muDoubleScalarMax(0.0, 1.0 - wet * wet);
    physical = position_limit * wet;
    s.coordinate_curvature_per_m = -2.0 * wet * jacobian / position_limit;
  }
  s.reference_center_b[0] = c_P_flood_internal_reference_ce[0];
  s.reference_center_b[1] = c_P_flood_internal_reference_ce[1];
  s.reference_center_b[2] = c_P_flood_internal_reference_ce[2] +
                            (P_flood_geometry_dimensions_m[2] - h) / 2.0;
  s.center_b[0] = c_P_flood_internal_reference_ce[0] + physical;
  s.center_b[1] = c_P_flood_internal_reference_ce[1];
  s.center_b[2] = s.reference_center_b[2];
  s.physical_axis[0] = 1.0;
  s.physical_axis[1] = 0.0;
  s.physical_axis[2] = 0.0;
  s.physical_axis[3] = 0.0;
  s.physical_axis[4] = s.center_b[2];
  s.physical_axis[5] = -c_P_flood_internal_reference_ce[1];
  r = _mm_loadu_pd(&s.physical_axis[0]);
  r1 = _mm_set1_pd(jacobian);
  _mm_storeu_pd(&s.coupling_axis[0], _mm_mul_pd(r1, r));
  r = _mm_loadu_pd(&s.physical_axis[2]);
  _mm_storeu_pd(&s.coupling_axis[2], _mm_mul_pd(r1, r));
  r = _mm_loadu_pd(&s.physical_axis[4]);
  _mm_storeu_pd(&s.coupling_axis[4], _mm_mul_pd(r1, r));
  V = c_P_flood_internal_travel_fract * P_flood_geometry_dimensions_m[0];
  fill = muDoubleScalarMax(muDoubleScalarAbs(q) - V, 0.0);
  wet = fill / muDoubleScalarMax(V, 2.2204460492503131E-16);
  h = omega2 * q;
  s_tmp = c_P_flood_internal_stop_frequen * c_P_flood_internal_stop_frequen;
  b_s_tmp = muDoubleScalarMax(V * V, 2.2204460492503131E-16);
  s.restoring_acceleration = h + s_tmp * muDoubleScalarPower(fill, 3.0) /
                                     b_s_tmp * muDoubleScalarSign(q);
  b_void = muDoubleScalarSqrt(omega2);
  wet = 2.0 * P_flood_internal_damping_ratio * b_void * v +
        2.0 * c_P_flood_internal_stop_frequen * (wet * wet) * v;
  s.mass_kg = mu;
  s.displacement_m = physical;
  s.relative_velocity_m_s = jacobian * v;
  s.modal_coordinate_m = q;
  s.modal_velocity_m_s = v;
  s.coordinate_jacobian = jacobian;
  s.damping_acceleration = wet;
}

// End of code generation (rhs_cabin_longitudinal.cpp)
