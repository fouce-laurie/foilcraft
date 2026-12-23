#!/usr/bin/env bash
set -eo pipefail
workspace=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
source /opt/ros/humble/setup.bash
v15_source=${V15_SOURCE:-"$workspace/../docs/auv_model_v15"}
if [[ ! -f "$v15_source/accelerators/generated_v14_rhs/build_rhs/auv_rhs_numeric_compiled.cpp" || ! -f "$v15_source/data/buoyancy_lookup.mat" ]]; then
  echo "Missing V15 model. Copy docs/auv_model_v15 or set V15_SOURCE to its directory." >&2
  exit 1
fi
v15_source=$(realpath "$v15_source")
colcon --log-base "$workspace/log" build --base-paths "$workspace/src" \
  --build-base "$workspace/build" --install-base "$workspace/install" \
  --cmake-args -DBUILD_TESTING=OFF "-DV15_SOURCE=$v15_source"
