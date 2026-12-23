//
// vecnorm.cpp
//
// Code generation for function 'vecnorm'
//

// Include files
#include "vecnorm.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include "mwmathutil.h"

// Function Definitions
namespace coder {
void vecnorm(const array<real_T, 2U> &x, array<real_T, 2U> &y)
{
  int32_T ncols_tmp;
  ncols_tmp = x.size(1);
  y.set_size(1, x.size(1));
  for (int32_T j{0}; j < ncols_tmp; j++) {
    real_T b_y;
    real_T scale;
    int32_T ix0;
    int32_T kend;
    ix0 = j * 3;
    b_y = 0.0;
    scale = 3.3121686421112381E-170;
    kend = ix0 + 3;
    for (int32_T k{ix0 + 1}; k <= kend; k++) {
      real_T absxk;
      absxk = muDoubleScalarAbs(x[k - 1]);
      if (absxk > scale) {
        real_T t;
        t = scale / absxk;
        b_y = b_y * t * t + 1.0;
        scale = absxk;
      } else {
        real_T t;
        t = absxk / scale;
        b_y += t * t;
      }
    }
    y[j] = scale * muDoubleScalarSqrt(b_y);
  }
}

} // namespace coder

// End of code generation (vecnorm.cpp)
