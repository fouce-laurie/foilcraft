//
// auv_flood_geometry.cpp
//
// Code generation for function 'auv_flood_geometry'
//

// Include files
#include "auv_flood_geometry.h"
#include "ixfun.h"
#include "mtimes.h"
#include "rt_nonfinite.h"
#include "sort.h"
#include "sumMatrixIncludeNaN.h"
#include "blas.h"
#include "mwmathutil.h"
#include <cstddef>
#include <cstring>
#include <emmintrin.h>

// Function Declarations
static real_T positive_mean(real_T t, real_T a, real_T b);

// Function Definitions
static real_T positive_mean(real_T t, real_T a, real_T b)
{
  real_T b_value;
  if (t <= 0.0) {
    b_value = 0.0;
  } else {
    b_value = a + b;
    if (t >= b_value) {
      b_value = t - b_value / 2.0;
    } else if (a == 0.0) {
      b_value = t * t / (2.0 * b);
    } else if (t <= a) {
      b_value = muDoubleScalarPower(t, 3.0) / (6.0 * a * b);
    } else if (t <= b) {
      b_value = ((3.0 * t * t - 3.0 * a * t) + a * a) / (6.0 * b);
    } else {
      b_value = (((3.0 * t * t - 3.0 * a * t) + a * a) -
                 muDoubleScalarPower(t - b, 3.0) / a) /
                (6.0 * b);
    }
  }
  return b_value;
}

void auv_flood_geometry(const real_T d[3], const real_T normal[3],
                        real_T volume, real_T *V, real_T first[3],
                        real_T second[9], real_T *cut)
{
  static const int8_T edges[24]{1, 1, 1, 2, 2, 3, 3, 4, 5, 5, 6, 7,
                                2, 3, 5, 4, 6, 4, 7, 8, 6, 7, 8, 8};
  static const int8_T faces[24]{1, 5, 1, 3, 1, 2, 3, 6, 2, 7, 5, 4,
                                4, 8, 6, 8, 7, 8, 2, 7, 5, 4, 3, 6};
  static const int8_T signs[24]{-1, 1,  -1, 1, -1, 1,  -1, 1,  -1, -1, 1, 1,
                                -1, -1, 1,  1, -1, -1, -1, -1, 1,  1,  1, 1};
  __m128d r;
  __m128d r1;
  __m128d r2;
  __m128d r3;
  ptrdiff_t incx_t;
  ptrdiff_t incy_t;
  ptrdiff_t n_t;
  real_T cap[60];
  real_T relative_data[60];
  real_T vertices[24];
  real_T angles_data[20];
  real_T b_y_data[20];
  real_T y_data[20];
  real_T poly[15];
  real_T b_poly[9];
  real_T c_poly[9];
  real_T proj[8];
  real_T axis[3];
  real_T u[3];
  real_T widths[3];
  real_T dv[2];
  real_T a;
  real_T axis_tmp;
  real_T b_axis_tmp;
  real_T b_d;
  real_T box_volume;
  real_T c_axis_tmp;
  real_T d_axis_tmp;
  real_T e_axis_tmp;
  real_T f_axis_tmp;
  real_T hi;
  real_T lo;
  real_T scale;
  real_T t;
  real_T total;
  int32_T iidx_data[20];
  int32_T relative_size[2];
  int32_T count;
  int32_T current;
  int32_T i;
  int32_T i1;
  int32_T idx;
  int32_T k;
  boolean_T exitg1;
  boolean_T reflect;
  //  Same box, linear half-space and 38-step liquid-level search as the
  //  reference. Clip its six known oriented faces, then close with the
  //  water-plane polygon. This removes the convex-hull search; tetrahedron
  //  moment formulas are unchanged.
  for (i = 0; i < 3; i++) {
    for (i1 = 0; i1 < 8; i1++) {
      idx = i1 + (i << 3);
      vertices[idx] = static_cast<real_T>(signs[idx]) * d[i] / 2.0;
    }
  }
  b_d = normal[0];
  lo = normal[1];
  hi = normal[2];
  for (i = 0; i <= 6; i += 2) {
    r = _mm_loadu_pd(&vertices[i]);
    r = _mm_mul_pd(r, _mm_set1_pd(b_d));
    r1 = _mm_loadu_pd(&vertices[i + 8]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(lo));
    r = _mm_add_pd(r, r1);
    r1 = _mm_loadu_pd(&vertices[i + 16]);
    r1 = _mm_mul_pd(r1, _mm_set1_pd(hi));
    r = _mm_add_pd(r, r1);
    _mm_storeu_pd(&proj[i], r);
  }
  reflect = !muDoubleScalarIsNaN(proj[0]);
  if (reflect) {
    idx = 1;
  } else {
    idx = 0;
    k = 2;
    exitg1 = false;
    while ((!exitg1) && (k < 9)) {
      if (!muDoubleScalarIsNaN(proj[k - 1])) {
        idx = k;
        exitg1 = true;
      } else {
        k++;
      }
    }
  }
  if (idx == 0) {
    lo = proj[0];
  } else {
    lo = proj[idx - 1];
    i = idx + 1;
    for (k = i; k < 9; k++) {
      b_d = proj[k - 1];
      if (lo > b_d) {
        lo = b_d;
      }
    }
  }
  if (reflect) {
    idx = 1;
  } else {
    idx = 0;
    k = 2;
    exitg1 = false;
    while ((!exitg1) && (k < 9)) {
      if (!muDoubleScalarIsNaN(proj[k - 1])) {
        idx = k;
        exitg1 = true;
      } else {
        k++;
      }
    }
  }
  if (idx == 0) {
    hi = proj[0];
  } else {
    hi = proj[idx - 1];
    i = idx + 1;
    for (k = i; k < 9; k++) {
      b_d = proj[k - 1];
      if (hi < b_d) {
        hi = b_d;
      }
    }
  }
  b_d = muDoubleScalarAbs(normal[0]);
  dv[0] = b_d;
  dv[1] = muDoubleScalarAbs(normal[1]);
  r = _mm_loadu_pd(&dv[0]);
  _mm_storeu_pd(&widths[0], _mm_mul_pd(r, _mm_loadu_pd(&d[0])));
  widths[2] = muDoubleScalarAbs(normal[2]) * d[2];
  coder::internal::sort(widths);
  box_volume = d[0] * d[1] * d[2];
  total = coder::sumColumnB(widths);
  for (int32_T j{0}; j < 38; j++) {
    *cut = (lo + hi) / 2.0;
    t = total / 2.0 - *cut;
    if (t <= 0.0) {
      scale = 0.0;
    } else if (t >= total) {
      scale = 1.0;
    } else {
      reflect = (t > total / 2.0);
      if (reflect) {
        t = total - t;
      }
      scale = muDoubleScalarMin(
          muDoubleScalarMax(
              (positive_mean(t, widths[0], widths[1]) -
               positive_mean(t - widths[2], widths[0], widths[1])) /
                  widths[2],
              0.0),
          1.0);
      if (reflect) {
        scale = 1.0 - scale;
      }
    }
    if (box_volume * scale > volume) {
      lo = *cut;
    } else {
      hi = *cut;
    }
  }
  *cut = (lo + hi) / 2.0;
  r = _mm_loadu_pd(&proj[0]);
  r1 = _mm_set1_pd(*cut);
  _mm_storeu_pd(&proj[0], _mm_sub_pd(r, r1));
  r = _mm_loadu_pd(&proj[2]);
  _mm_storeu_pd(&proj[2], _mm_sub_pd(r, r1));
  r = _mm_loadu_pd(&proj[4]);
  _mm_storeu_pd(&proj[4], _mm_sub_pd(r, r1));
  r = _mm_loadu_pd(&proj[6]);
  _mm_storeu_pd(&proj[6], _mm_sub_pd(r, r1));
  *V = 0.0;
  first[0] = 0.0;
  first[1] = 0.0;
  first[2] = 0.0;
  std::memset(&second[0], 0, 9U * sizeof(real_T));
  for (int32_T j{0}; j < 6; j++) {
    std::memset(&poly[0], 0, 15U * sizeof(real_T));
    count = -1;
    idx = faces[j + 18] - 1;
    for (k = 0; k < 4; k++) {
      current = faces[j + 6 * k] - 1;
      if ((proj[idx] >= 0.0) != (proj[current] >= 0.0)) {
        count++;
        a = proj[idx] / (proj[idx] - proj[current]);
        poly[count] = vertices[idx] + a * (vertices[current] - vertices[idx]);
        scale = vertices[idx + 8];
        poly[count + 5] = scale + a * (vertices[current + 8] - scale);
        scale = vertices[idx + 16];
        poly[count + 10] = scale + a * (vertices[current + 16] - scale);
      }
      if (proj[current] >= 0.0) {
        count++;
        poly[count] = vertices[current];
        poly[count + 5] = vertices[current + 8];
        poly[count + 10] = vertices[current + 16];
      }
      idx = current;
    }
    if (count - 2 >= 0) {
      n_t = (ptrdiff_t)3;
      incx_t = (ptrdiff_t)1;
      incy_t = (ptrdiff_t)1;
    }
    for (k = 0; k <= count - 2; k++) {
      widths[0] = poly[0];
      widths[1] = poly[5];
      widths[2] = poly[10];
      axis_tmp = poly[k + 11];
      b_axis_tmp = poly[k + 12];
      c_axis_tmp = poly[k + 7];
      d_axis_tmp = poly[k + 6];
      axis[0] = d_axis_tmp * b_axis_tmp - c_axis_tmp * axis_tmp;
      e_axis_tmp = poly[k + 1];
      f_axis_tmp = poly[k + 2];
      axis[1] = f_axis_tmp * axis_tmp - e_axis_tmp * b_axis_tmp;
      axis[2] = e_axis_tmp * c_axis_tmp - f_axis_tmp * d_axis_tmp;
      scale = ddot(&n_t, &widths[0], &incx_t, &axis[0], &incy_t);
      box_volume = scale / 6.0;
      a = box_volume / 20.0;
      *V += box_volume;
      for (i = 0; i < 3; i++) {
        i1 = k + 5 * i;
        lo = poly[5 * i];
        hi = poly[i1 + 1];
        total = poly[i1 + 2];
        scale = (lo + hi) + total;
        widths[i] = scale;
        first[i] += box_volume * scale / 4.0;
        c_poly[3 * i] = (poly[0] * lo + e_axis_tmp * hi) + f_axis_tmp * total;
        c_poly[3 * i + 1] =
            (poly[5] * lo + d_axis_tmp * hi) + c_axis_tmp * total;
        c_poly[3 * i + 2] =
            (poly[10] * lo + axis_tmp * hi) + b_axis_tmp * total;
      }
      r = _mm_loadu_pd(&widths[0]);
      _mm_storeu_pd(&b_poly[0], _mm_mul_pd(r, _mm_set1_pd(widths[0])));
      b_poly[2] = widths[0] * widths[2];
      r = _mm_loadu_pd(&widths[0]);
      _mm_storeu_pd(&b_poly[3], _mm_mul_pd(r, _mm_set1_pd(widths[1])));
      b_poly[5] = widths[1] * widths[2];
      r = _mm_loadu_pd(&widths[0]);
      _mm_storeu_pd(&b_poly[6], _mm_mul_pd(r, _mm_set1_pd(widths[2])));
      b_poly[8] = widths[2] * widths[2];
      r = _mm_loadu_pd(&c_poly[0]);
      r1 = _mm_loadu_pd(&b_poly[0]);
      r2 = _mm_loadu_pd(&second[0]);
      r3 = _mm_set1_pd(a);
      _mm_storeu_pd(&second[0],
                    _mm_add_pd(r2, _mm_mul_pd(r3, _mm_add_pd(r, r1))));
      r = _mm_loadu_pd(&c_poly[2]);
      r1 = _mm_loadu_pd(&b_poly[2]);
      r2 = _mm_loadu_pd(&second[2]);
      _mm_storeu_pd(&second[2],
                    _mm_add_pd(r2, _mm_mul_pd(r3, _mm_add_pd(r, r1))));
      r = _mm_loadu_pd(&c_poly[4]);
      r1 = _mm_loadu_pd(&b_poly[4]);
      r2 = _mm_loadu_pd(&second[4]);
      _mm_storeu_pd(&second[4],
                    _mm_add_pd(r2, _mm_mul_pd(r3, _mm_add_pd(r, r1))));
      r = _mm_loadu_pd(&c_poly[6]);
      r1 = _mm_loadu_pd(&b_poly[6]);
      r2 = _mm_loadu_pd(&second[6]);
      _mm_storeu_pd(&second[6],
                    _mm_add_pd(r2, _mm_mul_pd(r3, _mm_add_pd(r, r1))));
      second[8] += a * (c_poly[8] + b_poly[8]);
    }
  }
  std::memset(&cap[0], 0, 60U * sizeof(real_T));
  count = 0;
  for (int32_T j{0}; j < 8; j++) {
    if (proj[j] == 0.0) {
      count++;
      cap[count - 1] = vertices[j];
      cap[count + 19] = vertices[j + 8];
      cap[count + 39] = vertices[j + 16];
    }
  }
  for (int32_T j{0}; j < 12; j++) {
    idx = edges[j] - 1;
    lo = proj[idx];
    i = edges[j + 12];
    hi = proj[i - 1];
    if (lo * hi < 0.0) {
      count++;
      a = lo / (lo - hi);
      cap[count - 1] = vertices[idx] + a * (vertices[i - 1] - vertices[idx]);
      scale = vertices[idx + 8];
      cap[count + 19] = scale + a * (vertices[i + 7] - scale);
      scale = vertices[idx + 16];
      cap[count + 39] = scale + a * (vertices[i + 15] - scale);
    }
  }
  if (count >= 3) {
    real_T b_widths_tmp;
    real_T widths_tmp;
    relative_size[0] = count;
    relative_size[1] = 3;
    for (i = 0; i < 3; i++) {
      for (i1 = 0; i1 < count; i1++) {
        relative_data[i1 + count * i] = cap[i1 + 20 * i];
      }
    }
    widths[0] = coder::sumColumnB(relative_data, relative_size, 1, count);
    axis[0] = 1.0;
    widths[1] = coder::sumColumnB(relative_data, relative_size, 2, count);
    axis[1] = 0.0;
    widths[2] = coder::sumColumnB(relative_data, relative_size, 3, count);
    if (b_d > 0.8) {
      axis[0] = 0.0;
      axis[1] = 1.0;
    }
    u[0] = normal[1] * 0.0 - axis[1] * normal[2];
    u[1] = axis[0] * normal[2] - normal[0] * 0.0;
    u[2] = normal[0] * axis[1] - axis[0] * normal[1];
    scale = 3.3121686421112381E-170;
    lo = muDoubleScalarAbs(u[0]);
    if (lo > 3.3121686421112381E-170) {
      hi = 1.0;
      scale = lo;
    } else {
      t = lo / 3.3121686421112381E-170;
      hi = t * t;
    }
    lo = muDoubleScalarAbs(u[1]);
    if (lo > scale) {
      t = scale / lo;
      hi = hi * t * t + 1.0;
      scale = lo;
    } else {
      t = lo / scale;
      hi += t * t;
    }
    lo = muDoubleScalarAbs(u[2]);
    if (lo > scale) {
      t = scale / lo;
      hi = hi * t * t + 1.0;
      scale = lo;
    } else {
      t = lo / scale;
      hi += t * t;
    }
    hi = scale * muDoubleScalarSqrt(hi);
    relative_size[1] = 3;
    idx = (count / 2) << 1;
    current = idx - 2;
    for (i = 0; i < 3; i++) {
      u[i] /= hi;
      for (i1 = 0; i1 <= current; i1 += 2) {
        r = _mm_loadu_pd(&cap[i1 + 20 * i]);
        _mm_storeu_pd(
            &relative_data[i1 + count * i],
            _mm_sub_pd(r, _mm_set1_pd(widths[i] / static_cast<real_T>(count))));
      }
      for (i1 = idx; i1 < count; i1++) {
        relative_data[i1 + count * i] =
            cap[i1 + 20 * i] - widths[i] / static_cast<real_T>(count);
      }
    }
    widths[0] = -(normal[1] * u[2] - u[1] * normal[2]);
    widths[1] = -(u[0] * normal[2] - normal[0] * u[2]);
    widths[2] = -(normal[0] * u[1] - u[0] * normal[1]);
    current = coder::internal::blas::mtimes(relative_data, relative_size,
                                            widths, y_data);
    idx = coder::internal::blas::mtimes(relative_data, relative_size, u,
                                        b_y_data);
    if (current == idx) {
      k = current;
      for (i = 0; i < current; i++) {
        angles_data[i] = muDoubleScalarAtan2(y_data[i], b_y_data[i]);
      }
    } else {
      k = coder::internal::expand_atan2(y_data, current, b_y_data, idx,
                                        angles_data);
    }
    idx = coder::internal::sort(angles_data, k, iidx_data);
    for (i = 0; i < idx; i++) {
      y_data[i] = iidx_data[i];
    }
    n_t = (ptrdiff_t)3;
    incx_t = (ptrdiff_t)1;
    incy_t = (ptrdiff_t)1;
    i = static_cast<int32_T>(y_data[0]);
    t = cap[i - 1];
    widths_tmp = cap[i + 19];
    b_widths_tmp = cap[i + 39];
    for (int32_T j{0}; j <= count - 3; j++) {
      widths[0] = t;
      widths[1] = widths_tmp;
      widths[2] = b_widths_tmp;
      idx = static_cast<int32_T>(y_data[j + 2]);
      current = static_cast<int32_T>(y_data[j + 1]);
      axis_tmp = cap[current + 39];
      b_axis_tmp = cap[idx + 39];
      c_axis_tmp = cap[idx + 19];
      d_axis_tmp = cap[current + 19];
      axis[0] = d_axis_tmp * b_axis_tmp - c_axis_tmp * axis_tmp;
      e_axis_tmp = cap[current - 1];
      f_axis_tmp = cap[idx - 1];
      axis[1] = f_axis_tmp * axis_tmp - e_axis_tmp * b_axis_tmp;
      axis[2] = e_axis_tmp * c_axis_tmp - f_axis_tmp * d_axis_tmp;
      scale = ddot(&n_t, &widths[0], &incx_t, &axis[0], &incy_t);
      box_volume = scale / 6.0;
      a = box_volume / 20.0;
      *V += box_volume;
      for (i1 = 0; i1 < 3; i1++) {
        b_d = cap[(i + 20 * i1) - 1];
        lo = cap[(current + 20 * i1) - 1];
        hi = cap[(idx + 20 * i1) - 1];
        total = (b_d + lo) + hi;
        widths[i1] = total;
        first[i1] += box_volume * total / 4.0;
        c_poly[3 * i1] = (t * b_d + e_axis_tmp * lo) + f_axis_tmp * hi;
        c_poly[3 * i1 + 1] =
            (widths_tmp * b_d + d_axis_tmp * lo) + c_axis_tmp * hi;
        c_poly[3 * i1 + 2] =
            (b_widths_tmp * b_d + axis_tmp * lo) + b_axis_tmp * hi;
      }
      r = _mm_loadu_pd(&widths[0]);
      _mm_storeu_pd(&b_poly[0], _mm_mul_pd(r, _mm_set1_pd(widths[0])));
      b_poly[2] = widths[0] * widths[2];
      r = _mm_loadu_pd(&widths[0]);
      _mm_storeu_pd(&b_poly[3], _mm_mul_pd(r, _mm_set1_pd(widths[1])));
      b_poly[5] = widths[1] * widths[2];
      r = _mm_loadu_pd(&widths[0]);
      _mm_storeu_pd(&b_poly[6], _mm_mul_pd(r, _mm_set1_pd(widths[2])));
      b_poly[8] = widths[2] * widths[2];
      r = _mm_loadu_pd(&c_poly[0]);
      r1 = _mm_loadu_pd(&b_poly[0]);
      r2 = _mm_loadu_pd(&second[0]);
      r3 = _mm_set1_pd(a);
      _mm_storeu_pd(&second[0],
                    _mm_add_pd(r2, _mm_mul_pd(r3, _mm_add_pd(r, r1))));
      r = _mm_loadu_pd(&c_poly[2]);
      r1 = _mm_loadu_pd(&b_poly[2]);
      r2 = _mm_loadu_pd(&second[2]);
      _mm_storeu_pd(&second[2],
                    _mm_add_pd(r2, _mm_mul_pd(r3, _mm_add_pd(r, r1))));
      r = _mm_loadu_pd(&c_poly[4]);
      r1 = _mm_loadu_pd(&b_poly[4]);
      r2 = _mm_loadu_pd(&second[4]);
      _mm_storeu_pd(&second[4],
                    _mm_add_pd(r2, _mm_mul_pd(r3, _mm_add_pd(r, r1))));
      r = _mm_loadu_pd(&c_poly[6]);
      r1 = _mm_loadu_pd(&b_poly[6]);
      r2 = _mm_loadu_pd(&second[6]);
      _mm_storeu_pd(&second[6],
                    _mm_add_pd(r2, _mm_mul_pd(r3, _mm_add_pd(r, r1))));
      second[8] += a * (c_poly[8] + b_poly[8]);
    }
  }
}

// End of code generation (auv_flood_geometry.cpp)
