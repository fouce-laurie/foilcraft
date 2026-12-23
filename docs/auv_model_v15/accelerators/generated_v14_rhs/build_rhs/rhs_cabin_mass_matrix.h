//
// rhs_cabin_mass_matrix.h
//
// Code generation for function 'rhs_cabin_mass_matrix'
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

// Function Declarations
void rhs_cabin_mass_matrix(real_T volume, real_T P_env_rho,
                           const real_T P_flood_geometry_dimensions_m[3],
                           real_T s_mass_kg, real_T s_displacement_m,
                           const real_T s_reference_center_b[3],
                           const real_T s_center_b[3], real_T M[36]);

// End of code generation (rhs_cabin_mass_matrix.h)
