//
// strcmp.cpp
//
// Code generation for function 'strcmp'
//

// Include files
#include "strcmp.h"
#include "rt_nonfinite.h"

// Function Definitions
namespace coder {
namespace internal {
boolean_T b_strcmp(const char_T a_data[], const int32_T a_size[2])
{
  static const char_T b_cv[8]{'h', 'a', 'r', 'm', 'o', 'n', 'i', 'c'};
  boolean_T b_bool;
  b_bool = false;
  if (a_size[1] == 8) {
    int32_T kstr;
    kstr = 0;
    int32_T exitg1;
    do {
      exitg1 = 0;
      if (kstr < 8) {
        if (a_data[kstr] != b_cv[kstr]) {
          exitg1 = 1;
        } else {
          kstr++;
        }
      } else {
        b_bool = true;
        exitg1 = 1;
      }
    } while (exitg1 == 0);
  }
  return b_bool;
}

} // namespace internal
} // namespace coder

// End of code generation (strcmp.cpp)
