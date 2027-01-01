#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -x .vloodx/toolchain/blood-0.0.30/blood ]]; then
  export PATH="$PWD/.vloodx/toolchain/blood-0.0.30:$PATH"
fi
blood --version
blood check
blood test --show-output
blood lint
mkdir -p build
blood build vloodx.ports_lab.main --release -o build/vloodx-physics-lab
python3 scripts/verify-physics-ports.py
for entry in hydro particle_fluid atmosphere granular_earth thermal_elements cfd; do
  blood build "vloodx.$entry.main" --release -o "build/vloodx-$entry"
  "./build/vloodx-$entry"
done
