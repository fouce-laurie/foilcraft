#!/usr/bin/env bash
set -eo pipefail
workspace=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
source /opt/ros/humble/setup.bash
source "$workspace/install/setup.bash"
# Use the Ubuntu NumPy/SciPy pair required by ROS Humble and keep other
# user-installed Python modules available after the system packages.
export PYTHONPATH="/usr/lib/python3/dist-packages:${PYTHONPATH:-}"
export ROS_HOME=${ROS_HOME:-$workspace/.runtime/ros}
export ROS_LOG_DIR=${ROS_LOG_DIR:-$workspace/log/ros}
mkdir -p "$ROS_HOME" "$ROS_LOG_DIR"
exec ros2 launch onboard_bringup hardware.launch.py "$@"
