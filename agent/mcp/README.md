# Vloodx MCP architecture

## Purpose

The official Vloodx MCP server provides a typed, discoverable interface for AI agents and MCP-compatible clients. It is part of the project architecture and must evolve with the public SDK.

## MCP surfaces

- **Tools** perform bounded, documented operations.
- **Resources** expose documentation, API references, material catalogs, project metadata, benchmark results, and diagnostics.
- **Prompts** provide reusable task workflows for world construction, debugging, profiling, and extension development.

## Architectural boundary

MCP is an adapter, not a physics engine. Every operation delegates to the same validated application services used by the SDK or CLI. The MCP server must not directly mutate private memory layouts or duplicate simulation algorithms.

## Proposed tool domains

| Domain | Intended operations |
| --- | --- |
| Projects | inspect, validate, initialize supported project metadata |
| Worlds | create, inspect, snapshot, validate |
| Pixels | inspect and perform supported edits |
| Materials | list, inspect, validate definitions |
| Physics | configure supported parameters and inspect diagnostics |
| Structures | inspect connectivity and request validated fracture operations |
| Simulation | step, run bounded headless scenarios, capture results |
| Rendering | inspect configuration and request supported render outputs |
| Assets | validate and inspect supported assets |
| Debugging | inspect events, invariants, and structured errors |
| Profiling | capture bounded profiles and summarize bottlenecks |
| Testing | list and run named test scenarios |
| Documentation | search and retrieve versioned references |

Illustrative names such as `vloodx.world.inspect` are design examples only. Do not treat them as implemented tools until their schemas and tests exist.

## Safety model

- Read-only inspection is the default.
- Mutations require explicit scope and authorization.
- Destructive operations must describe their impact before execution.
- Apply limits to world dimensions, element counts, step counts, wall time, and profile size.
- Validate all arguments at the boundary.
- Never expose arbitrary native code execution, unrestricted shell commands, or raw memory editing.
- Return structured errors with stable categories and actionable messages.
- Log operation identity and outcome without recording secrets or unnecessary user data.

## Schema requirements

Every tool schema must define required and optional fields, bounds, defaults, side effects, authorization requirements, determinism guarantees, and error categories. Outputs must be machine-readable and include enough context for an agent to verify the result.

## Compatibility and testing

Pin supported MCP protocol behavior and test:
- schema validity;
- invalid and oversized requests;
- authorization and denied mutations;
- cancellation and timeouts;
- deterministic scenario results;
- compatibility with the SDK service layer;
- version negotiation and deprecation.

## Lifecycle

A tool is not ready merely because it is listed in a manifest. It is ready when the underlying engine operation exists, authorization and limits are enforced, integration tests pass, and documentation/skills are updated.

## Working native server

The first native server uses Blood's pinned MCP/stdIO package:
`blood build vloodx.mcp_server.main -o build/vloodx-mcp`.
It implements a bounded, read-only isolated 2D scenario and a separate session-owned 3D scratch world. The 2D path shares
`vloodx.run_demo` with the CLI; no agent commands execute arbitrary code or
read/write paths.

| Actual tool | Parameters | Result |
| --- | --- | --- |
| `vloodx_simulate` | integer width, height (12..128), steps (0..600) | Structured snapshot, raster and counts |
| `vloodx_world` | `op`: create, put, erase, step, inspect, snapshot, configure_grid, scenario, move, resize_blocks, cube_inspect, cube_move, temperature, water_ripple, water_resistance, water_focus, weather_start, weather_stop, frame, frame_full; dimensions 1..64, steps 1..5 | Real native 3D state; one isolated scratch world per process |
| Resource `vloodx://engine/contracts` | none | Verified world semantics |
| Prompt `verify-world` | none | Determinism/conservation verification workflow |

Example MCP client configuration (replace the absolute path):

```json
{"mcpServers":{"vloodx":{"command":"/absolute/path/VLOODX/build/vloodx-mcp","args":[]}}}
```

For Codex, from the checkout: `codex mcp add vloodx -- "$(pwd)/build/vloodx-mcp"`.
For Claude Code, use the same native executable in its MCP configuration.
The transport handshake and tools are tested over real stdio using
`python3 scripts/verify-mcp.py`. No live client installation is automatic.
Project-file mutation, arbitrary active-world persistence, custom materials and profiling tools remain future work. A bounded deterministic grid journal supports caller-managed saves. The server bounds each scenario but does not implement interruptible
mid-step cancellation or concurrent session scheduling yet.

In the ephemeral lab, reset accepts divisions (1–10000, default 100) per
base edge. This preserves the landscape extent. micro_open takes coarse
coordinates and links fine storage, returning the first tile up to 100×100 at the
top layer. micro_slice takes local x,y,z and returns the bounded tile
containing x,y (both default to zero). Use micro_set
in an empty coarse block followed by micro_activate with the same local x,y,z
(0..divisions−1). Step the world and read micro_slice. Activation is bounded to 10,000
tracked grains including sleepers. Coarse reset destroys the refinement.

Scenario 16 is a planar rigid workshop. Read bodies (meters, kilograms,
radians), planes (unit normals and offsets) and rigid_ticks (240 Hz) from
snapshots. Step runs eight rigid ticks per world tick. Voxel edits are disabled.

Scenario 17 starts hydraulic transport at resistance 128. Operation
resistance accepts viscosity 64..1024. Snapshots report water_resistance
and cumulative horizontal water_transfers. Effect kind 6 enables bank
erosion. Reset clears the coefficient and counters to the scenario defaults.

Reset accepts edge_dmm (1..10000 in tenths of a millimetre) or legacy
cell_mm (50..1000) and gravity_mm (1000..25000 mm/s²,
default 9810) for voxel scenes. Omit both for scene defaults. A custom gravity
requires a metric edge. Scenario 16 has fixed SI geometry. Invalid profiles
leave the current world intact. The drop operation sweeps the selected
column to its first native contact, even when the selected material moves.

In vloodx_lab use hydro or cfd with wet x,y, shower with x,y, and freeze,
melt, evaporate or condense with x,y,z. Inspect environment, phase_marks
(index and mode pairs, 3 ice, 4 vapor, 5 moist soil), flow_samples and
rain_hits (column, height, deposited nL). Rain budget equals air plus
retained plus soil plus removed soil plus cumulative runoff times cell volume.
Runoff is a transfer counter, never add it again to world occupancy.

Use move with the inspected id, source x,y,z and destination tx,ty,tz.
The operation rejects stale identities and obstructed paths. Snapshot drops
lists falling markers and impacts counts contacts. Effect kinds 7 through 10
select hurricane, earthquake, tsunami and firestorm. The water budget fields
ending in _nl are integer nanolitres. One parcel holds edge_dmm cubed nL.

For voxel snapshots, scanned counts motion visits only. It can be zero
while water_runs changes. Inspect the same column before and after stepping
to follow a released dense block as it exchanges places with water. A
water surface can still be visible when a solid is submerged.

The lab release command accepts the inspected x,y,z,id, signed dx and dy
in thousandths of the projected half-width of a voxel (±1000000), turn
0..3 and depth offset reach −192..192. Blood resolves the screen-plane
offset, validates clearance and returns x,y,z,id. Read snapshot or inspect
before stepping to verify zero velocity. Cancel locally before sending
release. The move operation remains available for explicit placement.

effect kind 5 supplies a 40-tick scene rain field. shower retains the
eight-column local model. breeze supplies a 120-tick surface wind field.
wind contains column and elevation pairs. Each field samples at most
64 stratified columns per tick. stop_effect clears pending weather.

frame is a read-only snapshot of the native voxel camera. The planar
rigid workshop uses its own legacy presentation. fw and fh are pixel
dimensions (96–1920 and 96–1280, product ≤ 1200000), zoom is per mille
(1–16000), pan_x and pan_y are signed framebuffer offsets (±100000),
turn is 0–3. shadows and grid are booleans. The response includes tick,
projection, face counts, visible pixel count, native draw and pack times.
pixels uses nine printable ASCII digits per horizontal run in row-major
order, permitting runs across rows. Subtract 48 from each six-bit digit.
First digit is run length minus one, next four encode RGB24 least significant
digit first, final four encode a face tag in the same order. Zero is the
background. For voxel index i the tag is 4 × (i+1) plus 0 for top, 1 for
the positive camera U face or 2 for the positive camera V face.

frame detail accepts 0 (auto), 1 (default), 2, 4, 8 or 16. Auto selects 2× from
1.6 and 4× from 3.6 projected half-width pixels. detail in the response
is the chosen multiplier. Requested 8× or 16× is capped at 4× below
four projected half-width pixels and 8× below eight. fine_faces counts submitted solid detail faces
before depth rejection and is included in faces. edited_blocks counts
candidate blocks meshed from linked exceptions through 16× (256 max).
fine_axis is the linked ratio or zero. fine_chunks, fine_overrides and
fine_grains count edited parents, material exceptions and active grains.
Larger ratios retain the separate microscope. reused indicates a retained native
solid color/depth layer. The liquid surface is still drawn at every tick.

Omit base or send zero for a self-contained frame. To request incremental
transport, echo the previous frame serial as base. If delta is true,
initialize the output from that exact previous frame and decode the same
runs. ASCII 47 followed by four six-bit digits encodes a count of unchanged
pixels to skip. Every other record overwrites both RGB and face owner.
An unexpected base or a size change produces a full frame. Clients must
reject malformed runs, missing bases and incomplete buffers.

Use op `resolution` with integer `divisions` in 1–10000 for a live
transaction. Success returns MicroStats and closes the previous slice.
Reopen a parent with micro_open before editing. Uniform chunks can
change to any allowed ratio. With exceptions use integer refinements
or homogeneous integer reductions. The transaction rejects tracked grains,
incompatible material edits and allocation overruns before replacing state.
World dimensions, parent IDs and tick remain unchanged. A reset is separate.

### Live world resolution and native LOD

`vloodx_lab` accepts `{"op":"resolution","divisions":8}` without resetting the active world. Aligned edits and quotas are validated; an unsupported resize is rejected rather than discarded. A fine logical resolution is not a guarantee that every cell is physically resolved at full scene scale. Native `frame` detail supports adaptive 0, 1, 2, 4, 8, and 16; the actual selected LOD is returned as `detail`. A fit view may reduce the requested LOD when projected cells are too small.

Packaged installation: `vloodx-agent config` emits a client-ready configuration; `vloodx-agent setup codex` or `vloodx-agent setup claude` explicitly registers the server and installs the integration skill. No background server is required. See [integration instructions](../../docs/INTEGRATE.md).

### Product MCP engine access (no Matter Lab)

`vloodx_world` delegates `configure_grid` (edge_dmm 1–10000, gravity_mm 1000–25000) to an empty unstepped world, `weather_start` (mode 1 rain, 2 wind, 3 rainstorm) and `weather_stop` to the current native environment, and `frame` to the native CPU raster without stepping. Frame dimensions are `fw` 96–320, `fh` 96–240, turn 0–3, detail 1/2/4; it returns a self-contained native frame using the run format described above. For explicit high-resolution sampling, `frame_full` accepts 96–1920 × 96–1080 with the same self-contained packet and no tick advancement. Both dispatch to the official native Blood task-host renderer; eligible independent-body scenes use parallel strips and report actual `raster_workers`, while smaller or unsupported native scenes fall back to the exact scalar renderer. The host C ABI offers both a same-thread scalar buffer entrypoint and the opt-in pooled native framebuffer with actual worker metadata, without MCP transport. High-resolution MCP readback/JSON is for inspection, not a 120 FPS streaming guarantee. The SDK/MCP parity gate compares byte-exact RGB and owner values on identical ordinary worlds.

### Native fixture, independent body and journal tools

`vloodx_world scenario` accepts ordinary fixtures 0,1,2,3,4,5,8,9,10,11,12,13,14,15,16,17,18. Their native dimensions may exceed the custom 64³ create limit; large fixtures use compact material snapshots (no redundant surface mesh). `move` requires source/destination cell coordinates plus stable ID. `resize_blocks` changes physical cube edges (edge_dmm 10..10000, tenths of mm); only supported dry solids, large bodies no wider than original pitch. `cube_inspect` uses index and returns actual solver density, mass, inertia, metric pose and velocities; `cube_move` requires index and stable ID with x_mm/y_mm/z_mm target center. The exact native collision-free metric move is independent of camera; >4096 body worlds permit vertical moves only. Grid edits/inspection reject independent or rigid body mode. Ordinary water options: `water_ripple` at x/y; `water_resistance` value 64..1024; `water_focus` at x/y and detailed boolean; temperature mode 1..4 (freeze, thaw, vaporize, condense) at compatible soil/water cell.

`vloodx_journal` owns a separate bounded deterministic grid session, not the currently active scenario. Create metric grid; record put/erase/move/step/temperature/weather_start/weather_stop (use value for material, step batch 1..5, or mode); inspect/snapshot; save returns SHA-protected caller-owned text; restore accepts that text without filesystem access; publish explicitly reconstructs a copy as the active `vloodx_world`. The native journal enforces 65,536 cells, 4,096 commands, 20 million cell-ticks and 2 MiB save envelope. No arbitrary scenario, independent-body or coupled-module checkpoint is implied.

### Native fine cells and planar rigid bodies

`vloodx_microcells` target defaults to scratch. Operations create (coarse dims 1..16, product ≤1024, 65,536 overrides, 1..1000 divisions), configure metric grid, regrid, set_block (coarse address), set_cell/inspect/activate (fine address), step (1..120), stats, slice/vertical_slice (sw/sh ≤100). Target world requires explicit link/regrid (1..1000 divisions) and active grid mode; only fine set_cell, inspect, activate, slices and stats thereafter. Direct step, set_block and configure are denied on linked storage; use vloodx_world step to remain in the same authority.

`vloodx_rigid` owns a distinct native planar solver. create empty scene or workshop; add an ordinary disk (position ±100 m, radius 0.01..5 m, mass 0.001..100 kg, friction 0..2, bounce 0..1), or unit plane (≤16 planes, offset ±100 m); step 1..60 at native 240 Hz with gravity 0..25 m/s²; snapshot includes positions, velocity, angle and spin. No cross-solver coupling implied.

### Coupled native continuous world

`vloodx_mixed` owns another native reusable world independent of the voxel lattice. create (bx/by/bz in meters, ≤5, each ≥3× spacing; spacing 0.02..0.4 m), add_solid (id, material other than water, x/y/z meters, vx/vy/vz m/s, edge 0.02..0.4 m, density kg/m³), add_water (id and physical position/velocity), resize_all (shared physical edge/nominal parcel size in meters), step (1..60 native 120 Hz ticks), snapshot (actual IDs, centers/velocities, contact counts and mass ledger). Native quotas 128 solids and 2,048 water parcels; no byte-copy visual effect, no full landscape scale or cross-world coupling.

### Direct authoritative grid checkpoint

`vloodx_world checkpoint_supported` reports the native scope hint. `checkpoint` returns actual tick and caller-owned SHA-protected text, `restore_checkpoint` accepts text and replaces the active world only after native validation. Supported ordinary dense grid only, ≤65,536 cells and ≤16 MiB envelope, no arbitrary continuous/linked fine/assembly checkpoint. No filesystem or screen-state dependency. Rendering at any supported dimension is read-only with respect to physical checkpoint state; actual fixed-step continuation parity is verified across two independent MCP processes.

### Additional native scratch models and discovery

`vloodx_hydro`: create up to 32² shallow-water columns (dx_m, dy_m 0.05..10; gravity 1..25); set_column depth 0..2m, velocities ±2m/s and bed ±2m; inspect; step 1..5 requested dt_s 0.0001..0.1 (native CFL chooses actual increment); snapshot depth/bed/flow/time/volume. Separate reference model.

`vloodx_thermal`: create 2..32 × 2..32 ordinary thermal cells; put_water/put_dirt (1..1000 g, native enthalpy in mJ); heat adds/removes bounded ±5,000,000 mJ; inspect; step 1..30; snapshot phase fractions/mass/energy ledger. Separate reference model, no reactive pressure or combustion.

`vloodx_materials`: list or get built-in IDs 1..24, read native name/family/phase, density, specific heat, conductivity and viscosity. Parameters are game reference values, not certified material database.

`vloodx_capabilities` returns currently registered product tool scopes, physical authority, source-only modules and incomplete functions. Physical simulation does not depend on rendering resolution. No arbitrary native symbol execution and no claims of complete cross-module coupling.

### Separate native sparse regions and clock

`vloodx_chunks` create with logical dimensions up to 1,048,576 per axis and bounded native product, resident quota 1..256. Native put, inspect, stable-ID move/erase, wake/sleep, dirty_version, list_chunks (active/resident), halo/halo_sample (logical cx/cy/cz plus local offsets -1..16), step 1..5 for native granular motion. Configure_clock 1..240 Hz and 1..8 max catch-up ticks; advance elapsed_ns ≤1s returns actual native stepped count and dropped time. Manual step advances world independently of scheduler accumulator. Checkpoint/restore_checkpoint uses caller-owned SHA JSON and restores a separate native sparse world; host accumulator resets to 60Hz/8 after restore. The sparse granular backend is not the active dense world or coupled wet landscape solver.

The native sparse streaming API also supports `evict_chunk` (cx,cy,cz) returning caller-owned SHA page text, `restore_chunk` (text), `is_paged` (world x,y,z), `stream_stats`, and paged coordinates in list_chunks. Store the page bytes and checkpoint manifest together. Unloaded matter is unavailable and frozen at a temporarily closed boundary, not erased or simulated detached. Restore validates the exact reservation and opens the seam; mismatched/stale pages leave state untouched. Halo `available=false` distinguishes a paged sample from valid empty space. The direct native stdio test restores manifest and page in a new process and verifies stable IDs and logical matter conservation.

`vloodx_world` and `vloodx_mixed` support exact model-clock scheduling independently of raster dimensions. clock_inspect returns the native model Hz, physical tick and clock plan (committed/backlog/fraction); clock_configure explicitly resets host scheduling epoch and sets max_steps (voxel ≤8, mixed ≤16); advance_time elapsed_ns ≤1 second advances the real native world, preserves backlog, and supports draining with zero elapsed. A rate-changing edit may require a new explicit clock configuration; direct steps are independently counted in world_tick. Checkpoint or world replacements initialize a fresh host clock, rendering never advances either tick.

### Ordinary oriented cuboid reference

`vloodx_cuboid` create/reset an independent scratch reference; add up to 8 ordinary bounded bodies (positions in meters, half extents in meters, density kg/m³, angular velocity rad/s, axis-angle rotation). inspect/snapshot returns actual position, velocity, quaternion, mass, anisotropic inertia, angular momentum, angular velocity and kinetic energy. overlap checks two distinct native oriented boxes. free_step/floor_step execute 1..30 real native body steps at caller dt_s 0.0001..1/60s under ordinary gravity, either free or stationary floor contact. No general multi-body collision or joint solver is implied; not yet the voxel or mixed-world orientation authority. Actual stdio test verifies rotation, gravity, native floor penetration and OBB overlap.

`vloodx_mixed heat` takes stable id and ordinary bounded delta_j (joules), uses native cell-specific temperature validation and actual phase migration on native step. The same native solid/water/ice authority records energy, mass, freeze/thaw counts and identity. The external C mixed SDK exposes equivalent bounded calls; independent C/MCP phase-cycle snapshots are exact. No general atmosphere, vapor or combustion model implied.

Sparse thermal operations: heat (x,y,z + signed delta_mj), moisture (amount_mg), temperature (cell metadata plus temperature_mc), thermal_stats, thermal_step/coupled_step (1..5 steps, dt_ms 1..1000). Uses existing material catalogue representative-gram sensible heat and retained ambient moisture; no phase chemistry or fluid transport. Heat and moisture are included in native page/checkpoint state, maintain ledger through ID motion and paging, and do not conduct across unavailable seams. Actual MCP/C thermal state checkpoint parity is verified.

### Native active World migration and metric selection

`vloodx_world migrate_mixed` (edge_dmm 200..4000 in eligible bounded ordinary grids) transactionally migrates the **existing** World into one real mixed authority, releases grid material arrays, and preserves physical centers/IDs. Native step then uses 120 Hz; clock_configure for the new rate. resize_blocks acts on real solid/liquid geometry; mixed_heat uses stable ID and ordinary delta_j; mixed_snapshot exposes native physical/thermal state. Legacy grid editing/inspection and direct dense checkpoint reject the migrated representation. Renderer coverage is backend-specific. C SDK and MCP independent same-handle migration states exactly match.

`geometry_query`: metric origin_x_m/origin_y_m/origin_z_m, direction_x/y/z, limit_m. It returns actual nearest native ID/material, distance/position/normal, or null for miss. Grid, independent axis-aligned physical cubes, or mixed solid AABBs and liquid contact spheres; unsupported rigid returns explicit error, no browser geometry copy and no tick advances. Read-only ordinary geometry selection.

### Native elastic assembly reference

`vloodx_xpbd` create separate bounded scratch assembly; add_node (stable id, position m, velocity m/s, mass_kg, pinned), add_distance (stable constraint id, a/b node IDs, rest length in m, compliance m/N), add_bend (a/b/c node IDs, rest angle in rad, compliance rad/N·m), node/constraint by stable ID, digest, step (1..5 fixed native steps, dt_s 0.0001..1/60, iterations 1..64 and ordinary gravity). Product quota 256 nodes/1024 constraints, native component supports larger standalone fixtures. Actual native residual and energy report; local test verifies pinned distance/bend fixture reaches requested geometry and duplicate ID rejection leaves digest unchanged. Separate native reference only, no voxel fracture or automatic assembly-world coupling.

Ordinary native scenario 19 is a bounded same-world mixed tank (16 solid cubes and 200 water parcels). Its frame packet returns `mixed_mode` and sorted decimal-string `mixed_owner_ids`; an owner group is the packed tag divided by four, with zero reserved for background and groups indexed from one. The native frame is read-only and legacy grid edits are rejected.

`vloodx_oriented` exposes a separate native 32-body oriented world at 120 Hz. Use `create`, `add`, `pin`, `inspect`, `step`, `snapshot`, `checkpoint`, `restore`. Checkpoints are bounded caller-owned JSON with native checksum and exact physical continuation. Real body-space inertia, quaternions and clipped OBB contact manifold drive the native state; it is not coupled to voxel or mixed liquid worlds. See [native oriented world](../../docs/NATIVE-ORIENTED-WORLD.md).

`vloodx_world world_contract` is a read-only actual per-world capability query. It reports authority kind, supported operation mask, model Hz, tick, current matter count, active grid records and mixed capacity. Choose supported operations after migration; unsupported stale grid edits or material transitions are rejected. See [Integration](../../docs/INTEGRATE.md#current-world-capability-contract-abi-1-bit-17).

## Current ordinary native World capability

Before choosing an operation, query `vloodx_world.world_contract`. The owning state may be a grid, dry independent cubes, mixed continuous matter, or a bounded native oriented solver. Use actual `vloodx_materials.get/list` per-solver admission rather than assuming every catalogue item is editable. The mixed model supports water phase IDs, ordinary heterogeneous solid edits, retained soil saturation/drainage and token-checked closed-domain transitions. Native oriented frames and checkpoints use real geometry. See [SDK integration](../../docs/INTEGRATE.md) for operations, exact units, native mode limits and rejection semantics. None of these bounded models demonstrates general streamed OBB/fluid/deformable coupling or calibrated scientific CFD.

### Managed native spatial residency
`vloodx_stream` is an actual bounded native tool, distinct from the existing sparse cellular `vloodx_chunks` authority. It consumes the current eligible owning mixed World into one typed native stream, exposes region and owner metadata, retains the exact native clock, and supports caller-owned page preparation/readback/retirement/restoration. Current occupied paging is restricted to one isolated resting stone page; unknown/unavailable frontier space is never silently treated as air. While the stream owns authority, direct owning-world edits, journal publish, linked micro edits and sparse consume reject. See [the C/MCP host contract](../../docs/NATIVE-MIXED-STREAM-HOST.md) for actual operation names and limits. This is experimental, not full active-fluid streaming or filesystem durability.

The distinct `vloodx_regionized` tool consumes an eligible ordinary cold
lattice into up to 64 actual native mixed tile owners with stable global IDs,
one exact clock, guarded adjacent merges and caller-owned checkpoint restart.
It is not arbitrary active coupled-fluid streaming. See the [regional host
contract](../../docs/NATIVE-REGIONIZED-HOST.md).

## Native isolated hydrostatic fixture diagnostics

The existing `vloodx_world` tool supports `shallow_create_hydrostatic_pool` with explicit `hydrostatic_case_id` 0–3 and `shallow_hydrostatic_body` for the actual native vertical prism view. This is four isolated authored cases only, not general connected-water buoyancy or writable body state. Existing native step, shallow frame/pick and validated checkpoint operate on the same World. Discover capabilities and kind7, bit24. Irrelevant or null hydrostatic, shallow-create, batch and camera/pixel keys reject before stateful dispatch. The complete native server roster now has 17 tools; `vloodx_world` declares 93 possible operations, guarded by the active world contract. See [bounded host contract](../../docs/NATIVE-SHALLOW-HYDROSTATIC-HOST.md).

## Native ordinary 3D perspective diagnostics

Discover global ABI bit39 and the actual owning World operation bit25 before invoking `vloodx_world perspective_frame` or `perspective_pick`. Supply the nested metric `perspective` camera object (origin/forward/up, resolution, vertical FOV, near/far, optional shadows/material sampling), with `pixel:{x,y}` for picking. Tool discovery describes possible operations, not the current authority or authorization of fields on other operations. Runtime rejects camera/pixel keys on non-perspective operations (even explicit JSON null) before transfer/residency; frame forbids pixel, and pick requires it. Native diagnostic frames are bounded to 128×96; depth bits and full stable IDs are decimal strings. No model tick or geometry edits occur; supported ordinary grid only, not mixed/shallow/rigid/oriented bodies. Use the native C ABI for larger caller-owned frame buffers, not repeated diagnostic JSON transport. See [exact native camera contract](../../docs/INTEGRATE.md#native-perspective-view-ordinary-3d-grid).

### Seeded open-world MCP (development source)

The local `vloodx_seeded` tool operates one separate native seeded sparse world. It uses the same Blood session, IDs, region transaction, player controller and exact actual pick as the C SDK. Up to 16 resident 16³ chunks are admitted; logical dimensions are independent of resident capacity. Each physical cell is 0.5 m. MCP creation and checkpoint import both require an exact JSON-safe integer seed (0–9,007,199,254,740,991); the native C SDK accepts the full unsigned 64-bit seed. In `status.stats` and the flat statistics returned by ordinary mutations, `tick`, `dirty_version`, `scanned` and `last_moves` are decimal strings so JSON clients cannot round them. The currently admitted dynamics are ordinary granular stepping and the caller-owned walking controller; general fluid/rigid fracture coupling is not implied.

- `status`, `create` (explicit versioned `recipe`, inclusive chunk `bounds`, optional `max_chunks`), `availability`, `inspect`, `put` (available empty cell), `erase` (exact decimal-string ID), `step` (one native granular step).
- `frame` with an explicit `perspective` (up to 96×64 diagnostic samples, decimal owner/depth/distance bits including unresolved kind), `pick` with explicit `perspective` and `pixel`, `player_probe`, `player_step`, `player_put` with caller-owned player pose. Unavailable space is not air. The player state is caller-owned, so the caller persists it separately. No native tool reads or writes files.
- `checkpoint_prepare` or `region_prepare` (explicit target bounds) exports a manifest containing `transfer_id`, `bytes`, `sha256`, `chunk_bytes` and `offset`. Fetch aligned `export_chunk` offsets of 262,144 bytes, concatenate exactly, verify SHA-256, retain the bytes, then `transfer_abort` to release the export. The transfer excludes other world operations except status. Checkpoints are native JSON, bounded to 48 MiB; region request/plan transport is bounded to 16 MiB.
- For travel, save every outgoing page from the exported region plan before acknowledging it. Build a native region request (schema version 1, plan bounds, world version, tick, token, incoming packet strings in plan order). The exported plan/checkpoint is native JSON text; preserve its exact integer tokens and original packet bytes (use a lossless integer parser if needed). Send the request with `region_import_begin` (byte length and SHA-256), then sequential `import_append` at each exact offset. Commit with `region_import_commit`, transfer ID and `plan_sha256` from the original exported plan. This checks current plan readback and native token/packet admission before changing authority. The caller maintains storage and durability; the MCP does not claim disk-atomic publication.
- To restart: export/verify/save the checkpoint; `close` requires SHA-256 of the exact current checkpoint and refuses a mismatch. A fresh process admits `checkpoint_import_begin`, aligned `import_append`, then `checkpoint_import_commit`. It refuses overwriting a live world, invalid checksums, malformed native packets, unsafe MCP seeds and resident quotas above 16 (before allocation of dense chunk arrays). Abort an incomplete transfer with its ID.

The release roster may be older; discover `vloodx_seeded` via `tools/list` and `vloodx_capabilities`. The tool is not part of the published v0.8.1 binary until a later release ships it.

### Bounded native stone connectivity and lattice relaxation

The new `rock_probe` operation recognizes one actual face-connected stone component (material 1), not a general authored bond graph. Supply `x,y,z`, an exact decimal-string stone `id`, and optionally `max_cells` (1–4096). It returns actual cell coordinates/IDs, world version, tick, and separate floor, blocked-below and unresolved-frontier flags. A component that reaches unknown space or exceeds the requested bound is never assumed detached.

`rock_relax` is an explicit experimental discrete terrain operation. Supply the same seed cell, ID and bound plus the exact decimal-string `world_version` and `tick` returned by the probe. It stages one ordinary native granular tick, then moves every admitted stone cell together by exactly 0.5 m down, preserving material, stable ID, thermal/moisture ledgers and matter count. If a moving grain obstructs the destination, a contact blocks it, or any version/identity is stale, the entire transaction is rejected and the checkpoint remains unchanged. No automatic rock settling, continuous acceleration, rotation, material stress, crack propagation or rock-to-sand fragmentation is claimed by this coarse lattice path.

C SDK: `vloodx_seeded_rock_probe_v1` returns native JSON; `vloodx_seeded_rock_relax_v1` writes four u64 words (tick, world version, moved rock count, seed ID). Short output does not mutate. The same native transaction is exposed through MCP.


### Batched resident stone gravity

`rock_batch_step` accepts `world_version` from `status.stats.dirty_version` and `tick` from `status.stats.tick` as exact decimal strings, plus explicit integer `max_cells` (1–4,096 per component) and `max_moves` (1–65,536 total). It advances one native ordinary granular tick, then classifies actual connected stone components and translates each admitted detached mass down one 0.5 m cell together. A newly occupied destination, floor, unknown frontier or oversized component stays put. Exceeding the total movement budget or using stale state refuses the whole staged tick; no partial move or clock advance. The receipt reports exact decimal-string `tick` and `world_version` and bounded integer component/visit/movement counts. The anchored, unresolved and oversized counts can overlap. This is a discrete coarse terrain operation, not continuous stress/rotation or general fracture. Ordinary `step` remains granular-only.
