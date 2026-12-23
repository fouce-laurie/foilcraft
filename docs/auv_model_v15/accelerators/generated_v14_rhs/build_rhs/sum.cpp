//
// sum.cpp
//
// Code generation for function 'sum'
//

// Include files
#include "sum.h"
#include "rt_nonfinite.h"
#include "sumMatrixIncludeNaN.h"
#include "coder_array.h"
#include <emmintrin.h>

// Function Definitions
namespace coder {
void sum(const real_T x[12], real_T y[6])
{
  _mm_storeu_pd(&y[0], _mm_add_pd(_mm_loadu_pd(&x[0]), _mm_loadu_pd(&x[6])));
  _mm_storeu_pd(&y[2], _mm_add_pd(_mm_loadu_pd(&x[2]), _mm_loadu_pd(&x[8])));
  _mm_storeu_pd(&y[4], _mm_add_pd(_mm_loadu_pd(&x[4]), _mm_loadu_pd(&x[10])));
}

real_T sum(const array<real_T, 2U> &x)
{
  array<real_T, 1U> c_x;
  real_T y;
  if (x.size(1) == 0) {
    y = 0.0;
  } else if (x.size(1) < 4096) {
    int32_T b_x;
    b_x = x.size(1);
    c_x = x.reshape(b_x);
    y = sumColumnB(c_x, x.size(1));
  } else {
    int32_T b_x;
    int32_T inb;
    int32_T nfb;
    int32_T nleft;
    nfb = static_cast<int32_T>(static_cast<uint32_T>(x.size(1)) >> 12);
    inb = nfb << 12;
    nleft = x.size(1) - inb;
    b_x = x.size(1);
    c_x = x.reshape(b_x);
    y = sumColumnB4(c_x, 1);
    if (nfb >= 2) {
      b_x = x.size(1);
    }
    for (int32_T ib{2}; ib <= nfb; ib++) {
      c_x = x.reshape(b_x);
      y += sumColumnB4(c_x, ((ib - 1) << 12) + 1);
    }
    if (nleft > 0) {
      b_x = x.size(1);
      c_x = x.reshape(b_x);
      y += sumColumnB(c_x, nleft, inb + 1);
    }
  }
  return y;
}

real_T sum(const array<real_T, 1U> &x)
{
  real_T y;
  if (x.size(0) == 0) {
    y = 0.0;
  } else if (x.size(0) < 4096) {
    y = sumColumnB(x, x.size(0));
  } else {
    int32_T inb;
    int32_T nfb;
    int32_T nleft;
    nfb = static_cast<int32_T>(static_cast<uint32_T>(x.size(0)) >> 12);
    inb = nfb << 12;
    nleft = x.size(0) - inb;
    y = sumColumnB4(x, 1);
    for (int32_T ib{2}; ib <= nfb; ib++) {
      y += sumColumnB4(x, ((ib - 1) << 12) + 1);
    }
    if (nleft > 0) {
      y += sumColumnB(x, nleft, inb + 1);
    }
  }
  return y;
}

void sum(const array<real_T, 2U> &x, real_T y[3])
{
  real_T bsum[3];
  if (x.size(1) == 0) {
    y[0] = 0.0;
    y[1] = 0.0;
    y[2] = 0.0;
  } else {
    __m128d r;
    int32_T firstBlockLength;
    int32_T lastBlockLength;
    int32_T nblocks;
    int32_T xoffset;
    if (x.size(1) <= 1024) {
      firstBlockLength = x.size(1);
      lastBlockLength = 0;
      nblocks = 1;
    } else {
      firstBlockLength = 1024;
      nblocks = static_cast<int32_T>(static_cast<uint32_T>(x.size(1)) >> 10);
      lastBlockLength = x.size(1) - (nblocks << 10);
      if (lastBlockLength > 0) {
        nblocks++;
      } else {
        lastBlockLength = 1024;
      }
    }
    y[0] = x[0];
    y[1] = x[1];
    y[2] = x[2];
    for (int32_T k{2}; k <= firstBlockLength; k++) {
      xoffset = (k - 1) * 3;
      r = _mm_loadu_pd(&y[0]);
      _mm_storeu_pd(&y[0], _mm_add_pd(r, _mm_loadu_pd(&x[xoffset])));
      y[2] += x[xoffset + 2];
    }
    for (int32_T ib{2}; ib <= nblocks; ib++) {
      int32_T hi;
      firstBlockLength = (ib - 1) * 3072;
      bsum[0] = x[firstBlockLength];
      bsum[1] = x[firstBlockLength + 1];
      bsum[2] = x[firstBlockLength + 2];
      if (ib == nblocks) {
        hi = lastBlockLength;
      } else {
        hi = 1024;
      }
      for (int32_T k{2}; k <= hi; k++) {
        xoffset = firstBlockLength + (k - 1) * 3;
        r = _mm_loadu_pd(&bsum[0]);
        _mm_storeu_pd(&bsum[0], _mm_add_pd(r, _mm_loadu_pd(&x[xoffset])));
        bsum[2] += x[xoffset + 2];
      }
      __m128d r1;
      r = _mm_loadu_pd(&y[0]);
      r1 = _mm_loadu_pd(&bsum[0]);
      _mm_storeu_pd(&y[0], _mm_add_pd(r, r1));
      y[2] += bsum[2];
    }
  }
}

} // namespace coder

// End of code generation (sum.cpp)
