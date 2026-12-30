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
regions together. Every staged native candidate must also pass actual native checkpoint save/restore validation and the 524,288-byte per-tile document cap before publication. If any is unsafe, none commit that global tick and every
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
Legacy v1/v2 still reject nonzero pressure diagnostic merges (v2 also requires exactly zero current geometric compression): a last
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
exactly equal to existing scalar diagnostics. A matching scalar mean is not enough: physical per-row support bounds and final geometry are independently checked on external restore and source/result merge admission. The history capture must
come from one real native tick; a contact-density refresh, phase or owner
identity change rejects instead of producing a stale after-term vector.
The v3 union interleaves those actual terms in preserved original water
ordinal and reduces them with the same native addition order; no reduction
of scalar means, no diagnostic reset. This enables positive local
compression before a pre-contact union under the same independent
swept-support proof. A genuine dense initialized zero-history region still cannot merge at genesis when its current geometric compression is positive. Prior separate coordinate origins can introduce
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

## Regional-only checkpoint admission

The checksums provide content integrity, not authentication or proof that a caller actually ran the solver. Regional native Fluid clocks start at zero when converting the authoritative source grid. A genesis checkpoint must retain its initialized zero historical compression diagnostics, and a cold region with at most five liquid parcels cannot have positive compression. For every parcel count, the exact native Poly6 self contribution is an upper bound on every support term. Repeating that same monotone f64 addition once per parcel bounds the native row density; repeating the resulting row-compression bound in the actual reduction order bounds both historical means, including their floating-point arithmetic. This is distinct from current geometric density, which can be positive in the initialized dense fixture and is not overwritten. Genuine post-tick multi-parcel compression remains supported. Each cold water row must carry exactly `native parcel mass × 417680 J/kg`; each admitted ordinary solid carries the native material-specific cold enthalpy (the exact ordinary add or migration seed arithmetic). An equal aggregate energy ledger cannot excuse redistribution between fixed cold rows. Generic mixed checkpoint rules are unchanged.

The admitted ordinary regional native Fluid has fixed parcel count and no solid/liquid contacts; each 120 Hz tick can perform at most five wall projections and two velocity-clamp increments per parcel. Joint owners preserve these cumulative integer bounds through merges. A rehashed imported state exceeding those physical bounds is refused before it becomes a live regional owner. The independent staged native checkpoint validation still fails closed even if a generic invalid candidate were introduced internally. The extra validation is correctness-first; no performance improvement is claimed. Native regional and regionized focused tests (3 + 7) and host C/MCP integration verify legitimate genesis and actual positive-pressure checkpoint continuation, 250 liquid IDs and 2352 aggregate IDs across 48 owners. Nine nested rehashed impossible cases are refused before ownership, after actual baseline native binaries demonstrated their former acceptance.

### Genesis geometry and current final pressure

A cold regional genesis is an actual freshly seeded native Fluid and ordinary solid state. It must respect the same native initial minimum pair distance (squared threshold `spacing² × 0.0256`, strict inequality) and speed bounds, zero initial solid angular velocity and the original conservative swept contact gate. This check is genesis-only: PBF evolution can leave close centers and generic live checkpoint restoration is not reinterpreted as insertion. Canonical admitted material density and edge, cold enthalpy, zero cold editing/thermal ledger and zero forbidden pair contact histories remain invariant in this no-edit, no-thermal regional scope.

For an actual committed post-tick cold region, the current geometric compression reduction uses exactly the same ordered native Poly6 calculation as its final velocity/pressure pass. Legacy v1/v2 external restore checks the exact current mean against `pressure_after`; it does not rewrite that diagnostic or attempt to infer `pressure_before` from later coordinates. V2 zero-compression union additionally checks current geometry. At genesis, initialized historical zero remains valid even when current geometry is compressed, but not for zero-compression union. The v3 historical coordinate-translation rule is documented below; none of these checkpoint contracts claim authentication. Current-density recomputation is restricted to external restore/merge admission, not the ordinary stage's native step.

Second exact correction: native region and regionized focused tests (5 + 7), type-check/lint and actual external native C/MCP passed. On the prior exact source, C/MCP admitted post-tick two-parcel positive before/after, coincident genesis, dense impossible pressure upper bound, compressed final geometry with forged zero and incompatible positive final diagnostic. Corrected C/MCP rejected all six plus the original three before native ownership. Genuine dense genesis exact SHA-256 `97b0f9962cf6f53dd55d98b0cb952b3366d24509aab2675d91a32b4bbd24ac62`; dense post-tick actual pressure-before 0.0021114360492520187 in each region and final checkpoint SHA-256 `d2367e0dc1b2e247fd7d92d0377191dff0469f570b5797c94de150f94112ca79` unchanged. Existing 2352 IDs/48 owners and 250 liquid IDs retained. No generic mixed checkpoint changes.

### Ranked union corrected-stack qualification

The exact original ranked native C/MCP implementation erroneously admitted and merged both a genuinely dense initialized 250-parcel zero-history state and a post-tick checkpoint with both histories rehashed to zero despite deliberately compressed final geometry. The corrected ranked gate rejects the genuine dense genesis merge without changing the live native checkpoint; valid genesis load and actual positive-pressure stepping remain supported. The inherited exact external checkpoint density gate rejects the forged post-tick compressed state before native ownership. All nine earlier malicious nested variants still reject. Native focused 5 + 8 and actual C/MCP release host gates passed; genuine 250-liquid historical pressure-before 0.0021114360492520187 per region, exact checkpoint/restart, and 2352 IDs across 48 owners retained. The corrected v2 dense final checkpoint SHA-256 is `a789b7bb690e8289a1757eab56ebd509bb6e8ab7952404d3dafdeed70ffe7067`.

The existing native tests author source grid Q8 motion directly, then compare both 16/36-particle cases to one actual monolithic control for 30 ticks, including true former-frontier crossing and opposite-cohort response. The public C/MCP grid constructor does not expose Q8 velocity authoring. The host regression authors the equivalent legitimate initial velocity in a genuine native genesis checkpoint, with recomputed nested digests; thereafter all motion and pressure come exclusively from actual native C/MCP physics. Both cases prove a blocked pre-merge tick retained exact pending credit, actual native automatic ownership union, 30 native ticks with former-frontier crossing and opposite-cohort velocity, and exact checkpoint/restart. The 36-particle case also shows actual positive compression. Final C/MCP checkpoint SHA-256: 16 IDs `1663a167cc0489793d3abdb80a3b122ad74f363ffbc173705d46a7ba67d35f8e`; 36 IDs `19e64f08d5426fb32498204fc108563df6e671a3fafdb642a8e5e6d096b15d79`. This is not a new public velocity-edit API or a generalized halo solver.

### V3 actual per-row historical admissibility

The first-pass native predicted positions are followed by four Jacobi corrections, each bounded to 0.2 spacing. A real-domain wall projection is nonexpansive, so each parcel moves at most 0.8 spacing from the first projection to final position; pair relative displacement is at most 1.6 spacing. A possible first-pass neighbor (support radius 2 spacing) must therefore lie within 3.6 spacing of the actual final center. Build one native ordered CSR candidate graph with radius `3.6 spacing + 4 µm` to conservatively cover separation uncertainty. For each row, its candidate count including self bounds the first native compression term: repeat the exact native Poly6 self contribution once per candidate in monotone f64 arithmetic, then `max(0,rho−1)`. A single isolated row cannot have positive compression, even when a forged ordered scalar mean happens to match. This is a physical upper bound, not reconstruction of the first projection.

The final XSPH compression term uses actual final positions. A merge preserves global positions exactly under the documented round-trip check but changes local coordinate origin. A binary64 add/subtraction of metric coordinates within an 80 m domain has absolute error of order 1e−14 m; even the <=64 possible regional ownership transitions and subtraction of two reconstructed coordinates leave the established 1 µm conservative coordinate guard far larger than such accumulated roundoff. The validator bounds each actual absolute coordinate separation by `max(0,d−1µm)` and `d+1µm`, squares and sums with the same native order, applies the monotone Poly6 kernel, then accumulates native lower/upper density contributions in canonical row order. The actual final historical row must be inside this *geometry-derived* compression interval; it is not reset, averaged, forced equal to a translated geometry or admitted by arbitrary pressure tolerance. Zero-weight absent neighbors preserve summation order, and conservative candidate radius covers the 2-spacing support widened along all axes. Where no prior ownership change exists (revision 0), v3 additionally requires exact current per-row final terms on external restore. Initialized tick-zero history is a separate true zero case, with current-compression merge refusal. V1/v2 retain their exact prior current-final validation and zero-only merge gates. The v3 geometry checks run on external restore and merge admission/result; ordinary actual capture and capture-disabled Fluid steps have no added geometry queries or historical pose storage. This doesn't prove which physically feasible historical before terms were genuinely observed, nor cryptographically authenticate execution.

On the exact original v3 implementation, actual C/MCP admitted all three mean-preserving rehashed attacks: a 27-water genuinely observed mean .6371473004473956 was redistributed into one impossible 17.202977112079683 term; an isolated parcel in an actual 126-water fixture received positive before 1.216485178128348 or after .055133932423233833 by swapping terms at the exact same ordered means 3.244139738943844 and .3809212615317289. Corrected actual C/MCP reject all three before ownership; genuine native checkpoint roundtrip remains exact. Native tests additionally prove a real positive-after captured state with actual last-bit current density change under translation is admitted without changing historical terms. Exact native 54-water/6-step continuation, generic capture direct/expanded checkpoint parity, all prior inherited cold/geometry attacks, actual 2352 IDs/48 owners, 16/36 native C/MCP crossings and dense positive-history 250-water union/restart pass. Native focused 3 + 5 + 9, check/lint and actual release host builds passed. Dense final v3 checkpoint SHA-256 `466d6ffb42f83f8cbfe0fcf087e375478d82cfa5f7e1994907897dc956f19f69` identical to original legitimate v3 native host evidence; each local historical pressure-before .0021114360492520187 and canonical union exactly the same. 16-ID and 36-ID crossing, exact restart SHA-256 `a253f10c6ef8b6baa01d8f47a92f727b7f5ef822167d615495267b84a407e9e6` and `0e32ab34638031290f124f8ccdc085da490229f0da45e1874dc209e0b15bce6c`. All host motion native, initial source offset/velocity authoring via valid genesis checkpoint only where public grid editor lacks those fields; direct native fixtures separately author actual source grid offsets. No unrestricted coupled halo or speedup claim.
