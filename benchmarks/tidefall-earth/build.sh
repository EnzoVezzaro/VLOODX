#!/usr/bin/env bash
# Isolated temporary workspace; the engine production manifest is unchanged.
set -euo pipefail
cd "$(dirname "$0")"
root="$(cd ../.. && pwd)"
out="${1:?absolute output executable path required}"
stage=$(mktemp -d "${TMPDIR:-/tmp}/earth-peer.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/engine" "$stage/peer"
printf 'Workspace { toolchain:"0.0.30", members:["engine","peer"] }\n' > "$stage/workspace.blood"
cp "$root/package.lock" "$stage/"
sed '/toolchain:/d' "$root/package.blood" > "$stage/engine/package.blood"
cp -R "$root/src" "$stage/engine/"
sed 's/toolchain:"0.0.30",//' package.blood > "$stage/peer/package.blood"
mkdir "$stage/peer/src"
case "${2:-moves}" in
  moves) cp main.blood "$stage/peer/src/main.blood";;
  inventory) cp inventory.blood "$stage/peer/src/main.blood";;
  *) echo "Unknown benchmark mode" >&2; exit 1;;
esac
cd "$stage"
blood build tidefall_earth.main --release --opt 3 -o "$out"
