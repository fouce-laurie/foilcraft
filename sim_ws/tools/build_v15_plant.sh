#!/usr/bin/env bash
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
deploy="$repo/sim_ws/native/auv_model_v14/stonefish_v14"
include="$repo/sim_ws/native/octave/usr/include/octave-6.4.0/octave"
library_dir="${FOIL_V15_LIBRARY_DIR:-$repo/sim_ws/install/auv14_model/lib}"
if [[ ! -f "$library_dir/libv15_control_rhs.so" ]]; then
  echo '请先运行 bash sim_ws/tools/build_ros.sh 构建 v15 数值内核。' >&2
  exit 1
fi
mkdir -p "$deploy/compat/v15"
build_tmp=$(mktemp -d "$deploy/compat/v15/.build-v15.XXXXXX")
trap 'rm -rf -- "$build_tmp"' EXIT
g++ -std=c++17 -O2 -fPIC -shared -I"$include" \
  "$repo/sim_ws/src/v14_native_bridge/plant_v15/native_mex.cpp" \
  -L"$library_dir" -Wl,-rpath,"$library_dir" -lv15_control_rhs \
  -o "$build_tmp/v15_native_mex.mex"
mv -f -- "$build_tmp/v15_native_mex.mex" "$deploy/compat/v15/v15_native_mex.mex"
