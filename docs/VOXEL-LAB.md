# Vloodx Matter Lab

A working browser front end for the **native Blood** voxel solver. It is not a
JavaScript simulation or a pre-rendered sequence. Every edit and step passes
to a persistent native executable through the official MCP stdio package.
All live views use the Blood CPU rasterizer. Blood selects mesh
faces, projects the camera, shades surfaces, tests depth and sends the
finished RGB buffer and face tags. The browser decodes runs, presents
the buffer, and sends input. The planar disk workshop is also rasterized in Blood, and the microscope returns final native RGB pixels. No WebGL2 or JavaScript scene renderer is loaded by Matter Lab.

## Start

From the root with Blood 0.0.26 on PATH:

```sh
./scripts/validate.sh
python3 studio/serve.py --port 4193
```

Visit http://127.0.0.1:4193/. The server binds loopback, checks host, origin
and an ephemeral session token on POST, and accepts bounded JSON commands.
There are no filesystem, shell or arbitrary-code tools. It has one ephemeral
lab world per server; closing it discards that state. It is a local development
tool, not an authenticated hosted service.

## Controls

- Nineteen scenarios: granular sandbox (2D), fluid barrier
  (2D), hollow voxel structures, support bridge, isometric city, city stress, prism burst, storm vortex, living fountain, micro glass workshop and micro ceramic vase, gravity and contacts, Caribbean coastal plaza, river highlands, calibrated cube workshop, tidal archipelago, rolling and impacts, lake spillway, and dry Highlands.
- Play/pause, single-step, reset, 1/2/5 steps per request.
- Dense reference solver or active-cell optimized solver.
- Atmospheric selector: rain, wind, rainstorm, coastal long wave (tsunami approximation), and ember shower (bounded heat input, not a combustion or meteor-impact model). Each lasts ten seconds of native simulation time, then stops applying new environmental forcing; accepted water and resulting movement persist. Rain uses the existing native moisture/runoff ledger, and wind couples to the liquid surface. The models are bounded game-simulation approximations, not validated meteorological CFD.
- The Blood CPU view has a depth-tested grid option, rotation, fit, pan and focus. Camera zoom controls are removed from Matter Lab. Click **Cube edge** and enter millimeters to change physical cuboid extents at unchanged centers in supported solid-only scenes (small arbitrary axis-aligned bodies or large aligned dry terrain with 60 Hz vertical contacts). The native solver subsequently moves the bodies through contact and gravity. Large lateral or enlarging edits beyond original pitch, liquids and linked fine-grid worlds reject unsupported commands; see [independent physical sizing](INDEPENDENT-CUBE-SIZE.md). Live and paused frames keep the same resolution and selected detail. Full-HD 60 FPS is not yet qualified. Automatic settling pauses after native activity stops; explicit Play continues.
- Erase exactly one cell by default, or select a bounded spherical brush.
  Paint adjacent cells of any supported material. Inspect stable identity.

Every occupied voxel, including assembly glass/ceramic, roads, ground, walls, windows, roofs, leaves
and internal floors, is individually stored, removable and replaceable.
Occluded cells become selectable once exposed. Removing support can detach
structures and trigger actual cell movement; the boundary at z=0 is the floor.
No building is a rigid sprite or a baked image.

## Physical contract

Grid coordinates are x/y horizontal, z up, integer positions. Worlds are bounded to 192×128×96 and at most 1,048,576 cells.
Materials: 0 empty, 1 stone, 2 sand, 3 water-like material, 4 brick, 5 stucco,
6 glass, 7 asphalt, 8 grass, 9 roof, 10 trim, 11 leaves, 12 wood.

The dense reference solver visits every grid cell, with deterministic
bottom-up z order and alternating x/y scan direction. Granular and liquid material attempt neighboring empty cells; loose solids traverse each intermediate cell during a step. Solids use persistent reciprocal authored bonds to z=0; disconnected cells become loose, translating with fixed-point velocity and swept occupancy contact. This is a connectivity-based collapse model,
not a stress/bending/fracture or full fluid solver.

The optimized solver caches connected support until a structural edit or
solid movement. When no unsupported solids remain, it traverses an indexed
list of granular/liquid cells ranked in **exactly** the same order as the
dense sweep. When unsupported solids exist, it falls back to full sweep.
Tests compare material rasters and stable identity across the two modes.

Native snapshots contain dimensions, tick, occupied count, removed count,
motion transfers, motion visits, native step time in ns and material RLE
pairs (count, material), physical profile metadata and native exposed-face RLE. Rendering is derived from state; snapshots are
not persistence files. CPU step time excludes native snapshot encoding,
IPC and rasterization. In native mode Draw CPU is the Blood raster time.
The frame HUD includes transport, decoding and the canvas write. Neither
counter measures monitor refresh. The separate step round trip includes
the simulation snapshot and does not include the frame request.

## Native MCP lab

`blood build vloodx.lab.main --release -o build/vloodx-lab`
runs the native MCP server standalone. It exposes one tool
`vloodx_lab` with op reset/resolution/step/erase/paint/inspect/snapshot/effect/stop_effect/throw/drop/ripple/cut_column/resistance and the micro operations in agent/mcp/README.md. Reset requires
scenario 0..17; step 1..5; erase radius 0..3; coords bounded by world; material
1..12. Changes affect only the ephemeral world, never project files.
The original read-only `vloodx-mcp` server remains available for isolated
2D scenario calls.

## Evidence

`scripts/verify-lab.py` tests the six original scenarios and rigid replay with real native MCP calls:
252 steps, dense/optimized exact raster parity, matter conservation, edit
and new stable ID, removing support from a voxel bridge, and input rejection.
The bridge fixture records 1,734 voxel transfers on its first unsupported
step after 70 individual editable cells are removed, with no spontaneous
loss of remaining material.


## Native forces and object contact

- **Hand** is the default voxel tool. Drag a cube onto another surface.
  Blood checks its identity, clearance above it, travel across the grid
  and the descent before committing. Blocked moves leave the world intact.
  **Move** or Shift-drag pans the camera.
- **Prism burst**, **Storm vortex** and **Living fountain** use impulses,
  tangential wind and upward force. The solver handles travel and collisions.
  The force counter measures inputs, including attempts that lead to contact.
- Hurricane, earthquake, tsunami and firestorm apply simplified wind,
  ground impulses, water momentum and heat/updraft respectively. Different
  fields overlap. Repeating a sustained field refreshes its duration.
  These are game forces without calibrated disaster prediction or combustion.
- Coastal swell starts with balanced height differences and momentum.
  Boundary stress continues driving waves during Play. WebGL samples native
  surface slopes for reflection and foam. Pausing freezes the surface.
  [Initial coast](evidence/swell-start.png) · [After twelve steps](evidence/swell-end.png)
- **Micro glass workshop** and **Micro ceramic vase** store the intact object
  as a group of original identifiable cells. An atomic grid translation moves
  the whole assembly, then a blocked translation releases the originals as
  independently moving fragments. Fragments inherit the assembly velocity. No cell is
  replaced, duplicated, or converted to a different material.
  Voxel modes are 0 normal, 1 intact assembly, 2 loose fragment.

The 1 px control changes display scale, not the physics; zoom and Fit permit
inspection of individual cells. A 2D cell spans one device pixel in that mode;
an isometric top face has one device pixel of projected horizontal width.
Atmospheric wisps, trails, glows and sparks are cosmetic browser layers keyed
to native event state; they do not participate in collision and are not counted
as simulated voxels. Renderer selection, Focus and grid controls are explicit.

Tests can be repeated using `scripts/validate.sh`: 27 Blood tests,
252 original lab comparison steps and 760 additional effects/assembly/throw
steps. Native cached and dense traces are identical for all compared states,
including material conservation and object IDs. See
[effects measurement data](../benchmarks/results/m2-effects-2026-12-29.json).

## Matter Lab 0.3: physics correctness

- Persistent reciprocal authored bonds, not automatic attachment by adjacency.
- Unanchored bonded islands transition to loose rigid material cells. Stable IDs,
  fixed-point linear velocity and subcell remainders, gravity, occupied-grid
  sweeps, material rebound and damping. This is translational game-cell physics,
  not a general rotational rigid-body, calibrated stress or fluid solver.
- Point-like game marker records first observed grid contact, or a miss;
  visual choreography consumes that event. No real-world weapon model.
- Scene 12 is a regression fixture with three independent adjacent pixels
  that fall from a column, while an actually bonded beam remains attached.
- Native diagnostics report released, loose, airborne-loose and contact ID
  separately. The browser has a fixed clock with capped catch-up.
- See [engine research playbook](physics/ENGINE-PLAYBOOK.md) and
  [visual target](VISUAL-TARGET.md).

## Matter Lab 0.4: finer worlds and explicit physical scale

- Caribbean coastal plaza: 192 × 128 × 40, 139,796 occupied cells.
- River highlands: 144 × 96 × 72, 197,638 occupied cells.
- Calibrated cube workshop: 48 × 36 × 32. Individually identifiable stone,
  glass and wood cubes fall, a separate cube slides, and a cube lands on
  another cube. These are ordinary game-physics fixtures.
- The three new scenes select 0.25 m cubic cells and a 30 Hz native tick.
  Fixed-point acceleration approximates 9.81 m/s² using 11 or 12 subcell
  units per tick, with a deterministic fractional carry over 625 ticks.
  Gravity is independent of material. Ground friction uses a bounded
  tangential deceleration proxy (coefficient 0.5); restitution coefficients
  remain illustrative game-material values. The profile removes automatic
  downhill sliding for a supported cube. Earlier scenes retain their
  unitless game timing and artistic behavior; no real-world calibration
  is claimed for them.
- Tests check half-second free fall against the analytical distance within
  grid quantization, equal acceleration for unlike materials, stable
  stacking, sliding to rest, no spontaneous creation or loss of matter.
- Blood extracts the exposed face mask. The native renderer reads masks
  directly and resolves color and picking against the same depth buffer.
  Fixed-point cell coordinates remain the authoritative physical state.
- Water lateral transfer requires a loaded column, with corner blocking;
  the fountain pump runs continuously until stopped. Whole-cell water
  equilibrium is a cellular approximation, not Navier–Stokes.

Limitations: no continuous rotational rigid-body solver, angular inertia,
density-dependent 3D impulse exchange, calibrated pairwise friction,
deformable stress, or continuous fluids. Geometry remains stylized; the
quarter-meter scale is separate from the projected screen-pixel size.

## Matter Lab 0.5: microscopic material editing, water and weather

- Choose **Settings → Fine cubes · live** to keep the landscape dimensions
  fixed. Each 25 cm base block supports 1–10,000 subdivisions per edge.
  Choose 25 for 0.01 m or 2500 for 0.0001 m fine cubes. A uniform block uses one record. Individual edits
  allocate sparse exceptions. Compatible subdivision changes preserve the scene.
- Select **Microscope** and click a block to link the current world. Each
  native slice contains up to 100 × 100 cells. At 1000× choose X and Y ranges
  and a layer from 0 to 999. Click to paint or erase one fine cell.
  The native main view resolves bounded edits through 16×. The separate
  grain test keeps its original scale.
- Native water stores signed surface displacement and edge momentum.
  Conservative pairwise flux, damping, reflecting dry/solid boundaries and
  gravity-driven flow produce evolving waves. Only the connected seaward
  boundary receives initial swell. Use **Ripple water** to disturb still water.
- Coastal architecture has varied roofs, balconies, masonry, wooden
  waterfront structures, paving, planted areas and market details. River
  highlands has more varied terrain strata, forest, field walls and a
  smoother river. These are actual occupied native voxels, not textures.
- Up to 16 showers can deposit atmospheric water concurrently.
  **Cut column** removes material and wakes the affected structure.
- **Micro lab** is a separate native 2.5 mm grain workshop. Activated individual grains move through contiguous fine cells under fixed-point gravity at 240 Hz, stop on occupied material, and conserve occupancy; up to 10,000 may be activated in the bounded fine solver. The vertical slice is rendered from native state. It is not linked to coarse-world edits.
- Tidal archipelago provides broad ocean wave surfaces, rocky islands, beaches, native foliage and a lighthouse.
- Full-world fine-scale independent collision, rotation and fracture are
  not implemented yet. Sparse logical resolution is distinct from active
  physics and visual detail, so the lab reports them separately.

Validation includes exact one-microcell edits, slice isolation, occupancy
accounting, time-varying volume-balanced native waves, basin boundaries,
weather identity conservation and native landscape benchmarks.

### Linked refinement

Opening the microscope now links sparse detail to the current world until reset.
Coarse transfers carry local overrides, erasures discard the selected block,
and an air block containing fine material rejects whole-block insertion.
Partial carvings retain the coarse collision envelope. The main view shows
coarse geometry only. Use Shift-click on a face to open adjacent air, paint,
then Alt-click the painted cell to activate vertical gravity. Close and step.
Each coarse tick advances eight fine ticks. Sleeping grains retain their IDs
and recheck support on changes. Reset clears all IDs. The separate workshop
still runs independently. The 10,000 grain budget includes sleepers.

### Lake spillway (scenario 17)

Press Play to drain the upper lake over stepped bedrock into the dry plain.
Flow resistance enables whole-parcel transport in any voxel scene. Reset to
restore scene defaults. Gravity takes precedence over lateral head. Each
horizontal move traverses one empty face neighbor. Credit accumulates from
the submerged depth and open drop, while drag limits travel on flat ground.
Resistance 64..1024 is a dimensionless game coefficient, not measured viscosity.
Surface waves remain a separate volume-balanced displacement field.
Bank erosion enables this flow and transfers at most one adjacent bonded
turf cell per tick into a vacated channel as loose matter. It preserves the
soil ID and does not estimate physical sediment loads. Ordinary storms and
fictional effects remain authored movements.

## Matter Lab 0.6 rendering and diagnostics

Coastal plaza now includes an editable portico, tiled canopy, cypresses and
striped quay shades. WebGL adds procedural tile, wood, glass and masonry
patterns. Both views sample one directional light ray per surface cell
from the received occupancy. Shadow edges are voxel approximations. Water
color reads depth, shoreline neighbors and the native displacement gradient.
The CPU reference checks geometry without the shader textures.

The lab counts native surface cells, rebuilt 8³ tiles and submitted faces
separately. GPU draw uses the optional WebGL2 disjoint timer extension and
excludes upload and presentation. A dash indicates no valid sample.
Unchanged land vertices stay resident during wave-only redraws.

Actual Chrome captures from the native lab show the [market](evidence/market.png),
[rolling workshop at tick 60](evidence/rigid-60.png) and
[spillway at tick 100](evidence/flood-end.png).

## Controls and settings

**Drop bomb** sends one arcade prism down a visible column near the center.
**Aim bomb** arms the pointer for repeated targeted drops. Click a voxel to
choose its column. Escape cancels aiming. Stop FX cancels an in-flight prism
and pauses playback. Native contact chooses the first occupied cell. A
completely empty column is a miss. The base layer remains fixed. The
native solver supports 64 simultaneous drops. Each applies a fictional
impulse at contact. Gravity and swept collision determine travel.

Settings saves the cube edge, gravity, sun shadows and
play-after-edit preference in this browser. Changing **World scale · reset** or the gravity profile
rebuilds the scene and discards its edits. View settings leave material edits intact. The edge changes
world dimensions and calibrated loose-body gravity at fixed cell count.
Custom base edges span 0.0001–1 m in 0.0001 m increments. The ruler
and material shading use the native edge. Fit frames the entire extent.
Use subdivisions to increase logical density at constant world size. The separate grain test remains at
2.5 mm. Playback rate changes wall-clock pacing. It does not recalibrate
gravity, the grid transport rules, arcade effects or the rigid SI workshop.
Select Scene default to restore each scene's original clock and scale.

Run `node scripts/browser-controls.cjs PORT` with Playwright and Chrome on
a disposable Matter Lab and `node scripts/browser-physics.cjs PORT` on the
separate reference lab. Both reset ephemeral worlds. The controls test
delays one step and verifies that drop, stop and reset still arrive in order.

[Settings screenshot](evidence/settings.png) · [Native prism impact](evidence/impact.png)

### Environment tools

Flow centers an 8 × 8 native hydro patch. The plaza and river start with
one patch each. CFD projects velocities on a fully wet, level patch using
periodic boundaries. A dry or stepped patch keeps shallow flow. The hydro
predictor uses CFL-limited time and feeds conservative Q8 surface transfers.
Existing parcel transport handles falls and wetting. This is a local coupling
approximation with separate solver clocks. The indicator shows actual steps.

Rain supplies an accelerated 40-step weather front across eight columns.
The atmosphere starts saturated. Deposits enter column storage, soil pores
and then whole water parcels. Moisture follows soil identity and reduces
effective friction under bank shear. A released voxel uses grid contacts.
This is a granular contact approximation. The full sphere solver remains
available in the reference lab.

Freeze, Thaw, Vaporize and Condense impose local enthalpy conditions.
Water retains its identity. Ice falls vertically, vapor rises and liquid
resumes transport. The last brush location exchanges heat with nearby soil
and water for 120 steps using representative equal-mass samples. This
does not model steam pressure, expansion or vapor mixing with the weather
front. Storm inventory and thermal parcel phases are tracked separately.

## Water contact and resting material

With playback enabled, paint a brick directly on open water in the coastal
plaza. After release it sinks, exchanging places with liquid parcels.
Wood and leaves can rise through water. Ice blocks the exchange. The
metric solver approximates full immersion when liquid is directly overhead.
It uses effective body/water density ratios of 0.6 and 2, fixed-point
acceleration and dissipative drag. These are two gameplay classes. The
model has no fractional submerged volume, torque or calibrated drag law.
Whole-cell exchanges retain parcel IDs, heat, moisture and carved detail.

In optimized mode a stable grid can report zero motion visits while the
surface waves continue. Material edits, support loss, impulses and phase
changes wake the grid. Linked grids wake on fine revision changes. The fine scheduler and
hydraulic transport with viscous credit keep their own motion checks. Full traversal remains
available to compare results.

### Hand and weather controls

Free air is the default hand mode. Drag vertically to lift the grasped
point, horizontally to translate across the view, and use the wheel during
a grab to shift depth. Escape abandons the pending edit. Release rounds to
the nearest grid address on that plane. Blocked paths and out-of-world
releases are rejected. With play after edit disabled, Step or Play starts
the fall. Choose Place on surface for the previous explicit placement mode.

Scene rain uses an accelerated external dose of a quarter parcel (minimum
1 nL) per sample over a stratified grid up to 8 × 8. Local rain keeps
the warm-rain model on a separate brush. Breeze drives exposed water and
reports air samples without detaching solids. Sculpt / erase permanently
removes the selected material for this session until scene reset.

### Native resolution and verification

**Fine cubes · live** under Settings changes Blood material storage without
resetting the scene, camera, parent IDs, simulation tick or prior compatible
edits. The scene clock pauses while the dialog is open. The default 25 cm
parent supports 62.5 mm at 4×, 31.25 mm at 8× and 15.625 mm at 16×.
The plaza stays 48 × 32 × 10 m. Open the microscope, paint a patch or erase
a fine cell and close the dialog. A 4× exception becomes 64 entries at 16×.
Coarsening requires each resulting group to be homogeneous. Non-integer
ratios with existing exceptions, grain identity conflicts and quota overruns
leave the old world intact. World scale and gravity remain a distinct reset.

**Surface LOD** sets the maximum uniform surface subdivision. Adaptive
16× uses 4× below four projected half-width pixels per parent and 8×
below eight. Zoom changes projected width. It never changes stored pitch.
Material relief, window bars, leaves and roof tiles are derived geometry.
Edited blocks through 16× sample the actual linked material grid even
when the uniform LOD is lower. At most 256 in-view edited blocks are
resolved per frame in lattice order, with up to 4,096 scratch bytes per
block reused sequentially. The other blocks use coarse occupancy.
Above 16× the microscope presents exact edits. Coarse collision envelopes,
hand selection and world sculpting still address parents. Only activated
air grains have independent fine gravity and contacts. The 2D workshop,
microscope and planar rigid view have separate presentation paths.

There are at most 1,048,576 chunk records and 1,048,576 exceptions per
grid, plus up to 10,000 tracked grains. Regridding briefly holds both
grids and key lists until the new grid is accepted. These are count limits,
not a byte cap on hash-table overhead. Support edits flag a sleeper check
before the next fine substep, across every chunk. Deleted air keys vanish
from the next native scan. A revision counter survives empty chunk deletion. Changed revisions invalidate the solid layer. A
complete depth/owner rebuild and comparison against prior pixels clears
deleted faces, including the last edit at a coordinate. No PR #5 chunk
version or wake behavior is assumed.

The HUD distinguishes occupied cells, candidate surface cells, submitted
faces, detail faces before depth rejection and final visible pixels.
Reused layers carry their original submission counts. The framebuffer is
bounded to 1.2 million pixels. A stationary scene retains at most
one solid color/depth layer plus liquid indices. The incremental stream
keeps one previous packed pixel buffer. Each color/owner or depth array
uses eight bytes per pixel in Blood. Camera changes invalidate the layer.
Moving or linked scenes may require full geometry work every tick.

**Chrome evidence** from the real CPU render path is available for the
[same camera at 1×](evidence/native/base.png) and [4×](evidence/native/fine.png),
the [full plaza](evidence/native/fine-fit.png), [release](evidence/native/release.png),
[rest](evidence/native/rest.png), [rain](evidence/native/rainAll.png)
and [breeze](evidence/native/breeze.png).

Run the browser checks only against a newly started disposable studio.
Both commands reset the scene and the quality test changes material.
Use an unused port and verify the server started successfully.

```sh
node scripts/browser-quality.cjs PORT
node scripts/browser-stream.cjs PORT
```

### Living fountain

Scene 09 starts with 1,147 parcel volumes over 697 wet columns. The
native closed-basin model keeps integer parcel identities plus signed
volume corrections in 1/256 cell units. Neighboring supported columns
with overlapping wet intervals exchange equal and opposite flux driven
by total head. Pressure uses gravity, step duration, pitch and depth with
a bounded coefficient and damped momentum. A central pump redistributes
volume from neighboring intakes. After motion decays, a connected-component
hydrostatic solve distributes residual integer units at rest, preserving
the component sum. Dry faces reflect. Whole parcels handle falls and
entry into dry cells. Fractional exchange is bounded by the top parcel
and one cell of headroom. This is a shallow approximation for the
fountain, with separate parcel transport in the spillway and boundary
waves at sea. It does not model arbitrary 3D liquid breakup.

Native tops lie at the total column elevation. Vertical faces close wet
steps and exposed shores. Gradient normals drive Fresnel blending and
Snell refraction. Rays sample solid pigment at half-cell intervals for
up to 12 cells. Sky radiance and attenuation are approximations. The
floor inlay is editable material. No clock enters the optics. See
[rest](evidence/native/pool-still.png) and [pump disturbance](evidence/native/pool-flow.png).

### Standalone sparse chunk contract

The separate `vloodx.chunks` API wakes an edited resident chunk and
resident face neighbors across touched 16-cell seams. Granular activity
has its own cell worklist. A renderer must compare `stats.dirty_version`
with its last synchronized epoch. On change, reconcile coordinate keys
against `resident_chunks`, evict missing keys and remesh changed chunks
and their face neighbors, including neighbors of deletions. The sorted
resident list includes sleeping chunks. An empty in-bounds coordinate
returns dirty version zero, so polling just the active list is insufficient.

### World library and integrated verification

The World Library opens on five landscapes and separates thirteen focused labs. Seventeen thumbnails are captured from idle native Blood frames, then cropped for navigation; the planar rigid workshop is explicitly labelled as a separate presentation. The thumbnails do not substitute for the live scene. Use the six accessible tool slots, keys 1–6, period to step, and Space to play/pause. On mobile the tool belt remains touch-sized.

Run `python3 scripts/verify-unified-world.py` after building the native lab to exercise the same coastal world without resetting it between gravity, resolution, waves, thermal phase changes, atmospheric sampling and microcell edits. Run `node scripts/browser-unified-world.cjs PORT` only in a disposable lab; it checks the actual browser framebuffer, filters, keyboard and mobile controls. See [v0.7.0 integrated verification](evidence/2026-12-29-v070-integrated/README.md).
