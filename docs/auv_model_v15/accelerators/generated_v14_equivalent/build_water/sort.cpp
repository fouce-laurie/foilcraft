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

// Function Definitions
namespace coder {
namespace internal {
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

} // namespace internal
} // namespace coder

// End of code generation (sort.cpp)
