# Jolteon-inspired native Blood rendering

Status: research and implementation proposal, not a shipped renderer. Baseline: main observed at 27449096a3bd4e653f25bdffaa75d440266f2d35. Upstream tree observed at 69f0825a118a519257e09b38261cd80d39f4ec34. Recheck exact commit refs and main ancestry before implementation.

## Goal
Build a high-quality agent-first optical pipeline over Vloodx's authoritative physical world. All engine algorithms, storage, bindings and local MCP remain Blood. No Rust renderer, Blender, Unreal or JS physics dependency. GPU support is conditional on verified Blood toolchain and platform interfaces; do not advertise unsupported backends.

## Evidence and adaptation
- [BVH4](https://github.com/wrong-nebula/jolteon/blob/main/crates/jolteon-bvh/src/bvh4.rs): 16-bin SAH, four-wide nodes, indexed geometry, on-demand attributes. For Vloodx, first benchmark hierarchical occupied-brick skipping against existing directional DDA; use BVH only where measured beneficial (sparse or irregular geometry). Preserve f64 boundary semantics; never blindly adopt triangle f32 tolerances or compressed normals for picking.
- [Oracle](https://github.com/wrong-nebula/jolteon/blob/main/crates/jolteon-cpu/src/oracle.rs): compact framing, visibility, exposure, finite values, convergence, object occlusion. Vloodx should add exact owner/depth/pick consistency and world digest isolation. Unlike upstream skipped audit receipt, skipped checks must never count as passed.
- [Material IR](https://github.com/wrong-nebula/jolteon/blob/main/crates/jolteon-ir/src/material.rs): OpenPBR lobes and compact shared parameters. Source asserts 192 bytes despite stale 160-byte comment. Design independent Blood optical parameters mapped from native material and phase, not a copied ABI or second material authority.
- [README](https://github.com/wrong-nebula/jolteon): realtime/fast/path modes, Metal/Vulkan, TAA, MIS, environment lighting, reconstruction, constrained agent interface. These are upstream claims, not Vloodx results. Upstream MIT license verified; retain copyright and permission notice for any substantial adapted code, audit third-party shaders, weights and assets separately. This proposal copies no upstream implementation.

## Reconciliation ledger
| Merged PRs | Invariant |
|---|---|
| #49, #50 | Native metric perspective, five-word RGB24/owner64/material/axial f64/radial f64 layout, caller-owned exact-length buffers, disjoint strips, no intermediate frame copy; preserve legacy allocating route and exact pick |
| #47 | Direct sparse halo read path, no materialization or full-world copy |
| #43, #45 | Dense regional interiors and original solver order; no renderer-induced union or reordered physical accumulation |
| #42 | Atomic bounded batch edits, preflight and rollback |
| #40, #35, #33, #24 | Exact locality, empty-group skip, demand-filled sampling, settled-world reuse; preserve invalidation and ties |
| #36, #38 | Supported shallow-water authority and lossless display deltas; do not claim perspective support for unsupported authorities |
| #29–#32 | Water conservation, shoreline coverage, finite spillway and region checkpoint lifecycle |
| #25–#28, #34 | Distribution, hosted zero-import Blood WASM, worker and UI correctness |
| #1–#3, #6–#23 | Existing physical clock, contacts, thermal/material laws, regional storage, SDK/MCP and rendering independence remain authoritative |

## Implementation stages
1. **Native audit**: consume existing PerspectiveSample or five-word output without allocation of a second frame. Validate shape before reads, count misses separately from unowned linked microcells, finite depths, material/owner coherence, luminance histogram and optional target visibility. Audit result distinguishes pass/fail/not evaluated. Exact pick probes use same camera and tick. No world mutation. Use existing MCP roster (16 tools) via additive operation only after schema review; preserve existing 91 operations and capability masks. CLI and C ABI additions only with explicit versioned contract.
2. **Exact traversal**: profile perspective_occupancy and perspective_sample in src/voxel_perspective.blood and reusable routes in src/voxel_perspective_reusable.blood. Compare DDA baseline, conservative brick hierarchy and optional BVH4. Derived index keyed by world identity and geometry revision, invalidate on edits, movement, phase changes, restore and residency transitions. Unknown regions are not empty. Fall back to exact existing traversal on uncertain bounds or unsupported authority. Test signed directions, axis-aligned rays, near/far clipping, corner ties and microcells.
3. **Optical pipeline**: preserve exact primary visibility buffer, add optional normal and linear radiance channels separately. Map src/materials.blood, src/materials_runtime.blood and src/voxel_surface_materials.blood to optical parameters; energy-conserving diffuse/GGX, Fresnel, shadows, HDR environment, exposure and tone mapping. No optical edit changes mass, temperature, phase or solver properties. Default legacy RGB remains exact.
4. **Reference path tracer**: deterministic seeds, bounded bounces, MIS, Russian roulette, optional thin lens; same authoritative intersection interface. Start CPU Blood; verify white furnace, reciprocity, PDF normalization, finite radiance and convergence against high-sample reference. Unsupported world types fail closed.
5. **Hardware and reconstruction**: inspect pinned Blood compiler for SIMD, Metal/Vulkan interop and shader generation. Prototype only supported interfaces, with explicit backend selection and honest fallback. Keep exact owner/depth/pick at full resolution; temporal jitter, motion vectors, denoising and upscaling affect beauty only. Reject history on disocclusion, edit, restore or camera cut. Do not bundle model weights without provenance and license.
6. **Agent and asset workflow**: reuse existing atomic transactions and SDK/MCP/CLI; compact audit receipts, bounded rendering budgets, optional asset import with explicit geometry ownership and units. No unrestricted shader execution, no automatic network fetch, no duplicate scene authority.

## Acceptance gates
- Read AGENTS.md, docs/ENGINE-PLATFORM-PLAN.md and ROADMAP.md; inspect pinned Blood toolchain and actual package commands before coding.
- Run baseline and candidate full native suite (PR50 reported 529 tests), C/MCP/CLI perspective, invalid lease/stride/shape, batch, sparse halo, checkpoint and render/physics isolation. Relevant scripts: scripts/verify-perspective-host.py, scripts/verify-render-physics-isolation.py, scripts/verify-mcp.py, scripts/verify-sdk-runtime.py.
- Exact legacy RGB/owner/material/depth/distance and checkpoint bytes across matched frames, serial/parallel and allocating/reusable routes. New optical mode may differ only in explicitly designated beauty channels.
- Benchmark cold/warm, static/moving camera, wet/coast, dense/sparse, high zoom, edits and restoration; matched ABBA runs, raw samples, p50/p95/p99, peak RSS, build/ref/hardware, native vs transport vs display time. Include index build/refit and transfer costs. Compare 720p and 1080p at native resolution; 60/120 FPS are goals (16.67/8.33 ms budgets), not claims. No speedup accepted by reducing geometry, physics rate, samples or resolution without explicit separate quality comparison.
- Hosted WASM: rebuild exact Ubuntu artifact when applicable, preserve worker transport, verify real browser and zero imports where required. GPU claims require real hardware tests; no silent software fallback in GPU qualification.
- Recheck latest main and open overlapping PRs before each implementation tranche, independently review exact candidate and require all CI before merge. No release implied.

## Deliverables
First implementation tranche: native audit and exact traversal experiments, with tests and raw evidence. Later tranches only after measured benefit and correctness. This PR is documentation-only; no native compilation, runtime changes, benchmarks or GPU validation performed.
