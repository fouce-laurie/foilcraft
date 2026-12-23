//
// unique.cpp
//
// Code generation for function 'unique'
//

// Include files
#include "unique.h"
#include "auv_struts_compiled_data.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include "mwmathutil.h"

// Function Definitions
namespace coder {
void unique_vector(const array<real_T, 2U> &a, array<real_T, 2U> &b)
{
  array<int32_T, 2U> idx;
  array<int32_T, 1U> iwork;
  real_T x;
  int32_T b_i;
  int32_T i;
  int32_T i1;
  int32_T j;
  int32_T k;
  int32_T n;
  int32_T nb;
  int32_T qEnd;
  boolean_T exitg1;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  i = a.size(1);
  n = a.size(1) + 1;
  idx.set_size(1, a.size(1));
  for (i1 = 0; i1 < i; i1++) {
    idx[i1] = 0;
  }
  if (a.size(1) != 0) {
    iwork.set_size(a.size(1));
    i1 = a.size(1) - 1;
    for (k = 1; k <= i1; k += 2) {
      x = a[k];
      if ((a[k - 1] <= x) || muDoubleScalarIsNaN(x)) {
        idx[k - 1] = k;
        idx[k] = k + 1;
      } else {
        idx[k - 1] = k + 1;
        idx[k] = k;
      }
    }
    if ((static_cast<uint32_T>(a.size(1)) & 1U) != 0U) {
      idx[a.size(1) - 1] = a.size(1);
    }
    b_i = 2;
    while (b_i < n - 1) {
      nb = b_i << 1;
      j = 1;
      for (int32_T pEnd{b_i + 1}; pEnd < n; pEnd = qEnd + b_i) {
        int32_T kEnd;
        int32_T p;
        int32_T q;
        p = j;
        q = pEnd - 1;
        qEnd = j + nb;
        if (qEnd > n) {
          qEnd = n;
        }
        k = 0;
        kEnd = qEnd - j;
        while (k + 1 <= kEnd) {
          x = a[idx[q] - 1];
          i1 = idx[p - 1];
          if ((a[i1 - 1] <= x) || muDoubleScalarIsNaN(x)) {
            iwork[k] = i1;
            p++;
            if (p == pEnd) {
              while (q + 1 < qEnd) {
                k++;
                iwork[k] = idx[q];
                q++;
              }
            }
          } else {
            iwork[k] = idx[q];
            q++;
            if (q + 1 == qEnd) {
              while (p < pEnd) {
                k++;
                iwork[k] = idx[p - 1];
                p++;
              }
            }
          }
          k++;
        }
        for (k = 0; k < kEnd; k++) {
          idx[(j + k) - 1] = iwork[k];
        }
        j = qEnd;
      }
      b_i = nb;
    }
  }
  b.set_size(1, a.size(1));
  for (k = 0; k < i; k++) {
    b[k] = a[idx[k] - 1];
  }
  k = 0;
  while ((k + 1 <= i) && muDoubleScalarIsInf(b[k]) && (b[k] < 0.0)) {
    k++;
  }
  n = k;
  k = a.size(1);
  while ((k >= 1) && muDoubleScalarIsNaN(b[k - 1])) {
    k--;
  }
  b_i = a.size(1) - k;
  exitg1 = false;
  while ((!exitg1) && (k >= 1)) {
    x = b[k - 1];
    if (muDoubleScalarIsInf(x) && (x > 0.0)) {
      k--;
    } else {
      exitg1 = true;
    }
  }
  i = (a.size(1) - k) - b_i;
  nb = -1;
  if (n > 0) {
    nb = 0;
  }
  while (n + 1 <= k) {
    x = b[n];
    do {
      n++;
    } while (!((n + 1 > k) || (b[n] != x)));
    nb++;
    b[nb] = x;
  }
  if (i > 0) {
    nb++;
    b[nb] = b[k];
  }
  n = k + i;
  for (j = 0; j < b_i; j++) {
    b[(nb + j) + 1] = b[n + j];
  }
  if (b_i - 1 >= 0) {
    nb += b_i;
  }
  if (nb + 1 < 1) {
    i = 0;
  } else {
    i = nb + 1;
  }
  b.set_size(b.size(0), i);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

} // namespace coder

// End of code generation (unique.cpp)
