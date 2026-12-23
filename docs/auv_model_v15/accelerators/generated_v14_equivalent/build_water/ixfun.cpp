//
// ixfun.cpp
//
// Code generation for function 'ixfun'
//

// Include files
#include "ixfun.h"
#include "rt_nonfinite.h"
#include "mwmathutil.h"

// Function Definitions
namespace coder {
namespace internal {
int32_T expand_atan2(const real_T a_data[], int32_T a_size,
                     const real_T b_data[], int32_T b_size, real_T c_data[])
{
  int32_T c_size;
  int8_T csz_idx_0;
  if (b_size == 1) {
    csz_idx_0 = static_cast<int8_T>(a_size);
  } else if (a_size == 1) {
    csz_idx_0 = static_cast<int8_T>(b_size);
  } else {
    csz_idx_0 = static_cast<int8_T>(muIntScalarMin_sint32(a_size, b_size));
  }
  c_size = csz_idx_0;
  if (csz_idx_0 != 0) {
    int32_T i;
    boolean_T b;
    boolean_T b1;
    b = (a_size != 1);
    b1 = (b_size != 1);
    i = csz_idx_0;
    for (int32_T k{0}; k < i; k++) {
      c_data[k] = muDoubleScalarAtan2(a_data[b * k], b_data[b1 * k]);
    }
  }
  return c_size;
}

} // namespace internal
} // namespace coder

// End of code generation (ixfun.cpp)
