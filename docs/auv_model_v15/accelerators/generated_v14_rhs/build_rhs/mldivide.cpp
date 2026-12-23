//
// mldivide.cpp
//
// Code generation for function 'mldivide'
//

// Include files
#include "mldivide.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"
#include <algorithm>

// Function Definitions
namespace coder {
void mldivide(const real_T A[36], real_T B[6])
{
  real_T b_A[36];
  real_T smax;
  int32_T a;
  int32_T i;
  int32_T jA;
  int8_T ipiv[6];
  std::copy(&A[0], &A[36], &b_A[0]);
  for (i = 0; i < 6; i++) {
    ipiv[i] = static_cast<int8_T>(i + 1);
  }
  for (int32_T j{0}; j < 5; j++) {
    int32_T A_tmp;
    int32_T b_tmp;
    int32_T jp1j;
    int32_T mmj_tmp;
    int8_T i1;
    mmj_tmp = 4 - j;
    b_tmp = j * 7;
    jp1j = b_tmp + 2;
    jA = 7 - j;
    a = 0;
    smax = muDoubleScalarAbs(b_A[b_tmp]);
    for (int32_T k{2}; k < jA; k++) {
      real_T s;
      s = muDoubleScalarAbs(b_A[(b_tmp + k) - 1]);
      if (s > smax) {
        a = k - 1;
        smax = s;
      }
    }
    if (b_A[b_tmp + a] != 0.0) {
      if (a != 0) {
        jA = j + a;
        ipiv[j] = static_cast<int8_T>(jA + 1);
        for (int32_T k{0}; k < 6; k++) {
          a = j + k * 6;
          smax = b_A[a];
          A_tmp = jA + k * 6;
          b_A[a] = b_A[A_tmp];
          b_A[A_tmp] = smax;
        }
      }
      i = (b_tmp - j) + 6;
      for (a = jp1j; a <= i; a++) {
        b_A[a - 1] /= b_A[b_tmp];
      }
    }
    jA = b_tmp;
    for (A_tmp = 0; A_tmp <= mmj_tmp; A_tmp++) {
      smax = b_A[(b_tmp + A_tmp * 6) + 6];
      if (smax != 0.0) {
        i = jA + 8;
        a = (jA - j) + 12;
        for (jp1j = i; jp1j <= a; jp1j++) {
          b_A[jp1j - 1] += b_A[((b_tmp + jp1j) - jA) - 7] * -smax;
        }
      }
      jA += 6;
    }
    i1 = ipiv[j];
    if (i1 != j + 1) {
      smax = B[j];
      B[j] = B[i1 - 1];
      B[i1 - 1] = smax;
    }
  }
  for (int32_T k{0}; k < 6; k++) {
    jA = 6 * k;
    if (B[k] != 0.0) {
      i = k + 2;
      for (a = i; a < 7; a++) {
        B[a - 1] -= B[k] * b_A[(a + jA) - 1];
      }
    }
  }
  for (int32_T k{5}; k >= 0; k--) {
    jA = 6 * k;
    smax = B[k];
    if (smax != 0.0) {
      smax /= b_A[k + jA];
      B[k] = smax;
      for (a = 0; a < k; a++) {
        B[a] -= B[k] * b_A[a + jA];
      }
    }
  }
}

} // namespace coder

// End of code generation (mldivide.cpp)
