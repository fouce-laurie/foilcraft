//
// mtimes.h
//
// Code generation for function 'mtimes'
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
namespace internal {
namespace blas {
void b_mtimes(const array<real_T, 2U> &A, const array<real_T, 1U> &B,
              real_T C[2]);

void b_mtimes(const real_T A[9], const array<real_T, 2U> &B,
              array<real_T, 2U> &C);

void c_mtimes(const real_T A[9], const array<real_T, 2U> &B,
              array<real_T, 2U> &C);

void d_mtimes(const real_T A[3], const array<real_T, 2U> &B,
              array<real_T, 2U> &C);

int32_T mtimes(const real_T A_data[], const int32_T A_size[2],
               const real_T B[3], real_T C_data[]);

void mtimes(const array<real_T, 2U> &A, const array<real_T, 1U> &B,
            real_T C[11]);

void mtimes(const real_T A[9], const array<real_T, 2U> &B,
            array<real_T, 2U> &C);

} // namespace blas
} // namespace internal
} // namespace coder

// End of code generation (mtimes.h)
