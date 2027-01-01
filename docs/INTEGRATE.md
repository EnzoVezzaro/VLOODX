# Install and integrate Vloodx

Vloodx is an **agent-first native physical-pixel and voxel engine**. Embed the SDK in a game, editor or simulator, or let a coding agent operate the bounded native world using the MCP server. The CLI is the headless scripting and verification surface. Use [`vloodx world`](HEADLESS-WORLD-CLI.md) for an ordinary native 3D batch with explicit ticks, material observations and portable checkpoints. Matter Lab is optional QA tooling; it is neither the product runtime nor a dependency of your application.

> Experimental pre-alpha, native Blood 0.0.26. The exported C ABI is version 1 and experimental. It is not a stable SDK guarantee or a complete Teardown-like engine.

## 1. Install the distribution

Download the matching **versioned** archive and SHA-256 checksums from [Releases](https://github.com/EnzoVezzaro/vloodx/releases). macOS ARM64 and Linux x64 distributions contain:

- `bin/vloodx`: native CLI, machine-readable results.
- `bin/vloodx-mcp`: native stdio MCP server.
- `bin/vloodx-agent`: MCP configuration, opt-in setup and optional lab runner.
- `lib/libvloodx.dylib` (macOS) or `lib/libvloodx.so` (Linux) and `include/vloodx-sdk.h`: experimental native C ABI.
- `agent/skills/`: agent workflows and executable example; `examples/sdk/native_consumer.c`.
- Optional test tools: `build/vloodx-lab`, `studio/`. No need to run these to consume the SDK.

v0.8.2 ships Linux x64 binaries only. For Apple Silicon use v0.8.0 (without perspective audit) or build from source. For a user-local install, inspect the versioned v0.8.2 installer first, then run it when released. The installer selects the newest published release by default; set `VLOODX_VERSION=vX.Y.Z` to pin one. Discover the actual installed binary:

```sh
curl -fLO https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.2/install.sh
VLOODX_VERSION=v0.8.2 bash install.sh
export PATH="$HOME/.local/bin:$PATH"
vloodx doctor
```

The installer downloads only the named platform archive, compares its SHA-256 against the release manifest, validates safe regular-file/directory extraction, stages the native CLI and verifies its reported version before publishing into `~/.local/share/vloodx/vX.Y.Z`, then adds the three executable links to `~/.local/bin`. It refuses to replace unrelated files. Later, `vloodx-agent update` installs a newer published release the same way, and `vloodx-agent lab` does so automatically before starting Matter Lab (skip with `--no-update` or `VLOODX_NO_UPDATE=1`). Set `VLOODX_PREFIX` to choose another user-owned location. It does not modify shell startup files, register MCP, install dependencies or start a server. macOS binaries are unsigned developer builds. The binary archive does not require the Blood compiler to run; Python 3 is required by the verified installer and optional configuration/lab helper; Codex automatic registration requires Python 3.11+ for its TOML configuration guard.

## 2. Make an agent ready

```sh
vloodx-agent doctor
vloodx-agent config      # standard MCP client configuration (JSON)
vloodx-agent setup codex # opt-in: register stdio MCP and install integration skill
# Or:
vloodx-agent setup claude
```

For other MCP-capable clients, use the emitted command path and the bundled `agent/skills/vloodx-integrate/SKILL.md`. The setup helper only modifies the selected agent's configuration when explicitly invoked; it refuses an existing registration and preserves an existing skill. The helper records only a fingerprint of the registration it created. `vloodx-agent teardown codex|claude` removes only that unchanged local user-scope registration; edited, unrelated, missing or previous-version registrations are refused. Skills and installed runtime remain intact. Use the originating version’s helper to remove its registration before registering another version. Do not delete whole client configuration files.
Current development source declares seventeen native MCP tools and 93 possible operations in `vloodx_world`; actual availability is per-world and input-specific. The versioned public release may expose fewer: use `tools/list` and `vloodx_capabilities` to discover the actual installed engine.
- `vloodx_simulate`: isolated deterministic 2D CPU scenario (12–128 per side, 0–600 steps).
- `vloodx_world`: one isolated 3D scratch world per process. Create (1–64 per axis), put/erase one valid voxel, inspect, snapshot, step 1–5 ticks, configure an empty metric grid, start or stop ordinary weather, or request a bounded native framebuffer (`frame` up to 320×240, opt-in `frame_full` up to 1920×1080); also load ordinary scenario fixtures, move grid cells by stable ID, resize supported independent dry bodies or eligible bounded ordinary wet/mixed matter, inspect/move actual supported metric centers, and configure ordinary water/temperature. It calls the same native voxel core. Direct checkpoint/restore is available for supported dense, dry, mixed and owning oriented world state without prior history. No project file writes or arbitrary shell execution.
- `vloodx_journal`: separate deterministic native GRID session with ordinary edits and steps, caller-owned save/restore JSON, and explicit publish of a reconstructed copy into the active world. It does not capture arbitrary existing scenarios/cube states.
- `vloodx_microcells`: ordinary sparse fine-cell storage, reads, slices, grain activation and gravity. Choose separate scratch or explicitly linked active world; linked grains advance only through the active world step.
- `vloodx_rigid`: separate native planar ordinary disks, unit planes, fixed-step gravity, pose/spin snapshots; not coupled to the voxel world.
- `vloodx_mixed`: independent native bounded continuous solid/water world, shared 120 Hz scheduler with fluid/solid contact, stable identities, real physical resize and explicit mass ledger. Native domains up to 80 m each, with bounded 1,536 solids and 4,096 liquid parcels; not unrestricted dense landscape physics; the latest matched target-M2 5,120-element sustained 600-tick comparison measured median p95 18.511 ms, missing the 120 Hz physical budget. General mixed-world connected-water hydrostatic coupling remains unqualified; the separate four-fixture kind7 owner has its own bounded contract. No standalone renderer.
- `vloodx_hydro`: separate bounded shallow-water columns, physical spacing/depth/velocity/bed and native CFL-controlled time.
- `vloodx_thermal`: separate ordinary water/dirt conductive thermal reference and actual phase/energy ledger.
- `vloodx_materials`: read-only native built-in catalogue, ordinary names and physical metadata.
- `vloodx_oriented`: separate 32-body oriented native World with true box manifold contacts, physical inertia, pin/release, fixed 120 Hz ticks, center/local-anchor links, angular cone constraints, explicit connector limits and stable native snapshots. See [Native oriented world](NATIVE-ORIENTED-WORLD.md).
- `vloodx_capabilities`: read-only actual supported tool scopes and remaining source-only/unimplemented gaps. It does not enable arbitrary native symbol calls.
- `vloodx_chunks`: separate native sparse 16³ cell region authority, stable IDs, exact halo reads, wake/sleep, ordinary granular stepping, fixed host-clock planning and caller-owned sparse checkpoint.
- `vloodx_cuboid`: separate bounded native oriented body reference; inspect real anisotropic inertia and quaternion/velocity, free rotation, stationary floor contact, true OBB overlap. Not a full angular voxel world or all-body contact solver.
- `vloodx_stream`: consuming managed mixed spatial residency; bounded empty regions, eight isolated sleeping-stone pages or one strictly inactive cold floor-liquid page, exact native clock and caller-owned durable packet readback. No active-fluid paging or filesystem ownership.
- `vloodx_regionized`: consumes an eligible cold ordinary lattice into up to 64 native mixed tile owners, stable global IDs, exact 120 Hz clock, actual intra-tile liquid support, guarded ordinal-preserving pre-contact ownership merge with actual v3 compression history with exact final rows (v2 zero-compression only, v1 strict independent merge), and caller-owned checkpoint restart. No unrestricted active coupled fluid/thermal halos. See [regional host contract](NATIVE-REGIONIZED-HOST.md).
- `vloodx_xpbd`: separate native bounded elastic assembly with pinned nodes, true distance and angular bending constraints, actual residual/energy report and stable IDs. Not integrated with the voxel/mixed world yet.

Example agent prompt: “Read the Vloodx integration skill. Discover tools with tools/list. Create an 8 × 8 × 8 scratch world, build a small stone floor, add a sand voxel, step five ticks and inspect its stable identity. Report actual state and limitations.”

See [MCP guide](../agent/mcp/README.md) and [agent skills](../agent/skills/README.md).

## 3. Embed the actual engine

Link the generated header and dynamic library, not Matter Lab. For a C or C++ host:

```c
#include "vloodx-sdk.h"
if (blood_thread_enter() == 0) {
    uint64_t world = vloodx_world_create(8, 8, 8);
    if (world != 0) {
        if (vloodx_world_put(world, 3, 3, 5, 2) == 1) {
            (void)vloodx_world_step(world, 5);
        }
        (void)vloodx_world_destroy(world);
    }
    blood_thread_leave();
}
```

In a real host, register the calling thread with `blood_thread_enter()` (0 = success), check each return value, and end it with `blood_thread_leave()` after releasing owned handles. The [tested consumer](../examples/sdk/native_consumer.c) contains an ordinary supported-floor example, material buffer transfer, independent world handles, physical-grid setup, natural weather, native framebuffer and retired-handle checks.

Compile the bundled example from the extracted distribution:
```sh
# macOS arm64
cc -Iinclude examples/sdk/native_consumer.c -Llib -lvloodx \
  -Wl,-rpath,'@loader_path/lib' -o example
./example

# Linux x64
cc -Iinclude examples/sdk/native_consumer.c -Llib -lvloodx \
  -Wl,-rpath,'$ORIGIN/lib' -o example
./example
```

| ABI 1 function | Contract |
|---|---|
| `vloodx_sdk_version()` | 1, experimental ABI revision |
| `vloodx_sdk_capabilities()` | 1099511627775 (current development source): bit 0 native framebuffer, bit 1 host tick and metric-grid configuration, bit 2 ordinary weather, bit 3 native fixtures and independent bodies, bit 4 direct dense checkpoint and grid move, bit 5 sparse world, bit 6 caller-owned sparse streaming, bit 7 separate coupled native continuous authority, bit 8 native sparse sensible heat/moisture, bit 9 same-world mixed migration, bit 10 native ordinary geometry query, bit 11 managed aggregate host admission, bit 12 native dry cube constraints, bit 13 atomic sparse region transitions, bit 14 bounded native oriented multi-body world, bit 15 native foreign-thread pooled framebuffer, bit 16 actual cube material state, bit 17 per-world capability contract, bit 18 measured medium dry contact residual, bit 19 native vapor inspection, bit 20 native material catalogue and admission profiles, bit 21 native oriented raster, bit 22 closed mixed domain transition, bit 23 owning mixed matter edits, bit 24 native retained soil moisture, bit 25 owning dry oriented migration/snapshot/frame; bit 26 consuming sparse-to-mixed authority bridge; bit 27 owning oriented center-distance XPBD link APIs; bit 28 native mixed stationary rotated baffle; bit 29 managed native mixed suspension; bit 30 oriented local-anchor constraints; bit 31 bounded managed native spatial stream; bit 32 optional native grid surface materials; bit 33 native tensile connector limits/events; bit 34 native angular cone constraints; bit 35 material axial elastic bars; bit 36 bounded managed regionized native mixed authority; bit 37 supported shallow owning native World; bit 38 isolated supported owning hydrostatic vertical prism; bit 39 native ordinary perspective and pick; additive ABI 1 exports |
| `vloodx_world_create(w,d,h)` | uint64 handle or 0; bounded by native core |
| `vloodx_world_destroy(handle)` | 1 success, 0 invalid/retired/wrong-thread |
| `vloodx_world_put/erase(...)` | 1 success; 0 rejected; single voxel |
| `vloodx_world_step(handle,steps)` | 1 success only when all requested 1–5 fixed ticks complete; inspect actual tick after a rejected/partial call |
| `vloodx_world_material(handle,x,y,z)` | 0 empty, admitted material IDs (1–12, 20, 25–28); 255 invalid |
| `vloodx_world_id(handle,x,y,z)` | stable uint64 ID; 0 empty or invalid |
| `vloodx_world_copy_materials(handle,output,len)` | number of material bytes (x-fastest, then y,z); a short/zero-length buffer returns required size without modification; 0 invalid |

| `vloodx_world_configure_grid(handle,edge_dmm,gravity_mm)` | 1 success; an empty unstepped grid only; edge 0.1–1000 mm in tenths of millimeters, gravity 1000–25000 mm/s² |
| `vloodx_world_tick(handle)` | Actual fixed-step tick; UINT64_MAX invalid |
| `vloodx_world_weather_start(handle,mode)` | 1 success, 0 rejected; admitted native environmental modes 1–13, 10 native simulation seconds; see [native atmosphere](NATIVE-ATMOSPHERE-12.md) |
| `vloodx_world_weather_stop(handle)` | 1 success, 0 invalid handle; no further new atmospheric forcing |
| `vloodx_world_weather_remaining(handle)` | Native remaining weather ticks; UINT64_MAX invalid |
| `vloodx_world_precipitation_supplied(handle)` | Actual cumulative precipitation supply, nanoliters; UINT64_MAX invalid |
| `vloodx_world_render_pixels(handle,w,h,turn,detail,zoom,pan_x,pan_y,flags,output,len)` | Required/written number of uint64 pixel elements; no output written for a short buffer; 0 invalid handle or request |

| `vloodx_world_create_scenario(id)` | Owned ordinary fixture handle or 0 |
| `vloodx_world_resize_blocks(handle,edge_dmm)` | 1 if eligible native dry or bounded wet/mixed resize accepted; 0 rejected without mutation. Dry 1–1000 mm (large dry worlds cannot exceed original grid pitch); wet/mixed 20–400 mm. Query current native model rate after the edit; [scope](NATIVE-WET-RESIZE.md). |
| `vloodx_world_cube_count(handle)` | Independent body count; zero for unavailable |
| `vloodx_world_cube_inspect(handle,index,metadata,meta_len,coordinates,coord_len)` | 1 success; writes two uint64 values ID/material and four doubles x,y,z,edge in mm; 0 failure leaves output unchanged |
| `vloodx_world_cube_move(handle,index,id,x_mm,y_mm,z_mm)` | 1 valid metric center relocation by stable ID; 0 stale, blocked, out-of-bounds or unsupported; large worlds permit only vertical edits |

Grid address edits and queries are rejected in independent or rigid body worlds, preventing access to obsolete lattice storage.

### Native framebuffer

`vloodx_world_render_pixels` renders the **same native CPU Blood framebuffer** as the web showcase into caller-owned memory. Width 96–1920, height 96–1280, product ≤2,073,600. Turn 0–3; detail 0 (auto), 1, 2, 4, 8, 16; zoom factor in thousandths 1–16000; pan signed framebuffer pixels ±100000; flags bit 0 shadows, bit 1 grid, bit 2 optional dry material detail (global capability bit 32). `vloodx_world_surface_materials_supported(handle)` checks the active grid authority. Unsupported parameters are rejected. See [native material detail](NATIVE-SURFACE-MATERIALS.md). Native LOD selection may cap requested detail based on projected voxel size, not on simulation playback. No tick advances during rendering.

Each row-major uint64 pixel is `(face_owner << 24) | rgb24`, with RGB channels in bits 16–23, 8–15 and 0–7. For grid worlds, face_owner is a frame-local geometric tag `4*(x-fastest cell index+1)+side`, zero for background; it is not the stable material ID. Query the native world by cell coordinates for the stable ID. The host owns presentation, frame timing and game logic. No window system or Matter Lab is required. For example, a host can query required length with NULL/0, allocate its own buffer, then copy exact native pixels on the same registered thread.

Product MCP has a process-lifetime pinned Blood task provider: `frame_full` uses the same native parallel strip implementation as Matter Lab whenever the scene and resolution satisfy its native eligibility conditions. Unsupported representations and small frames use the exact scalar fallback. The actual worker count is in the frame metadata. The original C framebuffer remains the explicit scalar baseline. Opt-in `vloodx_world_render_pixels_parallel` uses the same official native task provider on a registered foreign host thread; it returns actual worker-count and native raster-time metadata and falls back to scalar when the native scene is ineligible. No GPU or scheduler-speed guarantee is implied. MCP full JSON frames are diagnostic readbacks, not a high-rate presentation transport.

The C host can optionally export a real native frame with `./example world.ppm`. From source, after building the SDK and MCP, run `python3 scripts/verify-sdk-runtime.py` to compare exact RGB plus ownership of all pixels at three ticks across independent SDK and MCP worlds. The gate also compares ordinary material identity and actual rainfall supply. This is not an FPS, full scientific simulation, or general rigid-body or fully coupled ABI claim.

World storage is owned by Vloodx; handles are same-thread and cannot be reused after destroy. Caller-owned buffers are not retained by the library. The ABI is experimental; complete coupled physics, arbitrary-body SDK access, renderer performance, persistence and multithreaded API remain evolving. The header is generated by Blood, not handwritten. Bindings for Python, Rust, JavaScript and other ecosystems may build on this C ABI, but no unverified npm/Cargo/other registry package is claimed.

## 4. Build from source if you need the compiler

Install the pinned [Blood 0.0.26 toolchain](https://github.com/anomalyco/blood/releases/tag/v0.0.26). The source build does not require downloading or running Matter Lab:

```sh
git clone https://github.com/EnzoVezzaro/vloodx.git
cd vloodx
blood --version
mkdir -p build
blood build vloodx.main --release -o build/vloodx
blood build vloodx.mcp_server.main --release -o build/vloodx-mcp
./scripts/build-sdk.sh
./build/vloodx doctor
```

Use `./scripts/validate.sh` for the repository's development/CI suite, not as an installation prerequisite. Use `./scripts/package-release.sh` to build the native developer distribution on macOS ARM64 or Linux x64 (requires the pinned compiler, C compiler and Python 3 for verification). Native Blood modules such as `vloodx.voxel` are available in source; external consumers should prefer the verified ABI and MCP until the package dependency contract is fully stabilized.

## 5. Optional developer preview (Matter Lab)

Run the local dev/test tool when you want to visualize an actual scratch simulation:
```sh
vloodx-agent lab
```
Open http://127.0.0.1:4193/ locally. From a source checkout, first build `blood build vloodx.lab.main --release -o build/vloodx-lab`, then `python3 studio/serve.py --port 4193`.

Alternatively open the [hosted Lab](https://enzovezzaro.github.io/vloodx/lab/). It runs the same Blood lab engine in the browser as WebAssembly (`docs/lab/vloodx-lab.wasm`, built by `scripts/build-web-engine.sh` from `vloodx.lab.wasm_main`) inside a worker, with no imports, no local process and no pairing. JavaScript only loads the module and presents its native frames; there is no JS physics fallback. WebAssembly runs Blood tasks on one thread, so the multi-threaded native `vloodx-agent lab` remains the faster option.

### Native world save and restore

Use product MCP `vloodx_world` operations `checkpoint_supported`, `checkpoint`, and `restore_checkpoint` (caller-supplied text). Supported native dense grid state is bounded to 65,536 cells and 16 MiB checkpoint envelope; unsupported continuous body, linked fine, assembly or local atmospheric state is rejected. The host owns storage and authentication; SHA-256 detects corruption. The active world is replaced only after successful native reconstruction. This is separate from the command journal. Actual product MCP validation restores a live ordinary wet world in another process, samples a different screen resolution without advancing physics, steps the same fixed ticks, and compares byte-exact continuing checkpoints and native RGB/owner frames. Screen dimensions never define physical state, cube edge or simulated time.

[Optional native checkpoint codec](NATIVE-CHECKPOINT-CODEC.md) is an additive caller-owned lossless transport for canonical bytes. It is not a new world schema or a change to MCP/CLI defaults.

### Direct C host checkpoints and separate sparse authority

`vloodx_world_move_cell` moves a grid cell by source/destination integer addresses and stable ID. `vloodx_world_save_checkpoint(handle,output,len)` returns byte count for a bounded direct native grid checkpoint (0 unavailable); call with NULL/0 for required byte count and retry with an owned buffer. The UTF-8 payload is exactly that many bytes, no NUL appended. `vloodx_world_load_checkpoint(input,len)` returns a new independently owned native grid handle or 0; it never overwrites the prior world. Deterministic continuation is tested by exact native checkpoint bytes in two external C handles.

`vloodx_sparse_create(w,d,h,max_chunks)` creates a separate native sparse authority (1..256 resident chunks). `vloodx_sparse_destroy` owns only that handle type. `vloodx_sparse_put/inspect/move/erase/step` use physical-world integer addresses and stable IDs; inspect caller buffer contains [id, material, moved_tick]. `vloodx_sparse_stats` writes 12 uint64 fields [width, depth, height, allocated_chunks, active_chunks, occupied, capacity, dirty_version, tick, max_chunks, active_cells, last_moves]. `vloodx_sparse_halo_sample` addresses logical chunk cx/cy/cz plus local lx/ly/lz (-1..16); its four uint64 output fields are [flags, id, material, moved_tick], flag bit 0 inside logical domain and bit 1 available. `vloodx_sparse_save_checkpoint/load_checkpoint` follow the same byte-buffer ownership contract as dense checkpoints. The actual external host test creates a trillion-cell logical world with only three allocated chunks, reads shared borders and continues an exact saved state in a second handle. This sparse branch is not a full coupled wet landscape backend.

Sparse host page streaming: `vloodx_sparse_evict_chunk(handle,cx,cy,cz,output,len)` requires the 1 MiB maximum buffer before it can mutate residency. A NULL/short query on a resident coordinate returns the bound (no eviction). A successful eviction returns actual UTF-8 page bytes; host must retain them. `vloodx_sparse_restore_chunk(handle,input,len)` validates the exact reservation; duplicate or invalid bytes leave the reservation unchanged. `vloodx_sparse_is_paged` tests a world cell coordinate and `vloodx_sparse_stream_stats` returns [resident_chunks,paged_chunks,resident_cells,paged_cells,logical_cells,resident_quota] as six uint64 elements. The checkpoint includes page reservations, not paged cell data; store the manifest AND all outstanding page packets. Native halo flag bit 1 is false for an unloaded region; it is never empty simulated matter. The C host proof verifies short buffers do not evict, native stable-ID page roundtrip through a separately restored handle, corrupt/duplicate rejection and exact continuation.

### Model clock independent of display

On product MCP `vloodx_world` and `vloodx_mixed`, `clock_inspect` reports native solver Hz, actual world tick, scheduled committed ticks, retained backlog and fractional interpolation. `clock_configure` explicitly starts a new host scheduling epoch at the native model rate (max_steps 1..8 voxel, 1..16 mixed); this resets clock backlog, not physical state. `advance_time` accepts up to 1 second of elapsed integer nanoseconds and executes native physics only for committed ticks; zero elapsed drains outstanding ticks. No hidden catch-up time loss. The host clock is not part of grid physical checkpoints: creating/restoring a world starts a fresh scheduling epoch, and rate-changing physical edits require explicit clock configuration. A render never steps the model. C callers can query the actual native tick rate via `vloodx_world_model_hz` and drive explicit fixed ticks. Integration checks verify 60 exact ticks on a fractional-frame/backlog schedule against explicit steps in an independent process, with byte-identical checkpoint/raster and different presentation resolutions.

### Reusable mixed engine host (separate authority)

`vloodx_mixed_create(bx,by,bz,spacing)` returns a distinct native continuous-world handle (meters), destroyed by `vloodx_mixed_destroy`. Add ordinary physical solid cubes or water parcels with `vloodx_mixed_add_solid/add_water` (stable IDs and SI units); `vloodx_mixed_resize` physically resizes sizes, `vloodx_mixed_heat(handle,id,delta_j)` supplies/removes bounded ordinary heat, and `vloodx_mixed_step` commits 1..60 native 120Hz ticks. `vloodx_mixed_snapshot` returns exact caller-owned JSON using the standard length-query byte-buffer contract. This native bounded solver handles genuine water-to-ice expansion/ice-to-water migration with stable identities and explicit energy/mass ledger, not vapor transport or general landscape coupling. Product MCP `vloodx_mixed heat` invokes the same operation. The external SDK/MCP parity test compares complete independent native snapshots across a water → ice → water cycle, including exact identities, geometry and conserved mass/enthalpy. No web/studio dependency.

Native sparse cells preserve sensible heat and retained moisture as actual authoritative fields. `vloodx_sparse_heat` applies signed mJ, `vloodx_sparse_moisture` adds bounded ambient-temperature water in mg, `vloodx_sparse_thermal_cell` returns [temperature_mc, heat_mj, moisture_mg] (three signed int64 elements), `vloodx_sparse_thermal_step(handle,dt_ms,coupled)` runs native heat exchange alone (0) or granular motion plus heat (1), and `vloodx_sparse_thermal_stats` returns caller-owned JSON with exact resident/paged energy and moisture ledgers. Reference scope: representative gram, sensible 0..80°C, no vapor/phase/pressure transport. MCP sparse heat/moisture/temperature/thermal_step/coupled_step/thermal_stats invokes the same native authority. Actual external client tests prove byte-identical thermal checkpoint across C/MCP, heat/moisture move with ID, closed page insulation and conservative exchange when the streamed seam is restored.

### One native World, explicitly migrated mixed authority

`vloodx_world_migrate_mixed(handle,edge_dmm)` transactionally transfers eligible ordinary bounded native grid solids and liquid water to the real mixed continuous authority **on the same handle**, freeing legacy lattice storage. Stable IDs and physical centers persist, not a visual rescale or duplicate scene. Rate becomes native 120 Hz; reconfigure the host's exact model clock explicitly. Existing step/resize APIs advance that single authority. `vloodx_world_mixed_heat` accepts stable ID and bounded joule input; `vloodx_world_mixed_snapshot` copies actual current JSON into the caller buffer. Legacy grid operations reject migrated representation; schema-4 checkpoint preserves actual mixed authority, not the former grid. Product MCP `vloodx_world migrate_mixed/mixed_snapshot/mixed_heat` calls the same native functions. A real external C handle and independent MCP session verify byte-equivalent mixed state after migration, six ticks, physical resize and heat.

### Ordinary metric geometry selection

`vloodx_world_geometry_query` accepts metric origin xyz, direction xyz and max range in meters, metadata[2] [id,material], output[7] [distance, hit xyz, normal xyz]. Return 1 actual hit, 0 miss/rejection and 2 unsupported body representation. It reads native occupied grid or exact independent cube geometry (including actual linked fine occupancy and stable parent IDs where available), never a projected display pixel or duplicate browser solver; read-only, no simulation tick advancement. Mixed authority also reads live solid AABBs and physical liquid contact spheres (0.35 × nominal edge); a liquid display marker can be larger than its actual contact surface. Rigid scene authority remains unsupported. Ordinary fixture 19 loads the actual small mixed tank using either C scenario creation or product MCP; its native frame includes a decimal stable-ID owner lookup table in MCP and exact packed owner tags in the C framebuffer. Product MCP `geometry_query` returns structured hit or null for valid miss; unsupported authority errors explicitly. Actual SDK/MCP checks demonstrate the same ID's nearest geometry changes only on real physical resize, not query or camera.


### Managed native SDK lifecycle (ABI 1, capability bit 11)

For a reusable game/editor host that needs bounded aggregate admission, create one
managed session per registered host thread with
`vloodx_session_create(max_handles, max_units)`. The limits are 1–32 children
and 1–2,097,152 reservation units. A unit is **a conservative admission weight,
not a byte of memory**. Different native representations reserve against the same
ledger before allocation:

| Managed constructor | Reservation |
| --- | ---: |
| `vloodx_session_world_create(ctx,width,depth,height)` | width × depth × height |
| `vloodx_session_world_scenario(ctx,id)` | 1,048,576 |
| `vloodx_session_world_load(ctx,input,len)` | 1,048,576 |
| `vloodx_session_sparse_create(ctx,width,depth,height,max_chunks)` | 4096 × max_chunks |
| `vloodx_session_sparse_load(ctx,input,len)` | 1,048,576 |
| `vloodx_session_mixed_create(ctx,bx,by,bz,spacing)` | 65,536 |
| `vloodx_session_oriented_create(ctx,gx,gy,gz,floor)` | 65,536 |
| `vloodx_session_oriented_load(ctx,input,len)` | 65,536 |

Child handles are the exact same typed native handles used by all existing world
APIs. Both count and capacity are enforced across models. Invalid or over-budget
creation returns zero without changing the ledger. Reservations remain until
release, including after resizing or migration; this is intentionally conservative.
Checkpoint loading uses the maximum reservation before accepting input, so it
does not allocate hidden worlds to estimate cost.

`vloodx_session_stats(ctx,output,len)` returns four uint64 values
[child count, max children, reserved units, max units]. A short buffer returns
the required length (4) without writing. `vloodx_session_release(ctx,child)`
retires that child and releases its reservation; unrelated or already-released handles
are rejected. `vloodx_session_destroy(ctx)` closes every remaining child and
retires the context. A child previously destroyed through the legacy native
API can be reconciled by release; its reservation is retained until then.
Call close before `blood_thread_leave()` on the originating registered thread.

This is **per-context admission**, not a global process RSS limit. The pinned
Blood runtime has no mutable globals; direct ABI1 constructors remain backward
compatible and unmanaged, so a host requiring bounded aggregate admission
must use one managed context and refrain from allocating outside it. Temporary
raster/solver scratch and caller-owned buffers are not measured by reservation
units. Do not share handles across threads: native typed handles reject wrong
thread, wrong type, stale and retired accesses. A host can use separate contexts
on independent registered threads, budgeting them externally.

The native external integration gate checks weighted and handle-count quota
rejection, invalid creation rollback, actual simultaneous wrong-thread operations,
wrong-type and retired handles, independent contexts, checkpoint restoration,
close-all cleanup and repeated allocation lifecycle. No Matter Lab dependency.

### Native dry cube checkpoints (schema 2)

The existing `vloodx_world_save_checkpoint` / `load_checkpoint` and MCP `checkpoint` / `restore_checkpoint` support ordinary dry independent cubes as well as schema-1 grid worlds. The SHA-256 envelope stores the authoritative SI pose, velocity, stable identity and material; restored geometry is not reconstructed from the original voxel map. Aligned large bodies use exact column indices and vertical states; arbitrary dry poses are limited to 65,536 bodies, aligned dry worlds to 262,144 and all packets to 16 MiB. Reject invalid identity, shape or schema without mutation; callers store bytes durably. Constraint schema 3 additionally wraps the same body packet with stable support pins, link endpoints/parameters and observed native multipliers, for ≤128 bodies and ≤512 links. Schema 4 also restores the bounded mixed solid/water/ice authority, with its native clocks, enthalpy and phase identities. Schema 5 additionally saves the owning dry oriented authority with actual poses and supported nested constraints. Unsupported active states still reject. Run `python3 scripts/verify-cube-checkpoint.py` (add `--large` for the 215,448-body terrain).


### Foreign native pooled framebuffer (ABI 1, capability bit 15)

After `blood_thread_enter()`, the owning registered C host thread can call
`vloodx_world_render_pixels_parallel(..., output, output_len, metadata, metadata_len)`.
The parameters up to `output_len` are identical to the scalar API; metadata
contains four uint64 values: [actual native raster workers, native raster
nanoseconds, world tick, faces]. Use distinct non-overlapping caller-owned
buffers. A short/zero-sized pixel output queries required size without writing
pixel/metadata data. A full call requires at least four metadata entries.
Invalid/stale/wrong-thread handles return zero without writing outputs.

The Blood entry point leases the typed native World, supplies the official
`std.tasks.PoolTasks` provider in a lexical task scope and joins the strips
before restoring the same world and copying into caller-owned buffers. Neither
caller pointer enters a worker task. The original registered thread retains
world ownership; separate registered host threads may create and operate their
own world handles but cannot operate a world on a different thread. Renderer
eligibility, resolution and native fallback are identical to the product MCP
and Matter Lab. Returned worker count 1 is an explicit scalar fallback, not a
claim of GPU/parallel work.

Run `python3 scripts/verify-sdk-parallel.py` after building the SDK to verify
actual packed RGB/owner parity at 1920×1080 across independent registered host
threads, wrong-thread rejection, scalar fallback and lifetime. Optional
`--benchmark` alternates the same immutable rendered state and view between
the two C entry points, measuring native readback and caller-buffer copy, not
simulation, presentation or delivered unique FPS.

### Material audit: actual cube solver values (ABI 1, bit 16)

`vloodx_world_cube_physics(handle,index,metadata,meta_len,state,state_len)` returns 1 and writes ID/material plus ten SI doubles: effective density kg/m³, mass kg, principal inertia kg·m², edge m, velocity xyz m/s, angular xyz rad/s. Short/invalid inputs leave the caller buffers unchanged. MCP `cube_inspect` includes the same actual density, mass, inertia and velocities. The built-in catalogue is intrinsic reference material data; the voxel-cell bulk density profile is the actual existing solver parameter (e.g. stone 2200, brick 1900, sand 1600 kg/m³). Do not substitute intrinsic catalogue density silently or infer calibrated mechanical properties from the palette. A physical edge change preserves density, recomputes mass and inertia, and maintains the stable material ID.

### Current world capability contract (ABI 1, bit 17)

`vloodx_world_contract(handle,output,len)` returns 8 required uint64 values and writes only with sufficient capacity: kind (1 grid, 2 independent dry cubes, 3 mixed, 4 rigid fixture, 5 owning oriented, 6 supported shallow, 7 isolated supported hydrostatic), operation mask, native Hz, committed tick, matter count, authoritative grid records, bounded mixed solid and liquid capacity (zero when not applicable). The local MCP `vloodx_world world_contract` returns the same named values. Mask bits: 0 grid edit, 1 physical resize, 2 dry inspect/move, 3 native geometry query, 4 checkpoint, 5 mixed heat, 6 bounded dry constraints, 7 ordinary grid weather, 8 native frame, 9 vertical-only dry movement, 10 mixed closed domain plan, 11 mixed native matter edit, 12 mixed moisture query, 13 owning oriented migration, 14 oriented frame/snapshot, 15 oriented center links and pins, 16 mixed stationary OBB boundary, 17 local anchor constraints, 18 tensile connector limits/report, 19 angular cone constraints, 20 native axial elasticity, 21 supported shallow read, 22 supported shallow edit, 23 eligible shallow migration, 24 isolated hydrostatic body view, 25 ordinary-grid perspective. Unsupported flags disappear automatically after actual authority migration; individual operations still validate their exact inputs and limits. Read-only, does not step/render, does not promise a request will pass all input conditions.

### Material and phase inspection (ABI 1, bits 18–19)

Use the C SDK `vloodx_world_medium_cube_contact_report` or MCP `vloodx_world.medium_cube_contacts` for measured overlap and closing velocity in non-aligned medium dry worlds. The strict convergence flag is not a promise of exact contact. Use `vloodx_mixed_vapor_snapshot` and `vloodx_world_vapor_snapshot` (two-pass caller-owned JSON buffers) or MCP `vloodx_mixed.vapor_snapshot` and `vloodx_world.mixed_vapor_snapshot` for actual vapor parcels, their IDs, position, velocity, mass and enthalpy. See [native phase model](NATIVE-MIXED-WATER-PHASE.md) and [solid materials](NATIVE-DRY-SOLID-MATERIALS.md). The vapor model is bounded atmospheric transport, not pressure CFD.

The [mixed material authority](NATIVE-MIXED-MATERIALS.md) admits soil, steel and quartz together with water phases. Pass the exact catalogue density for expanded material IDs to `vloodx_mixed_add_solid` / MCP `vloodx_mixed.add_solid`; incorrect density and moisture-bearing grid migration reject atomically.

### Native material admission catalogue (ABI 1, bit 20)

`vloodx_material_catalog` and `vloodx_material_profile` output caller-owned two-pass JSON exactly matching MCP `vloodx_materials list/get`. The 28 reference materials indicate actual grid, dry cube, mixed solid and same-water-ID phase admission independently. `dry_bulk_density_kg_m3` is the actual default dry collider density, not a claim that the reference intrinsic density applies to old bulk materials. Standalone legacy mixed inputs can choose validated density; expanded solid IDs require catalogue density. The metadata is not an assertion of full gas, liquid or fracture support.

### Distribution identity and installed-runtime smoke

A source packaging run emits a platform tarball plus a per-target
`.tar.gz.sha256` row. The release publisher must combine only validated
platform rows into the versioned `vloodx-vX.Y.Z-SHA256SUMS.txt`; local
artifacts are not a public release. Each new package also embeds
`manifest.json` with product version, target, observed ABI revision and
capability bits, pinned compiler version, source commit and dirty-source flag.
A clean published package must report a clean source tree. The manifest
and checksum establish identity/integrity, not a cryptographic publisher
signature.

The packaging gate verifies the actual archive through the installer in a
temporary isolated prefix, calls the installed native CLI and MCP stdio server
(ordinary grid create/put/step, clean stdin EOF), compiles and runs an external C
consumer against the installed header/library, and checks invalid checksum,
archive traversal and existing-file preservation. If Codex CLI is available,
it verifies explicit local registration and receipt-owned teardown using an
isolated HOME; this never modifies the real user's settings. Claude registration
requires its own client-specific confirmation and test before claiming support.


### Owning mixed matter, domain and moisture (ABI 1, bits 22–24)

After native mixed migration, `vloodx_world_mixed_add_solid` (SI position and physical edge; actual default bulk density) and `vloodx_world_mixed_add_water` (SI position and existing nominal parcel spacing) return engine-allocated stable IDs or zero. MCP `vloodx_world.mixed_add_solid` and `mixed_add_water` use x/y/z_mm, edge_dmm for the solid and return the same ID. Actual heterogeneous solids and native water are immediately part of one continuous World; duplicate/overlap/capacity rejection is atomic. The previous grid is not edited.

`vloodx_world_mixed_moisture_snapshot` and `vloodx_mixed_moisture_snapshot` return actual native retained-water identities, host IDs, dry/wet mass and pore saturation. MCP operations `mixed_moisture_snapshot` in vloodx_world and `moisture_snapshot` in vloodx_mixed return identical JSON. Retained liquid follows the host, never an extra collider or extra mass in total ledgers. See [scope](NATIVE-MIXED-WET-SOIL.md). No arbitrary pore-pressure or desorption model.

`vloodx_world_mixed_region_plan` produces a read-only JSON plan for new closed-domain dimensions; commit with the exact 64-byte hex token and schema 1. MCP `mixed_region_plan` / `mixed_region_switch` use width, depth, height, token, schema_version. A stale token, clipped full collider/parcel, or invalid domain is rejected without mutating the world. Direct C `vloodx_world_mixed_region_switch` supports only a non-increasing current logical allocation. To grow, use `vloodx_session_world_mixed_region_switch` with the owning context: the reservation grows before success, rejects insufficient quota, and remains reserved on shrink. Standalone `vloodx_mixed_region_plan/switch` use SI bounds with fixed model quota; MCP standalone operations `region_plan/switch` use bx/by/bz. All maintain one owning state, not paged independent simulation.

World contract operations bits 10–12 respectively mean closed mixed domain plan, heterogeneous mixed matter edit, and retained moisture inspection. Individual edits remain subject to validation.


### Native owning oriented world (ABI 1 bit 25)

`vloodx_world_migrate_oriented(handle, allow_open_sides)` / MCP `vloodx_world.migrate_oriented` with `allow_open_sides:false` (the default; C argument 0) atomically replaces an eligible bounded dry state with a single native six-plane closed OBB authority. Use true (C argument 1) only to explicitly choose the distinct floor-only/open-side mode. Wet, linked, pinned/bonded, unsupported pose or shape, and closed source outside the complete collider domain reject. Mixed fluid coupling remains unimplemented. MCP rejects a rate change when exact-clock fractional or whole credit remains; empty credit rebases to the new native rate. C clock scheduling is caller-owned. World kind 5 exposes native 120 Hz, material metadata, actual state and stable IDs with `vloodx_world_owned_oriented_snapshot` / `owned_oriented_snapshot`. Read-only C `vloodx_world_owned_oriented_frame` / MCP `owned_oriented_frame` use actual material palette, true OBB geometry/visibility, native dimensions bounded 640×480, `pixels_per_m` and metric camera target. Generic grid/mixed/dry edits and generic raster reject. Use existing world checkpoint to save/restore schema 5 with actual oriented state. See [owning oriented authority](NATIVE-OWNING-ORIENTED.md).

### Exact clock transitions

Changing an owning-world rate through metric grid configuration, independent cube resize, mixed migration or oriented migration automatically rebases an **empty** native clock. Outstanding whole or fractional credit rejects a rate-changing operation without mutating state. Same-rate edits and catch-up budget changes retain actual credit and committed ticks. If a native solver declines an individual planned tick, the exact scheduler reports only committed ticks and returns the unexecuted planned credit to backlog; a rendering or capture frame never consumes model time. Explicit world create/restore replaces the prior state and clock.

### Consuming sparse storage into a mixed physical world (ABI 1, bit 26)

For a fully resident, bounded sparse world, call `vloodx_session_sparse_consume_mixed(context, source, pitch_dmm, hz, report, report_len, written, written_len)` with a context-owned source and at least 4096 report bytes. The returned handle replaces the retired sparse handle in the same session. On rejection the source and reservation are unchanged. MCP offers `vloodx_chunks` operation `consume_mixed` with `pitch_dmm` and the existing sparse clock; its destination must be empty and unstepped. The conversion preserves native IDs, committed tick, temperatures and explicitly derives SI mass/enthalpy from physical pitch. It rejects paged or partially resident state, prior retained moisture, independent thermal time and uncommitted clock credit. This is a bounded transition, not sparse streaming of an already coupled continuous world. See [native bridge](NATIVE-SPARSE-MIXED-BRIDGE.md).

### Owning oriented center links (ABI 1, bit 27)

The current owning oriented world admits up to 64 center-distance constraints on up to 32 native OBB bodies. Use `vloodx_world_owned_oriented_pin`, `_distance_add`, `_distance_remove`, `_distance_inspect`, and `_constraints` (with the full `vloodx_world_owned_oriented` prefix) or corresponding `owned_oriented_*` operations through `vloodx_world`. Units are meters and m/N compliance. The report contains actual length, residual, signed force, elastic energy and the last projection kinetic work, not a total-energy guarantee. Link state shares the native contact solver and persists under exact checkpoints. This implementation deliberately excludes angular-anchor joints, plasticity and fracture. See [native center links](NATIVE-ORIENTED-CENTER-LINKS.md).

The standalone bounded OBB authority exposes the same center-link solver through `vloodx_oriented_distance_add/remove/inspect`, `vloodx_oriented_constraints` and MCP `vloodx_oriented` operations `distance_add/remove/inspect` and `constraints`. Use the existing standalone pin API. It is not an additional solver inside the owning World.

### Managed native mixed whole-world suspension (ABI 1, bit 29)
The SDK and local MCP can consume the active bounded mixed world into caller-stored exact checkpoint and compact receipt, then resume with exact rational clock credit and stable identities. The caller owns actual filesystem durability and a single-owner lease; no spatial paging or global ownership guarantee is implied. See [native host protocol](NATIVE-MIXED-RESIDENCY-HOST.md).

### Owning mixed stationary oriented geometry (ABI 1, bit 28)
A native bounded mixed world can admit one stationary smooth adiabatic OBB geometry boundary. The native liquid/solid/vapor contacts, true raster and direct matter ray occlusion use the same geometry. C SDK and local MCP expose set/clear/snapshot. Boundary ID belongs to separate geometry namespace, not selectable matter. See [actual geometry contract](NATIVE-MIXED-ROTATED-BOUNDARY.md); this is not dynamic rotating solid/fluid coupling.

### Native oriented local anchor distances (ABI 1, bit 30)
Owning and standalone oriented worlds expose body-local endpoint vectors, actual rotational inertia/torque and XPBD distance compliance with native contact. The API includes add/inspect and the existing remove/pin. Local anchor constraints persist under nested schema 4; existing center-only schema remains unchanged. See [native local anchor contract](NATIVE-ORIENTED-LOCAL-ANCHORS.md).

### Managed bounded native spatial stream (ABI 1, bit 31)
The dedicated local MCP `vloodx_stream` and managed C lifecycle consume the active owning mixed World into bounded resident/empty page authority, up to eight isolated sleeping-stone pages or one strictly inactive cold floor-liquid page (mutually exclusive occupied page modes). No simultaneous shadow World; explicit caller readback, native clock and quotas preserve stable identity. Use `vloodx_stream_liquid_prepare/evict/restore` or local `liquid_prepare/evict/restore` with exact tokens and packet bytes; stream checkpoint schema 4 contains receipt metadata and resident state, not the detached packet. Active-fluid unloading, arbitrary coupled regional streaming and disk-lease guarantees remain unqualified. See [stream host contract](NATIVE-MIXED-STREAM-HOST.md).

### Ordinary oriented connector tensile failure (ABI 1, bit 33)
Native caller-declared soft link tensile strain and force thresholds retire only the actual connector after a completed valid tick. Body matter persists, with event force/strain and removed elastic energy; no extra impulse or general fracture claim. Standalone and owning C/MCP set/clear/report. See [bounded connector contract](NATIVE-ORIENTED-CONNECTOR-FAILURE.md).

### Bounded native angular, material, fine-query and wet-edit extensions

Global capability bit 34 and owning operation bit 19 admit actual angular cone constraints in the standalone and owning dry OBB models; see [native C/MCP contract](NATIVE-ORIENTED-ANGULAR-CONE.md). The small-strain actual axial elastic bar for stone, wood, steel and quartz is exposed through native Blood, C SDK and local MCP (global bit 35, owning bit 20). See [native material axial contract](NATIVE-AXIAL-MATERIAL-ELASTICITY.md). The linked-grid native ray query now resolves actual fine occupancy and stable parent ID, rather than only the coarse proxy ([scope](LINKED-FINE-OCCUPANCY.md)).

For eligible ordinary bounded wet grids, existing `resize_blocks` consumes the old grid into the owning mixed authority. Native rate becomes 120 Hz and subsequent resize edits the same actual matter, preserving IDs, metric centers and domain. Existing exact MCP clock preflight refuses a rate change with residual credit. Unsupported weather, hydrology, topology, retained pore-water and oversized domains reject. No camera/LOD implication, and density-preserving changes are explicitly external mass/enthalpy edits. See [wet resize contract](NATIVE-WET-RESIZE.md).

For the separate bounded regional mixed authority, see
[NATIVE-REGIONIZED-HOST.md](NATIVE-REGIONIZED-HOST.md) for the managed C
lifecycle, native local MCP, source admission, exact clock, checkpoint
readback and guarded merge contract.

The bounded supported shallow owner (kind6, per-world bits21–23, global bit37) has dedicated C and existing-world MCP/CLI operations for actual fractional water/roots, supported obstacle lift, exact native frames and checkpoint restart. See [supported shallow host contract](NATIVE-SHALLOW-HOST.md). It is not unrestricted 3D liquid/thermal or authored landscape simulation.

The distinct kind7 supported hydrostatic column exposes four explicit native float/rest/neutral/sink fixtures, actual body/pressure view, native fractional cell/ray/frame and validated v2 checkpoint through managed C and existing MCP/CLI. See [bounded hydrostatic host contract](NATIVE-SHALLOW-HYDROSTATIC-HOST.md). No arbitrary connected water, lateral body dynamics or general buoyancy claim.

### Native perspective view (ordinary 3D grid)

The additive ABI 1 capability bit 39 and per-world operation bit 25 admit a
metric pinhole camera only on a live ordinary **3D grid**. Use
`vloodx_world_perspective_supported(handle)` to discover actual support.
Unsupported body, mixed, oriented, shallow, planar, stale and foreign-thread
handles reject. Existing isometric frame APIs remain unchanged.

`vloodx_world_perspective_render(handle,width,height,camera,camera_len,flags,output,output_len,metadata,metadata_len)`
uses the native Blood row task provider on the registered owning thread.
`camera[12]` contains origin xyz (m), forward xyz, up xyz, vertical FOV
(degrees), near and far planes (m). Forward/up need finite nonzero and
non-collinear directions; FOV 10–150°, near ≥0, far >near and the furthest
corner ray ≤1000 m. Origin plus extent bounded to 1,000,000 m. Width
1–1920, height 1–1080, product ≤2,073,600. Flags 1 shadows, 2 surface
material recipes, combinations 0–3 only.

Return required/written count of **u64 words**: five per pixel, x-fastest
row-major, `[RGB24, full owner ID64, material, axial depth f64 bits,
radial distance f64 bits]`. A zero/short output returns required count
without rendering or writes. For adequate output, metadata requires five
words `[width,height,tick,visible_pixels,raster_workers]`. Invalid input
returns 0 without writing. Buffers are caller-owned, valid non-null storage for any nonzero length, and must not alias.
A miss has material 0, ID 0, both depths −1, native sky color. A linked
fine element may have material but ID 0; do not treat ID alone as a miss.

`vloodx_world_perspective_pick(handle,width,height,camera,camera_len,flags,x,y,metadata,metadata_len,output,output_len)`
queries the same native camera sample center and near/far clipping.
Returns 0 invalid/unavailable, 1 valid miss (no writes), 2 hit.
Hit metadata `[owner ID64,material]`; output f64 `[axial depth,radial distance,
hit xyz (m),normal xyz]`. All reads leave the existing world and clock intact.

A perspective ray keeps its original camera origin and a canonical camera-space direction q = forward + u·right + v·up. Its parameter is axial metres: the caller’s near and far values are passed directly as a closed global interval, never converted through a rounded dot product. An exact far-plane face is included, and a clipped ray beginning inside a voxel reports that owner at the requested near plane with zero entry normal. Returned axial depth is the selected parameter; the hit point is origin + q·depth and radial distance is depth·|q| (the exact center has a unit radial scale). Normalized basis directions use scale-free component ratios; exactly proportional ratio inputs produce identical rays. The separate ordinary geometry-query API retains a normalized radial-distance parameter. Adjacent ordinary and linked fine cells share canonical lattice-plane coordinates, only exactly zero direction is parallel, and distinct representable crossings are never collapsed by an epsilon. The renderer carries the selected cell identity into live phase/moisture and SI material sampling without a shifted hit-point lookup.

The C render call fills an exact-length caller-owned five-word buffer directly in scoped native row jobs, with no temporary full-frame copy. Oversized buffers retain the existing allocation/copy path and leave their unused tail untouched. Both routes share the exact native selector, shape/lease checks and frame metadata. The [public direct-output qualification](evidence/benchmarks/2026-12-29-native-perspective/reusable-output-qualification.md) reports matched native measurements, not a presentation FPS guarantee.

MCP tool discovery is descriptive; current authority bit25 and exact request validation still apply. A camera or pixel key on any other operation, including a transfer or residency command, is rejected before stateful dispatch even when explicitly null. A frame rejects a pixel key; a pick requires it.

MCP `perspective_frame` / `perspective_pick` use an explicit nested
`perspective` object with `width,height,origin_x_m,origin_y_m,origin_z_m,
forward_x,forward_y,forward_z,up_x,up_y,up_z,vertical_fov_deg,near_m,far_m`
and optional booleans `shadows,surface_materials`. Pick also takes
`pixel:{x,y}`. Bounded diagnostic JSON frames ≤128×96, not an interactive
transport; owner IDs and IEEE-754 bit words are decimal strings so JS
does not round u64. CLI `vloodx world` accepts the same final
`perspective` and optional `perspective_pixel` request fields after
ordinary commands. Both return the actual owning native result, not a
second renderer. CLI uses scalar native reference; CPU task count is
reported separately from exact pixels. No new physical steps, no GPU
or production frame-time claim. Native ordinary lattice water is
occupied cube geometry, not arbitrary continuous water optics.

See [native perspective geometry and indexed-render measurements](evidence/benchmarks/2026-12-29-native-perspective/README.md). The indexed renderer builds fresh material occupancy each admitted frame, preserves exact native hit samples, and does not retain stale rendered state. The [independent corrected qualification](evidence/benchmarks/2026-12-29-native-perspective/independent-qualification.md) records the preceding numeric contract; earlier indexed timings predate corrected numerical selection. The separate [current axial native direct-output measurements](evidence/benchmarks/2026-12-29-native-perspective/reusable-output-qualification.md#requalification-on-exact-axial-parameter-camera-parent) compare exact-size versus oversized C caller-owned buffers, not old indexed render speed or delivered FPS. Neither is a Full-HD frame-time guarantee, presented FPS, or global engine throughput claim.

### Seeded sparse worlds (experimental)

The native seeded-world SDK creates a bounded resident window in a much
larger deterministic world. It exposes stable physical cell IDs, persistent
edits, caller-owned cold pages and cached surface geometry. The initial
implementation supports the existing sparse granular solver, not continuous
mixed-material physics or an unlimited active world. See
[Tidefall open-world integration](TIDEFALL-OPEN-WORLD.md#native-seeded-host)
and the [external C consumer](../examples/sdk/seeded_consumer.c).

The seeded C SDK also exposes `vloodx_seeded_player_put`: provide the current caller-owned feet pose and target cell; one native session operation rejects occupied, unavailable or player-overlapping placement. Rejected edits leave the checkpoint unchanged. Moving granular matter does not yet have reciprocal player contact.

For display only, `vloodx_seeded_perspective_rgb_v1` writes exactly three
RGB bytes per pixel into a caller-owned buffer, with the same six aggregate
metadata words and quality flags as the full frame. A short buffer returns
the required byte count without writing. Use the original full geometry
API for audit/depth/identity frames or the native pick call for selection.


The experimental `vloodx_seeded_perspective_tiles_v1` C entry writes the same six-word geometry receipt and six aggregate metadata words as the ordinary audited frame (flags 0 or 2 only). It requires exact-sized output and a fully resident finite seeded world with certified empty near plane; it returns zero without output writes on unsupported geometry. A short buffer reports the required word count. The existing DDA and packed RGB routes remain the default and are the fallback for partial or preview worlds.


`vloodx_seeded_perspective_window_tiles_v1` exposes the native streamed-window path with flags 0/2 (actual frontier) or 4/6 (virgin preview). Same six-word audited frame and metadata; requires a fully available rectangular resident window with actual-air near rectangle and exact-sized output. A refused state returns zero without writes. The existing full-HD preview audit and RGB24 entrypoints automatically select the guarded hybrid when admissible, otherwise retain ordinary DDA. Unknown and historic cold storage retain their original meaning; this changes no world state.

### Native seeded-world tool

Development source exposes `vloodx_seeded` for one independent native 0.5 m seeded sparse authority (16 resident chunks), actual edits, ordinary granular stepping, player probe/step/placement, bounded diagnostic frames and exact real picks. Region and checkpoint bytes are transferred by the same native local MCP; the caller owns the page/checkpoint files and their durability. See the [seeded MCP contract](../agent/mcp/README.md#seeded-open-world-mcp-development-source) and [open-world qualification](TIDEFALL-OPEN-WORLD.md). The Linux v0.8.2 package includes the seeded session; older packages do not. Seeded loads reject resident quota/record counts above 16 before dense chunk allocation. MCP seed inputs and checkpoint import use JSON-safe integers; the status clock, version and movement counters use exact decimal strings. Native checkpoint and region packet text preserve full integer tokens.

The seeded tool additionally exposes explicit bounded stone connectivity and whole-component 0.5 m lattice relaxation with the ordinary granular tick. The two additive C SDK functions are `vloodx_seeded_rock_probe_v1` and `vloodx_seeded_rock_relax_v1`; see the [seeded stone contract](../agent/mcp/README.md#bounded-native-stone-connectivity-and-lattice-relaxation). These are coarse terrain operations, not continuous rigid fracture or subvoxel disaggregation.

For an unchanged Full HD display only, the additive `vloodx_seeded_perspective_rgb_memoized_v1` endpoint admits a bounded native RGB buffer after two identical successful requests. The native world version, residency and camera validate every reuse. Tick metadata remains current and the ordinary RGB endpoint is uncached. See [unchanged display memoization](TIDEFALL-OPEN-WORLD.md#exact-unchanged-display-memoization); no repeated pixels are counted as fresh simulation frames.


### Batched resident stone gravity (development source)

`vloodx_seeded_rock_batch_step_v1(handle, version, tick, max_component, max_moves, output, len)` advances the same bounded native transaction as MCP `vloodx_seeded.rock_batch_step`. It writes ten exact u64 words in order: tick, world version, components, examined cells, stone cells, anchored, unresolved, oversized, moved components, moved cells. A shorter buffer returns the required count without stepping; invalid state/budget returns zero without writing or stepping. Component bound 1–4096, total 1–65536. Classification is after the ordinary granular tick. See [scope and benchmark](TIDEFALL-OPEN-WORLD.md#batched-resident-stone-gravity). No default behavior change or continuous fracture claim.
