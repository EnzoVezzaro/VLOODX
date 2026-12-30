# Fractional dry-cell wetting: native authority design and acceptance gap

Status: **bounded supported shallow owning World and experimental host adapters**. The original isolated research and native-only acceptance stages below are historical; the current admitted C, MCP and CLI contract is documented in [NATIVE-SHALLOW-HOST.md](NATIVE-SHALLOW-HOST.md). Existing ordinary grid authority at
`a4463a7` could not represent positive water volume in a completely dry cell.
This is separate from the existing supported wet-column Q8 cavity refill and
from finite whole-parcel spillway routing. A rendered surface extension must
not be reported as an independently occupied liquid element.

## Existing authority and why a local patch is unsafe

- `voxel.blood:Voxel` stores material, mode, stable ID, motion, heat and
  moisture, but no occupied liquid volume. `put` creates one whole cell and
  one ID; `erase` removes a whole cell; `transfer` demands material zero at
  destination and moves the complete source cell/identity. `parcel_nl`
  returns a fixed native pitch cubed. A fractional liquid cell accepted as
  material 3 would currently be treated as having a full parcel volume.
- `voxel_water.blood:WaterField` stores signed Q8 height displacement and
  edge momenta. Existing `water_refresh` discovers actual exposed liquid
  voxels; `wave_connected` requires both wet columns; `wave_transfer` moves
  a signed correction between those existing columns. A dry column has zero
  surface, zero displacement, no actual water ID, and no wet interval.
  Its nominal volume cannot become positive through that path.
- `dynamic_move` moves whole parcels by gravity/fall or overlying whole-cell
  pressure. A supported one-cell layer has no such overlying load. Enabling
  unqualified sideways whole-cell swaps would churn the empty location,
  not create a conserved fractional film.
- `voxel_optics:head_at` and raster top owner use an actual exposed
  voxel/index. `at`, C/MCP material/ID queries, collision admission,
  phase/thermal accounting, checkpoint and streaming all still depend on
  discrete occupancy. A visual-only wet patch or synthetic water ID would
  make these disagree.
- `voxel_mixed:mixed_eligible` refuses nonzero Q8 heights/edge momenta,
  basin-mode, open-sea, linked and weather/flow states and unsupported
  authored solids; `migrate_mixed` imports each whole water parcel then
  retires the entire grid. The existing particle mixed solver is not a
  fractional cell occupancy representation.
- `vof_water_tank` has actual volume fractions and pressure projection
  in an independent analytic tank; its cells do not yet participate in the
  owning ordinary grid, arbitrary solid boundaries, grid selection, or
  root parcel lineage. Geometric VOF/dual momentum primitives are useful
  later, but running that tank next to the current grid would duplicate
  physics authority.

## Minimal admissible owning implementation

Add a *versioned, bounded, explicitly selected* supported shallow-water
authority to the existing native World. Initial gate is a small finite,
flat-bottom supported basin with static impermeable walls/obstacles and
water only; not ocean, falling fluids, weather, active phases, linked
microgeometry, or arbitrary moving bodies. Keep actual grid solid storage,
but **retire all original liquid Voxel slots, their dynamic worklist entries,
and their old WaterField pressure evolution** on a single valid migration.
Only the new fractional authority may evolve water volume. This is one
owning World and one liquid authority, not a decorative overlaid solver.

1. Admission: initially accept only ordinary liquid mode 0, stable full-cell
   water IDs, exact zero legacy Q8 height and edge momentum, supported
   shallow geometry, no active linked/phase/thermal/weather fields. Every
   original water identity contributes exactly Q integer volume units
   (e.g. 256 per cell for first exact gate). Prevalidate all cells and bounds,
   allocate replacement and lineage, then commit; all invalid imports leave
   the legacy checkpoint byte-identical. A previous Q8 offset does not
   encode original donor lineage; do not invent it during migration.
2. Fractional cells store integer volume 0..Q in actual open native cells,
   plus face connectivity and material/solid capacity. Sum of root fragments
   equals each cell volume. Full water parcels enter as one root fragment,
   preserving root identity. A partial transfer splits a fragment physically:
   old surviving part keeps its ID and new fragment receives a new monotonic
   ID with explicit root ancestry. Whole-fragment transfers retain its ID.
   Merge/recombine only with explicit retired-fragment/lineage accounting.
   No new root water identity exists absent explicit external injection.
   Bound fragments/storage and reject or reduce a transfer before mutation
   if capacity cannot accommodate its exact lineage.
3. Conservative ordinary hydrostatic flux across actual open *shared faces*:
   pressure head derives from occupied volume, bed elevation and SI gravity;
   transfer q is bounded by donor mass and receiving capacity. Stage all
   flux/lineage changes simultaneously with deterministic tie-break and a
   signed rounding ledger. The first fixture may validate a bounded
   hydrostatic relaxation only, explicitly not calibrated transient CFD.
   Add dimensioned timestep/viscosity/CFL/velocity transport in the next
   step using existing VOF geometric/momentum components; preserve exact
   mass conservation.
4. Solid contact is not just raster occlusion: capacity is zero for an
   occupied impermeable solid; a wall has zero normal transport. Removing
   or lifting a supported obstacle opens real empty capacity without
   inserting water. Any later solid insertion/displacement into wet cells
   must stage conservative volume routing and contact state or reject
   atomically. The first gate should reject unsupported moving-solid
   dynamics; it can allow the simple transactional lift to a dry supported
   position needed by the acceptance case.
5. Selection/rendering/measurement are from this same authority. A cell
   inspect reports actual volume, material, fragment lineage IDs and solid
   contact; an old singular-ID API must reject multi-fragment ambiguity or
   have explicit new semantics, never choose a fake representative. The
   raster uses actual occupied interval geometry (fractional height on a
   flat supported bed), actual owner index and native depth; ray selection
   returns that material/cell and its real fragments. Cells with zero
   volume remain air for contact/query/raster. Native optics sample actual
   wet geometry. A solid placement consults this authority and cannot treat
   a fractional wet cell as geometrically empty.
6. Persist complete fractions, fragments/root ancestry, clock/flux/rounding
   state, material/solid fields, mass/edit ledger, and allocator in a new
   explicit checkpoint variant. No hidden legacy liquid cells or old
   surface authority serialized. Restore validates cell capacities, IDs,
   fragment sums, exact per-root and total mass, contact boundaries and
   clock, before atomically swapping the live World. Prior checkpoint
   schemas and old supported-column behavior remain unchanged.
7. Public API exposes exact volume and lineage (not just material count);
   capability discovery advertises supported static shallow case and
   rejects unsupported fluid/solid/thermal operations while inactive or
   out of domain. Add C/MCP/raster parity, then integrate with larger
   solver only after qualification. Existing standalone mixed and VOF
   authorities remain distinct until a real atomic migration/coupling gate.

## Concrete tiny acceptance matrix

Ordinary 7×5×5 grid; impermeable walls surround a 3×3 supported pool on
a flat floor. Interior liquid begins at z=1 with full cells. One external
dry pocket lies behind the sealed wall. Two independent cases:

- erase exactly one center water parcel in nine;
- begin with center occupied by impermeable stone, lift it to a supported
  dry position outside the basin.

Both have exactly eight full-parcel-equivalent remaining volumes, or
2,048 Q8 units, in nine available cells. No water is added by either edit.
At hydrostatic equilibrium, each open cell (including the previously
dry center) must contain 227 or 228 Q8 units (total exactly 2,048).
The exterior sealed cells must retain zero volume. The remaining original
root IDs and their total lineage mass must be conserved, although physical
split fragments may receive explicit new IDs. The removed ID never returns.
The obstacle identity moves once; no matter overlaps the wet capacity.
No unstable whole-parcel migration through the wall. Exact deterministic
checkpoint+restore continuation and C/MCP/inspection/native raster
ownership must agree; malformed lineage/capacity/overlap or unsupported
solid insertion must leave prior checkpoint unchanged.

Current native characterization executable:

```sh
blood build vloodx.native_fractional_dry_audit.main --release -o build/fractional-dry-audit
build/fractional-dry-audit
```

It checks actual legacy state, surviving root IDs and volume residual for
240 normal ticks after edits, and reports `fractional_wetting_pass` from
the center's actual native column/occupancy. A zero bit is an intentionally
visible unmet physical criterion, not a passing feature test. The executable
is not a production solver and must not be used to claim fractional wetting.

## Isolated native first gate

`vloodx.shallow_fractional.World` is an actual separate bounded research
volume authority, not instantiated by Vloodx's owning grid, SDK, MCP,
Matter Lab, or renderer. It has a single implicit flat support plane,
2–16 cells per axis, static impermeable solid cells, integer Q8 water
volume derived directly from live fragment records, and no duplicate
whole-water array. A full insertion creates an original root. Partial
face exchange creates a distinct fragment only when a new root-cell
contribution is actually stored, while the original root mass remains
accounted. Reunion records retired fragment and successor. Manual removal
updates the root removal ledger. Ordinary stone lift to dry supported
capacity preserves the stone ID; insertion or lift into a wet destination
currently rejects atomically rather than silently displacing/deleting water.

Each bounded relaxation sweep operates on an isolated candidate, performs
only face-connected conservative exchanges, validates the complete actual
state, then commits. Integer residual gradients are resolved conservatively
by a one-Q unit relay along actual open faces; this is a discrete hydrostatic
relaxation, not a calibrated time integrator or transient flow model.
Selection reports the actual cell volume, root fragments and occupied
vertical interval relative to the flat support; integration with existing
native raster/geometry-query and owning world clock remains open.
Checkpoint has explicit variant, hash, validated fragment/retired identities,
global and per-root mass, solid exclusion/capacity and exact continuation.

Reproduce native research qualification:

```sh
blood test -k 'native bounded shallow fractional' --engine native --release
blood build vloodx.native_shallow_fractional_audit.main --release -o build/shallow-fractional-audit
build/shallow-fractional-audit
```

Do not ship this as a second active water simulation or claim the existing
grid dry-cell hole is fixed until an atomic owning migration, native frame/
selection/contact integration and external interface tests have qualified.

### Owning-world integration map (next gate, read-only assessment)

The first integrated mode should use `World.shallow` plus an explicit mode,
with the actual old grid as sole static-solid/terrain authority. The shallow
model's obstacle IDs are a derived capacity index, not a second independently
mutable solid world; only owning edit transactions may change it, against
actual grid geometry. Preserve real existing solid material IDs, heat and
roles in the grid; the research model currently labels its generic solid
capacity as material 1 and must not substitute that for actual materials.

- Construction/migration: extend `voxel.World` initialization; build
  the complete candidate from a protected direct grid checkpoint, sorted
  existing root IDs and actual layer obstacles. Validate uniform supported
  flat bed, static solids, no unsupported state, zero Q8 displacement and
  momentum, and reserve the global ID allocator beyond every actual grid ID
  (including floors/walls outside the layer). Retire old liquid cells,
  dynamic slots, old WaterField and its evolution in the same atomic
  commit. Validate actual static solid capacity against the derived mask;
  do not expose independent shallow solid edits for an owning instance.
- Edit/state dispatch: `voxel.put`, `erase`, `carry` and `step` need an
  early owning-mode branch before their old lattice mutation logic. Do not
  run old liquid gravity, hydraulic, phase, thermal or Q8 pressure paths.
  First mode supports explicit fractional removal and transactional
  static obstacle lift only; all other unsupported mutations fail closed.
  Lift must preserve source solid ID/material and update the actual grid
  support/bond/cache state plus derived capacity in one validated candidate;
  no unsupported body integration or partial overlapping writes.
- Query and capabilities: `voxel.at`, `host_grid_active`,
  `host_material_at`, `host_world_contract`, `snapshot` and
  `geometry_query` require mode-aware semantics. Ordinary single-voxel
  material/id is not sufficient for shared lineage. New explicit fractional
  inspect gives exact volume, root/fragment identities, and actual occupied
  interval. Legacy mutation and ambiguous identity queries reject. Aggregate
  counts must distinguish solid bodies, wet cells, original roots and
  fragments rather than reuse old `live` semantics blindly.
- Native geometry: `voxel_raster:base_layer_mode`/draw cell and
  `raster_buffer`, `voxel_optics:head_at`, and `voxel_query:geometry_query`
  need an explicit fractional layer representation: wet interval from
  actual volume/bed, original solid geometry from the grid. Mark changed
  capacity/volume columns in the real native mesh/raster invalidation path.
  Native depth/selection identifies the real fractional cell; inspect then
  reports all actual fragments. Do not paint water into empty volume, and
  do not make fractional water opaque solid collision geometry.
- Persistence: `save_world`/ `load_world` dispatch an explicit new owning
  checkpoint variant with grid solids, exact shallow checkpoint, actual
  global allocator/clock, original grid dimensions/pitch and current edit/
  removal ledger. Validate zero old liquid cells and Q8 state, corresponding
  solid masks and stable IDs with no cross-representation overlap. Reject
  edits/migration/checkpoint admission atomically if any invariant fails.
  The relaxation tick is algorithmic, not calibrated simulation time; mode
  metadata must not claim 30/120 Hz physical dynamics before a dimensioned
  transport solver is established.
- Public C/MCP and Matter Lab: add capabilities and operations only after
  owning native erase/lift, selection geometry, solid exclusion, native
  frame and fresh checkpoint parity pass. Ensure default ordinary grid
  remains unchanged until the user explicitly chooses supported migration.

### Private owning conversion and geometry proof (not public)

On native source `532137a`, the isolated research patch implements a
private owning mode and an actual atomic conversion using the existing
`voxel.World`. Ordinary legacy checkpoint bytes remain unchanged. Admission
requires a supported z=1 layer on an actual complete static floor, small
bounded dimensions, ordinary static solids and ambient ordinary water,
no legacy Q8 momentum/pressure or active weather, linked/phase/thermal
state. Unsupported admission leaves the exact preexisting legacy checkpoint
unchanged.

The native conversion stages the original grid and actual model before
commit. It removes every old water voxel, legacy dynamic entry/slot and
surface-wave state; actual static solids remain in the grid. The new
fractional model holds the sole water volume/lineage and an immutable,
validated solid capacity index. The actual global allocator is reserved past
all original IDs, including non-layer solids, and advances with physically
split fragments. The model and owning grid allocator agree on restore.
No water source is created. Private erase removes actual fractional volume;
private supported static lift preserves the real solid material and ID in
the grid, updates bonds/capacity transactionally, and rejects a wet target.
A future wet solid displacement still needs a real conservative contact
transaction.

Private cell inspect reports actual material, exact volume, all fragment
lineages and occupied interval. Private downward ray and native proof
film intersect/render the same physical interval using ordinary native
depth/owner machinery, with a deliberately simple flat water pigment
(no production optical quality claim). In the tiny test, the ray switches
from the original actual floor to the new actual occupied water interval;
the visible top pixel uses the actual fractional cell index, not a fake
voxel ID. Tall walls occlude it correctly; the proof camera uses a shallow
wall to expose the target. Private checkpoint contains exact static grid
and actual fractional state, with duplicate ghost water, capacity/identity,
allocator and clock validation. Corrupted private packets reject. The
owning physical World clock does not advance during quasi-static
relaxation; the explicit research relaxation counter does.

Native legacy `at`, public host capabilities, normal step, frame/picking,
and public checkpoint entry points fail closed for this private mode.
It is not selectable via scenarios, Matter Lab, C/MCP, generic
`load_world`, or public normal timestep. No private checkpoint is admitted
through generic public `load_world`. The private audit is a standalone
test executable, not a second live physics solver.

Reproduce:

```sh
blood test -k 'private owning shallow' -k 'native bounded shallow fractional' --engine native --release
blood build vloodx.native_shallow_owning_audit.main --release -o build/shallow-owning-audit
build/shallow-owning-audit
```

The exact native ordinary fixture measures center=228 Q, occupied
top=0.1890625m, downward ray entry=0.2609375m from z=0.45m, native
pixel owner=208 and depth=6.954890295783967, legacy water slots=0,
global allocator 93→109, eight original roots with 2,048 total Q and
exact private checkpoint after 256 algorithmic relaxation sweeps.
The physical World tick stays at zero. Raw native trace:
`benchmarks/results/cloud-shallow-owning-first-gate.txt`.

**Next gate**: define dimensioned unsteady supported fluid timestep and
momentum law; only then advertise correct native Hz and wire the actual
owning scheduler. Extend native water optics and real frame transport,
selection/geometry/material APIs, exact wet-solid displacement/contact,
global mass/phase/thermal restrictions, and public checkpoint roundtrip with
C/MCP parity. Preserve old grid behavior on unsupported migration.
No public product or scene fix is established by this private result.

### Private dimensioned transient gate (separate from hydrostatic relaxation)

The private owning mode has an optional explicitly selected unsteady
flat-bed shallow-water dynamics authority. Actual volume/lineage remains
the same `shallow_fractional.World.fragments`; dynamics stores horizontal
SI momentum per open cell, exact rational 120 Hz clock, per-face Q8 flux
rounding debt, and wall impulse ledger, **not duplicate water mass**.
It cannot be selected after quasi-static relaxation, a nonzero previous
physical clock, or unsupported migration. Starting from the admitted
tick-zero state, each successful owning transient step advances the actual
private World tick by one and its separately validated momentum clock by
one. Public normal `step` and advertised capabilities still reject the
private mode.

Water density 1,000 kg/m³, gravity 9.81 m/s², cell pitch from native metric
grid, depth from exact occupied volume. The plane-face numerical flux uses
the first-order depth-averaged shallow-water Rusanov mass and momentum
conservation equations, hydrostatic pressure and gravity wave speed.
Volume flux is quantized to actual Q8 fragment transfer with signed
rounding debt and deterministic old-donor/receiver capacity budgets.
Each nonzero transfer traverses an actual open shared face and retains
root lineage. At a wet/dry face the momentum flux is scaled to actual
quantized mass, so rounded-zero wetting produces no dry momentum.
Wet/wet momentum flux includes the correction for actual mass transport.
A fully dried cell projects residual momentum only to an actual wet
recipient of its local mass flux or rejects the candidate. Closed faces
have zero mass flux, nonnegative reflecting normal pressure/damping and
explicit wall impulse accounting; no tangential wall force in this setup.
The total horizontal momentum minus wall impulse remains zero to numerical
tolerance, from a zero-momentum initial condition.

The admitted rate is exactly 120 Hz and bounded by CFL <= 0.45 with
supported pitch 20–400 mm. A slower unsafe request, invalid state,
identity exhaustion or rejected candidate cannot advance either mass,
momentum, residual, wall or clock state. The native algorithm stages
and validates the complete candidate before commit. The separate private
owning checkpoint variant 2 stores exact mass/lineage, actual static
solids, momentum/debt/wall state and the physical clock; variant 1 remains
the previous private quasi-static checkpoint bytes. No generic public
checkpoint is admitted for this mode.

Actual finite ordinary lake-at-rest and closed gravity-release fixtures,
plus both owning ordinary erase/lift cases, validate the first bounded
transient gate. A dry target becomes truly wet from actual face flux,
seal stays dry, solid identity is preserved, and private ray geometry
uses the actual instantaneous occupied interval. No post-start solid
lift or water erase occurs yet: that requires a real swept/dimensioned
wet-solid contact and momentum/volume transaction. This limited
flat-bed one-layer law uses Q8 volume and bounded capacity/flux limiting;
it is not qualified arbitrary free-surface 3D CFD, calibrated dam-wave
arrival speed, varying bathymetry, turbulence, wetting films below 1/256
cell, or production rendering/performance.

Reproduce:

```sh
blood test -k 'native dimensioned shallow transient' -k 'private owning dimensioned shallow transient' --engine native --release
blood build vloodx.native_shallow_transient_audit.main --release -o build/shallow-transient-audit
build/shallow-transient-audit
```

Actual native measured result (100 mm pitch, one second = 120 steps):
- Uniform 16 kg lake: exactly zero horizontal momentum, kinetic energy,
  wall impulse and volume flux; 4,096 Q conserved, potential 7.848 J.
- Closed ordinary gravity release: all 3,072 Q / 12 kg conserved;
  initially dry downstream cell 3 reaches 10, 111, 124, 145 Q at
  ticks 1, 30, 60, 120; farther cell 5 reaches 167 Q at tick 120.
  Momentum x at tick120 -0.6905009992815538 kg·m/s, summed wall impulse
  -0.6905009992815677 kg·m/s, residual 1.39e-14 kg·m/s.
  Potential+kinetic decreases from 5.886 J to approximately 3.167 J
  (first-order dissipative method, not calibrated energy preservation).
- Both private actual owning erase/lift: dry center becomes 40 Q after
  1 tick, 236 Q at 0.25s, 228 Q at 0.5s and 1s. Eight original
  roots/8 kg/2,048 Q, sealed pocket remains dry, actual native ray entry
  from z=0.45m is 0.2609375m at t=1s. At t=1s kinetic energy
  8.77e-6 J and momentum residual below 3.5e-17 kg·m/s.
  Native private restore and continuation through tick136 match exactly.
- An actual valid 20mm state rejects requested 30Hz (CFL >0.45); both
  checkpoints unchanged. Also an actual staged wetting split with exhausted
  identity allocator rejects and rolls back all state and clock. No unstable
  candidate is mislabeled as a verified operational timestep.

Raw audit:
`benchmarks/results/cloud-shallow-transient-first-gate.txt`.
Final selected native ordinary regression tests: 26/26 PASS, including
the preceding private owning/quasi-static, legacy checkpoint, cavity and
spillway qualifications. No timed performance claim.

### Private post-start interactions and edit ledger

The private transient owning mode now admits two explicit ordinary edit
operations at a nonzero 120 Hz tick:

1. Remove an actual water cell's current fractional volume. All selected
   live fragments retire with original root and exact amounts; the existing
   per-root removal ledger changes by that amount. Removed mass carries its
   actual horizontal momentum and local kinetic plus depth-integrated
   hydrostatic potential energy relative to the flat support. The
   destination is truly dry, not just hidden, and has zero remaining
   momentum. Momentum conservation includes the actual withdrawn momentum:
   current water momentum + removed momentum − wall impulse = initial
   zero momentum. The instantaneous energy difference is the recorded
   removed energy; numerical time evolution remains dissipative, not
   claimed exact energy conservation.
2. Lift a supported static obstacle to another actual dry supported cell at
   the same elevation. Its original actual grid identity/material remains
   unchanged, bonds/capacity update atomically, the source opens genuine
   liquid capacity, and no water or momentum is inserted or withdrawn.
   This is an authored static edit, not swept rigid-body motion, arbitrary
   path collision, or displacement of a moving body through wet geometry.
   Wet destination rejects before mutation.

Both edits leave the physical tick, rational 120 Hz clock, initial root
identity, and global allocator unchanged at the instant of the edit.
Incident unexecuted numerical Q8 flux debt is cleared and reported; debt
is not physical volume. Subsequent ordinary transient steps execute real
face flux into the newly accessible dry cell, preserving all remaining
mass and sealed exterior. Exact old-state/no-edit momentum checkpoint
serialization stays byte-compatible. Edited dynamics packet schema 2
contains an explicit event ledger, retired-fragment evidence, and
initial/removed mass and momentum/energy sums; edited owning wrapper
schema 3 additionally verifies initial volume and event count. Validation
checks actual retired root fragments, event ordering and solid identity
lift chain against current capacity. Generic public checkpoint dispatch
continues to reject the private mode. This validates current state and
ledger consistency, not an authenticated historical journal.

Native tests exercise removal and lift at tick24 from rest and tick8
from moving initial flow, physical continuation for another 120 ticks,
exact private restart, native fractional ray and depth/owner, sealed
pockets, actual zero old water slots, and rollback of repeated dry erase,
wet static destination, forged event/fragment ledger. The root/fragment
identity is never replaced by an unrelated synthetic water object.

### Bounded public qualification map (not enabled by this patch)

The next admissible scope is an **explicit small supported shallow pool**
in the existing owning World, with public capability metadata clearly
separate from unrestricted landscape fluid, not an automatic replacement
for open-sea, fountain-basin, linked, or mixed-authority scenes. Existing
fountain/ocean/large landscape states fail the current migration gates;
a native supported fixture can qualify first. To avoid misleading users,
old scenarios must remain unchanged until equivalent physical admission
and boundary/contact behavior are proven.

1. Native authority/timestep: `voxel.blood:World/step`,
   `voxel_model_clock:model_hz`, `voxel_shallow_research` and scheduler
   operations. Expose only an explicit validated migration/fixture and
   normal 120 Hz owning step that calls the actual transient candidate.
   Rejection must not advance physical time or mutate matter. Current
   private owning edits/steps clone and validate complete packets; profile
   the bounded native case and replace serialization-based per-tick scratch
   with an equivalent detached native candidate if needed, before latency
   claims. Old grid/wave and other native authorities remain disabled in
   this new owning mode. Admit no unsupported initial phase, water/solid
   dynamics, open sea, linked geometry, or weather.
2. Inspection and actions: `voxel_runtime_api:host_world_contract`,
   `sdk.blood` / additive SDK module, `mcp_server.blood`. Reserve an
   explicit owning kind and capability bits. A supported native shallow
   inspect gives volume Q, mass/height, root+fragment IDs, actual solid
   material/identity, current tick and edit report. Legacy singular
   `world_id` and whole-voxel put/erase/resize cannot silently stand in for
   multi-fragment fractional water. Expose explicit supported remove and
   static-lift operations under the owning mode, with dry target validation;
   reject unsupported insertions, moving wet contact, weather and phase.
   Capability changes only when each actual operation is qualified. Matter
   counts distinguish solids, wet cells, roots, fragments and volume.
3. Native geometry and frame: `voxel_raster`, `voxel_optics`,
   `voxel_query`, native frame owner transport. Replace the private proof
   pigment with native shallow optical sampling from actual occupied
   interval/head; adapt ray traversal to actual fractional water slab,
   not whole-cell air/water or legacy Q8 field. Use standard native depth
   and real cell owner index, then explicit fragment inspect. Production
   frame and selection must match geometry at all supported camera angles.
   No second water surface or hidden old cell. Static grid solids remain
   actual original materials and native geometry.
4. Persistence and clock: `voxel_checkpoint:save_world/load_world`,
   `sdk_sparse`, MCP checkpoint transfer and exact clock. Dispatch only
   validated shallow packet variant(s), requiring no old liquid slots/
   pressure ghosts, real static capacity, global allocator, clock,
   lineage and edit ledger. Fresh-process C/MCP/native restart, corrupted
   tolerance/identity/volume/clock and unsupported migration rollback.
5. Browser/Matter Lab: `lab_server`, `docs/lab/lab.js`,
   actual WASM native worker. Native frame owner resolves to explicit
   shallow inspect (volume/lineage), not a fabricated whole voxel or old
   material run. Native material summary may state wet occupancy if actual
   volume>0; visual depth/physical selection must use the precise interval.
   Show which actions are supported. Exact native worker and true browser
   acceptance for running erase/lift, rejection, saved continuation and
   frame ownership, including actual user-facing visual quality. Regenerate
   exact Ubuntu CI WASM and enforce byte match. Only then expose supported
   native capability in product; do not advertise this as universal fluid/
   weather/phase/moving-solid coupling or unqualified landscape performance.

Measured 100mm cell native running-edit observations:

| Case | Actual edit tick | Remaining Q | Removed Q | Center Q next 1/120s tick | Center Q after 1s | Ray entry m after 1s |
|---|---:|---:|---:|---:|---:|---:|
| erase at rest |24|2048|256|40|228|0.2609375|
| erase moving |8|1804|244|34|200|0.271875|
| lift at rest |24|2048|0|40|228|0.2609375|
| lift moving |8|1792|0|34|198|0.27265625|

Moving erase withdraws 244 Q (0.953125kg), actual momentum
(-0.03799310910450633, -0.037993109104506324) kg·m/s, kinetic
0.0015144669790708686J, hydrostatic potential 0.4455933837890626J.
The residual after one further second is below 3.4e-16 kg·m/s on
each axis. At-rest removal withdraws exactly 1kg and 0.4905J
hydrostatic potential, with zero removed momentum. Static supported
lift withdraws no water, momentum or fluid energy.
Actual native top owner=208 in all four cases and the proof depth/ray
agree with the measured volume. Exact restart continues through
tick160 (at-rest edits) or tick144 (moving edits). No clock reset.
Previously qualified **no-edit** exact gravity release and both native
owning restart hashes are unchanged. Final native selected regression
29/29 PASS; raw output:
`benchmarks/results/cloud-shallow-running-first-gate.txt`.

### Explicit bounded native Blood capability (public native only)

The admitted static supported shallow mode now has a native Blood public
entry, **not a universal landscape fluid migration**. The constructor
`vloodx.voxel.shallow_supported_pool(obstacle)` creates a 7×5×5 ordinary
100mm-pitch supported pool, one actual layer z=1, 3×3 water interior
and static walls, with a dry external area. The explicit
`migrate_shallow_supported(mut world)` transaction admits only a
qualified supported grid at tick zero; existing ocean, fountain-basin,
weather, linked, unsupported material/geometry, nonzero Q8 momentum,
or other authority remains unchanged/rejects atomically. No existing
scene is silently replaced. One actual liquid volume/lineage authority;
all legacy water cells, dynamic slots and Q8 wave authority are retired.

Native normal `voxel.step` now advances a successful supported public
mode at exact `model_hz=120`. The native transient step stages both
volume and momentum before committing; static grid geometry is not
copied/serialized for each public tick. A failed staged step leaves
physical time unchanged. No FPS claim; the remaining bounded model is
flat-bed, one supported layer, no wet dynamic bodies/general phase/
weather coupling. The supported native edits are explicit water removal
and same-elevation static obstacle lift to dry capacity only.

Native public calls:

- `shallow_authority`, `shallow_migration_eligible`,
  `migrate_shallow_supported`, `shallow_supported_pool`.
- `shallow_snapshot` for actual static count, wet cells, original/active
  root count, fragments, retired fragments, exact mass/momentum/clock
  report and full bounded layer cell views; `shallow_report` for dynamics.
- `shallow_cell(w,x,y,z)` returns actual material, solid ID (zero for
  water), exact occupied volume Q, bottom/top in meters and all actual
  lineage fragments. `shallow_pick` uses the same real slab geometry and
  returns actual cell+ray entry distance. Old singular `at` and
  `geometry_query` reject across shallow authority to avoid pretending
  a multi-root fractional liquid cell has one ordinary voxel ID.
- `shallow_remove_water` and `shallow_lift_static` perform validated
  current-clock transactions, including actual edit ledger, reject wet
  destination or unsupported control without mutating state. Legacy
  full-cell put/erase/carry, resize, alternate-body migration, weather,
  fine geometry and unqualified mutations reject.
- Standard native `raster_buffer`, `next_frame` and their parallel
  entry points deliver actual shallow wet geometry (same native scalar
  path for this bounded mode), original static solids, native depth and
  owner index. Reflection/transmission use the existing native optical
  sampling from actual fractional height and face gradient, not old
  liquid slots or a fake overlay. Native frame owner identifies real
  cell; use explicit `shallow_cell` for every root fragment. Optional
  unrelated dry-surface-material recipe remains unsupported. Generic
  snapshot RLE is a **material occupancy summary** derived from actual
  nonzero volume, not a whole-cell liquid representation; old
  `surface_runs` and `water_runs` stay empty and actual fractional state
  is obtained from `shallow_snapshot`. Existing legacy packet schemas
  unchanged.
- Native standard `save_world`/`load_world` use a distinct public
  envelope tagged `supported_shallow_v1` and the validated nested owning
  checkpoint state, static capacity, global allocator, ledger, and
  exact clock; private research packets remain refused. At the native-only stage, generic C/MCP/CLI checkpoint loaders used
  `load_host_world` and deliberately rejected this public-native mode. The
  subsequent qualified host adapter admits only the validated public
  `supported_shallow_v1` envelope, not private research packets.

Capability registry checked against latest main `7a05196`:
`src/voxel_runtime_api.blood` used kinds1–5 and per-world bits0–20;
`src/sdk_world_contract.blood` exports the stable unchanged eight-u64
layout, generated SDK header is not tracked. At the native-only stage, global
`vloodx_sdk_capabilities` remained 137438953471 (bits0–36, regionized=36;
global 21–23 are unrelated oriented/mixed operations). New native
owning kind6 per-world bits only: 21 (2097152) explicit shallow
inspect/ray/report, 22 (4194304) supported fractional remove/static lift,
23 (8388608) eligible explicit migration in a legacy source mode. Active
kind6 additionally has existing bit4 checkpoint and bit8 native frame,
not old bit0 ordinary grid or bit3 singular geometry. Active kind6
`operations=6291728`, `native_hz=120`, `grid_cells=0`,
matter_count=static solids + actually wet cells, root limit=256;
root/fragment counts explicit in shallow snapshot. **Global bit37 was
not advertised at the native-only stage**. The qualified C/MCP/CLI adapter
now advertises bit37; existing unsupported native kinds/contracts remain unchanged.

The independent actual C/MCP/CLI adapter for this explicit scope is
qualified (see the host contract); next is hosted exact WASM/browser native
frame/action/selection/restore acceptance. Existing Matter Lab fountain/open-sea/full landscape is
not migrated by this native subset. Moving wet-solid contact, isolated
prismatic hydrostatic reaction, broader dynamic water/fluid phase and
performance remain separate gates.

Native public audit (same ordinary fixture, actual normal steps):
both erase and lift at tick24 refill to 40 Q at tick25 and 228 Q at
tick144, 2,048 Q / 8kg remaining, native owner208, depth6.954890295783967
and ray entry0.2609375m. Native transported frame and raw native pixels
are identical, public checkpoint fresh load exact continuation to
tick160. Public erase native pixel SHA256
`e06b5d04c558e411ba00d5ae60aea947a008487b87b8b6917e1de6ada07d9471`;
lift `b0f0f3237cd9f596c36efc68fca2d3fd5a82f33c891d8cb3957ef8575c889f48`.
The prior no-edit gravity volume/momentum and both private owning restart
SHA256 values match byte-exactly. Actual failed native normal step
(exhausted split allocator) leaves public checkpoint and tick unchanged;
unsupported legacy mutations likewise reject unchanged.

```sh
blood test -k 'native public shallow' --engine native --release
blood build vloodx.native_shallow_public_audit.main --release -o build/shallow-public-audit
build/shallow-public-audit
```

Final native `blood check` and **50/50 selected ordinary native
regressions** passed (public 4/4 plus private fractional/physical/running
edits and existing ordinary clock, checkpoint, geometry, raster, optics,
landscapes). Raw output:
`benchmarks/results/cloud-shallow-public-first-gate.txt`.
