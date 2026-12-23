//
// rhs_rigid_body_matrix.h
//
// Code generation for function 'rhs_rigid_body_matrix'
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
struct qc_struct_T;

struct tc_struct_T;

// Function Declarations
void rhs_rigid_body_matrix(const qc_struct_T &geom, const tc_struct_T &P,
                           real_T MRB[36]);

// End of code generation (rhs_rigid_body_matrix.h)
