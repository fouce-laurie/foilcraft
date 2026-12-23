//
// combineVectorElements.cpp
//
// Code generation for function 'combineVectorElements'
//

// Include files
#include "combineVectorElements.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "coder_array.h"

// Function Definitions
namespace coder {
void combineVectorElements(const array<real_T, 2U> &x, real_T y[3])
{
  if (x.size(0) < 4096) {
    y[0] = sumColumnB(x, 1, x.size(0));
    y[1] = sumColumnB(x, 2, x.size(0));
    y[2] = sumColumnB(x, 3, x.size(0));
  } else {
    int32_T inb;
    int32_T nfb;
    int32_T nleft;
    nfb = static_cast<int32_T>(static_cast<uint32_T>(x.size(0)) >> 12);
    inb = nfb << 12;
    nleft = x.size(0) - inb;
    for (int32_T col{0}; col < 3; col++) {
      real_T s;
      s = sumColumnB4(x, col + 1, 1);
      for (int32_T ib{2}; ib <= nfb; ib++) {
        s += sumColumnB4(x, col + 1, ((ib - 1) << 12) + 1);
      }
      if (nleft > 0) {
        s += sumColumnB(x, col + 1, nleft, inb + 1);
      }
      y[col] = s;
    }
  }
}

} // namespace coder

// End of code generation (combineVectorElements.cpp)
