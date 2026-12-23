#!/usr/bin/env bash
set -euo pipefail
V14_DEPLOY_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
V14_SF_ROOT="${V14_STONEFISH_ROOT:-/home/nvidia/Documents/Codex/2026-10-27/bang/outputs/stonefish}"
cd "$V14_DEPLOY_ROOT/.."
mkdir -p "$V14_DEPLOY_ROOT/runtime/debs/partial" "$V14_DEPLOY_ROOT/runtime/octave" "$V14_DEPLOY_ROOT/results"
if [[ ! -x "$V14_DEPLOY_ROOT/runtime/octave/usr/bin/octave-cli" ]]; then
 apt-get -o Debug::NoLocking=1 -o Dir::Cache::archives="$V14_DEPLOY_ROOT/runtime/debs" --download-only --no-install-recommends -y install octave liboctave-dev libjson-c-dev libqhull-dev
 for v14_deb in "$V14_DEPLOY_ROOT"/runtime/debs/*.deb; do dpkg-deb -x "$v14_deb" "$V14_DEPLOY_ROOT/runtime/octave"; done
fi
if [[ ! -f "$V14_DEPLOY_ROOT/runtime/octave/usr/include/libqhull/qhull_a.h" ]]; then
 (cd "$V14_DEPLOY_ROOT/runtime/debs" && apt-get download libqhull-dev)
 for v14_deb in "$V14_DEPLOY_ROOT"/runtime/debs/libqhull-dev*.deb; do dpkg-deb -x "$v14_deb" "$V14_DEPLOY_ROOT/runtime/octave"; done
fi
/usr/bin/python3 "$V14_DEPLOY_ROOT/prepare_lookup.py"
v14_inc="$V14_DEPLOY_ROOT/runtime/octave/usr/include/octave-6.4.0/octave"
for v14_mode in encode decode tree stream; do
 v14_flags=();v14_json_name="json$v14_mode"
 if [[ "$v14_mode" == decode ]]; then v14_flags=(-DV14_JSON_DECODE);fi
 if [[ "$v14_mode" == tree ]]; then v14_flags=(-DV14_JSON_TREE_ENCODE);v14_json_name=v14_json_tree;fi
 if [[ "$v14_mode" == stream ]]; then v14_json_name=v14_json_stream;fi
 g++ -std=c++17 -O2 -fPIC -shared -I"$v14_inc" -I"$V14_DEPLOY_ROOT/runtime/octave/usr/include" "${v14_flags[@]}" "$V14_DEPLOY_ROOT/cpp/json_bridge.cpp" -l:libjson-c.so.5 -o "$V14_DEPLOY_ROOT/compat/$v14_json_name.mex"
done
source "$V14_SF_ROOT/setup.bash"
cmake -S "$V14_DEPLOY_ROOT/cpp" -B "$V14_DEPLOY_ROOT/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$V14_DEPLOY_ROOT/build" -j2
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_helpers.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_runtime_helpers()"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_native.py" --optimization O2 --generic-cpu --no-lto --cache none --output-dir "$V14_DEPLOY_ROOT/build/precision_reference"
cp "$V14_DEPLOY_ROOT/build/precision_reference/v14_native_step.mex" "$V14_DEPLOY_ROOT/compat/v14_phase2_reference_step.new.mex"
mv "$V14_DEPLOY_ROOT/compat/v14_phase2_reference_step.new.mex" "$V14_DEPLOY_ROOT/compat/v14_phase2_reference_step.mex"
cp "$V14_DEPLOY_ROOT/build/precision_reference/v14_native_rhs.mex" "$V14_DEPLOY_ROOT/compat/v14_phase2_reference_rhs.new.mex"
mv "$V14_DEPLOY_ROOT/compat/v14_phase2_reference_rhs.new.mex" "$V14_DEPLOY_ROOT/compat/v14_phase2_reference_rhs.mex"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_native.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_diagnostics.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_leaves.py"
V14_DISABLE_NATIVE=1 "$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_native()"
V14_DISABLE_NATIVE=1 "$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_phase3_candidate('v14_native_step','phase3_o3_precision.json')"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_native.py"
V14_DISABLE_PERFORMANCE=1 "$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_leaves();validate_flood_leaf()"
V14_DISABLE_PERFORMANCE=1 V14_VALIDATE_FAST_STEP=1 "$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_fast_step();validate_fast_batch()"
V14_VALIDATE_FAST_STEP=1 "$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_phase2()"
V14_VALIDATE_FAST_STEP=1 "$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_water_roundoff_limits();validate_water_roundoff_regression()"
/usr/bin/python3 "$V14_DEPLOY_ROOT/tests/validate_water_roundoff.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_json_stream()"
/usr/bin/python3 "$V14_DEPLOY_ROOT/tests/validate_worker_packet_reuse.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/tests/validate_pacing.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_performance.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_vertical_disturbance.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_slosh_demo.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/tests/validate_slosh_energy.py"
V14_VALIDATE_SLOSH_DEMO=1 "$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_slosh_demo()"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_slosh_demo.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_vertical_disturbance.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_planar_water.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_planar_water_geometry();validate_planar_water_batch()"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_planar_water.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_compute_optimization.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/tests/build_compute_quadrature_check.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_compute_quadrature();validate_compute_optimization()"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_compute_optimization.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_diagnostics_optimization.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_diagnostic_points();validate_diagnostics_optimization()"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_diagnostics_optimization.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_added_mass_optimization.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_added_mass_optimization();validate_added_mass_optimization('compute2_frozen_state.json','mass5_surface_validation.json')"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_workspace_optimization.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_workspace_optimization();validate_workspace_optimization('compute2_frozen_state.json','workspace6_surface_validation.json');validate_workspace_lifetime()"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_redundancy_optimization.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_diagnostic_reduction.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_diagnostic_reduction_points();validate_diagnostic_reduction();validate_diagnostic_reduction('compute2_frozen_state.json','reduce7_surface_validation.json');validate_diagnostic_reduction('compute7_heavy_frozen_state.json','reduce7_peak_validation.json')"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_diagnostic_reduction.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/build_surface_quadrature_optimization.py"
/usr/bin/python3 "$V14_DEPLOY_ROOT/tests/build_surface_rule_check.py"
"$V14_DEPLOY_ROOT/octave.sh" --eval "addpath('$V14_DEPLOY_ROOT/matlab');validate_surface_rule_points();validate_surface_quadrature_optimization();validate_surface_quadrature_optimization('compute2_frozen_state.json','surface10_surface_validation.json');validate_surface_quadrature_optimization('compute8_last_frozen_state.json','surface10_peak_validation.json')"
/usr/bin/python3 "$V14_DEPLOY_ROOT/activate_surface_quadrature_optimization.py"
echo '部署完成。运行 ./launch_v14_stonefish.sh'
