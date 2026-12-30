# Native owning isolated hydrostatic prism scene

Exact public shallow native base 7dfc45eb55b86e317d5f62237c51cfbf6fd45c0b
plus the previously validated hydrostatic body physics module. This
increment exposes an explicit isolated-column prism
contract on the actual owning World; not general buoyancy, a compound
body, connected water/rigid coupling, or general browser support. The bounded C/MCP/CLI host qualification is documented separately.

## Authority and state

shallow_supported_hydrostatic_pool(case_id 0..3) constructs a native
grid with floor, real static walls and one actual water root. Before
the transient clock begins, an authored initial split allocates two
exact q128 shares in two isolated pockets, preserving root identity
and native monotonic allocator. This is initial geometry authoring,
not a claimed simulated transfer. The body is attached with
the internal authored attachment from the same owner allocator; actual test
body ID 34, no duplicate hydraulic state. The owning World stores
optional HydroBody beside its existing actual shallow World/Dynamics;
normal step calls hydrostatic_advance **instead of**, not in addition
to, advance_transient. Native World, W/D and body tick advance once.

Admission requires actual isolated fluid cell, supported floor,
empty vertical column above, sufficient column capacity and no
existing body. Reject all shallow water erase and static lift while
body live because an edit could invalidate the isolated volume/
pressure model. Standard host grid/resize/weather/etc guards remain.
Explicit shallow_hydrostatic_authority and shallow_native_body_view;
host kind7 exposes only bit21 fractional read, bit24 body view and common frame/checkpoint bits4/8. The host accepts the exact native validated public hydrostatic checkpoint schema; private research packets remain rejected.

Public native checkpoint has authority supported_shallow_hydrostatic_v1,
version2, a dedicated embedded owned packet version4 where reserved body
ID34 and center cell12 are bound independently of the body payload, plus
exact body checkpoint bound to actual W/D hashes. The draft earlier v2
wrapper with the ordinary inner version2 is intentionally no longer accepted.
Normal shallow public v1 checkpoint serialization stays unchanged. Its
zero-transport lineage must contain only full original live/retired roots.
Once a generated non-root fragment exists, every subsequent allocated
fragment ID is accounted for in a contiguous live/retired interval ending
at next_id−1. Historical initial grid reservation gaps remain legitimate.
A positive cumulative flux value is not evidence of transport. Native
admission bounds flux above (initial volume times actual tick) and below
(each original root's total quantity weighted by the minimum actual
open-face distance from a feasible initial cell to all live and terminally
removed destinations). It reverses static lifts through exact stable IDs
and occupancy, then propagates root origins only through positive native
time intervals in original event order. A prefix union of real open faces
provides conservative weighted distance bounds before every removal.
Valid native CFL≤.45 and |quantization debt|<1 imply at most 116 quanta
per face per tick. The first step of an ordinary migrated world begins
with whole roots, zero horizontal momentum and zero debt; its native
Rusanov wet/dry rest flux gives a stricter pitch-dependent first-step
upper bound (11Q conservatively at pitch 0.1m; actual first transfer
10Q). Conservative incoming capacity at a destination accounts for that
first step and bounds distinct mass from a different genesis cell.
Additionally, a water family with exactly two ever-existing IDs, both
live and both exceeding the per-face bound, must occupy adjacent cells:
a split begins adjacent, the last transfer into that heavy range is
adjacent, and a whole heavy fragment cannot relocate without an
additional ID or a retirement. Nonadjacent light fragments and families
with additional live or retired IDs are not subject to this test. Actual
whole-cell removals and dry lift endpoints clear possible origins.
Distinct-root feasible genesis matching is bounded to the 256-cell
domain; weighted minima and face-distance union overapproximate possible
transport, not exact ordinary replay. The disconnected authored split
fails fabricated tick-zero, tick-one, tick-two, and later lift histories,
even with inflated flux and the generated tail ID gap removed. This is
necessary lineage feasibility, not authenticated or complete ordinary
history replay. Genuine adjacent heavy native pairs, nonadjacent light
shares, multiple roots, retirees, multi-edit continuation and initial ID
reservation gaps remain supported.

The four authored isolated body cases have known immutable genesis.
Their water roots and columns remain fixed: exact horizontal momentum,
face debt, wall impulse, dry projection/quantization/limiter counters
and edits remain zero, with actual initial ledger 256Q. Free-body
pressure impulse is bounded by the prism's own submerged length, not
the entire column height; sealed contact includes actual top head.
External body restoration reconstructs the exact authorized genesis
and replays the same native scalar motion helper and per-step numeric
validator used by live stepping, including each actual repeated f64
ledger addition. The canonical serialized body must match exactly.
No replay runs during normal live steps. No new tick cap, no
approximate closed-form substitution or arbitrary history authentication.
Only the fixed authored isolated hydrostatic trajectories are exactly
replayed; general ordinary edited-water history is necessary bounded
physical/schema validation, not cryptographic proof of provenance.
No separate body clock.
Fresh-process validation below uses only public native save/load.

## Native geometry/raster/pick

shallow_native_body_view gives actual stable physics ID, centered prism
footprint, actual bottom/top, corrected local free surface, and explicit
reserved one-based frame_owner_index = lattice cells + 1. Packed
body raster owner is frame_owner_index*4 plus existing face bits;
stable body ID is obtained only from this explicit mapping, never
interpreting a lattice index or raw packed tag as an instance ID.
Frame JSON schema remains unchanged; match frame tick to explicit body view to resolve the reserved owner index.
Generic grid runs remain lattice summary; use native body view for
actual instance, not a synthetic grid voxel. Native pick returns actual
body ID, material4 (display pigment), index=reserved owner index−1.

Shared native geometry box list decomposes water into disjoint four
side rectangular columns plus center below/above the actual prism,
plus actual prism box. Water measure equals actual physical q volume,
not entire corrected surface slab. Native rectangular raster uses
same camera affine ray/depth convention and closest-owner rule as
ordinary cube renderer. Native ray tests same exact decomposition:
visible body hit agrees reserved owner mapping; water ring hit is actual
fluid fragment cell; fully submerged body remains occluded by opaque
water above it. No fake visible outline or ray-through-water selection.
Water optics are bounded existing pigment/reflection approximation,
not submerged refraction, body reflection, or production optical CFD.

## Native validation

Pinned Blood 0.0.26 Linux, isolated checkout:
```sh
blood check
blood test -k 'native public shallow' --show-output
blood test -k 'owning fractional prismatic hydrostatic' --show-output
blood test -k 'native owning hydrostatic body' --show-output
blood build vloodx.native_shallow_hydro_owner_audit.main --release -o build/shallow-hydro-owner-audit
blood lint
```

Prior native shallow 4/4, hydrostatic physics 3/3, actual native owner
2/2 passed; lint passed (nonblocking style advice). Actual tests:
- same owner root q256, body-water cell q128, stable body ID across
  240 public steps (2s) for each of four fixtures;
- light release rises/oscillates, analytic light rest and neutral
  immersed stable, dense sinks to actual floor and explicit impact;
- disjoint water volume equals physical q, actual prism volume;
  visible body and ring water ray, submerged water occlusion;
- four camera turns exact body roof owner and affine depth,
  native raw raster equals live frame buffer, checkpoint exact continuation;
- unsupported water edit/static lift preserve identical checkpoint,
  host restore accepts the exact validated public body authority; private inner checkpoints remain unavailable.

Fresh native process audit, four cases: generate state after 12
public steps, restore in a different native process and advance
28, compare against direct 40-step native process. Output records
(including exact public owner checkpoint, body physics, four turn
pixel SHA and actual ray selections) are **byte-identical**.
Then independently run 240 public steps:
- light release body 90 visible pixels in every turn at 320×240;
- analytic rest 122 visible pixels every turn;
- neutral and dense zero visible body pixels, overhead hits actual
  water above submerged prism; body is still actual physical state.
All four have stable ID34, owner/body/W/D tick240. No performance claim.

Cross-process audit request via stdin:
{"case_id":0,"steps":12,"checkpoint":""}
Then supply returned checkpoint as Request.checkpoint and steps28;
direct steps40 comparison. Native audit binary output includes
checkpoint string and SHA. Compact raw records (with checkpoint hashes)
in benchmarks/results/cloud-shallow-hydro-owner-2026-12-29.json;
exact checkpoint bytes preserved separately as raw validation archive.

## Remaining

No connected dynamic wet prism coupling, lateral transport, vertical
fluid inertia, arbitrary body shape, rotation, compound assembly,
water turbulence, general3D buoyancy, or general browser capability. Native owner geometry/view/tick/save and the bounded host contract qualify only the isolated hydrostatic column. See [C/MCP/CLI qualification](NATIVE-SHALLOW-HYDROSTATIC-HOST.md).
