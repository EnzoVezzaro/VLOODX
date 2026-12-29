# Engine-first acceptance contract

The product is the reusable native Blood simulation engine, not the Matter Lab website or a desktop app. Native source is authoritative; the optional web showcase forwards bounded commands and presents native pixels. A passing website or a pleasing image cannot establish physics correctness.

## Reproduce the external native conformance gate

From an exact checkout with its pinned Blood toolchain, build the native lab command target. Then use an independent, stdlib-only JSON-RPC client:

```sh
mkdir -p build
blood build vloodx.lab.main --release -o build/vloodx-lab
python3 scripts/verify-engine-acceptance.py --binary build/vloodx-lab
```

No HTTP server, browser, Studio implementation or external solver is imported. The test runs and closes two independent native processes, exercises ordinary environmental state and cube sizing, and decodes native RGB/owner frame packets independently from Studio's decoder.

Verified on Apple Silicon against the native binary of PR #14 candidate, SHA-256 `e13a9a13fa2a4c2149eba35c74d3422099402d3a8b3047db7405c26fafa7494` (source base `deb3b4d`):

- Two isolated native worlds remained independent while one client inspected, froze and melted a water cell. Water ID 941 survived both phase changes; after 20 ticks, matching mutation traces produced an identical state digest and zero water balance residual.
- Extra camera views and frame reads did not advance either simulation or change authoritative state. Repeating a view gave byte-identical colors and owners. The full and delta native packets reconstructed the same 640×360, LOD4 framebuffer, with identical camera geometry.
- The calibrated solid workshop physically resized 1,734 cuboids from 250 mm to 125 mm at unchanged tick and camera geometry; native visible coverage changed from 76,502 to 53,182 pixels, and all 1,734 body slots were visible and in range. A rejected zero edge left the world unchanged. After 20 ticks every body remained present and the native rendered frame changed.
- On the baseline, mixed-liquid resizing rejected explicitly. The independent body packet encodes visible body slots, not stable IDs; identity and exact world-coordinate checks are covered by native unit tests and require explicit external SDK access before they can become a public API acceptance claim.
- This is conformance evidence, not a performance benchmark, scientific validation, or full runtime completion.

## Required release gates

Evaluate each gate against the exact candidate commit, using unchanged quality and hardware settings. Record failed or unsupported cases; no hidden fallback or API shall silently alter the physical semantics.

| Gate | Mandatory evidence | Baseline status |
|---|---|---|
| Native build and unit tests | Pinned compiler, check, lint, full native suite; verified release artifacts for advertised OS/architecture | Build and tests exist. |
| Reusable runtime | Standalone C host consumes the generated SDK without web or Studio; creates independent worlds, puts, erases, moves, reads IDs, steps, copies native state and tears down handles | ABI 1 partial, historical baseline; current C SDK and ten local MCP tools expose native render, resize, metric body movement, material and bounded module operations. |
| State authority | Two separate native clients, deterministic mutation replay, observation cannot advance ticks; exact RGB/owner packets and delta parity | External gate above passed for bounded fixtures. Persistent save/restore and live network replication not qualified. |
| Independent physical voxel sizing | Preserve original centers and stable IDs on resize at fixed camera; contact, gravity and support consistent after change; arbitrary world dimensions, solids and fluids, valid edits across size transitions | 1,734-body workshop and 215,448 aligned dry terrain bodies passed. External metric body queries and bounded mixed-module resizing pass; full mixed landscapes and arbitrary large lateral contacts remain open. |
| Coupled natural world | Fluid/solid exchange, thermal phases, precipitation, runoff, pressure, erosion, matter and energy ledgers with explicit sources/sinks; deterministic repeated coupling | Native runoff, water mass, thermal and bounded mixed solid/water shared-step tests pass. General multiphase landscape integration and scientific convergence remain open. |
| Rendering | At play/pause, view dimensions, sampling and detail remain fixed. Measure native step and raster times separately from external 1920×1080/60 capture; report actual unique native states, repeated samples, pace and quality. | Camera/read-only invariance passed. External hardware capture passed 1920×1080/60 with 420 decoded frames; full browser and native core budget across all scenes remain unqualified. |
| Ordinary interaction | Validate hit ID, pickup, arbitrary release, ground settling, and repeat resize while preserving identity in both native client and actual browser | Native lattice and independent-body hand selection, metric release and gravity verified in Chrome. Full mixed-world integration remains open. |
| Integrated scene showcases | Each supported landscape uses the same native engine/API as other clients; native state, water ledger, renderer owner IDs, and user-visible controls verified in real UI. No separate browser solver or asset pretending to be simulation | Matter Lab forwards to native command process, but showcase success does not establish SDK or complete engine parity. |
| Game-engine breadth | A real small game host exercising reusable scene/entity lifecycle, input, timers, collisions, asset import, rendering, events, audio and persistence; multiplayer only qualified after separate authoritative replication gates | Future runtime/SDK work; no game-independent complete game framework yet. |

The final production claim is gated by integrated interoperability and measured runtime behavior rather than number of modules, unit tests, or screenshots.

### Cross-feature render/physics non-interference gate (native C)

`python3 scripts/verify-render-physics-isolation.py` creates independent headless and rendered native worlds and applies identical edits and 120 fixed physical ticks. Only the rendered world receives 48 native scalar/pooled frame requests at varying turns, zoom, resolution and detail. Every checkpoint after the physical step must match byte-for-byte. The dry ordinary stack mixes three materials, drops a cube, physically resizes, and settles to 50/150/250 mm with exact floor contacts and stable IDs; actual native material bulk density stays unchanged and mass/inertia are recomputed from the physical cube edge, and bad output buffers remain untouched. The mixed fixture freezes and thaws a real parcel while ordinary fluid/solid and thermal contact continue; all IDs, phase states and energy/mass ledgers must match the unrendered world. Actual M2 run passed, 7,953 fluid contacts and 3,846 thermal contacts, residual mass −5.68e−14 kg, residual energy 2.79e−8 J; these are bounded model tolerances, not universal material accuracy. This gate prevents raster optimization from masquerading as changed physics.
