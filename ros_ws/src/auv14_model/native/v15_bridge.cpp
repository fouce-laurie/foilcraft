#include "auv_rhs_numeric_compiled.h"
#include "auv_rhs_numeric_compiled_data.h"
#include "rt_nonfinite.h"

#include <algorithm>
#include <cmath>
#include <mutex>
#include <stdexcept>

extern "C" __attribute__((visibility("default"))) int v15_rhs(
    const double* state, int size, const double* command, const double* parameters,
    double time, const double* geometric, double* derivative, double* tau,
    double* mass, char* error) {
    static std::mutex gate;
    const std::lock_guard<std::mutex> lock(gate);
    try {
        if (size != 14 && size != 18 && size != 22) {
            throw std::invalid_argument("V15 state must have 14, 18 or 22 elements");
        }
        static const bool initialized = [] {
            mex_InitInfAndNan();
            omp_init_lock(&emlrtLockGlobal);
            omp_init_nest_lock(&auv_rhs_numeric_compiled_nestLockGlobal);
            return true;
        }();
        const int32_T input_shape[] = {size};
        int32_T output_shape[1];
        double output[22];
        auv_rhs_numeric_compiled(state, input_shape, command, parameters, time,
                                 geometric, output, output_shape, tau, mass);
        if (output_shape[0] != size) {
            throw std::runtime_error("V15 state and enabled flood dynamics disagree");
        }
        // Position is integrated with a quaternion in the plant. At the
        // Euler singularity its angle derivatives are intentionally undefined.
        if (!std::all_of(output + 6, output + size, [](double v) { return std::isfinite(v); })) {
            throw std::runtime_error("Nonfinite V15 acceleration or flood derivative");
        }
        std::copy_n(output, size, derivative);
        return 0;
    } catch (const std::exception& exc) {
        std::snprintf(error, 2048, "%s", exc.what());
        return 1;
    }
}
