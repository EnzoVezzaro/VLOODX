#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -x .vloodx/toolchain/blood-0.0.26/blood ]]; then
  export PATH="$PWD/.vloodx/toolchain/blood-0.0.26:$PATH"
fi
blood --version
blood check
blood test --show-output
blood lint
mkdir -p build
blood build vloodx.main -o build/vloodx
blood build vloodx.mcp_server.main -o build/vloodx-mcp
python3 scripts/verify-mcp.py
blood build vloodx.lab.main --release -o build/vloodx-lab
python3 scripts/verify-lab.py

python3 scripts/verify-effects.py

python3 scripts/verify-physics.py
