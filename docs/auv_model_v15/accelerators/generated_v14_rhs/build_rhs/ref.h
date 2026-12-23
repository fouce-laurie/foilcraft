//
// ref.h
//
// Code generation for function 'ref'
//

#pragma once

// Include files
#include "rtwtypes.h"
#include "coder_array.h"
#include "emlrt.h"
#include "mex.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// Type Definitions
namespace coder {
class captured_var {
public:
  real_T contents;
};

class b_captured_var {
public:
  real_T contents[3];
};

class c_captured_var {
public:
  array<real_T, 2U> contents;
};

class d_captured_var {
public:
  array<real_T, 1U> contents;
};

class e_captured_var {
public:
  real_T contents[2];
};

} // namespace coder

// End of code generation (ref.h)
