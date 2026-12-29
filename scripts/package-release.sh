#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
BLOOD=${BLOOD:-blood}
ver=$(sed -n 's/.*version: "\([^"]*\)".*/\1/p' package.blood | head -1)
[[ "$ver" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
case "$(uname -s)-$(uname -m)" in Darwin-arm64) target=macos-arm64; ext=dylib;; Linux-x86_64) target=linux-x64; ext=so;; *) echo "Release target not validated: $(uname -sm)" >&2; exit 2;; esac
"$BLOOD" --version | grep '0.0.26'
mkdir -p build dist
"$BLOOD" build vloodx.main --release -o build/vloodx
"$BLOOD" build vloodx.mcp_server.main --release -o build/vloodx-mcp
BLOOD="$BLOOD" ./scripts/build-sdk.sh
"$BLOOD" build vloodx.lab.main --release -o build/vloodx-lab
python3 scripts/verify-mcp.py
python3 scripts/verify-sdk-runtime.py
python3 scripts/verify-sdk-parallel.py
base="vloodx-v$ver"; stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
root="$stage/$base"
mkdir -p "$root"/{bin,lib,include,build,examples/sdk}
cp build/vloodx build/vloodx-mcp scripts/vloodx-agent "$root/bin/"
cp "build/libvloodx.$ext" "$root/lib/"
cp build/vloodx-sdk.h "$root/include/"
cp build/vloodx-lab "$root/build/"
cp examples/sdk/native_consumer.c "$root/examples/sdk/"
cp -R docs agent studio benchmarks "$root/"
cp README.md LICENSE THIRD-PARTY-NOTICES.md ROADMAP.md ARCHITECTURE.md "$root/"
find "$root" -type d -name __pycache__ -prune -exec rm -rf {} +
# Do not package unused static-hosted copies of the developer interface.
rm -rf "$root/docs/lab"
printf 'Vloodx %s pre-alpha (%s)\nStart: bin/vloodx doctor\nAgent: bin/vloodx-agent config\nSDK: docs/INTEGRATE.md\nOptional lab: bin/vloodx-agent lab\n' "$ver" "$target" > "$root/START.txt"
tar -czf "dist/$base-$target.tar.gz" -C "$stage" "$base"
echo "Built dist/$base-$target.tar.gz"
