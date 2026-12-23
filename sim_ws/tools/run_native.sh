#!/usr/bin/env bash
set -euo pipefail
v14_ws=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
v14_deploy="$v14_ws/native/auv_model_v14/stonefish_v14"
export FOIL_MODEL_VERSION="${FOIL_MODEL_VERSION:-15}"
case "$FOIL_MODEL_VERSION" in
  15)
    export FOIL_V15_SOURCE="${FOIL_V15_SOURCE:-$v14_ws/../docs/auv_model_v15}"
    export FOIL_V15_WORKER="$v14_ws/src/v14_native_bridge/plant_v15"
    if [[ ! -f "$v14_deploy/compat/v15/v15_native_mex.mex" ||
          "$FOIL_V15_WORKER/rk4.hpp" -nt "$v14_deploy/compat/v15/v15_native_mex.mex" ||
          "$FOIL_V15_WORKER/native_mex.cpp" -nt "$v14_deploy/compat/v15/v15_native_mex.mex" ]]; then
      bash "$v14_ws/tools/build_v15_plant.sh"
    fi
    ;;
  14) ;;
  *) echo "Unsupported hydrodynamic model version: $FOIL_MODEL_VERSION" >&2; exit 1 ;;
esac
if [[ ! -f "$v14_deploy/runtime/native_sources.json" || ! -x "$v14_deploy/build/v14_stonefish" ]]; then
  echo '请先运行 bash sim_ws/tools/build_native.sh' >&2; exit 1
fi
export PYTHONNOUSERSITE=1
export PYTHONPATH="/usr/lib/python3/dist-packages${PYTHONPATH:+:$PYTHONPATH}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
# The ARM deployment render-cache interposition hides animated parts on this engine.
export V14_DISABLE_RENDER_REUSE=1
export V14_STONEFISH_ROOT="${V14_STONEFISH_ROOT:-/usr/local}"
export LD_LIBRARY_PATH="$V14_STONEFISH_ROOT/lib:${LD_LIBRARY_PATH:-}"
cd "$v14_deploy/.."
exec /usr/bin/python3 "$v14_ws/tools/launch_native.py" "$@"
