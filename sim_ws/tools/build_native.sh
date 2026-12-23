#!/usr/bin/env bash
set -euo pipefail
v14_ws=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
v14_deploy="$v14_ws/native/auv_model_v14/stonefish_v14"
if [[ ! -d "$v14_deploy" ]]; then /usr/bin/python3 "$v14_ws/tools/prepare_native.py"; fi
if [[ ! -x "$v14_ws/native/octave/usr/bin/octave-cli" ]]; then bash "$v14_ws/tools/fetch_octave.sh"; fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
/usr/bin/python3 "$v14_ws/tools/patch_realtime.py"
/usr/bin/python3 "$v14_ws/tools/patch_link.py"
/usr/bin/python3 "$v14_ws/tools/patch_environment.py"
/usr/bin/python3 "$v14_ws/tools/patch_realtime_observation.py"
/usr/bin/python3 "$v14_ws/tools/patch_v15_transport.py"
# Use the user-specified V8 buoyancy table with the original V14 lookup.
export PYTHONNOUSERSITE=1
export PYTHONPATH="/usr/lib/python3/dist-packages${PYTHONPATH:+:$PYTHONPATH}"
v14_include="$v14_ws/native/octave/usr/include/octave-6.4.0/octave"
for v14_mode in encode decode tree stream; do
  v14_flags=(); v14_name="json$v14_mode"
  if [[ "$v14_mode" == decode ]]; then v14_flags=(-DV14_JSON_DECODE); fi
  if [[ "$v14_mode" == tree ]]; then v14_flags=(-DV14_JSON_TREE_ENCODE); v14_name=v14_json_tree; fi
  if [[ "$v14_mode" == stream ]]; then v14_flags=(-DV14_JSON_STREAM_ENCODE); v14_name=v14_json_stream; fi
  g++ -std=c++17 -O2 -fPIC -shared -I"$v14_include" "${v14_flags[@]}" "$v14_deploy/cpp/json_bridge.cpp" -ljson-c -o "$v14_deploy/compat/$v14_name.mex"
done
/usr/bin/python3 "$v14_deploy/build_helpers.py"
/usr/bin/python3 "$v14_deploy/build_native.py" --optimization O2 --generic-cpu --no-lto --cache none --output-dir "$v14_deploy/build/precision_reference"
cp "$v14_deploy/build/precision_reference/v14_native_step.mex" "$v14_deploy/compat/v14_phase2_reference_step.mex"
cp "$v14_deploy/build/precision_reference/v14_native_rhs.mex" "$v14_deploy/compat/v14_phase2_reference_rhs.mex"
/usr/bin/python3 "$v14_deploy/build_native.py"
/usr/bin/python3 "$v14_deploy/build_diagnostics.py"
/usr/bin/python3 "$v14_deploy/build_leaves.py"
V14_DISABLE_NATIVE=1 "$v14_deploy/octave.sh" --eval "addpath('$v14_deploy/matlab');addpath('$v14_ws/tools');validate_original_native()"
V14_DISABLE_PERFORMANCE=1 "$v14_deploy/octave.sh" --eval "addpath('$v14_deploy/matlab');validate_leaves();validate_flood_leaf()"
/usr/bin/python3 "$v14_ws/tools/activate_realtime.py" --leaves-only
/usr/bin/python3 "$v14_ws/tools/activate_original_native.py"
V14_VALIDATE_PARTIAL=1 "$v14_deploy/octave.sh" --eval "addpath('$v14_deploy/matlab');addpath('$v14_ws/tools');validate_partial_batch();validate_batch_recovery();validate_realtime_observations()"
/usr/bin/python3 "$v14_ws/tools/activate_realtime.py"
/usr/bin/python3 "$v14_ws/tools/activate_original_native.py"
"$v14_deploy/octave.sh" --eval "addpath('$v14_deploy/matlab');addpath('$v14_ws/tools');validate_original_trajectory();check_historical_fixture()"
/usr/bin/python3 "$v14_ws/tools/prepare_local_pkgconfig.py"
export PKG_CONFIG_PATH="$v14_ws/native/octave/usr/lib/x86_64-linux-gnu/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
cmake -S "$v14_deploy/cpp" -B "$v14_deploy/build" -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="${V14_STONEFISH_ROOT:-/usr/local}"
cmake --build "$v14_deploy/build" -j2
