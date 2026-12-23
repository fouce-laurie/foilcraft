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
struct xc_struct_T;

struct bd_struct_T;

struct oc_struct_T;

// Function Declarations
void rhs_rigid_body_matrix(const xc_struct_T &geom, const bd_struct_T &P,
                           real_T MRB[36], oc_struct_T &info);

void rhs_rigid_body_matrix(const xc_struct_T &geom, const bd_struct_T &P,
                           real_T MRB[36]);

// End of code generation (rhs_rigid_body_matrix.h)
