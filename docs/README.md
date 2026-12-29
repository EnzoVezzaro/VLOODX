# Vloodx guide

Start at [installation and SDK integration](INTEGRATE.md). Matter Lab is optional developer testing, not the engine itself.

| Topic | Guide |
|---|---|
| Install, SDK, and agent setup | [Integration guide](INTEGRATE.md), [Pinned toolchain](decisions/0001-blood-toolchain.md) |
| World model | [World contract](WORLD-CORE.md) |
| Interactive UI | [Matter Lab](VOXEL-LAB.md) |
| Physics methods | [Engine playbook](physics/ENGINE-PLAYBOOK.md), [native reference models](physics/REFERENCE-PORTS.md) |
| Structure and design | [Architecture](../ARCHITECTURE.md), [native world runtime implementation gates](NATIVE-WORLD-RUNTIME.md) |
| Native CLI and agent tools | [Agent guide](../agent/README.md), [MCP API](../agent/mcp/README.md) |
| Measure and reproduce | [Benchmarks](../benchmarks/README.md) |
| Contribute | [Contributing](../CONTRIBUTING.md), [Roadmap](../ROADMAP.md) |
| Branding and release | [Identity](brand/README.md), [Release gates](release/RELEASE-CHECKLIST.md) |

The renderer is an observer of the native simulation. Keep the simulation, renderer and transport contracts explicit; distinguish what has executable evidence from what is planned.
