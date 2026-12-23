//
// chol.cpp
//
// Code generation for function 'chol'
//

// Include files
#include "chol.h"
#include "rt_nonfinite.h"
#include "blas.h"
#include "mwmathutil.h"
#include <cstddef>
#include <cstring>

// Function Definitions
namespace coder {
namespace internal {
int32_T chol(real_T A[36], int32_T &jmax)
{
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t lda_t;
  ptrdiff_t m_t;
  ptrdiff_t n_t;
  real_T beta1;
  real_T ssq_tmp;
  int32_T flag;
  int32_T idxA1j;
  int32_T info;
  int32_T j;
  char_T TRANSA;
  boolean_T exitg1;
  info = -1;
  j = 0;
  exitg1 = false;
  while ((!exitg1) && (j < 6)) {
    real_T ssq;
    idxA1j = j * 6;
    flag = idxA1j + j;
    ssq = 0.0;
    if (j >= 1) {
      for (int32_T k{0}; k < j; k++) {
        ssq_tmp = A[idxA1j + k];
        ssq += ssq_tmp * ssq_tmp;
      }
    }
    ssq = A[flag] - ssq;
    if (ssq > 0.0) {
      ssq = muDoubleScalarSqrt(ssq);
      A[flag] = ssq;
      if (j + 1 < 6) {
        int32_T idxAjjp1;
        idxAjjp1 = flag + 7;
        if (j >= 1) {
          ssq_tmp = -1.0;
          beta1 = 1.0;
          TRANSA = 'T';
          m_t = (ptrdiff_t)j;
          n_t = (ptrdiff_t)(5 - j);
          lda_t = (ptrdiff_t)6;
          incx_t = (ptrdiff_t)1;
          incy_t = (ptrdiff_t)6;
          dgemv(&TRANSA, &m_t, &n_t, &ssq_tmp, &A[idxA1j + 6], &lda_t,
                &A[idxA1j], &incx_t, &beta1, &A[flag + 6], &incy_t);
        }
        ssq = 1.0 / ssq;
        idxA1j = (flag + 6 * (4 - j)) + 7;
        for (int32_T k{idxAjjp1}; k <= idxA1j; k += 6) {
          A[k - 1] *= ssq;
        }
      }
      j++;
    } else {
      A[flag] = ssq;
      info = j;
      exitg1 = true;
    }
  }
  flag = info + 1;
  if (info + 1 == 0) {
    jmax = 6;
  } else {
    jmax = info;
  }
  for (j = 0; j <= jmax - 2; j++) {
    idxA1j = j + 2;
    if (idxA1j <= jmax) {
      std::memset(&A[(j * 6 + idxA1j) + -1], 0,
                  static_cast<uint32_T>((jmax - idxA1j) + 1) * sizeof(real_T));
    }
  }
  return flag;
}

} // namespace internal
} // namespace coder

// End of code generation (chol.cpp)
