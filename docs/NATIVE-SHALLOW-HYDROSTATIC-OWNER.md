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
A positive cumulative flux value is not evidence of transport. Admission
bounds actual flux both above (initial volume times native tick) and below
(sum of Q minus largest aggregate destination amount of each original
root, including terminal removals). It reverses actual recorded static
lifts through their exact stable IDs and occupancy to reconstruct genesis,
then propagates possible origin cells through face-connected open regions
only over positive simulated intervals in original event order. Same-tick
lifts cannot create transport; terminal removals and dry lift endpoints
clear possible origins. Each whole original root must have a nonempty
origin intersection and a distinct feasible genesis cell. The bounded
256-cell model uses four-word bitsets per cell, not per-tick replay.
The authored disconnected split fails even with fabricated tick-zero lift
history, forged flux1 or flux128 and all rebuilt checksums.
At tick zero, body admission requires one of four exact authored
density/bottom pairs, exact initial energy, zero speed/contact/impact/
impulses/loss and fresh native dynamics. Neutral and analytic light rest
poses remain their authored depth with speed within 1e-12 at every tick;
equal-energy alternate neutral poses are not admitted. All free authored
body trajectories have zero support/impacts/loss; the dense sealed case
has exactly one impact, positive loss and positive support. Generic
hydrostatic energy/impulse validation still applies.
These are necessary bounded physical/schema invariants, not cryptographic
proof or complete replay of an arbitrarily fabricated history. No separate
body clock.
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
