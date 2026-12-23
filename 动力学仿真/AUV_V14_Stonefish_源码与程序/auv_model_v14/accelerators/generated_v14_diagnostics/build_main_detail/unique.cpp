//
// unique.cpp
//
// Code generation for function 'unique'
//

// Include files
#include "unique.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"

// Function Definitions
namespace coder {
void unique_vector(const real_T a[2], real_T b_data[], int32_T b_size[2])
{
  real_T x;
  int32_T b_k;
  int32_T k;
  int32_T nInf;
  int32_T nMInf;
  int32_T nNaN;
  int32_T nb;
  int8_T idx_idx_0;
  int8_T idx_idx_1;
  boolean_T exitg1;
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
  k = 0;
  while ((k + 1 <= 2) && muDoubleScalarIsInf(b_data[k]) && (b_data[k] < 0.0)) {
    k++;
  }
  nMInf = k;
  k = 2;
  while ((k >= 1) && muDoubleScalarIsNaN(b_data[k - 1])) {
    k--;
  }
  nNaN = 2 - k;
  exitg1 = false;
  while ((!exitg1) && (k >= 1)) {
    x = b_data[k - 1];
    if (muDoubleScalarIsInf(x) && (x > 0.0)) {
      k--;
    } else {
      exitg1 = true;
    }
  }
  nInf = 2 - (k + nNaN);
  nb = -1;
  if (nMInf > 0) {
    nb = 0;
  }
  b_k = nMInf + 1;
  while (b_k <= k) {
    x = b_data[b_k - 1];
    do {
      b_k++;
    } while (!((b_k > k) || (b_data[1] != x)));
    nb++;
    b_data[nb] = x;
  }
  if (nInf > 0) {
    nb++;
    b_data[nb] = b_data[k];
  }
  b_k = k + nInf;
  for (nMInf = 0; nMInf < nNaN; nMInf++) {
    b_data[(nb + nMInf) + 1] = b_data[b_k + nMInf];
  }
  if (nNaN - 1 >= 0) {
    nb += nNaN;
  }
  if (nb + 1 < 1) {
    b_size[1] = 0;
  } else {
    b_size[1] = nb + 1;
  }
}

} // namespace coder

// End of code generation (unique.cpp)
