# Native regionized mixed ownership: conservative first transition

This is a real initial **multi-region owning mixed authority** and consuming
source conversion, not a declaration of general landscape resizing or
arbitrary cross-region pressure. Each admitted tile owns its actual native
continuous bodies/parcels exactly once, with one shared 120 Hz model clock
and one global stable ID namespace. There is no global shadow solver and no
copy of active matter attached to another tile. The regional physics is the
existing native mixed solver, not a new approximation.

## Consuming segmented source preflight

`prepare_regionized_mixed(world, span_cells, source_exact_clock)` admits a
plain ordinary lattice (including one larger than the legacy monolithic
checkpoint) only if all required state is representable. It binds the exact
segmented source manifest SHA-256, actual raw physical state, native source
clock, immutable global dimensions/pitch and region plan to a token. Caller
can independently persist/read the documented segmented grid source before
conversion. Stale token rejects. `consume_regionized_mixed(move world, span,
clock, token)` consumes the actual owning native source on success or returns
it unchanged on failure. No generated scenario or scene reset is involved.

The initial domain partition is horizontal XY tiles spanning the full global
Z range, with exact metric origins and stable region IDs. Up to 64 tile
entries, including empty ones; span 4–64 original cells. Every original
occupied cell is assigned by its actual Q8-adjusted SI center, not just its
lattice index. Current source native stable IDs must be unique and below the
original allocator; global `next_id` and original source tick/rate/counters
are retained. Native velocities derive from the actual source model rate and
Q8 velocity, and density/mass from the existing native material admission.
Coordinates translated to local XY must round-trip exactly to their original
SI global values. There is no hidden position change or rescale.

Initial admitted matter is cold, unbonded ordinary supported solid/liquid,
no owner/retained moisture/phase fields, with exact native default enthalpy
for its material. Original metric pitch 20–400 mm, gravity 9.81 m/s², domain
≤80 m per axis. This deliberately excludes large real authored wet landscapes
with topology, open-sea/basin/flow/hydraulic state, active weather or linked
fine authority: those cannot be silently discarded. Their true blockers are
documented in [NATIVE-LARGE-WET-RESIDENCY.md](NATIVE-LARGE-WET-RESIDENCY.md).
Per tile: ≤64 solid bodies and ≤512 liquid parcels for the actual strict
frontier gate. Aggregate can exceed old single-native-world caps. A source
cell's actual geometry and two-spacing interaction halo must fit its
internal tile faces. The final staged native candidate must pass actual cold
independent local solver admission before the original source is retired.

The source grid has no continuous SI mass ledger; physical masses and
enthalpies are interpreted explicitly from native material density and
metric voxel volume, the same initialization as ordinary mixed migration.
`regionized_snapshot` reports actual native resident stable IDs per tile,
global original mass/energy and residuals. `regionized_pose` returns actual
stable individual SI global center, velocity, edge, material, mass and energy.
Source historical removed/released/contact counters are preserved separately;
no historical motion is replayed. No physical resize or edit API is added in
this first regional authority.

## One native clock, conservative internal boundary admission

Each tile's local mixed solver owns real native gravity, pressure and
contacts. An internal tile face is only a spatial partition, not an
artificial physics wall. Before an entire global tick, every tile must pass
the ordinary swept native guard excluding potential solid/solid and
solid/liquid contacts in this bounded first scope. Liquid pairs are stricter:
at least one initial coordinate axis must separate them by more than
`4.4 * spacing + 1 µm`. Native pressure support is 2 spacings, prediction
at most 0.4 spacing/tick and four corrections at most 0.2 spacing each,
so no neighbor can enter support at any substage. All native committed
pressure diagnostics remain exact zero in this independent scope. Existing
swept geometry extended by two spacings + 1 mm must stay strictly inside
all **internal** XY faces. Real outer global domain walls remain native
physical boundaries. There is no fabricated bounce/force/clipping at seams.

`advance_regionized_mixed(world, elapsed_ns)` plans exact rational 120Hz
ticks. A complete preflight is required before any staged native local solver
advances. Then each actual native solver advances one tick; final geometry,
clock and independent material checks must all pass before committing all
regions together. If any is unsafe, none commit that global tick and every
unexecuted planned tick returns to exact pending credit. Original local
solver state is preserved. This staged exact-checkpoint transaction is
intentionally expensive correctness-first validation, not a hot path or FPS
claim. Native region clocks all start at the conversion origin and share the
actual committed global tick. A clock-rate change may never delete pending
fractional time; the source clock must be safely rebaseable before conversion.

## Real adjacent region transition

`prepare_regionized_merge(world, first_id, second_id)` admits two adjacent
rectangular XY regions sharing the other axis range, whose combined
solids/liquids fit the guarded native per-tile quota. The plan binds both
actual native checkpoints, original global tick, region revision, exact
pending clock and target union bounds. IDs are canonicalized; the lower
stable region ID survives. `commit_regionized_merge` validates exact fresh
token, then consumes two staged actual native local worlds into one native
union world and atomically retires both previous owners. It preserves actual
stable physical IDs, global SI positions and velocities, angular velocity,
edges, density/inertia, enthalpy, native shared tick and additive native
contact/energy/mass diagnostics. Records use canonical global ID order;
independence admission guarantees no unsolved cross-contact at this
transition. Internal former face ceases to exist. That allows actual
previously-blocked ordinary motion to cross it under native physics without
an invented boundary effect. Other regions remain actual disjoint owners.
A stale token, wrong ID, oversized combined region, invalid translated
position or unsafe remaining internal halo rejects atomically.

This initial merge is a real ownership transition, **not** general region
split/evict or neighbor exchange. Active pressure/contact halos,
thermally active regions, retained moisture/topology and large authored
open-sea/basin conversion remain unqualified. No size edit on these regional
solvers is claimed. The next architectural steps are independently durable
per-region paging, safe dynamic region split/reassignment preserving original
order and exact history, shared active pressure/contact/thermal exchange,
and only then real large-world collider-size editing with unchanged initial
SI centers and explicit mass/energy edit.

## Actual native release qualification

`blood test -k 'native regionized' --release` exercises:

1. A 294,912-slot segmented ordinary source with 2,304 actual isolated soil
   bodies and 48 liquid parcels, 2,352 stable IDs across 48 actual native XY
   solvers, exceeding the previous 1,536 aggregate solid limit. Consuming
   source, native shared tick and real gravity preserve mass/energy and IDs.
2. Actual ordinary moving liquid reaches a conservative internal seam and
   blocks the shared clock. Two native regions then merge, with stale token
   rejection, stable poses and exact actual continuation matching an
   independent unwrapped native control. The same liquid crosses the former
   x=2m seam under real native velocity, no coordinate/zoom trick.
3. A 983,040-slot segmented ordinary source with 4,800 independent liquid
   parcels and 12 solids across 12 native regions, beyond the old 4,096
   aggregate liquid limit. Actual shared native tick preserves mass/IDs.

The qualification fixtures are deliberately independent ordinary matter,
not the authored coastal/river/sea scenes. Their success establishes a real
regional ownership and seam transition architecture, not full streamed CFD
or a promise of on-the-fly resizing in those still-unqualified scenes.

### Native restart and bounded automatic merge
`save_regionized_mixed(world)` produces a bounded SHA-256-wrapped schema-1
JSON document containing every authoritative local native mixed checkpoint,
region ID/bounds/order, global allocator and physical tick, source origin
and counters, total mass/energy, revision, and exact 120 Hz rational clock
(including fractional and whole-tick backlog). `load_regionized_mixed(text)`
validates every local checkpoint, the complete nonoverlapping tile cover,
global unique matter IDs, source allocator ≤1 trillion, source counters ≤10¹⁸, matching local ticks/extent/pitch and conservation
before constructing the new owner. Source dimensions/rate and committed clock accounting must match the admitted lattice. Exact pending credit remains u64 and is never silently dropped. Limit 32 MiB encoded envelope and 512 KiB
per local checkpoint. Hash detects corruption, not malicious authorship.
Caller owns durable storage, readback and the exclusive world lease; it must
retire its prior live world before publishing the restored owner. No implied
filesystem writes or background authority.

`advance_regionized_auto_merge(world, elapsed_ns)` is opt-in. An ordinary
guarded tick runs first; only if it commits zero ticks and has pending work
does the method consider a full-edge neighbor with an actual threatened
internal face. Stable ascending region IDs choose the candidate. A staged
native merge and native catch-up tick must both succeed before replacing the
old owners. At most one union per host call. Incompatible/oversized/contact
frontiers retain exact pending clock credit. It does not handle arbitrary
coupled fluid crossings, thermal halos, partition splitting or active
occupied paging. The bounded public C/MCP ownership and resource contract is documented in
[NATIVE-REGIONIZED-HOST.md](NATIVE-REGIONIZED-HOST.md).
