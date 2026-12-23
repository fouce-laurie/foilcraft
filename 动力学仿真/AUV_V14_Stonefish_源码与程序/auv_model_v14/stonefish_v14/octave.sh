#!/usr/bin/env bash
set -euo pipefail
V14_DEPLOY_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
V14_OCTAVE_ROOT="$V14_DEPLOY_ROOT/runtime/octave"
if command -v octave-cli >/dev/null; then
  exec octave-cli --no-gui --quiet "$@"
fi
export OCTAVE_HOME="$V14_OCTAVE_ROOT/usr"
export LD_LIBRARY_PATH="$V14_OCTAVE_ROOT/usr/lib/aarch64-linux-gnu/octave/6.4.0:$V14_OCTAVE_ROOT/usr/lib/aarch64-linux-gnu:$V14_OCTAVE_ROOT/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
exec "$V14_OCTAVE_ROOT/usr/bin/octave-cli" --no-gui --quiet "$@"
