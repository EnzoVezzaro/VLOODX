# Native oriented cuboid world (experimental)

`vloodx.cuboid.OrientedWorld` is a bounded standalone native Blood rigid-body
authority, rather than a visual rotation or a pairwise diagnostic. The existing
voxel grid, mixed water model, renderer and public foreign handle APIs are
unchanged. This does not make all voxel landscapes oriented rigid bodies.

Create with `oriented_new(gravity,floor)`, add validated oriented cuboids with
`oriented_add(world,id,body,fixed,friction,restitution)`, advance at 120 Hz by
`oriented_step(world)`, query a stable ID via `oriented_body(world,id)`, and
read `oriented_report(world)` for completed ticks, actual contact count,
penetration residual, kinetic energy and total mobile-body momenta. All spatial
and physical quantities use SI units. A failed step leaves the prior world
unchanged. The source-level API is exposed by the product MCP and native SDK as a separate world.

- At most 32 bodies, half-extents 0.01–2 m, mass 0.001–100,000 kg, bounded
  initial velocity/angular velocity, gravity magnitude ≤25 m/s². Fixed bodies
  must be stationary. Duplicate or zero IDs and invalid inertias are rejected.
- Complete 15-axis OBB SAT; intersection vertices from actual box edges clipped
  against the opposing rotated slabs, projected onto the shared overlap contact
  patch, at most eight deterministic extremal contact samples per pair.
- Native midpoint quaternion integration with anisotropic physical inertia and
  world angular momentum; equal/opposite impulses at the same world point use
  each body's mass and rotated inverse inertia. Nonnegative accumulated normal
  impulses and clamped Coulomb tangential impulses are iterated 32 times.
- Optional stationary floor and fixed oriented box supports. Separate 12-pass
  mass-weighted geometric overlap correction avoids adding velocity; it may
  slightly alter orbital angular momentum and is not a fully geometric
  constraint solver. Restitution is calculated from pre-solve closing speed.
- Tests exercise real oblique contact and linear momentum conservation, a
  rotating box descending onto fixed support, and a rotated two-box stack
  over repeated native steps. The latter runs independently twice and compares
  exact tick/energy/penetration each step. Near-zero physical angular speed is
  normalized before axis-angle calculation, avoiding a previous invalid-axis
  failure after friction settles a body.

Scope: bounded CPU reference with direct pair search, no continuous collision
detection, warm-start cache, arbitrary mesh colliders, large-scene broadphase,
fluid coupling, joints, general fracture or GPU claim. High-speed tunneling and
deeply interpenetrating initial conditions remain limitations; the documented
stack tolerance is 0.1 mm penetration, not a universal guarantee.


## Local product integration

The product MCP tool `vloodx_oriented` operates its own isolated native world:
`create`, `add`, `inspect`, `pin`, `step` and `snapshot`. Create sets
vertical gravity and optional stationary floor. Add supplies an ID, metric
position/extents, density, orientation axis/angle, velocities, friction and
restitution. Pin sets `fixed=true` (explicitly stops motion); `fixed=false`
releases the same stable body. The snapshot returns real quaternion and
momentum data, shape, mass, fixed flag, tick, contact count and residual.
A request advances at most 30 native 120 Hz ticks.

Native C SDK capability bit 14 exposes `vloodx_oriented_create(gx,gy,gz,floor)`,
`vloodx_oriented_destroy(handle)`, `vloodx_oriented_add(handle,id,values,len,fixed)`,
`vloodx_oriented_pin(handle,id,pinned)`, `vloodx_oriented_step(handle,steps)`
(actual committed ticks) and `vloodx_oriented_snapshot(handle,out,len)` (UTF-8
JSON length query and copy). Add accepts exactly 19 doubles: position xyz,
velocity xyz, half-extents xyz, density, rotation axis xyz, angle in radians,
angular velocity xyz, friction, restitution. The managed session variant
`vloodx_session_oriented_create(ctx,gx,gy,gz,floor)` reserves 65,536 aggregate
units and retires the child with the owning context.

The integration test compares exact native JSON snapshots from an independent
linked foreign C host and local MCP process across a rotated stack, 90 native
ticks, pin/release and managed admission/retirement. No renderer or UI is
involved.

## Exact checkpoint and restart

The standalone oriented authority supports native
`oriented_save_checkpoint(world)` / `oriented_load_checkpoint(text)`.
Schema 1 is a bounded 256 KiB UTF-8 JSON envelope with SHA-256 over its exact
payload. The payload includes actual quaternion, translational velocity,
world angular momentum (which determines angular velocity), unchanged
anisotropic inertia, physical size/mass, contact materials, stable IDs and
ordering, gravity, floor, pins, completed ticks and the last contact report.
It does not renormalize the saved quaternion or reconstruct inertia through
a new body creation. No warm-start state is retained between native ticks.

Product MCP `vloodx_oriented checkpoint` returns caller-owned `text`;
`restore` takes that text and atomically replaces only the isolated oriented
world on valid input. Native C SDK `vloodx_oriented_save_checkpoint(handle,out,len)`
uses the usual length query/short-buffer contract.
`vloodx_oriented_load_checkpoint(input,len)` returns a new typed world handle;
`vloodx_session_oriented_load(ctx,input,len)` reserves the same aggregate
65,536 units before restoring a managed child. Neither path writes a file.
The caller owns storage and authentication; SHA-256 detects corruption, not
provenance. Duplicate/zero IDs, invalid pose/inertia, out-of-range
configuration and malformed or corrupted content are rejected.

Native tests verify exact restart through 120 continuing ticks. The external
gate restarts a live rotating/pinned C world in a fresh MCP process, rejects
bad digest and duplicate IDs without changing its state, then verifies
byte-identical checkpoint and continuation after another 30 native ticks.


## Native oriented framebuffer (bounded)

`oriented_frame(world, OrientedCamera)` renders the actual authoritative rotated
cuboids directly in Blood. The orthographic camera has an explicit target in
metres, 0–3 quarter-turns, and pixels per metre (4–1024). Width is 96–640 and
height is 96–480. It does not step the world or modify camera/physics state.

Each body is projected using its eight rotated corners for a conservative
screen-space bounding rectangle. Every covered sample is then tested against
the three actual rotated local slabs, selecting the nearest real face by
depth. The optional physical floor has no body owner. Wood, stone and quartz
tones are presentation colors derived from density; the standalone oriented
authority does not yet carry shared material catalogue IDs.

MCP `vloodx_oriented frame` accepts `fw`, `fh`, `turn`,
`pixels_per_m`, and camera target `x,y,z` (metres).
C SDK capability bit 21 provides
`vloodx_oriented_frame(handle,width,height,turn,pixels_per_m,x,y,z,out,len)`
as a bounded UTF-8 JSON packet with the same caller-controlled buffer contract
as snapshots. No separate JavaScript or axis-aligned renderer is used.

The packet carries `width,height,tick,turn,pixels_per_m,target,visible_pixels,
owner_ids,pixels`. `owner_ids` is the ascending stable-ID table, stored as
exact decimal strings. `pixels` uses nine ASCII bytes per run (count minus
one, little-endian RGB24, little-endian owner24, six-bit digits plus ASCII 48).
Owner zero is no body; otherwise `owner / 8 - 1` (integer division) indexes
`owner_ids`, with local face `owner % 8`:
0=-X, 1=+X, 2=-Y, 3=+Y, 4=-Z, 5=+Z.
These are real native rotational geometry ownership samples. Existing
voxel framebuffer formats and worlds remain unchanged. The bounded
oriented renderer is not a claim of full-scene 1080p60 performance.

### Tick-local separating-axis reuse (December 31, 2026)

The final 12 positional projection passes can reuse the exact normalized separating axes and projected radius sums for each body pair. This phase occurs after angular/link projection; positions change, but orientation and half extents do not. Each pair builds only its tested prefix of the original 15 axes, including the same degeneracy threshold and tie order. Current relative positions, penetration, normals, corrections and impulse ordering are unchanged. The scratch cache is local to this phase, not checkpoint state. It is enabled at 16 or more bodies (at most 7,440 axis terms and 496 prefix counters in the bounded 32-body model); smaller worlds use the previous path. Earlier link/angular projections, contact manifold creation and final penetration report still use the original SAT.

Three independent Cloud x86-64 processes each compared 120 matched full native solver ticks with the original projection. Every canonical checkpoint after every tick matched. Pooled median/p95 latencies (old → new, milliseconds): 32 separated bodies 0.907→0.787 / 4.373→3.542; 24-body ordinary stone stack 0.971→0.862 / 1.982→1.688; 21 bodies falling onto a fixed inclined cuboid 0.988→0.844 / 2.359→2.098; 16-body stack 0.513→0.474 / 2.059→2.110 (tail essentially flat). All three process medians improved in each enabled scene. Two-body unchanged control 0.041581→0.041616 ms median. The largest penetration over the 24-body stack was 7.804 μm, rockfall 1.0001 μm, identical in both routes; these are solver observations, not claims of perfect real-world physics. Unit tests include fixed-orientation moving pairs, degenerate axes and a 16-body stack with exact checkpoint continuation. [Raw receipts](../benchmarks/results/cloud-oriented-sat-cache-2026-12-31.json).

### Immutable normal and contact-row facts (December 31, 2026)

During the 32 velocity impulse sweeps, contact points, body poses, masses and inertias do not change. The native solver now computes the exact inverse mass/inertia diagonal, contact lever arms and normal effective denominator once. Relative velocity still reads the current actual momentum; tangential effective mass is recomputed for every changing tangent direction. The original addition, cross products, rotational tensor arithmetic and impulse ordering are unchanged. Facts are discarded before positional correction and never stored in checkpoints. If no contacts exist, neither array is allocated.

Three matched Cloud x86-64 processes each ran 120 full solver ticks, using PR82's final position-projection route on both sides. Median/p95 latencies (old → new, milliseconds): separated 32 bodies 1.013→0.835 / 2.024→1.519; 24-body stone stack 1.247→0.972 / 3.089→2.586; 21-body ordinary rockfall 1.200→0.966 / 5.335→2.769; 16-body stack 0.656→0.505 / 1.179→0.921; two-body contact 0.05684→0.04356 / 0.16000→0.11858. All five scenes improved in every process median, with the same canonical checkpoint at every tick. The largest observed stack overlap remained 7.804 μm and the rockfall 1.0001 μm; this does not change the solver's bounded physical model. Focused tests compare actual wall/pair relative velocity, normal/tangent effective mass and impulses against the original kernels, including a fixed body, with exact continuing checkpoints. [Raw receipts](../benchmarks/results/cloud-oriented-contact-row-2026-12-31.json).
