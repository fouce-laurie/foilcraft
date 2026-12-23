#pragma once
#include <algorithm>
#include <cmath>
#include <cstddef>

namespace v15_polar {
#include "v15_polar_data.inc"

template <std::size_t N, std::size_t M>
inline double evaluate(double angle, const double (&knots)[N], const double (&coeff)[N][M]) {
    std::size_t i = 0;
    while (i + 1 < N && angle >= knots[i + 1]) ++i;
    const double delta = angle - knots[i];
    double value = coeff[i][M - 1];
    for (std::size_t k = M - 1; k > 0; --k) value = value * delta + coeff[i][k - 1];
    return value;
}

inline void coefficients(double theta, double &lift, double &drag) {
    const double angle = std::atan2(std::sin(theta), std::abs(std::cos(theta))) * (180.0 / 3.141592653589793);
    lift = evaluate(angle, CL_break_deg, CL_coeff);
    drag = std::max(evaluate(angle, CD_break_deg, CD_coeff), 0.0);
}
}
