#!/usr/bin/env bash
set -eo pipefail
v14_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
source /opt/ros/humble/setup.bash
source "$v14_root/sim_ws/install/setup.bash"
export PYTHONNOUSERSITE=1
export PYTHONPATH="/usr/lib/python3/dist-packages:${PYTHONPATH:-}"
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-225}"
export ROS_LOCALHOST_ONLY=1
# 专用三屏验证仅使用本机共享内存。Humble 的 localhost 强制选项会另建 UDP。
if [[ "${FOIL_VERIFY_SHM:-0}" == 1 ]]; then
  export FASTRTPS_DEFAULT_PROFILES_FILE="$v14_root/sim_ws/tools/hmi_verify_shm.xml"
  export ROS_LOCALHOST_ONLY=0
fi
export FOIL_MODEL_VERSION="${FOIL_MODEL_VERSION:-15}"
export FOILCRAFT_ROOT="$v14_root"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export ROS_LOG_DIR="$v14_root/sim_ws/log/ros"
mkdir -p "$ROS_LOG_DIR"
if /usr/bin/python3 "$v14_root/sim_ws/tools/check_connected.py" "$@"; then
  :
else
  v14_check_code=$?
  if [[ "$v14_check_code" == 10 ]]; then exit 0; fi
  exit "$v14_check_code"
fi
printf 'V%s 原模型 + ROS 控制 + 网页上位机，ROS_DOMAIN_ID=%s\n' "$FOIL_MODEL_VERSION" "$ROS_DOMAIN_ID"
exec ros2 launch v14_native_bridge connected.launch.py "$@"
