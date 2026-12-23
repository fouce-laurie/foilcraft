//
// auv_flood_geometry.h
//
// Code generation for function 'auv_flood_geometry'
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
real_T auv_flood_geometry(const real_T d[3], const real_T normal[3],
                          real_T volume, real_T b_first[3], real_T b_second[9],
                          real_T &cut);

// End of code generation (auv_flood_geometry.h)
