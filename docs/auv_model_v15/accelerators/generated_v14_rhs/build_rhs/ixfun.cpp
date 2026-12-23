//
// ixfun.cpp
//
// Code generation for function 'ixfun'
//

// Include files
#include "ixfun.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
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

void expand_atan2(const array<real_T, 2U> &a, const array<real_T, 2U> &b,
                  array<real_T, 2U> &c)
{
  int32_T sak;
  int32_T sbk;
  sak = a.size(1);
  sbk = b.size(1);
  if (b.size(1) == 1) {
    sak = a.size(1);
  } else if (a.size(1) == 1) {
    sak = b.size(1);
  } else {
    sak = muIntScalarMin_sint32(sak, sbk);
  }
  c.set_size(1, sak);
  if (sak != 0) {
    boolean_T b1;
    boolean_T b_b;
    b_b = (a.size(1) != 1);
    b1 = (b.size(1) != 1);
    for (sbk = 0; sbk < sak; sbk++) {
      c[sbk] = muDoubleScalarAtan2(a[b_b * sbk], b[b1 * sbk]);
    }
  }
}

void expand_min(const array<real_T, 2U> &a, const array<real_T, 2U> &b,
                array<real_T, 2U> &c)
{
  int32_T sak;
  int32_T sbk;
  sak = a.size(1);
  sbk = b.size(1);
  if (b.size(1) == 1) {
    sak = a.size(1);
  } else if (a.size(1) == 1) {
    sak = b.size(1);
  } else {
    sak = muIntScalarMin_sint32(sak, sbk);
  }
  c.set_size(1, sak);
  if (sak != 0) {
    boolean_T b1;
    boolean_T b_b;
    b_b = (a.size(1) != 1);
    b1 = (b.size(1) != 1);
    for (sbk = 0; sbk < sak; sbk++) {
      c[sbk] = muDoubleScalarMin(a[b_b * sbk], b[b1 * sbk]);
    }
  }
}

} // namespace internal
} // namespace coder

// End of code generation (ixfun.cpp)
