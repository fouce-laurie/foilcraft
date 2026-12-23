#pragma once
#include <cmath>
struct __m128d{double x,y;};
inline __m128d _mm_loadu_pd(const double* p){return {p[0],p[1]};}
inline void _mm_storeu_pd(double* p,__m128d a){p[0]=a.x;p[1]=a.y;}
inline __m128d _mm_set1_pd(double a){return {a,a};}
inline __m128d _mm_add_pd(__m128d a,__m128d b){return {a.x+b.x,a.y+b.y};}
inline __m128d _mm_sub_pd(__m128d a,__m128d b){return {a.x-b.x,a.y-b.y};}
inline __m128d _mm_mul_pd(__m128d a,__m128d b){return {a.x*b.x,a.y*b.y};}
inline __m128d _mm_div_pd(__m128d a,__m128d b){return {a.x/b.x,a.y/b.y};}
inline __m128d _mm_sqrt_pd(__m128d a){return {std::sqrt(a.x),std::sqrt(a.y)};}
