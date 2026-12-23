#!/usr/bin/env bash
set -euo pipefail
V14_DEPLOY_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if [[ ! -f "$V14_DEPLOY_ROOT/compat/jsondecode.mex" || ! -f "$V14_DEPLOY_ROOT/runtime/buoyancy_lookup_octave.mat" ]]; then
  echo '请先运行 stonefish_v14/setup.sh 完成运行环境准备。' >&2
  exit 1
fi
if [[ $# -eq 0 ]] && /usr/bin/python3 -c 'import urllib.request; urllib.request.urlopen("http://127.0.0.1:8140/api/state",timeout=1)' 2>/dev/null; then
  exec /usr/bin/python3 -c 'import json, urllib.request
for action in ("viewer","focus"):
 request=urllib.request.Request("http://127.0.0.1:8140/api/action",data=json.dumps({"action":action}).encode(),headers={"Content-Type":"application/json"})
 urllib.request.urlopen(request,timeout=3).read()
print("AUV V14 Stonefish 窗口已打开。")' 
fi
cd "$V14_DEPLOY_ROOT/.."
exec /usr/bin/python3 "$V14_DEPLOY_ROOT/server.py" "$@"
