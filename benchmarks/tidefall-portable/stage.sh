#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$(cd ../.. && pwd)"
stage="${1:?stage directory required}"
mkdir -p "$stage/engine" "$stage/route"
sed '/toolchain:/d' "$root/package.blood" > "$stage/engine/package.blood"
cp -R "$root/src" "$stage/engine/"
sed 's/ toolchain:"0.0.30",//' package.blood > "$stage/route/package.blood"
cp main.blood wire.blood "$stage/route/"
printf 'Workspace { toolchain:"0.0.30", members:["route","engine"] }\n' > "$stage/workspace.blood"
cp "$root/package.lock" "$stage/"
cd "$stage"
"${BLOOD:-blood}" check tidefall_portable
