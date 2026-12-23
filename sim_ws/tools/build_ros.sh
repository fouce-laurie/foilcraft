#!/usr/bin/env bash
set -eo pipefail
v14_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
source /opt/ros/humble/setup.bash
export PYTHONNOUSERSITE=1
export PYTHONPATH="/usr/lib/python3/dist-packages:${PYTHONPATH:-}"
# Use a clean linked-stack install; retired simulation packages in older
# ros_ws/install cannot enter this environment.
colcon --log-base "$v14_root/sim_ws/log" build --base-paths "$v14_root/ros_ws/src" "$v14_root/sim_ws/src" \
  --build-base "$v14_root/sim_ws/build" --install-base "$v14_root/sim_ws/install" \
  --symlink-install --cmake-args -DBUILD_TESTING=OFF
