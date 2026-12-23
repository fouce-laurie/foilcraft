#pragma once
#include <cmath>
#define muDoubleScalarAbs std::fabs
#define muDoubleScalarAcos std::acos
#define muDoubleScalarAsin std::asin
#define muDoubleScalarAtan2 std::atan2
#define muDoubleScalarCeil std::ceil
#define muDoubleScalarCos std::cos
#define muDoubleScalarExp std::exp
#define muDoubleScalarHypot std::hypot
#define muDoubleScalarIsInf std::isinf
#define muDoubleScalarIsNaN std::isnan
#define muDoubleScalarMax std::fmax
#define muDoubleScalarMin std::fmin
#define muDoubleScalarPower std::pow
#define muDoubleScalarRem std::fmod
#define muDoubleScalarRound std::round
#define muDoubleScalarSin std::sin
#define muDoubleScalarSqrt std::sqrt
#define muDoubleScalarTan std::tan
#define muDoubleScalarTanh std::tanh
inline double muDoubleScalarSign(double v){return std::isnan(v)?v:(v>0?1:v<0?-1:0);}
#include <algorithm>
#include <cstdint>
inline int32_t muIntScalarMin_sint32(int32_t a,int32_t b){return std::min(a,b);}
