//
// unique.cpp
//
// Code generation for function 'unique'
//

// Include files
#include "unique.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include "mwmathutil.h"

// Function Declarations
namespace coder {
static int32_T count_nonfinites(const array<real_T, 2U> &b, int32_T nb,
                                int32_T &nFinite, int32_T &nPInf,
                                int32_T &nNaN);

}

// Function Definitions
namespace coder {
static int32_T count_nonfinites(const array<real_T, 2U> &b, int32_T nb,
                                int32_T &nFinite, int32_T &nPInf, int32_T &nNaN)
{
  int32_T k;
  int32_T nMInf;
  boolean_T exitg1;
  k = 0;
  while ((k + 1 <= nb) && muDoubleScalarIsInf(b[k]) && (b[k] < 0.0)) {
    k++;
  }
  nMInf = k;
  k = nb;
  while ((k >= 1) && muDoubleScalarIsNaN(b[k - 1])) {
    k--;
  }
  nNaN = nb - k;
  exitg1 = false;
  while ((!exitg1) && (k >= 1)) {
    real_T d;
    d = b[k - 1];
    if (muDoubleScalarIsInf(d) && (d > 0.0)) {
      k--;
    } else {
      exitg1 = true;
    }
  }
  nPInf = (nb - k) - nNaN;
  nFinite = k - nMInf;
  return nMInf;
}

void b_unique_vector(const real_T a[2], real_T b_data[], int32_T b_size[2])
{
  array<real_T, 2U> b_b_data;
  int32_T k;
  int32_T khi;
  int32_T nInf;
  int32_T nMInf;
  int32_T nNaN;
  int32_T nb;
  int8_T idx_idx_0;
  int8_T idx_idx_1;
  if ((a[0] <= a[1]) || muDoubleScalarIsNaN(a[1])) {
    idx_idx_0 = 1;
    idx_idx_1 = 2;
  } else {
    idx_idx_0 = 2;
    idx_idx_1 = 1;
  }
  b_size[0] = 1;
  b_data[0] = a[idx_idx_0 - 1];
  b_data[1] = a[idx_idx_1 - 1];
  b_b_data.set(&b_data[0], 1, 2);
  nMInf = count_nonfinites(b_b_data, 2, khi, nInf, nNaN);
  nb = -1;
  if (nMInf > 0) {
    nb = 0;
  }
  khi += nMInf;
  k = nMInf + 1;
  while (k <= khi) {
    real_T x;
    x = b_data[k - 1];
    do {
      k++;
    } while (!((k > khi) || (b_data[1] != x)));
    nb++;
    b_data[nb] = x;
  }
  if (nInf > 0) {
    nb++;
    b_data[nb] = b_data[khi];
  }
  k = khi + nInf;
  khi = static_cast<uint8_T>(nNaN);
  for (nMInf = 0; nMInf < khi; nMInf++) {
    b_data[(nb + nMInf) + 1] = b_data[k + nMInf];
  }
  if (static_cast<uint8_T>(nNaN) - 1 >= 0) {
    nb += static_cast<uint8_T>(nNaN);
  }
  if (nb + 1 < 1) {
    b_size[1] = 0;
  } else {
    b_size[1] = nb + 1;
  }
}

void unique_vector(const array<real_T, 2U> &a, array<real_T, 2U> &b)
{
  array<int32_T, 2U> idx;
  array<int32_T, 1U> iwork;
  real_T x;
  int32_T b_i;
  int32_T i;
  int32_T i2;
  int32_T j;
  int32_T k;
  int32_T khi;
  int32_T n;
  int32_T nb;
  int32_T qEnd;
  emlrtHeapReferenceStackEnterFcnR2012b(emlrtRootTLSGlobal);
  khi = a.size(1);
  n = a.size(1) + 1;
  idx.set_size(1, a.size(1));
  for (i = 0; i < khi; i++) {
    idx[i] = 0;
  }
  if (a.size(1) != 0) {
    iwork.set_size(a.size(1));
    i = a.size(1) - 1;
    for (k = 1; k <= i; k += 2) {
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
      i2 = b_i << 1;
      j = 1;
      for (nb = b_i + 1; nb < n; nb = qEnd + b_i) {
        int32_T kEnd;
        int32_T p;
        int32_T q;
        p = j;
        q = nb - 1;
        qEnd = j + i2;
        if (qEnd > n) {
          qEnd = n;
        }
        k = 0;
        kEnd = qEnd - j;
        while (k + 1 <= kEnd) {
          x = a[idx[q] - 1];
          i = idx[p - 1];
          if ((a[i - 1] <= x) || muDoubleScalarIsNaN(x)) {
            iwork[k] = i;
            p++;
            if (p == nb) {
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
              while (p < nb) {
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
      b_i = i2;
    }
  }
  b.set_size(1, a.size(1));
  for (k = 0; k < khi; k++) {
    b[k] = a[idx[k] - 1];
  }
  b_i = count_nonfinites(b, a.size(1), khi, n, i2);
  nb = -1;
  if (b_i > 0) {
    nb = 0;
  }
  khi += b_i;
  while (b_i + 1 <= khi) {
    x = b[b_i];
    do {
      b_i++;
    } while (!((b_i + 1 > khi) || (b[b_i] != x)));
    nb++;
    b[nb] = x;
  }
  if (n > 0) {
    nb++;
    b[nb] = b[khi];
  }
  b_i = khi + n;
  for (j = 0; j < i2; j++) {
    b[(nb + j) + 1] = b[b_i + j];
  }
  if (i2 - 1 >= 0) {
    nb += i2;
  }
  if (nb + 1 < 1) {
    khi = 0;
  } else {
    khi = nb + 1;
  }
  b.set_size(b.size(0), khi);
  emlrtHeapReferenceStackLeaveFcnR2012b(emlrtRootTLSGlobal);
}

void unique_vector(const real_T a[5], real_T b_data[], int32_T b_size[2])
{
  array<real_T, 2U> b_b_data;
  real_T x;
  int32_T idx[5];
  int32_T iwork[5];
  int32_T b_i;
  int32_T i;
  int32_T i2;
  int32_T j;
  int32_T khi;
  int32_T nb;
  int32_T pEnd;
  int32_T qEnd;
  for (i = 0; i < 5; i++) {
    idx[i] = 0;
  }
  for (khi = 0; khi <= 3; khi += 2) {
    x = a[khi + 1];
    if ((a[khi] <= x) || muDoubleScalarIsNaN(x)) {
      idx[khi] = khi + 1;
      idx[khi + 1] = khi + 2;
    } else {
      idx[khi] = khi + 2;
      idx[khi + 1] = khi + 1;
    }
  }
  idx[4] = 5;
  b_i = 2;
  while (b_i < 5) {
    i2 = b_i << 1;
    j = 1;
    for (pEnd = b_i + 1; pEnd < 6; pEnd = qEnd + b_i) {
      int32_T kEnd;
      int32_T q;
      nb = j;
      q = pEnd - 1;
      qEnd = j + i2;
      if (qEnd > 6) {
        qEnd = 6;
      }
      khi = 0;
      kEnd = qEnd - j;
      while (khi + 1 <= kEnd) {
        x = a[idx[q] - 1];
        i = idx[nb - 1];
        if ((a[i - 1] <= x) || muDoubleScalarIsNaN(x)) {
          iwork[khi] = i;
          nb++;
          if (nb == pEnd) {
            while (q + 1 < qEnd) {
              khi++;
              iwork[khi] = idx[q];
              q++;
            }
          }
        } else {
          iwork[khi] = idx[q];
          q++;
          if (q + 1 == qEnd) {
            while (nb < pEnd) {
              khi++;
              iwork[khi] = idx[nb - 1];
              nb++;
            }
          }
        }
        khi++;
      }
      for (khi = 0; khi < kEnd; khi++) {
        idx[(j + khi) - 1] = iwork[khi];
      }
      j = qEnd;
    }
    b_i = i2;
  }
  b_size[0] = 1;
  for (khi = 0; khi < 5; khi++) {
    b_data[khi] = a[idx[khi] - 1];
  }
  b_b_data.set(&b_data[0], 1, 5);
  i2 = count_nonfinites(b_b_data, 5, khi, b_i, pEnd);
  nb = -1;
  if (i2 > 0) {
    nb = 0;
  }
  khi += i2;
  while (i2 + 1 <= khi) {
    x = b_data[i2];
    do {
      i2++;
    } while (!((i2 + 1 > khi) || (b_data[i2] != x)));
    nb++;
    b_data[nb] = x;
  }
  if (b_i > 0) {
    nb++;
    b_data[nb] = b_data[khi];
  }
  i2 = khi + b_i;
  i = static_cast<uint8_T>(pEnd);
  for (j = 0; j < i; j++) {
    b_data[(nb + j) + 1] = b_data[i2 + j];
  }
  if (static_cast<uint8_T>(pEnd) - 1 >= 0) {
    nb += static_cast<uint8_T>(pEnd);
  }
  if (nb + 1 < 1) {
    b_size[1] = 0;
  } else {
    b_size[1] = nb + 1;
  }
}

} // namespace coder

// End of code generation (unique.cpp)
