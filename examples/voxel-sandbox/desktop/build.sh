#!/bin/bash
# Build the native client against exactly the source in this checkout.
set -euo pipefail
cd "$(dirname "$0")"
[[ $(uname -sm) == 'Darwin arm64' ]] || { echo 'Requires Apple Silicon macOS' >&2; exit 1; }
blood=${BLOOD:-blood}
"$blood" --version | grep -q '^blood 0\.0\.30 ' || { echo 'Use BLOOD=/path/to/blood 0.0.30' >&2; exit 1; }
game="$(cd .. && pwd)"
root="$(cd ../../.. && pwd)"
stage=$(mktemp -d "${TMPDIR:-/tmp}/tidefall.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/"{engine,desktop,controller/src}
cp package.lock workspace.blood "$stage/"
cp package.blood "$stage/desktop/"
cp -R src "$stage/desktop/"
cp -R "$root/src" "$stage/engine/"
# Blood requires toolchain pins on the workspace, never individual members.
sed '/toolchain:/d' "$root/package.blood" > "$stage/engine/package.blood"
sed '/toolchain:/d' ../controller/package.blood > "$stage/controller/package.blood"
# The same functions are exported from the reference dylib. Blood prohibits
# cross-package calls to @export functions. Omit only those ABI annotations.
for src in ../controller/src/*.blood; do
    sed '/^@export("tide_/d' "$src" > "$stage/controller/src/${src##*/}"
done
mkdir -p "$stage/Tidefall.app/Contents/"{MacOS,Resources}
cp "$root/data/earth/manhattan/earth-grid.json" "$stage/Tidefall.app/Contents/Resources/"
cp "$root/data/earth/cordillera/earth-grid.json" "$stage/Tidefall.app/Contents/Resources/earth-cordillera.json"
cp "$root/data/earth/midtown/earth-grid.json" "$stage/Tidefall.app/Contents/Resources/earth-midtown.json"
cp Info.plist "$stage/Tidefall.app/Contents/"
cd "$stage"
export BLOOD_JOBS=${BLOOD_JOBS:-2}
"$blood" check isles
"$blood" lint isles
"$blood" test isles tidefall --engine native
BLOOD_CPU=native "$blood" build isles.main --release --opt 3 -o Tidefall.app/Contents/MacOS/Tidefall
codesign --force --sign - Tidefall.app
codesign --verify --strict Tidefall.app
mkdir -p "$game/dist"
ditto Tidefall.app "$game/dist/Tidefall.app"
codesign --verify --strict "$game/dist/Tidefall.app"
echo "$game/dist/Tidefall.app"
