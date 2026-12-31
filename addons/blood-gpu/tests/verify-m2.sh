#!/bin/bash
# Download only the pinned bindings into a disposable package.
set -euo pipefail
cd "$(dirname "$0")"
here=$PWD
target=$(mktemp -d)
trap 'rm -rf "$target"' EXIT
cd "$target"
mkdir gen
base=https://raw.githubusercontent.com/awburgard/timshel/d7988cc302546d948d040aa5293c7e1216c3a07e/blood-engine/third_party/bgpu/bgpu-metal
while read -r hash file; do
  curl -fsSL "$base/$file" -o "$file"
done < "$here/bg-metal.sha256"
shasum -a 256 -c "$here/bg-metal.sha256"
cp "$here/vx_tests.blood.in" vx_tests.blood
blood test --engine native
