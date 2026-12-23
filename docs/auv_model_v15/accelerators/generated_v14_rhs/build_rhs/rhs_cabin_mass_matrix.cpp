//
// rhs_cabin_mass_matrix.cpp
//
// Code generation for function 'rhs_cabin_mass_matrix'
//

// Include files
#include "rhs_cabin_mass_matrix.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include <cstring>
#include <emmintrin.h>

// Function Definitions
void rhs_cabin_mass_matrix(real_T volume, real_T P_env_rho,
                           const real_T P_flood_geometry_dimensions_m[3],
                           real_T s_mass_kg, real_T s_displacement_m,
                           const real_T s_reference_center_b[3],
                           const real_T s_center_b[3], real_T M[36])
{
  real_T I_tmp[9];
  real_T S[9];
  real_T b[9];
  real_T b_I_tmp[9];
  real_T a;
  real_T b_s_center_b;
  real_T h;
  real_T m;
  real_T v_idx_0_tmp;
  real_T v_idx_1_tmp;
  //  Replace the longitudinal quasi-static mass distribution, not add water.
  m = P_env_rho * volume;
  h = volume /
      (P_flood_geometry_dimensions_m[0] * P_flood_geometry_dimensions_m[1]);
  a = m / 12.0;
  h *= h;
  v_idx_0_tmp =
      P_flood_geometry_dimensions_m[1] * P_flood_geometry_dimensions_m[1];
  v_idx_1_tmp =
      P_flood_geometry_dimensions_m[0] * P_flood_geometry_dimensions_m[0];
  std::memset(&b[0], 0, 9U * sizeof(real_T));
  b[0] = v_idx_0_tmp + h;
  b[4] = v_idx_1_tmp + h;
  b[8] = v_idx_1_tmp + v_idx_0_tmp;
  h = s_reference_center_b[2] * s_reference_center_b[2];
  v_idx_0_tmp = (s_reference_center_b[0] * s_reference_center_b[0] +
                 s_reference_center_b[1] * s_reference_center_b[1]) +
                h;
  for (int32_T i{0}; i < 9; i++) {
    I_tmp[i] = v_idx_0_tmp * static_cast<real_T>(iv[i]);
  }
  __m128d r;
  r = _mm_loadu_pd(&s_reference_center_b[0]);
  _mm_storeu_pd(&b_I_tmp[0],
                _mm_mul_pd(r, _mm_set1_pd(s_reference_center_b[0])));
  b_I_tmp[2] = s_reference_center_b[0] * s_reference_center_b[2];
  _mm_storeu_pd(&b_I_tmp[3],
                _mm_mul_pd(r, _mm_set1_pd(s_reference_center_b[1])));
  b_I_tmp[5] = s_reference_center_b[1] * s_reference_center_b[2];
  _mm_storeu_pd(&b_I_tmp[6],
                _mm_mul_pd(r, _mm_set1_pd(s_reference_center_b[2])));
  b_I_tmp[8] = h;
  b_s_center_b =
      (s_center_b[0] * s_center_b[0] + s_center_b[1] * s_center_b[1]) +
      s_center_b[2] * s_center_b[2];
  h = m * (s_reference_center_b[0] +
           s_mass_kg / muDoubleScalarMax(m, 2.2204460492503131E-16) *
               s_displacement_m);
  v_idx_0_tmp = m * s_reference_center_b[1];
  v_idx_1_tmp = m * s_reference_center_b[2];
  S[0] = 0.0;
  S[3] = -v_idx_1_tmp;
  S[6] = v_idx_0_tmp;
  S[1] = v_idx_1_tmp;
  S[4] = 0.0;
  S[7] = -h;
  S[2] = -v_idx_0_tmp;
  S[5] = h;
  S[8] = 0.0;
  for (int32_T i{0}; i < 3; i++) {
    int32_T M_tmp;
    int32_T i2;
    int8_T i1;
    i1 = iv[3 * i];
    h = I_tmp[3 * i];
    v_idx_0_tmp = b_I_tmp[3 * i];
    M[6 * i] = m * static_cast<real_T>(i1);
    v_idx_1_tmp = S[3 * i];
    M_tmp = 6 * (i + 3);
    M[M_tmp] = -v_idx_1_tmp;
    M[6 * i + 3] = v_idx_1_tmp;
    M[M_tmp + 3] = (a * b[3 * i] + m * (h - v_idx_0_tmp)) +
                   s_mass_kg * (((b_s_center_b * static_cast<real_T>(i1) -
                                  s_center_b[0] * s_center_b[i]) -
                                 h) +
                                v_idx_0_tmp);
    i2 = 3 * i + 1;
    i1 = iv[i2];
    h = I_tmp[i2];
    v_idx_0_tmp = b_I_tmp[i2];
    M[6 * i + 1] = m * static_cast<real_T>(i1);
    v_idx_1_tmp = S[i2];
    M[M_tmp + 1] = -v_idx_1_tmp;
    M[6 * i + 4] = v_idx_1_tmp;
    M[M_tmp + 4] = (a * b[i2] + m * (h - v_idx_0_tmp)) +
                   s_mass_kg * (((b_s_center_b * static_cast<real_T>(i1) -
                                  s_center_b[1] * s_center_b[i]) -
                                 h) +
                                v_idx_0_tmp);
    i2 = 3 * i + 2;
    i1 = iv[i2];
    h = I_tmp[i2];
    v_idx_0_tmp = b_I_tmp[i2];
    M[6 * i + 2] = m * static_cast<real_T>(i1);
    v_idx_1_tmp = S[i2];
    M[M_tmp + 2] = -v_idx_1_tmp;
    M[6 * i + 5] = v_idx_1_tmp;
    M[M_tmp + 5] = (a * b[i2] + m * (h - v_idx_0_tmp)) +
                   s_mass_kg * (((b_s_center_b * static_cast<real_T>(i1) -
                                  s_center_b[2] * s_center_b[i]) -
                                 h) +
                                v_idx_0_tmp);
  }
}

// End of code generation (rhs_cabin_mass_matrix.cpp)
