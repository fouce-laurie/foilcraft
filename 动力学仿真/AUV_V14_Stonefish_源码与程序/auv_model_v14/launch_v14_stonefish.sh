#!/usr/bin/env bash
set -euo pipefail
V14_PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec "$V14_PROJECT_ROOT/stonefish_v14/run.sh" "$@"
