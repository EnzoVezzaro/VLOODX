---
name: vloodx-pixel-physics
description: Build and verify simulations on Vloodx's deterministic discrete physical-pixel world.
---

Read [the world contract](../../../docs/WORLD-CORE.md) before using the API.
Use `world_new`, `insert`, `remove`, `inspect`, `step`, and `snapshot`
rather than accessing storage. Coordinate units are cells. Material IDs: 0
empty, 1 stone, 2 sand, 3 water. A move is at most one cell-neighbor transfer per tick.

Build with `scripts/validate.sh`. Run a reproducible scenario via
`build/vloodx simulate 48 32 120` or the MCP tool `vloodx_simulate`.
Compare exact snapshots for repeats and material counts at tick 0 and tick 120.
Do not represent water as a physically accurate fluid or claim rigid bodies,
chunks, GPU, or thermal physics before those systems exist.
