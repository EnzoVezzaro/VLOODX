#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -x .vloodx/toolchain/blood-0.0.26/blood ]]; then
  export PATH="$PWD/.vloodx/toolchain/blood-0.0.26:$PATH"
fi
python3 scripts/verify-native-core.py
blood --version
blood check
# The full-resolution octant reference deliberately exercises six momentum
# fields at n=24 in dev mode. Keep the assertions; give this case a bounded
# runner allowance independent of the release-mode benchmark.
blood test --show-output \
  --timeout='vloodx.vof_coupled_projection.locally resolved octant phase preserves variable-density component momentum=90'
blood lint
mkdir -p build
blood build vloodx.main -o build/vloodx
blood build vloodx.mcp_server.main -o build/vloodx-mcp
python3 scripts/verify-mcp.py
python3 scripts/verify-seeded-mcp.py
python3 scripts/benchmark-agent-grid-batch.py --validate-only --sizes 1 64
blood build vloodx.lab.main --release -o build/vloodx-lab
python3 scripts/verify-lab.py
python3 scripts/verify-engine-acceptance.py --binary build/vloodx-lab
python3 scripts/verify-step-frame.py
python3 scripts/verify-adapter-bounds.py
python3 scripts/verify-raster-transport.py
python3 scripts/verify-weather-duration.py
python3 scripts/verify-unified-world.py
python3 scripts/verify-pages-bridge.py
./scripts/build-sdk.sh
python3 scripts/verify-sdk-runtime.py
for fixture in common sparse district large; do
  python3 scripts/verify-checkpoint-codec.py --fixture "$fixture" --mode validate
done
python3 scripts/verify-cli-world.py
python3 scripts/verify-sdk-parallel.py
python3 scripts/verify-render-physics-isolation.py
python3 scripts/verify-world-contract.py
python3 scripts/verify-medium-contact.py build/vloodx-mcp build/sdk-medium-contact-consumer
python3 scripts/verify-material-world.py
python3 scripts/verify-water-refill.py
python3 scripts/verify-material-catalog.py
python3 scripts/verify-material-restart.py
python3 scripts/verify-mixed-wet-region.py
python3 scripts/verify-oriented-raster.py
python3 scripts/verify-owning-oriented.py
python3 scripts/verify-oriented-anchors.py
python3 scripts/verify-oriented-connector-failure.py
python3 scripts/verify-oriented-angular-cone.py
python3 scripts/verify-oriented-elastic-bars.py
python3 scripts/verify-surface-material-adapters.py
python3 scripts/verify-api-atomicity.py
python3 scripts/verify-mixed-tick-atomic.py
python3 scripts/verify-resource-lifecycle.py --cycles 12 --mcp-cycles 12
python3 scripts/verify-sparse-mixed-bridge.py
python3 scripts/verify-world-residency.py
python3 scripts/verify-world-stream.py
python3 scripts/verify-regionized-world.py
python3 scripts/verify-shallow-host.py
python3 scripts/verify-perspective-host.py
python3 scripts/verify-perspective-audit.py
python3 scripts/verify-shallow-hydrostatic-host.py
python3 scripts/verify-world-cold-liquid-page.py
python3 scripts/verify-mixed-baffle.py
python3 scripts/verify-region-runtime.py
python3 scripts/verify-region-durability.py
python3 scripts/verify-world-constraints.py
python3 scripts/verify-cube-checkpoint.py
python3 scripts/verify-cube-checkpoint.py --large
python3 scripts/verify-mixed-checkpoint.py

python3 scripts/verify-scientific-properties.py --seeds 16

python3 scripts/verify-effects.py

python3 scripts/verify-physics.py
blood build vloodx.landscape_benchmark.main --release -o build/vloodx-landscapes
./build/vloodx-landscapes
node scripts/verify-depth.mjs
node scripts/verify-display-transport.mjs
python3 scripts/verify-micro-wave.py
blood build vloodx.microcells.main --release -o build/vloodx-microcells
./build/vloodx-microcells
blood build vloodx.rigid.main --release -o build/vloodx-rigid
./build/vloodx-rigid
blood build vloodx.environment_benchmark.main --release -o build/vloodx-environment
./build/vloodx-environment
blood build vloodx.raster_benchmark.main --release -o build/vloodx-raster
./build/vloodx-raster
