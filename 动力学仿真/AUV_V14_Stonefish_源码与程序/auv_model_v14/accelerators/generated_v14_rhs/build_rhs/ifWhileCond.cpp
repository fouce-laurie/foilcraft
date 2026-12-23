//
// ifWhileCond.cpp
//
// Code generation for function 'ifWhileCond'
//

// Include files
#include "ifWhileCond.h"
#include "rt_nonfinite.h"

// Function Definitions
namespace coder {
namespace internal {
boolean_T ifWhileCond(const boolean_T x_data[])
{
  boolean_T y;
  y = true;
  return x_data[0] && y;
}

} // namespace internal
} // namespace coder

// End of code generation (ifWhileCond.cpp)
