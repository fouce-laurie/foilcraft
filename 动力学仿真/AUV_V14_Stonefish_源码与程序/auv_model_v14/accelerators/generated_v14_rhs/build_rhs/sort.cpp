//
// sort.cpp
//
// Code generation for function 'sort'
//

// Include files
#include "sort.h"
#include "rt_nonfinite.h"
#include "sortIdx.h"
#include "mwmathutil.h"
#include <algorithm>
#include <cstring>

// Function Definitions
namespace coder {
namespace internal {
void b_sort(real_T x[5])
{
  real_T xwork[5];
  real_T x4[4];
  int32_T i;
  int32_T i1;
  int32_T i2;
  int32_T ib;
  int32_T nNaNs;
  x4[0] = 0.0;
  x4[1] = 0.0;
  x4[2] = 0.0;
  x4[3] = 0.0;
  nNaNs = 0;
  ib = 0;
  for (int32_T k{0}; k < 5; k++) {
    if (muDoubleScalarIsNaN(x[k])) {
      xwork[4 - nNaNs] = x[k];
      nNaNs++;
    } else {
      ib++;
      x4[ib - 1] = x[k];
      if (ib == 4) {
        real_T d;
        real_T d1;
        int32_T b_i1;
        int32_T i3;
        int32_T i4;
        ib = k - nNaNs;
        if (x4[0] <= x4[1]) {
          i1 = 1;
          i2 = 2;
        } else {
          i1 = 2;
          i2 = 1;
        }
        if (x4[2] <= x4[3]) {
          i3 = 3;
          i4 = 4;
        } else {
          i3 = 4;
          i4 = 3;
        }
        d = x4[i1 - 1];
        d1 = x4[i3 - 1];
        if (d <= d1) {
          d = x4[i2 - 1];
          if (d <= d1) {
            i = i1;
            b_i1 = i2;
            i1 = i3;
            i2 = i4;
          } else if (d <= x4[i4 - 1]) {
            i = i1;
            b_i1 = i3;
            i1 = i2;
            i2 = i4;
          } else {
            i = i1;
            b_i1 = i3;
            i1 = i4;
          }
        } else {
          d1 = x4[i4 - 1];
          if (d <= d1) {
            if (x4[i2 - 1] <= d1) {
              i = i3;
              b_i1 = i1;
              i1 = i2;
              i2 = i4;
            } else {
              i = i3;
              b_i1 = i1;
              i1 = i4;
            }
          } else {
            i = i3;
            b_i1 = i4;
          }
        }
        x[ib - 3] = x4[i - 1];
        x[ib - 2] = x4[b_i1 - 1];
        x[ib - 1] = x4[i1 - 1];
        x[ib] = x4[i2 - 1];
        ib = 0;
      }
    }
  }
  if (ib > 0) {
    int8_T perm[4];
    perm[1] = 0;
    perm[2] = 0;
    perm[3] = 0;
    if (ib == 1) {
      perm[0] = 1;
    } else if (ib == 2) {
      if (x4[0] <= x4[1]) {
        perm[0] = 1;
        perm[1] = 2;
      } else {
        perm[0] = 2;
        perm[1] = 1;
      }
    } else if (x4[0] <= x4[1]) {
      if (x4[1] <= x4[2]) {
        perm[0] = 1;
        perm[1] = 2;
        perm[2] = 3;
      } else if (x4[0] <= x4[2]) {
        perm[0] = 1;
        perm[1] = 3;
        perm[2] = 2;
      } else {
        perm[0] = 3;
        perm[1] = 1;
        perm[2] = 2;
      }
    } else if (x4[0] <= x4[2]) {
      perm[0] = 2;
      perm[1] = 1;
      perm[2] = 3;
    } else if (x4[1] <= x4[2]) {
      perm[0] = 2;
      perm[1] = 3;
      perm[2] = 1;
    } else {
      perm[0] = 3;
      perm[1] = 2;
      perm[2] = 1;
    }
    i = static_cast<uint8_T>(ib);
    for (int32_T k{0}; k < i; k++) {
      x[((k - nNaNs) - ib) + 5] = x4[perm[k] - 1];
    }
  }
  ib = (nNaNs >> 1) + 5;
  for (int32_T k{0}; k <= ib - 6; k++) {
    i = (k - nNaNs) + 5;
    x[i] = xwork[4 - k];
    x[4 - k] = xwork[i];
  }
  if ((static_cast<uint32_T>(nNaNs) & 1U) != 0U) {
    i = ib - nNaNs;
    x[i] = xwork[i];
  }
  if (5 - nNaNs > 4) {
    for (i1 = 0; i1 < 5; i1++) {
      xwork[i1] = x[i1];
    }
    i2 = 0;
    ib = -1;
    int32_T exitg1;
    do {
      exitg1 = 0;
      ib++;
      if (xwork[i2] <= xwork[4]) {
        x[ib] = xwork[i2];
        if (i2 + 1 < 4) {
          i2++;
        } else {
          exitg1 = 1;
        }
      } else {
        x[ib] = xwork[4];
        ib -= i2;
        for (i1 = i2 + 1; i1 < 5; i1++) {
          x[ib + i1] = xwork[i1 - 1];
        }
        exitg1 = 1;
      }
    } while (exitg1 == 0);
  }
}

void b_sort(real_T x[7], int32_T idx[7])
{
  real_T xwork[7];
  real_T x4[4];
  int32_T iwork[7];
  int32_T b_i;
  int32_T b_i1;
  int32_T i;
  int32_T i1;
  int32_T i2;
  int32_T i3;
  int32_T nNaNs;
  int8_T idx4[4];
  for (i = 0; i < 7; i++) {
    idx[i] = 0;
  }
  x4[0] = 0.0;
  idx4[0] = 0;
  x4[1] = 0.0;
  idx4[1] = 0;
  x4[2] = 0.0;
  idx4[2] = 0;
  x4[3] = 0.0;
  idx4[3] = 0;
  nNaNs = 0;
  i = 0;
  for (int32_T k{0}; k < 7; k++) {
    if (muDoubleScalarIsNaN(x[k])) {
      idx[6 - nNaNs] = k + 1;
      xwork[6 - nNaNs] = x[k];
      nNaNs++;
    } else {
      i++;
      idx4[i - 1] = static_cast<int8_T>(k + 1);
      x4[i - 1] = x[k];
      if (i == 4) {
        real_T d;
        real_T d1;
        int32_T i4;
        i = k - nNaNs;
        if (x4[0] <= x4[1]) {
          i1 = 1;
          i2 = 2;
        } else {
          i1 = 2;
          i2 = 1;
        }
        if (x4[2] <= x4[3]) {
          i3 = 3;
          i4 = 4;
        } else {
          i3 = 4;
          i4 = 3;
        }
        d = x4[i1 - 1];
        d1 = x4[i3 - 1];
        if (d <= d1) {
          d = x4[i2 - 1];
          if (d <= d1) {
            b_i = i1;
            b_i1 = i2;
            i1 = i3;
            i2 = i4;
          } else if (d <= x4[i4 - 1]) {
            b_i = i1;
            b_i1 = i3;
            i1 = i2;
            i2 = i4;
          } else {
            b_i = i1;
            b_i1 = i3;
            i1 = i4;
          }
        } else {
          d1 = x4[i4 - 1];
          if (d <= d1) {
            if (x4[i2 - 1] <= d1) {
              b_i = i3;
              b_i1 = i1;
              i1 = i2;
              i2 = i4;
            } else {
              b_i = i3;
              b_i1 = i1;
              i1 = i4;
            }
          } else {
            b_i = i3;
            b_i1 = i4;
          }
        }
        idx[i - 3] = idx4[b_i - 1];
        idx[i - 2] = idx4[b_i1 - 1];
        idx[i - 1] = idx4[i1 - 1];
        idx[i] = idx4[i2 - 1];
        x[i - 3] = x4[b_i - 1];
        x[i - 2] = x4[b_i1 - 1];
        x[i - 1] = x4[i1 - 1];
        x[i] = x4[i2 - 1];
        i = 0;
      }
    }
  }
  if (i > 0) {
    int8_T perm[4];
    perm[1] = 0;
    perm[2] = 0;
    perm[3] = 0;
    if (i == 1) {
      perm[0] = 1;
    } else if (i == 2) {
      if (x4[0] <= x4[1]) {
        perm[0] = 1;
        perm[1] = 2;
      } else {
        perm[0] = 2;
        perm[1] = 1;
      }
    } else if (x4[0] <= x4[1]) {
      if (x4[1] <= x4[2]) {
        perm[0] = 1;
        perm[1] = 2;
        perm[2] = 3;
      } else if (x4[0] <= x4[2]) {
        perm[0] = 1;
        perm[1] = 3;
        perm[2] = 2;
      } else {
        perm[0] = 3;
        perm[1] = 1;
        perm[2] = 2;
      }
    } else if (x4[0] <= x4[2]) {
      perm[0] = 2;
      perm[1] = 1;
      perm[2] = 3;
    } else if (x4[1] <= x4[2]) {
      perm[0] = 2;
      perm[1] = 3;
      perm[2] = 1;
    } else {
      perm[0] = 3;
      perm[1] = 2;
      perm[2] = 1;
    }
    b_i = static_cast<uint8_T>(i);
    for (int32_T k{0}; k < b_i; k++) {
      i3 = ((k - nNaNs) - i) + 7;
      b_i1 = perm[k];
      idx[i3] = idx4[b_i1 - 1];
      x[i3] = x4[b_i1 - 1];
    }
  }
  i = (nNaNs >> 1) + 7;
  for (int32_T k{0}; k <= i - 8; k++) {
    i1 = (k - nNaNs) + 7;
    i2 = idx[i1];
    idx[i1] = idx[6 - k];
    idx[6 - k] = i2;
    x[i1] = xwork[6 - k];
    x[6 - k] = xwork[i1];
  }
  if ((static_cast<uint32_T>(nNaNs) & 1U) != 0U) {
    b_i = i - nNaNs;
    x[b_i] = xwork[b_i];
  }
  if (7 - nNaNs > 4) {
    for (i = 0; i < 7; i++) {
      iwork[i] = 0;
    }
    if (3 - nNaNs != 0) {
      i = 7 - nNaNs;
      if (i - 1 >= 0) {
        std::copy(&idx[0], &idx[i], &iwork[0]);
        std::copy(&x[0], &x[i], &xwork[0]);
      }
      i2 = 0;
      i = 4;
      i1 = -1;
      int32_T exitg1;
      do {
        exitg1 = 0;
        i1++;
        if (xwork[i2] <= xwork[i]) {
          idx[i1] = iwork[i2];
          x[i1] = xwork[i2];
          if (i2 + 1 < 4) {
            i2++;
          } else {
            exitg1 = 1;
          }
        } else {
          idx[i1] = iwork[i];
          x[i1] = xwork[i];
          if (i + 1 < 7 - nNaNs) {
            i++;
          } else {
            i = i1 - i2;
            for (i1 = i2 + 1; i1 < 5; i1++) {
              i3 = i + i1;
              idx[i3] = iwork[i1 - 1];
              x[i3] = xwork[i1 - 1];
            }
            exitg1 = 1;
          }
        }
      } while (exitg1 == 0);
    }
  }
}

void c_sort(real_T x[28], int32_T idx[28])
{
  real_T xwork[28];
  real_T x4[4];
  int32_T iwork[28];
  int32_T b_i1;
  int32_T i;
  int32_T i1;
  int32_T i3;
  int32_T ib;
  int32_T nNaNs;
  int32_T quartetOffset;
  int8_T idx4[4];
  std::memset(&idx[0], 0, 28U * sizeof(int32_T));
  x4[0] = 0.0;
  idx4[0] = 0;
  x4[1] = 0.0;
  idx4[1] = 0;
  x4[2] = 0.0;
  idx4[2] = 0;
  x4[3] = 0.0;
  idx4[3] = 0;
  nNaNs = 0;
  ib = 0;
  for (int32_T k{0}; k < 28; k++) {
    if (muDoubleScalarIsNaN(x[k])) {
      idx[27 - nNaNs] = k + 1;
      xwork[27 - nNaNs] = x[k];
      nNaNs++;
    } else {
      ib++;
      idx4[ib - 1] = static_cast<int8_T>(k + 1);
      x4[ib - 1] = x[k];
      if (ib == 4) {
        real_T d;
        real_T d1;
        int32_T i4;
        quartetOffset = k - nNaNs;
        if (x4[0] <= x4[1]) {
          i1 = 1;
          ib = 2;
        } else {
          i1 = 2;
          ib = 1;
        }
        if (x4[2] <= x4[3]) {
          i3 = 3;
          i4 = 4;
        } else {
          i3 = 4;
          i4 = 3;
        }
        d = x4[i1 - 1];
        d1 = x4[i3 - 1];
        if (d <= d1) {
          d = x4[ib - 1];
          if (d <= d1) {
            i = i1;
            b_i1 = ib;
            i1 = i3;
            ib = i4;
          } else if (d <= x4[i4 - 1]) {
            i = i1;
            b_i1 = i3;
            i1 = ib;
            ib = i4;
          } else {
            i = i1;
            b_i1 = i3;
            i1 = i4;
          }
        } else {
          d1 = x4[i4 - 1];
          if (d <= d1) {
            if (x4[ib - 1] <= d1) {
              i = i3;
              b_i1 = i1;
              i1 = ib;
              ib = i4;
            } else {
              i = i3;
              b_i1 = i1;
              i1 = i4;
            }
          } else {
            i = i3;
            b_i1 = i4;
          }
        }
        idx[quartetOffset - 3] = idx4[i - 1];
        idx[quartetOffset - 2] = idx4[b_i1 - 1];
        idx[quartetOffset - 1] = idx4[i1 - 1];
        idx[quartetOffset] = idx4[ib - 1];
        x[quartetOffset - 3] = x4[i - 1];
        x[quartetOffset - 2] = x4[b_i1 - 1];
        x[quartetOffset - 1] = x4[i1 - 1];
        x[quartetOffset] = x4[ib - 1];
        ib = 0;
      }
    }
  }
  if (ib > 0) {
    int8_T perm[4];
    perm[1] = 0;
    perm[2] = 0;
    perm[3] = 0;
    if (ib == 1) {
      perm[0] = 1;
    } else if (ib == 2) {
      if (x4[0] <= x4[1]) {
        perm[0] = 1;
        perm[1] = 2;
      } else {
        perm[0] = 2;
        perm[1] = 1;
      }
    } else if (x4[0] <= x4[1]) {
      if (x4[1] <= x4[2]) {
        perm[0] = 1;
        perm[1] = 2;
        perm[2] = 3;
      } else if (x4[0] <= x4[2]) {
        perm[0] = 1;
        perm[1] = 3;
        perm[2] = 2;
      } else {
        perm[0] = 3;
        perm[1] = 1;
        perm[2] = 2;
      }
    } else if (x4[0] <= x4[2]) {
      perm[0] = 2;
      perm[1] = 1;
      perm[2] = 3;
    } else if (x4[1] <= x4[2]) {
      perm[0] = 2;
      perm[1] = 3;
      perm[2] = 1;
    } else {
      perm[0] = 3;
      perm[1] = 2;
      perm[2] = 1;
    }
    i = static_cast<uint8_T>(ib);
    for (int32_T k{0}; k < i; k++) {
      quartetOffset = ((k - nNaNs) - ib) + 28;
      b_i1 = perm[k];
      idx[quartetOffset] = idx4[b_i1 - 1];
      x[quartetOffset] = x4[b_i1 - 1];
    }
  }
  ib = (nNaNs >> 1) + 28;
  for (int32_T k{0}; k <= ib - 29; k++) {
    i1 = (k - nNaNs) + 28;
    quartetOffset = idx[i1];
    idx[i1] = idx[27 - k];
    idx[27 - k] = quartetOffset;
    x[i1] = xwork[27 - k];
    x[27 - k] = xwork[i1];
  }
  if ((static_cast<uint32_T>(nNaNs) & 1U) != 0U) {
    i = ib - nNaNs;
    x[i] = xwork[i];
  }
  if (28 - nNaNs > 1) {
    std::memset(&iwork[0], 0, 28U * sizeof(int32_T));
    i3 = (28 - nNaNs) >> 2;
    quartetOffset = 4;
    while (i3 > 1) {
      if ((static_cast<uint32_T>(i3) & 1U) != 0U) {
        i3--;
        ib = quartetOffset * i3;
        i1 = 28 - (nNaNs + ib);
        if (i1 > quartetOffset) {
          c_merge(idx, x, ib, quartetOffset, i1 - quartetOffset, iwork, xwork);
        }
      }
      ib = quartetOffset << 1;
      i3 >>= 1;
      for (int32_T k{0}; k < i3; k++) {
        c_merge(idx, x, k * ib, quartetOffset, quartetOffset, iwork, xwork);
      }
      quartetOffset = ib;
    }
    if (28 - nNaNs > quartetOffset) {
      c_merge(idx, x, 0, quartetOffset, 28 - (nNaNs + quartetOffset), iwork,
              xwork);
    }
  }
}

void sort(real_T x[3])
{
  if ((x[0] <= x[1]) || muDoubleScalarIsNaN(x[1])) {
    if ((!(x[1] <= x[2])) && (!muDoubleScalarIsNaN(x[2]))) {
      if ((x[0] <= x[2]) || muDoubleScalarIsNaN(x[2])) {
        real_T tmp;
        tmp = x[1];
        x[1] = x[2];
        x[2] = tmp;
      } else {
        real_T tmp;
        tmp = x[2];
        x[2] = x[1];
        x[1] = x[0];
        x[0] = tmp;
      }
    }
  } else if ((x[0] <= x[2]) || muDoubleScalarIsNaN(x[2])) {
    real_T tmp;
    tmp = x[0];
    x[0] = x[1];
    x[1] = tmp;
  } else if ((x[1] <= x[2]) || muDoubleScalarIsNaN(x[2])) {
    real_T tmp;
    tmp = x[0];
    x[0] = x[1];
    x[1] = x[2];
    x[2] = tmp;
  } else {
    real_T tmp;
    tmp = x[0];
    x[0] = x[2];
    x[2] = tmp;
  }
}

int32_T sort(real_T x_data[], const int32_T &x_size, int32_T idx_data[])
{
  real_T vwork_data[20];
  int32_T dim;
  int32_T i;
  int32_T idx_size;
  int32_T vstride;
  int32_T vwork_size;
  dim = 2;
  if (x_size != 1) {
    dim = 1;
  }
  if (dim <= 1) {
    vwork_size = x_size;
  } else {
    vwork_size = 1;
  }
  idx_size = x_size;
  vstride = 1;
  i = dim - 2;
  for (int32_T k{0}; k <= i; k++) {
    vstride *= x_size;
  }
  for (int32_T j{0}; j < vstride; j++) {
    int32_T iidx_data[20];
    for (int32_T k{0}; k < vwork_size; k++) {
      vwork_data[k] = x_data[j + k * vstride];
      iidx_data[k] = 0;
    }
    if (vwork_size != 0) {
      real_T xwork_data[20];
      real_T x4[4];
      int32_T iwork_data[20];
      int32_T b_i1;
      int32_T i1;
      int32_T i2;
      int32_T i3;
      int32_T i4;
      int32_T nNaNs;
      int8_T idx4[4];
      x4[0] = 0.0;
      idx4[0] = 0;
      x4[1] = 0.0;
      idx4[1] = 0;
      x4[2] = 0.0;
      idx4[2] = 0;
      x4[3] = 0.0;
      idx4[3] = 0;
      nNaNs = 0;
      dim = 0;
      for (int32_T k{0}; k < vwork_size; k++) {
        iwork_data[k] = 0;
        if (muDoubleScalarIsNaN(vwork_data[k])) {
          i3 = (vwork_size - nNaNs) - 1;
          iidx_data[i3] = k + 1;
          xwork_data[i3] = vwork_data[k];
          nNaNs++;
        } else {
          dim++;
          idx4[dim - 1] = static_cast<int8_T>(k + 1);
          x4[dim - 1] = vwork_data[k];
          if (dim == 4) {
            real_T d;
            real_T d1;
            dim = k - nNaNs;
            if (x4[0] <= x4[1]) {
              i1 = 1;
              i2 = 2;
            } else {
              i1 = 2;
              i2 = 1;
            }
            if (x4[2] <= x4[3]) {
              i3 = 3;
              i4 = 4;
            } else {
              i3 = 4;
              i4 = 3;
            }
            d = x4[i1 - 1];
            d1 = x4[i3 - 1];
            if (d <= d1) {
              d = x4[i2 - 1];
              if (d <= d1) {
                i = i1;
                b_i1 = i2;
                i1 = i3;
                i2 = i4;
              } else if (d <= x4[i4 - 1]) {
                i = i1;
                b_i1 = i3;
                i1 = i2;
                i2 = i4;
              } else {
                i = i1;
                b_i1 = i3;
                i1 = i4;
              }
            } else {
              d1 = x4[i4 - 1];
              if (d <= d1) {
                if (x4[i2 - 1] <= d1) {
                  i = i3;
                  b_i1 = i1;
                  i1 = i2;
                  i2 = i4;
                } else {
                  i = i3;
                  b_i1 = i1;
                  i1 = i4;
                }
              } else {
                i = i3;
                b_i1 = i4;
              }
            }
            iidx_data[dim - 3] = idx4[i - 1];
            iidx_data[dim - 2] = idx4[b_i1 - 1];
            iidx_data[dim - 1] = idx4[i1 - 1];
            iidx_data[dim] = idx4[i2 - 1];
            vwork_data[dim - 3] = x4[i - 1];
            vwork_data[dim - 2] = x4[b_i1 - 1];
            vwork_data[dim - 1] = x4[i1 - 1];
            vwork_data[dim] = x4[i2 - 1];
            dim = 0;
          }
        }
      }
      i4 = vwork_size - nNaNs;
      if (dim > 0) {
        int8_T perm[4];
        perm[1] = 0;
        perm[2] = 0;
        perm[3] = 0;
        if (dim == 1) {
          perm[0] = 1;
        } else if (dim == 2) {
          if (x4[0] <= x4[1]) {
            perm[0] = 1;
            perm[1] = 2;
          } else {
            perm[0] = 2;
            perm[1] = 1;
          }
        } else if (x4[0] <= x4[1]) {
          if (x4[1] <= x4[2]) {
            perm[0] = 1;
            perm[1] = 2;
            perm[2] = 3;
          } else if (x4[0] <= x4[2]) {
            perm[0] = 1;
            perm[1] = 3;
            perm[2] = 2;
          } else {
            perm[0] = 3;
            perm[1] = 1;
            perm[2] = 2;
          }
        } else if (x4[0] <= x4[2]) {
          perm[0] = 2;
          perm[1] = 1;
          perm[2] = 3;
        } else if (x4[1] <= x4[2]) {
          perm[0] = 2;
          perm[1] = 3;
          perm[2] = 1;
        } else {
          perm[0] = 3;
          perm[1] = 2;
          perm[2] = 1;
        }
        i = static_cast<uint8_T>(dim);
        for (int32_T k{0}; k < i; k++) {
          i3 = (i4 - dim) + k;
          b_i1 = perm[k];
          iidx_data[i3] = idx4[b_i1 - 1];
          vwork_data[i3] = x4[b_i1 - 1];
        }
      }
      dim = nNaNs >> 1;
      for (int32_T k{0}; k < dim; k++) {
        i1 = i4 + k;
        i2 = iidx_data[i1];
        i3 = (vwork_size - k) - 1;
        iidx_data[i1] = iidx_data[i3];
        iidx_data[i3] = i2;
        vwork_data[i1] = xwork_data[i3];
        vwork_data[i3] = xwork_data[i1];
      }
      if ((static_cast<uint32_T>(nNaNs) & 1U) != 0U) {
        dim += i4;
        vwork_data[dim] = xwork_data[dim];
      }
      if (i4 > 1) {
        i3 = i4 >> 2;
        i2 = 4;
        while (i3 > 1) {
          if ((static_cast<uint32_T>(i3) & 1U) != 0U) {
            i3--;
            dim = i2 * i3;
            i1 = i4 - dim;
            if (i1 > i2) {
              merge(iidx_data, vwork_data, dim, i2, i1 - i2, iwork_data,
                    xwork_data);
            }
          }
          dim = i2 << 1;
          i3 >>= 1;
          for (int32_T k{0}; k < i3; k++) {
            merge(iidx_data, vwork_data, k * dim, i2, i2, iwork_data,
                  xwork_data);
          }
          i2 = dim;
        }
        if (i4 > i2) {
          merge(iidx_data, vwork_data, 0, i2, i4 - i2, iwork_data, xwork_data);
        }
      }
    }
    for (int32_T k{0}; k < vwork_size; k++) {
      i = j + k * vstride;
      x_data[i] = vwork_data[k];
      idx_data[i] = iidx_data[k];
    }
  }
  return idx_size;
}

void sort(real_T x[29], int32_T idx[29])
{
  real_T xwork[29];
  real_T x4[4];
  int32_T iwork[29];
  int32_T b_i1;
  int32_T i;
  int32_T i1;
  int32_T i3;
  int32_T ib;
  int32_T nNaNs;
  int32_T quartetOffset;
  int8_T idx4[4];
  std::memset(&idx[0], 0, 29U * sizeof(int32_T));
  x4[0] = 0.0;
  idx4[0] = 0;
  x4[1] = 0.0;
  idx4[1] = 0;
  x4[2] = 0.0;
  idx4[2] = 0;
  x4[3] = 0.0;
  idx4[3] = 0;
  nNaNs = 0;
  ib = 0;
  for (int32_T k{0}; k < 29; k++) {
    if (muDoubleScalarIsNaN(x[k])) {
      idx[28 - nNaNs] = k + 1;
      xwork[28 - nNaNs] = x[k];
      nNaNs++;
    } else {
      ib++;
      idx4[ib - 1] = static_cast<int8_T>(k + 1);
      x4[ib - 1] = x[k];
      if (ib == 4) {
        real_T d;
        real_T d1;
        int32_T i4;
        quartetOffset = k - nNaNs;
        if (x4[0] <= x4[1]) {
          i1 = 1;
          ib = 2;
        } else {
          i1 = 2;
          ib = 1;
        }
        if (x4[2] <= x4[3]) {
          i3 = 3;
          i4 = 4;
        } else {
          i3 = 4;
          i4 = 3;
        }
        d = x4[i1 - 1];
        d1 = x4[i3 - 1];
        if (d <= d1) {
          d = x4[ib - 1];
          if (d <= d1) {
            i = i1;
            b_i1 = ib;
            i1 = i3;
            ib = i4;
          } else if (d <= x4[i4 - 1]) {
            i = i1;
            b_i1 = i3;
            i1 = ib;
            ib = i4;
          } else {
            i = i1;
            b_i1 = i3;
            i1 = i4;
          }
        } else {
          d1 = x4[i4 - 1];
          if (d <= d1) {
            if (x4[ib - 1] <= d1) {
              i = i3;
              b_i1 = i1;
              i1 = ib;
              ib = i4;
            } else {
              i = i3;
              b_i1 = i1;
              i1 = i4;
            }
          } else {
            i = i3;
            b_i1 = i4;
          }
        }
        idx[quartetOffset - 3] = idx4[i - 1];
        idx[quartetOffset - 2] = idx4[b_i1 - 1];
        idx[quartetOffset - 1] = idx4[i1 - 1];
        idx[quartetOffset] = idx4[ib - 1];
        x[quartetOffset - 3] = x4[i - 1];
        x[quartetOffset - 2] = x4[b_i1 - 1];
        x[quartetOffset - 1] = x4[i1 - 1];
        x[quartetOffset] = x4[ib - 1];
        ib = 0;
      }
    }
  }
  if (ib > 0) {
    int8_T perm[4];
    perm[1] = 0;
    perm[2] = 0;
    perm[3] = 0;
    if (ib == 1) {
      perm[0] = 1;
    } else if (ib == 2) {
      if (x4[0] <= x4[1]) {
        perm[0] = 1;
        perm[1] = 2;
      } else {
        perm[0] = 2;
        perm[1] = 1;
      }
    } else if (x4[0] <= x4[1]) {
      if (x4[1] <= x4[2]) {
        perm[0] = 1;
        perm[1] = 2;
        perm[2] = 3;
      } else if (x4[0] <= x4[2]) {
        perm[0] = 1;
        perm[1] = 3;
        perm[2] = 2;
      } else {
        perm[0] = 3;
        perm[1] = 1;
        perm[2] = 2;
      }
    } else if (x4[0] <= x4[2]) {
      perm[0] = 2;
      perm[1] = 1;
      perm[2] = 3;
    } else if (x4[1] <= x4[2]) {
      perm[0] = 2;
      perm[1] = 3;
      perm[2] = 1;
    } else {
      perm[0] = 3;
      perm[1] = 2;
      perm[2] = 1;
    }
    i = static_cast<uint8_T>(ib);
    for (int32_T k{0}; k < i; k++) {
      quartetOffset = ((k - nNaNs) - ib) + 29;
      b_i1 = perm[k];
      idx[quartetOffset] = idx4[b_i1 - 1];
      x[quartetOffset] = x4[b_i1 - 1];
    }
  }
  ib = (nNaNs >> 1) + 29;
  for (int32_T k{0}; k <= ib - 30; k++) {
    i1 = (k - nNaNs) + 29;
    quartetOffset = idx[i1];
    idx[i1] = idx[28 - k];
    idx[28 - k] = quartetOffset;
    x[i1] = xwork[28 - k];
    x[28 - k] = xwork[i1];
  }
  if ((static_cast<uint32_T>(nNaNs) & 1U) != 0U) {
    i = ib - nNaNs;
    x[i] = xwork[i];
  }
  if (29 - nNaNs > 1) {
    std::memset(&iwork[0], 0, 29U * sizeof(int32_T));
    i3 = (29 - nNaNs) >> 2;
    quartetOffset = 4;
    while (i3 > 1) {
      if ((static_cast<uint32_T>(i3) & 1U) != 0U) {
        i3--;
        ib = quartetOffset * i3;
        i1 = 29 - (nNaNs + ib);
        if (i1 > quartetOffset) {
          b_merge(idx, x, ib, quartetOffset, i1 - quartetOffset, iwork, xwork);
        }
      }
      ib = quartetOffset << 1;
      i3 >>= 1;
      for (int32_T k{0}; k < i3; k++) {
        b_merge(idx, x, k * ib, quartetOffset, quartetOffset, iwork, xwork);
      }
      quartetOffset = ib;
    }
    if (29 - nNaNs > quartetOffset) {
      b_merge(idx, x, 0, quartetOffset, 29 - (nNaNs + quartetOffset), iwork,
              xwork);
    }
  }
}

} // namespace internal
} // namespace coder

// End of code generation (sort.cpp)
