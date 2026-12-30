# Performance proposals reconciled with the native engine

Base audit: `787729ece8b82d22cd97db427cf5e318bfc821dd` (PR #35).
This is the implementation ledger for the two December 29 performance
reviews. Their numerical estimates are hypotheses, not measured improvements
or new release requirements. No existing qualified state, renderer output, or
API contract should be discarded merely to claim a speedup.

## Verified work and next implementation gates

| Proposal | Current evidence / gap | Next acceptance gate |
|---|---|---|
| Exact settled columns; reuse of independent-body frames | Already implemented: PR #24 and existing pose/view revision cache. | Keep exact wake/invalidations, measure moving edits and resize separately from settled fixed-camera frames. |
| High-zoom draw order, culling and memory | PR #30 corrected geometry; #33 demand-filled sample table; #35 skips empty mask groups. | Retained-strip candidate, exact 240 distinct moving frames; separately qualify full 1920×1080 active-water scene. Do not conflate native raster, display, or capture. |
| Dirty row snapshot/RLE | Mesh tiles cache actual masks; active material playback still scans complete lattice to discover delta. | Independent per-row revisions / accepted-base serial; byte-identical canonical merged RLE, undo/restore/reset and phase/moisture invalidation. Bounded cache and existing full fallback. |
| Delta/binary frame transport | Existing native frame history/delta in Lab; MCP frame history recreated per call. Browser copies full previous color/owner on delta. | Validate all spans before modifying a frame; exact RGB and owner, no full copy/count for skip-only delta. Optional bounded binary full-frame lease for already-rendered native output, not a new render or step. Separate MCP base-serial lifecycle and compact explicit edit replies. |
| Mixed contact, neighbor and thermal indexing | Persistent mixed indexes were partly implemented by PR #24 and earlier exact density/pressure work. Sustained dense gate remains open. | Profile actual 5,120-element, 600-tick workload; prioritize missing repeated work only, with exact checkpoint, contact, mass, energy and momentum parity. |
| Active sparse chunks and streaming | Separate 16³ sparse authority and bounded regionized owning mixed bridge (PR #32); unrestricted active coupled halos absent. | One authoritative resident map, deterministic conservative cross-region exchange; exact unload/reload and thermal/moisture/clock with no ghost or duplicate matter. |
| Compact palette and dirty scheduling | Existing sparse chunks/scheduler and partial active lists; ordinary dense World still has full-cell records. | Measure actual bytes and lookup/edit cost; bounded palette prototype with identity, material, motion and heat state preserved; deterministic row/region scheduling. No arbitrary stochastic shortcut to physical accuracy. |
| Shallow water and material volume | This candidate adds a bounded native supported pool with fractional lineage, actual timed refill after edits, native frame/pick/checkpoint and C/MCP/CLI. | Integrate the same native model into WASM/Matter Lab and test live removal/lift. Bounded vertical hydrostatics separately qualified before exposing body interactions. Deep and arbitrary authored water, moving 3D phase interface, full active regions remain open. |
| Composite rigid voxels and islands | Existing native oriented/elastic and rigid assembly primitives are bounded and not fully unified with active mixed streaming. | Stable object/piece/voxel IDs, ordinary structural joint/support/contact, free body and detached-piece mass/inertia/energy, exact checkpoint. General rotation and coupled material geometry still need integration. |
| Binary/delta checkpoints | Existing versioned compact cube checkpoints, caller-owned bounded transfer, regional checkpoints. | Measure storage and copies on actual load. Versioned exact payload, backward reading, transactional invalid/corrupt restore, native C/MCP parity; use dirty regions only once authority is established. |
| Quadratic or repeated work outside current benchmark | Vapor/moisture/granular/fine-cell, chunk thermal and original 2D hot paths are candidate investigations, not proven current regressions. | Per-stage real workload/profile, small local exact indexing change, no physical model or tolerance reduction. |
| GPU acceleration, native frame presentation | Pinned Blood 0.0.26 GPU service has in-memory simulator, no proved native compute adapter. Browser native WASM has no GPU imports. | First optimize native publication. Optional hardware presentation of completed Blood pixels is separate from engine authority; actual device/adapter/limits, frame/owner parity, loss recovery and matched hardware performance must be verified. GPU physics or raster kernels outside Blood need an explicit architecture decision and equivalent model validation. |
| LOD and visual quality; external output | Actual native metric size and camera separation; native detail16 improvements; 1080p60 hardware capture previously measured independently. | Native high-detail quality and camera-only zoom, real active-water and moving scenes. Stream/LOD must preserve physical identity/size. Actual output 1080p/60 and native 120 target are different measurements. |

## Sequence

1. Land the qualified native supported-water contract; preserve the exact
   previous landscape and independent-body behavior. Follow with native WASM
   integration and independently observed browser input, frame, inspection,
   mass ledger, and checkpoint restore.
2. Land independent lossless transports/cache improvements only after exact
   parity and paired benchmarks on the current base. Keep the same camera
   motion, native physical work, output dimensions, detail and state.
3. Address sustained dense mixed performance and sparse authority convergence.
   Do not label an isolated sleeping or cold fixture as general mixed,
   arbitrarily coupled 3D physics.
4. Qualify ordinary composite structure/rotation and broader materials,
   resident coupling and checkpoint durability. Explore real GPU output
   acceleration and architecture within the language and authority contract.
5. Only after all release gates pass, build the separate original voxel sandbox
   and compare to Minecraft on the same M2 with equivalent visible and
   simulated workloads.

Current target evidence: [PR35 M2/Linux high-zoom group scan](NATIVE-HIGHZOOM-MASK-GROUPS.md)
has exact native 240-frame parity per system and M2 115/120 transactions within
8.333 ms versus 61/120 baseline. One candidate repeat p95 remains 8.406 ms.
There is no sustained 120 FPS or 100× engine-wide claim.

The [production gate](PRODUCTION-READINESS.md), [release gate](RELEASE-GATE.md)
and [120 FPS plan](PERFORMANCE-120-PLAN.md) remain authoritative. Every change
must have its own reproducible raw evidence, precise scope and limitations,
independent exact-head review, and required CI before merge.
