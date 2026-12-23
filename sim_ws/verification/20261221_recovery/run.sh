#!/usr/bin/env bash
# Run from repository root. Pick an unused port/domain offset in [1, 30].
set -eo pipefail
d=sim_ws/verification/20261221_recovery
name=${1:-standby}; port=${2:-15}
duration=460; cases=1; extra=()
case "$name" in
 default) hold=10;;
 standby) hold=60;;
 pulse) hold=90; cases=3; extra=(--impulse-time 269 --impulse-scale 0.04);;
 *) echo "Use default, standby or pulse. Earlier configurations require archived sources." >&2; exit 2;;
esac
[[ $port =~ ^[1-9][0-9]?$ && $port -le 30 ]] || exit 2
source /opt/ros/humble/setup.bash
source sim_ws/install/setup.bash
out=$(mktemp -d "$d/${name}_XXXXXX")
echo "$out"
cp "$0" "$out/runner_used.sh"
cp "$d/observe.py" "$out/observer_used.py"
export FOIL_MODEL_VERSION=15 ROS_LOCALHOST_ONLY=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONNOUSERSITE=1
export PYTHONPATH=/usr/lib/python3/dist-packages:$PYTHONPATH ROS_LOG_DIR=$PWD/$out/log
mkdir -p "$ROS_LOG_DIR"
if [[ $name == standby ]]; then
  ROS_DOMAIN_ID=$((200+port)) /usr/bin/python3 "$d/observe.py" "$out" >"$out/observer.log" 2>&1 &
  observer=$!
fi
/usr/bin/python3 sim_ws/tools/check_web_takeoff.py --cases "$cases" "${extra[@]}" --route "$d/route_input.json" --duration "$duration" --terminal-observation "$hold" --ros-domain $((200+port)) --web-port $((8770+port)) --backend-port $((8150+port)) --output "$out" | tee "$out/run.log"
if [[ $name == standby ]]; then wait "$observer"; fi
/usr/bin/python3 "$d/verify_standby.py" "$(basename "$out")"
