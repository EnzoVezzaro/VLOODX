#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
blood --version
blood check
blood test --show-output
blood lint
mkdir -p build
blood build vloodx.main -o build/vloodx
blood build vloodx.mcp_server.main -o build/vloodx-mcp
python3 scripts/verify-mcp.py
