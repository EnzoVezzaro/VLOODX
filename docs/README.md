# Vloodx guide

Start at [installation and SDK integration](INTEGRATE.md) or the [published pre-alpha releases](https://github.com/EnzoVezzaro/vloodx/releases). Use the v0.8.2 release assets when available; discover installed capabilities instead of assuming older versions match development source. Matter Lab is optional developer testing, not the engine itself. Discover native SDK/MCP capabilities on your installed binary instead of assuming every development-source feature is present.

| Topic | Guide |
|---|---|
| Install, SDK, and agent setup | [Integration guide](INTEGRATE.md), [Pinned toolchain](decisions/0001-blood-toolchain.md) |
| World model | [World contract](WORLD-CORE.md), [regional ownership and checkpoint](NATIVE-REGIONIZED-HOST.md), [bounded hydrostatic fixtures](NATIVE-SHALLOW-HYDROSTATIC-HOST.md) |
| Interactive UI | [Matter Lab](VOXEL-LAB.md) |
| Physics methods | [Engine playbook](physics/ENGINE-PLAYBOOK.md), [native reference models](physics/REFERENCE-PORTS.md) |
| Structure and design | [Architecture](../ARCHITECTURE.md), [native world runtime implementation gates](NATIVE-WORLD-RUNTIME.md) |
| Native CLI and agent tools | [Agent guide](../agent/README.md), [MCP API](../agent/mcp/README.md) |
| Native camera and caller-owned frames | [Perspective host contract](INTEGRATE.md#native-perspective-view-ordinary-3d-grid), [direct-output qualification](evidence/benchmarks/2026-12-29-native-perspective/reusable-output-qualification.md) |
| Measure and reproduce | [Benchmarks](../benchmarks/README.md), [sparse halo read](NATIVE-SPARSE-HALO-READ.md), [production-readiness gates](PRODUCTION-READINESS.md) |
| Contribute | [Contributing](../CONTRIBUTING.md), [Roadmap](../ROADMAP.md) |
| Branding and release | [Identity](brand/README.md), [Release gates](release/RELEASE-CHECKLIST.md) |

The renderer is an observer of the native simulation. Keep the simulation, renderer and transport contracts explicit; distinguish what has executable evidence from what is planned.

For the game preview, see [Tidefall living matter](TIDEFALL-LIVING-MATTER.md) and the [seeded open-world contract](TIDEFALL-OPEN-WORLD.md). These pages include native receipts and screenshots, plus known limits.
