//
// sumMatrixIncludeNaN.cpp
//
// Code generation for function 'sumMatrixIncludeNaN'
//

// Include files
#include "sumMatrixIncludeNaN.h"
#include "rt_nonfinite.h"

// Function Definitions
namespace coder {
real_T sumColumnB(const real_T x[3])
{
  return (x[0] + x[1]) + x[2];
}

real_T sumColumnB(const real_T x_data[], const int32_T x_size[2], int32_T col,
                  int32_T vlen)
{
  real_T y;
  int32_T i;
  int32_T i0;
  i0 = (col - 1) * x_size[0];
  y = x_data[i0];
  i = static_cast<uint8_T>(vlen - 1);
  for (int32_T k{0}; k < i; k++) {
    y += x_data[(i0 + k) + 1];
  }
  return y;
}

} // namespace coder

// End of code generation (sumMatrixIncludeNaN.cpp)
