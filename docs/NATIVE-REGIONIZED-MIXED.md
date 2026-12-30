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
solid/liquid contacts in this bounded first scope. Liquid parcels may
interact **within one tile** using the unchanged native PBF solver and all
four pressure iterations. Native pressure support is 2 spacings, prediction
at most 0.4 spacing/tick and four corrections at most 0.2 spacing each.
Collision radius is 0.35 spacing, so the conservative water box of radius
1.55 spacing + 1 µm covers the complete physical motion during the tick.
The owning regional guard additionally requires those swept boxes plus
2 spacings + 1 mm to remain strictly inside every **internal** XY face.
Consequently no particle can approach an artificial tile wall, and no
neighbor in another tile can be within the actual pressure/viscosity
kernel at any substage. Actual positive native per-tile mean compression
diagnostics remain in the authoritative checkpoint. Real outer global
domain walls remain native physical boundaries. No fabricated boundary
force or cross-tile ghost fluid is added. This is the bounded independent
support analogue of the interaction cutoff + displacement guard described
in [LAMMPS neighbor lists](https://docs.lammps.org/stable/Developer_par_neigh.html);
the local native equations remain [Position Based Fluids](https://blog.mmacklin.com/position-based-fluids/).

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
contact/energy/mass diagnostics. For legacy v1 checkpoints records use canonical global ID order;
independence admission guarantees no unsolved cross-contact at this
transition. All participating native pressure-before/after diagnostics must
still be zero for the existing exact diagnostic merge format. Legacy zero
means alone are insufficient: each merge's liquid cohort must also satisfy
the old >4.4-spacing + 1 µm separation on at least one coordinate axis per
pair. That rule excludes potentially interactive rows before canonical ID
reordering.

The next bounded ranked path records the stable IDs in the **actual
original lattice traversal** at consuming migration, matching native
monolithic solid/water enumeration. Existing local native arrays must be
subsequences of that rank. The immutable source order is bounded by the
64-region × (64 solids + 512 liquid parcels) quota; no per-particle rank
sorting or PBF changes occur each tick. Only the rare merge interleaves
actual records by the original rank, never rewrites a local accumulation
order by ID. Source/owner IDs and order remain unchanged through each
staged native tick; current boxes and support must still satisfy the
no-cross-face proof before removing the former seam. The exact rank is
bound to the merge token and checkpoint, with membership/subsequence
validation. A legacy document cannot regenerate the original ordinal.
Legacy v1/v2 still reject nonzero pressure diagnostic merges: a last
mean is not enough to reconstruct the exact native per-row summation.
Newly authored v3 owners instead capture the actual per-particle terms
`max(0,rho/rho0-1)` already produced by the native first Jacobi pass and
final XSPH row. These are dimensionless historical compression diagnostics,
not pressure in pascals or additional physical forces. The existing
ordinary solver passes literal non-recording paths, retains no history
arrays, and keeps the generic Fluid/Mixed checkpoint format unchanged.
V3 stores two f64 terms per liquid parcel (64 × 512 × 2 × 8 = 524,288 bytes
maximum persistent raw terms, plus durable IDs/metadata; isolated staging
may transiently hold another candidate). No duplicate physical poses,
velocities, mass or solver exist. Ordinary capture-disabled short Cloud
allocation/latency evidence is reported below; sustained regional and M2
performance remain unqualified.

Each historical row is bound to exact tile native checkpoint SHA, native
tick and actual ordered water IDs. Admission checks bounded finite
nonnegative terms, exact count/order, and native left-to-right sum/N
exactly equal to existing scalar diagnostics. The history capture must
come from one real native tick; a contact-density refresh, phase or owner
identity change rejects instead of producing a stale after-term vector.
The v3 union interleaves those actual terms in preserved original water
ordinal and reduces them with the same native addition order; no reduction
of scalar means, no diagnostic reset. This enables positive local
compression before a pre-contact union under the same independent
swept-support proof. Prior separate coordinate origins can introduce
floating roundoff versus uninterrupted global coordinates; the history
represents actual local observations, not invented global history.
Historical before terms cannot be rederived from final geometry, and no
cryptographic proof of provenance is claimed. Exact post-union state
continuation and canonical diagnostic sum are the admission target.
No ghost solver or hidden continuation past a blocked seam. See the
original [PBF paper](https://matthias-research.github.io/pages/publications/pbf_sig_preprint.pdf)
and [ReproBLAS](https://bebop.cs.berkeley.edu/reproblas/) for why local
constraint terms and floating summation order must remain explicit; no
external solver or alternative summation algorithm is imported.
Internal former face ceases to exist. That allows actual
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

4. Compressed interior clusters (54 actual liquid parcels and two ordinary
   isolated solids) compared against the unchanged monolithic native solver
   over six 120 Hz steps. Maximum measured SI difference: position
   5.33e−15 m, velocity 1.60e−13 m/s, mean-pressure diagnostic 1.11e−16.
   Actual first regional compression mean 0.7610112017525905 versus
   monolithic 0.7610112017525904; no change to native pressure iterations.
   Reported total mass and enthalpy residuals remained exactly zero, IDs
   and per-record mass/enthalpy identical. Exact regional checkpoints
   reloaded and continued byte-identically on every step; unsafe interacting
   frontier retains committed physical digest and pending clock credit.
   A separate legacy v1 two-neighbor exact-zero-pressure case advances
   normally but rejects merge, since zero compression does not imply zero
   kernel support.
   Native managed C/MCP additionally stepped 250 liquid IDs across two
   independent interior tiles, with positive pressure-before 0.0021114360
   each, exact cross-adapter restart and nonzero merge rejection. No FPS or
   throughput comparison is implied by these correctness tests.

5. Ranked frontier qualification: deliberately reversed ID creation order,
   exact original rank and per-particle order versus monolithic native control.
   Both initial cohorts merge at zero mean compression before the first
   unsafe internal-wall tick; the pending tick commits in the one actual
   union owner. Over 30 actual native 120 Hz steps each, dilute 16-parcel
   inflow crosses the former face at tick21 and transfers velocity to the
   initially stationary opposite cohort at tick25 (zero compression).
   Denser 36-parcel inflow crosses at tick11, transfers velocity at tick13,
   and produces actual positive pressure-before at tick16
   (0.0005070967357845599), peak tick17 (0.006985926239038431), resolved to
   zero mean compression afterward. Both use unchanged PBF iterations.
   Every native pose/velocity/pressure and particle order matched monolithic
   exactly, reported mass/enthalpy residuals remained zero, and regional
   restart was byte-exact after every tick. Malformed rank membership and
   local-order swaps reject. Managed C/MCP actual 16 source-ordered ID merge,
   strict legacy v1 fallback, malformed restore and exact restart passed.
   No arbitrary active halo or timing claim; this prior v2 qualification
   admitted only zero compression at union.
6. V3 native qualification: actual positive local first-pass terms in
   two compressed 27-parcel interiors, exact source-order aggregate and
   binary-coordinate first-pass terms against unwrapped native reference.
   Final terms agree within documented floating-origin roundoff bounds;
   the actual captured historic arrays are retained exactly at union.
   Six subsequent native steps matched an independent control initialized
   from the identical actual merged checkpoint byte-for-byte, including
   pressure terms, mass/enthalpy and exact regional restart. Eight
   reconstructed malformed history documents rejected; genuine legacy
   v1/v2 restored byte-exact and nonzero merge remained unavailable.
   Managed C/MCP stepped and merged 250 particles whose two measured local
   first-pass means were 0.0021114360492520187; canonical merged mean was
   exactly that value, with actual stored terms, invalid restore rejection
   and exact cross-adapter continuation. Optional native recording also
   preserved every generic checkpoint byte at 125 direct and 512 expanded
   particles. In a short same-Cloud Release ABBA of the unchanged ordinary
   1024-solid/4096-liquid 60-tick workload (capture disabled), all four
   hashes, ledgers, 1732 allocations / 100944244 allocated bytes and zero
   buffer copies matched exactly. Baseline p50 11.327/11.972 ms, candidate
   11.556/10.567 ms; p95 baseline 16.244/23.574, candidate 15.962/13.447 ms.
   No observed regression in this short sample, not a sustained/M2 speedup
   qualification. No arbitrary coupled halos or pressure-in-pascals claim.

The qualification fixtures are deliberately independent ordinary matter,
not the authored coastal/river/sea scenes. Their success establishes a real
regional ownership and seam transition architecture, not full streamed CFD
or a promise of on-the-fly resizing in those still-unqualified scenes.

### Native restart and bounded automatic merge
`save_regionized_mixed(world)` produces a bounded SHA-256-wrapped JSON
document. Legacy schema1 contains every authoritative local native mixed checkpoint,
region ID/bounds/order, global allocator and physical tick, source origin
and counters, total mass/energy, revision, and exact 120 Hz rational clock
(including fractional and whole-tick backlog). `load_regionized_mixed(text)`
validates every local checkpoint, the complete nonoverlapping tile cover,
global unique matter IDs, source allocator ≤1 trillion, source counters ≤10¹⁸, matching local ticks/extent/pitch and conservation
before constructing the new owner. Source dimensions/rate and committed clock accounting must match the admitted lattice. Exact pending credit remains u64 and is never silently dropped. Limit 32 MiB encoded envelope and 512 KiB
per local checkpoint. New source owners use schema2 with the exact legacy
base and `source_order` (unique live IDs in original grid order). Admission
checks complete set equality, bounds and actual per-tile solid/water
subsequences; unknown, absent, duplicate and reordered local ranks reject.
A genuinely restored v1 remains v1 byte-exact and strict old merge-only.
A restored v2 likewise retains exact v2 bytes and zero-compression ranked
merge only; no history is inferred or auto-upgraded. Newly authored v3
also includes the actual per-tile before/after vectors, checkpoint digest,
ordered water IDs and exact native tick; invalid/missing/reordered/stale
history or inconsistent scalar mean rejects at load. Hash detects corruption, not malicious authorship: reconstructing an
entire world or cross-region relative rank is not authenticated provenance.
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
