//
// auv_added_mass_compiled.h
//
// Code generation for function 'auv_added_mass_compiled'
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
struct xc_struct_T;

struct bc_struct_T;

// Function Declarations
void auv_added_mass_compiled(const real_T eta[6], const xc_struct_T &geom,
                             const bc_struct_T &P, real_T MA[36],
                             real_T parts[504], real_T wet[14]);

// End of code generation (auv_added_mass_compiled.h)
