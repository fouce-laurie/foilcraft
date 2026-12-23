#include <hdf5.h>

#include "mex.h"
#include <algorithm>
#include <functional>
#include <array>
#include <cmath>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <vector>

// The published V15 PCHIP implementation is also used by MATLAB's lookup.
namespace source_v15 {
#define mexFunction cubic_lookup_mex
#include "auv_lookup_cubic_v14_mex.cpp"
#undef mexFunction
}

namespace {
using Result = std::array<double, 4>;  // Volume and three body first moments.
using Data = std::vector<double>;

struct H5Handle {
    hid_t id;
    herr_t (*close)(hid_t);
    H5Handle(hid_t value, herr_t (*release)(hid_t)) : id(value), close(release) {
        if (id < 0) throw std::runtime_error("Cannot open V15 buoyancy table or dataset");
    }
    ~H5Handle() { close(id); }
    H5Handle(const H5Handle&) = delete;
    H5Handle& operator=(const H5Handle&) = delete;
    operator hid_t() const { return id; }
};

Data read(hid_t group, const char* key, const std::vector<hsize_t>& expected = {}) {
    H5Handle dataset(H5Dopen2(group, key, H5P_DEFAULT), H5Dclose);
    H5Handle space(H5Dget_space(dataset), H5Sclose);
    std::vector<hsize_t> shape(H5Sget_simple_extent_ndims(space));
    H5Sget_simple_extent_dims(space, shape.data(), nullptr);
    if (!expected.empty() && shape != expected) {
        throw std::runtime_error(std::string("Unexpected V15 buoyancy dataset shape: ") + key);
    }
    Data result(H5Sget_simple_extent_npoints(space));
    if (H5Dread(dataset, H5T_NATIVE_DOUBLE, H5S_ALL, H5S_ALL, H5P_DEFAULT, result.data()) < 0) {
        throw std::runtime_error(std::string("Cannot read V15 buoyancy dataset: ") + key);
    }
    return result;
}

struct Grid {
    Data pitch, roll, height, contact, volume, moment;
    explicit Grid(hid_t group) :
        pitch(read(group, "pitch_axis")), roll(read(group, "roll_axis")),
        height(read(group, "height_axis")),
        contact(read(group, "contact_max_body", {roll.size(), pitch.size()})),
        volume(read(group, "volume_grid", {height.size(), roll.size(), pitch.size()})),
        moment(read(group, "moment_body_grid", {3, height.size(), roll.size(), pitch.size()})) {
        for (const auto* axis : {&pitch, &roll, &height}) {
            if (axis->size() < 2 || std::adjacent_find(axis->begin(), axis->end(),
                                                     std::greater_equal<double>()) != axis->end()) {
                throw std::runtime_error("Invalid V15 buoyancy grid axes");
            }
        }
    }

    Result interpolate(double p, double r, double depth, bool cubic, double& h) const {
        const auto i = source_v15::lower(pitch.data(), pitch.size(), p);
        const auto j = source_v15::lower(roll.data(), roll.size(), r);
        const double a = (p - pitch[i]) / (pitch[i + 1] - pitch[i]);
        const double b = (r - roll[j]) / (roll[j + 1] - roll[j]);
        const size_t stride = pitch.size() * roll.size();
        const size_t plane = stride * height.size();
        const size_t idx[] = {i + pitch.size()*j, i + pitch.size()*j + 1,
                              i + pitch.size()*(j + 1), i + pitch.size()*(j + 1) + 1};
        const double w[] = {(1-a)*(1-b), a*(1-b), (1-a)*b, a*b};
        h = depth;
        for (size_t q = 0; q < 4; ++q) h += w[q] * contact[idx[q]];
        Result result{};
        for (size_t q = 0; q < 4; ++q) {
            const double z = cubic ? depth + contact[idx[q]] : h;
            const size_t k = source_v15::lower(height.data(), height.size(), z);
            for (size_t c = 0; c < result.size(); ++c) {
                const double* values = c ? moment.data() + (c-1)*plane : volume.data();
                const size_t offset = idx[q];
                double v;
                if (z <= height.front()) v = values[offset];
                else if (z >= height.back()) v = values[offset + (height.size()-1)*stride];
                else if (cubic) v = source_v15::curve(values, offset, stride, height.data(), height.size(), k, z);
                else {
                    const double fraction = (z-height[k])/(height[k+1]-height[k]);
                    v = (1-fraction)*values[offset+k*stride] + fraction*values[offset+(k+1)*stride];
                }
                result[c] += w[q]*v;
            }
        }
        return result;
    }
};

double smoothstep(double x) {
    x = std::clamp(x, 0., 1.);
    return x*x*(3-2*x);
}

Result mix(const Result& a, const Result& b, double w) {
    Result result;
    for (size_t i = 0; i < result.size(); ++i) result[i] = (1-w)*a[i] + w*b[i];
    return result;
}

struct Table {
    std::string path;
    std::unique_ptr<Grid> base;
    std::vector<Grid> refined;
    Data center, origin;
    double full, scale;
    explicit Table(const char* filename) : path(filename) {
        H5Handle file(H5Fopen(filename, H5F_ACC_RDONLY, H5P_DEFAULT), H5Fclose);
        H5Handle group(H5Gopen2(file, "/lookup", H5P_DEFAULT), H5Gclose);
        if (read(group, "schema_version", {1, 1})[0] != 1 ||
            read(group, "periodic_full_attitude", {1, 1})[0] != 1) {
            throw std::runtime_error("Incompatible V15 full-attitude buoyancy table");
        }
        center = read(group, "full_center_b", {1, 3});
        origin = read(group, "body_origin_mesh", {1, 3});
        full = read(group, "full_volume", {1, 1})[0];
        scale = read(group, "mesh_length_scale", {1, 1})[0];
        base = std::make_unique<Grid>(group);
        H5Handle dataset(H5Dopen2(group, "refinements", H5P_DEFAULT), H5Dclose);
        H5Handle space(H5Dget_space(dataset), H5Sclose);
        if (H5Sget_simple_extent_npoints(space) != 2) {
            throw std::runtime_error("Unexpected number of V15 buoyancy refinements");
        }
        hobj_ref_t references[2];
        if (H5Dread(dataset, H5T_STD_REF_OBJ, H5S_ALL, H5S_ALL, H5P_DEFAULT, references) < 0) {
            throw std::runtime_error("Cannot read V15 buoyancy refinements");
        }
        for (const auto& reference : references) {
            H5Handle item(H5Rdereference2(dataset, H5P_DEFAULT, H5R_OBJECT, &reference), H5Gclose);
            refined.emplace_back(item);
        }
    }

    Result lookup(double depth, double roll, double pitch, double blend, double& h) const {
        constexpr double rad_to_deg = 180. / 3.14159265358979323846;
        pitch *= rad_to_deg;
        roll *= rad_to_deg;
        if (pitch < -90 || pitch > 90) {
            pitch = std::remainder(pitch, 360.);
            if (pitch > 90) { pitch = 180-pitch; roll += 180; }
            else if (pitch < -90) { pitch = -180-pitch; roll += 180; }
        }
        if (roll < -180 || roll > 180) roll = std::remainder(roll, 360.);
        const double distance = std::max(std::abs(pitch)-20, std::abs(roll)-20);
        auto result = base->interpolate(pitch, roll, depth, distance > 0, h);
        if (distance <= 0) {
            if (h <= base->height.front()) return {};
            if (h >= base->height.back()) return {full, full*center[0], full*center[1], full*center[2]};
            return result;
        }
        const double limits[] = {21.5, 3.5}, widths[] = {1., .5};
        for (size_t j = 0; j < refined.size(); ++j) {
            const double weight = smoothstep((limits[j]-std::abs(pitch))/widths[j]);
            if (weight > 0) result = mix(result, refined[j].interpolate(pitch, roll, depth, true, h), weight);
        }
        if (distance < blend) {
            double legacy_height;
            result = mix(base->interpolate(std::clamp(pitch,-20.,20.), std::clamp(roll,-20.,20.),
                                           depth, false, legacy_height), result, smoothstep(distance/blend));
        }
        return result;
    }
};
}

extern "C" __attribute__((visibility("default"))) int v15_buoyancy(
    const char* path, const double* pose, double waterline, double blend, int symmetric,
    double* output, char* error) {
    static std::mutex lock;
    static std::unique_ptr<const Table> table;
    try {
        const std::lock_guard<std::mutex> guard(lock);
        if (!table || table->path != path) table = std::make_unique<Table>(path);
        output[6] = table->full;
        std::copy(table->center.begin(), table->center.end(), output + 7);
        std::copy(table->origin.begin(), table->origin.end(), output + 10);
        output[13] = table->scale;
        const double depth = pose[2]-waterline;
        Result value = table->lookup(depth, pose[3], pose[4], blend, output[5]);
        if (symmetric) {
            double unused;
            auto reflected = table->lookup(depth, -pose[3], pose[4], blend, unused);
            reflected[2] *= -1;
            value = mix(value, reflected, .5);
        }
        if (!std::isfinite(value[0]) || value[0] < 0 || value[0] > table->full + 1e-9) {
            throw std::runtime_error("Invalid V15 lookup volume");
        }
        const double volume = value[0] > 1e-12 ? value[0] : 0.;
        output[0] = volume;
        for (int i = 0; i < 3; ++i) output[1+i] = volume ? value[1+i]/volume : table->center[i];
        output[4] = volume/table->full;
        return 0;
    } catch (const std::exception& exc) {
        std::snprintf(error, 2048, "%s", exc.what());
        return 1;
    }
}
