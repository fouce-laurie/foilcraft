#!/usr/bin/env bash
set -euo pipefail
v14_ws=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
mkdir -p "$v14_ws/native/debs/partial" "$v14_ws/native/octave"
apt-get -o Debug::NoLocking=1 -o Dir::Cache::archives="$v14_ws/native/debs" --download-only --no-install-recommends -y install octave liboctave-dev libjson-c-dev libqhull-dev libpango1.0-dev
for v14_deb in "$v14_ws"/native/debs/*.deb; do
  dpkg-deb -x "$v14_deb" "$v14_ws/native/octave"
done

/usr/bin/python3 "$v14_ws/tools/prepare_local_pkgconfig.py"
