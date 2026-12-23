//
// interp1.h
//
// Code generation for function 'interp1'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "coder_array.h"
#include "emlrt.h"
#include "mex.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Function Declarations
namespace coder {
void b_interp1(const real_T varargin_1[7], const real_T varargin_2[7],
               const array<real_T, 2U> &varargin_3, array<real_T, 2U> &Vq);

void c_interp1(const real_T varargin_1[28], const real_T varargin_2[28],
               const array<real_T, 2U> &varargin_3, array<real_T, 2U> &Vq);

void interp1(const real_T varargin_1[29], const real_T varargin_2[29],
             const array<real_T, 2U> &varargin_3, array<real_T, 2U> &Vq);

} // namespace coder

// End of code generation (interp1.h)
