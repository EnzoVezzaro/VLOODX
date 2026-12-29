#!/usr/bin/env bash
# Build the Blood Matter Lab engine for the browser. The hosted lab loads
# docs/lab/vloodx-lab.wasm in a worker; it has no imports and no JS physics.
set -euo pipefail
cd "$(dirname "$0")/.."
BLOOD=${BLOOD:-blood}
"$BLOOD" --version | grep '0.0.26'
mkdir -p build docs/lab
"$BLOOD" build vloodx.lab.wasm_main --release --target wasm32-unknown-unknown --emit cdylib -o build/vloodx-lab.wasm
cp build/vloodx-lab.wasm docs/lab/vloodx-lab.wasm
echo "Built docs/lab/vloodx-lab.wasm ($(wc -c < build/vloodx-lab.wasm) bytes)"
