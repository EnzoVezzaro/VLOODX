#!/usr/bin/env bash
# Run only in an idle macOS arm64 slot. Output must be a new directory.
set -euo pipefail
cd "$(dirname "$0")/../.."
base=787729ece8b82d22cd97db427cf5e318bfc821dd
test "$(uname -sm)" = "Darwin arm64"
compiler=$(command -v "${BLOOD:-blood}")
version=$("$compiler" --version)
grep -Eq '(^|[^0-9.])0\.0\.26([^0-9.]|$)' <<<"$version"
mkdir "${1:?provide an unused SDK destination}"
dest=$(cd "$1" && pwd)
sandbox=$(mktemp -d)
trap 'rm -rf "$sandbox"' EXIT
git archive "$base" | tar -x -C "$sandbox"
git rev-parse "$base" > "$dest/source.txt"
echo "$version" > "$dest/compiler.txt"
cd "$sandbox"
BLOOD_JOBS=2 "$compiler" build vloodx.sdk.main --release --emit cdylib --emit-header "$dest/vloodx-sdk.h" -o "$dest/libvloodx.dylib"
cd "$dest"
shasum -a 256 libvloodx.dylib vloodx-sdk.h compiler.txt source.txt > SHA256SUMS
