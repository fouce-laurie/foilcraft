//
// repmat.cpp
//
// Code generation for function 'repmat'
//

// Include files
#include "repmat.h"
#include "rt_nonfinite.h"
#include "coder_array.h"

// Function Definitions
namespace coder {
void repmat(const real_T a[3], real_T varargin_2, array<real_T, 2U> &b)
{
  int32_T i;
  i = static_cast<int32_T>(varargin_2);
  b.set_size(3, i);
  for (int32_T jtilecol{0}; jtilecol < i; jtilecol++) {
    int32_T ibtile;
    ibtile = jtilecol * 3;
    b[ibtile] = a[0];
    b[ibtile + 1] = a[1];
    b[ibtile + 2] = a[2];
  }
}

} // namespace coder

// End of code generation (repmat.cpp)
