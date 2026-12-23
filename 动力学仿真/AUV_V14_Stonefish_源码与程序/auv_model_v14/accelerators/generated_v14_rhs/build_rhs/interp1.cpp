//
// interp1.cpp
//
// Code generation for function 'interp1'
//

// Include files
#include "interp1.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"
#include "coder_array.h"
#include "mwmathutil.h"
#include "omp.h"
#include <algorithm>

// Function Declarations
namespace coder {
static void b_interp1Linear(emlrtCTX aTLS, const real_T y[7],
                            const array<real_T, 2U> &xi, array<real_T, 2U> &yi,
                            const real_T varargin_1[7]);

static void c_interp1Linear(emlrtCTX aTLS, const real_T y[28],
                            const array<real_T, 2U> &xi, array<real_T, 2U> &yi,
                            const real_T varargin_1[28]);

static void interp1Linear(emlrtCTX aTLS, const real_T y[29],
                          const array<real_T, 2U> &xi, array<real_T, 2U> &yi,
                          const real_T varargin_1[29]);

} // namespace coder

// Function Definitions
namespace coder {
static void b_interp1Linear(emlrtCTX aTLS, const real_T y[7],
                            const array<real_T, 2U> &xi, array<real_T, 2U> &yi,
                            const real_T varargin_1[7])
{
  real_T maxx;
  real_T minx;
  real_T r;
  real_T r_tmp;
  int32_T b_interp1Linear_numThreads;
  int32_T high_i;
  int32_T low_i;
  int32_T low_ip1;
  int32_T mid_i;
  int32_T ub_loop;
  minx = varargin_1[0];
  maxx = varargin_1[6];
  ub_loop = xi.size(1);
  emlrtEnterParallelRegion(aTLS, static_cast<boolean_T>(omp_in_parallel()));
  b_interp1Linear_numThreads =
      emlrtAllocRegionTLSs(aTLS, static_cast<boolean_T>(omp_in_parallel()),
                           omp_get_max_threads(), omp_get_num_procs());
#pragma omp parallel for num_threads(b_interp1Linear_numThreads) private(      \
        r_tmp, low_i, low_ip1, high_i, mid_i, r)

  for (int32_T k = 0; k < ub_loop; k++) {
    r_tmp = xi[k];
    if (muDoubleScalarIsNaN(r_tmp)) {
      yi[k] = rtNaN;
    } else if ((!(r_tmp > maxx)) && (!(r_tmp < minx))) {
      low_i = 1;
      low_ip1 = 2;
      high_i = 7;
      while (high_i > low_ip1) {
        mid_i = (low_i + high_i) >> 1;
        if (xi[k] >= varargin_1[mid_i - 1]) {
          low_i = mid_i;
          low_ip1 = mid_i + 1;
        } else {
          high_i = mid_i;
        }
      }
      r_tmp = varargin_1[low_i - 1];
      r = (xi[k] - r_tmp) / (varargin_1[low_i] - r_tmp);
      if (r == 0.0) {
        yi[k] = y[low_i - 1];
      } else if (r == 1.0) {
        yi[k] = y[low_i];
      } else {
        r_tmp = y[low_i - 1];
        if (r_tmp == y[low_i]) {
          yi[k] = r_tmp;
        } else {
          yi[k] = (1.0 - r) * r_tmp + r * y[low_i];
        }
      }
    }
  }
  emlrtExitParallelRegion(aTLS, static_cast<boolean_T>(omp_in_parallel()));
}

static void c_interp1Linear(emlrtCTX aTLS, const real_T y[28],
                            const array<real_T, 2U> &xi, array<real_T, 2U> &yi,
                            const real_T varargin_1[28])
{
  real_T maxx;
  real_T minx;
  real_T r;
  real_T r_tmp;
  int32_T c_interp1Linear_numThreads;
  int32_T high_i;
  int32_T low_i;
  int32_T low_ip1;
  int32_T mid_i;
  int32_T ub_loop;
  minx = varargin_1[0];
  maxx = varargin_1[27];
  ub_loop = xi.size(1);
  emlrtEnterParallelRegion(aTLS, static_cast<boolean_T>(omp_in_parallel()));
  c_interp1Linear_numThreads =
      emlrtAllocRegionTLSs(aTLS, static_cast<boolean_T>(omp_in_parallel()),
                           omp_get_max_threads(), omp_get_num_procs());
#pragma omp parallel for num_threads(c_interp1Linear_numThreads) private(      \
        r_tmp, low_i, low_ip1, high_i, mid_i, r)

  for (int32_T k = 0; k < ub_loop; k++) {
    r_tmp = xi[k];
    if (muDoubleScalarIsNaN(r_tmp)) {
      yi[k] = rtNaN;
    } else if ((!(r_tmp > maxx)) && (!(r_tmp < minx))) {
      low_i = 1;
      low_ip1 = 2;
      high_i = 28;
      while (high_i > low_ip1) {
        mid_i = (low_i + high_i) >> 1;
        if (xi[k] >= varargin_1[mid_i - 1]) {
          low_i = mid_i;
          low_ip1 = mid_i + 1;
        } else {
          high_i = mid_i;
        }
      }
      r_tmp = varargin_1[low_i - 1];
      r = (xi[k] - r_tmp) / (varargin_1[low_i] - r_tmp);
      if (r == 0.0) {
        yi[k] = y[low_i - 1];
      } else if (r == 1.0) {
        yi[k] = y[low_i];
      } else {
        r_tmp = y[low_i - 1];
        if (r_tmp == y[low_i]) {
          yi[k] = r_tmp;
        } else {
          yi[k] = (1.0 - r) * r_tmp + r * y[low_i];
        }
      }
    }
  }
  emlrtExitParallelRegion(aTLS, static_cast<boolean_T>(omp_in_parallel()));
}

static void interp1Linear(emlrtCTX aTLS, const real_T y[29],
                          const array<real_T, 2U> &xi, array<real_T, 2U> &yi,
                          const real_T varargin_1[29])
{
  real_T maxx;
  real_T minx;
  real_T r;
  real_T r_tmp;
  int32_T high_i;
  int32_T interp1Linear_numThreads;
  int32_T low_i;
  int32_T low_ip1;
  int32_T mid_i;
  int32_T ub_loop;
  minx = varargin_1[0];
  maxx = varargin_1[28];
  ub_loop = xi.size(1);
  emlrtEnterParallelRegion(aTLS, static_cast<boolean_T>(omp_in_parallel()));
  interp1Linear_numThreads =
      emlrtAllocRegionTLSs(aTLS, static_cast<boolean_T>(omp_in_parallel()),
                           omp_get_max_threads(), omp_get_num_procs());
#pragma omp parallel for num_threads(interp1Linear_numThreads) private(        \
        r_tmp, low_i, low_ip1, high_i, mid_i, r)

  for (int32_T k = 0; k < ub_loop; k++) {
    r_tmp = xi[k];
    if (muDoubleScalarIsNaN(r_tmp)) {
      yi[k] = rtNaN;
    } else if ((!(r_tmp > maxx)) && (!(r_tmp < minx))) {
      low_i = 1;
      low_ip1 = 2;
      high_i = 29;
      while (high_i > low_ip1) {
        mid_i = (low_i + high_i) >> 1;
        if (xi[k] >= varargin_1[mid_i - 1]) {
          low_i = mid_i;
          low_ip1 = mid_i + 1;
        } else {
          high_i = mid_i;
        }
      }
      r_tmp = varargin_1[low_i - 1];
      r = (xi[k] - r_tmp) / (varargin_1[low_i] - r_tmp);
      if (r == 0.0) {
        yi[k] = y[low_i - 1];
      } else if (r == 1.0) {
        yi[k] = y[low_i];
      } else {
        r_tmp = y[low_i - 1];
        if (r_tmp == y[low_i]) {
          yi[k] = r_tmp;
        } else {
          yi[k] = (1.0 - r) * r_tmp + r * y[low_i];
        }
      }
    }
  }
  emlrtExitParallelRegion(aTLS, static_cast<boolean_T>(omp_in_parallel()));
}

void b_interp1(const real_T varargin_1[7], const real_T varargin_2[7],
               const array<real_T, 2U> &varargin_3, array<real_T, 2U> &Vq)
{
  real_T x[7];
  real_T y[7];
  int32_T i;
  for (i = 0; i < 7; i++) {
    y[i] = varargin_2[i];
    x[i] = varargin_1[i];
  }
  Vq.set_size(1, varargin_3.size(1));
  i = varargin_3.size(1);
  for (int32_T b_i{0}; b_i < i; b_i++) {
    Vq[b_i] = rtNaN;
  }
  if (varargin_3.size(1) != 0) {
    if (varargin_1[1] < varargin_1[0]) {
      real_T xtmp;
      xtmp = x[0];
      x[0] = x[6];
      x[6] = xtmp;
      xtmp = y[0];
      y[0] = y[6];
      y[6] = xtmp;
      xtmp = x[1];
      x[1] = x[5];
      x[5] = xtmp;
      xtmp = y[1];
      y[1] = y[5];
      y[5] = xtmp;
      xtmp = x[2];
      x[2] = x[4];
      x[4] = xtmp;
      xtmp = y[2];
      y[2] = y[4];
      y[4] = xtmp;
    }
    b_interp1Linear(emlrtRootTLSGlobal, y, varargin_3, Vq, x);
  }
}

void c_interp1(const real_T varargin_1[28], const real_T varargin_2[28],
               const array<real_T, 2U> &varargin_3, array<real_T, 2U> &Vq)
{
  real_T x[28];
  real_T y[28];
  int32_T loop_ub;
  std::copy(&varargin_2[0], &varargin_2[28], &y[0]);
  std::copy(&varargin_1[0], &varargin_1[28], &x[0]);
  Vq.set_size(1, varargin_3.size(1));
  loop_ub = varargin_3.size(1);
  for (int32_T i{0}; i < loop_ub; i++) {
    Vq[i] = rtNaN;
  }
  if (varargin_3.size(1) != 0) {
    if (varargin_1[1] < varargin_1[0]) {
      for (loop_ub = 0; loop_ub < 14; loop_ub++) {
        real_T xtmp;
        xtmp = x[loop_ub];
        x[loop_ub] = x[27 - loop_ub];
        x[27 - loop_ub] = xtmp;
        xtmp = y[loop_ub];
        y[loop_ub] = y[27 - loop_ub];
        y[27 - loop_ub] = xtmp;
      }
    }
    c_interp1Linear(emlrtRootTLSGlobal, y, varargin_3, Vq, x);
  }
}

void interp1(const real_T varargin_1[29], const real_T varargin_2[29],
             const array<real_T, 2U> &varargin_3, array<real_T, 2U> &Vq)
{
  real_T x[29];
  real_T y[29];
  int32_T loop_ub;
  std::copy(&varargin_2[0], &varargin_2[29], &y[0]);
  std::copy(&varargin_1[0], &varargin_1[29], &x[0]);
  Vq.set_size(1, varargin_3.size(1));
  loop_ub = varargin_3.size(1);
  for (int32_T i{0}; i < loop_ub; i++) {
    Vq[i] = rtNaN;
  }
  if (varargin_3.size(1) != 0) {
    if (varargin_1[1] < varargin_1[0]) {
      for (loop_ub = 0; loop_ub < 14; loop_ub++) {
        real_T xtmp;
        xtmp = x[loop_ub];
        x[loop_ub] = x[28 - loop_ub];
        x[28 - loop_ub] = xtmp;
        xtmp = y[loop_ub];
        y[loop_ub] = y[28 - loop_ub];
        y[28 - loop_ub] = xtmp;
      }
    }
    interp1Linear(emlrtRootTLSGlobal, y, varargin_3, Vq, x);
  }
}

} // namespace coder

// End of code generation (interp1.cpp)
