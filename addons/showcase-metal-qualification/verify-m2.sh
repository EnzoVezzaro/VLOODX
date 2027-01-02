#!/usr/bin/env bash
# Isolated native qualification. No app/game/save modification or dependency install.
set -euo pipefail
cd "$(dirname "$0")"
[[ $(uname -sm) == 'Darwin arm64' ]] || { echo 'Requires Apple Silicon macOS' >&2; exit 1; }
blood=${BLOOD:-blood}
"$blood" --version | grep -q '^blood 0\.0\.30 ' || { echo 'Use Blood 0.0.30' >&2; exit 1; }
root=$(cd ../.. && pwd)
here=$PWD
stage=$(mktemp -d "${TMPDIR:-/tmp}/vloodx-metal-qual.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/engine" "$stage/qualification"
cp "$root/package.lock" "$stage/"
printf 'Workspace {toolchain:"0.0.30",members:["engine","qualification"]}\n' > "$stage/workspace.blood"
sed '/toolchain:/d' "$root/package.blood" > "$stage/engine/package.blood"
cp -R "$root/src" "$stage/engine/"
cp package.blood "$stage/qualification/"
cp -R src "$stage/qualification/"
cd "$stage"
export BLOOD_JOBS=${BLOOD_JOBS:-1}
"$blood" check showcase_metal
"$blood" build showcase_metal.main --release --opt 2 -o "$stage/showcase-metal"
if [ -n "${VLOODX_METAL_BUILD_OUTPUT:-}" ]; then
    mkdir -p "$VLOODX_METAL_BUILD_OUTPUT"
    cp "$stage/showcase-metal" "$here/district-first-hit.metal" "$root/data/earth/midtown/earth-grid.json" "$VLOODX_METAL_BUILD_OUTPUT/"
    (cd "$VLOODX_METAL_BUILD_OUTPUT" && shasum -a 256 showcase-metal district-first-hit.metal earth-grid.json > SHA256SUMS)
fi
export TIDEFALL_EARTH_GRID="$root/data/earth/midtown/earth-grid.json"
export VLOODX_METAL_SHADER="$here/district-first-hit.metal"
"$stage/showcase-metal"
