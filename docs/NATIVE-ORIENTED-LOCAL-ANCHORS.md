# Native oriented local-anchor links

The existing owning oriented solver supports one additional bounded link model:
distance between two **body-local metric points** rigidly attached to ordinary
native cuboids. The center-to-center API remains unchanged, including its
center-only arithmetic and checkpoint encoding.

Native Blood calls:
- `vloodx.cuboid.oriented_anchor_add(world, id, first_id, second_id, first_local, second_local, rest_m, compliance_m_per_n)`
- `vloodx.cuboid.oriented_anchor(world, id)` reports local/world endpoint
  coordinates alongside length, extension, signed link force and energy.
- `vloodx.voxel.owned_oriented_anchor_add` and `owned_oriented_anchor`
  address the same owning authority, not a second assembly.
- Existing distance removal, pin, report, step and checkpoint operations also
  apply. Both endpoints may be zero: this takes the legacy center-only route.

For each fixed 120 Hz step, a scalar XPBD link has constraint
(C=|x_b+R_b r_b-x_a-R_a r_a|-L). With unit direction n, linear gradients
are -n and n, rotational gradients are -R_a r_a × n and R_b r_b × n.
The denominator includes inverse masses, each world inverse-inertia
quadratic form and compliance divided by dt². Corrections update the native
poses; corresponding projected link impulses update linear velocity and
world angular momentum. Contact geometry is the same real OBB solver
and closed/open-domain policy. Pins contribute zero generalized inverse mass.

Limits: 32 bodies, 64 links, one link per unordered pair, finite endpoint
coordinates within actual local half-extents, existing bounded rest/compliance.
An iteration rejecting a rotation correction above 0.25 rad, invalid speed
or non-convergent hard constraint rejects the detached candidate atomically.
Soft joint residual is explicitly measurable, not guaranteed universally
small; e.g. off-center compliant stacked bodies may settle with greater
extension than a center spring. Projection work includes rotational-energy
change; the discrete scheme is not claimed to conserve total energy or
angular momentum exactly for large corrections, contact or fixed supports.
No hinge, general joint, anchor outside body, plasticity or arbitrary
large-step/contact convergence claim.

Checkpoint optional nested oriented schema 4 contains local anchors when any
offset is nonzero. Schema 1, 2 and 3 byte formats remain untouched for worlds
without offsets; the enclosing owning schema is unchanged. Native tests
check analytic rotational impulse in a small free-pair perturbation, equal
and opposite internal linear momentum, fixed-anchor gravity torque,
near-center linked OBB stack contacts, invalid endpoint rejection, exact
checkpoint continuation, and true owning state with no grid arrays.

## C SDK and local MCP

SDK feature bit 30 advertises the adapter. Per-world operation bit 17
advertises native local anchors on an actual owning oriented world, never
on dry grid or mixed modes. C ABI exports:
- `vloodx_oriented_anchor_add` and `vloodx_world_owned_oriented_anchor_add`
  receive handle, link ID, first and second body IDs, pointer to exactly six
  finite doubles in [first xyz, second xyz] order, element count, rest
  length in metres, and compliance in metres/newton.
- `vloodx_oriented_anchor_inspect` and
  `vloodx_world_owned_oriented_anchor_inspect` receive handle, link ID,
  output pointer and byte capacity. Zero capacity returns the required
  UTF-8 JSON size. A short buffer returns size without writing; invalid
  handles/IDs return zero. Existing distance removal and pin functions apply.

Example local MCP call on a valid owning oriented world with body IDs
1 and 2, both actual local half-widths at least 0.04 m and appropriately
spaced anchor positions:

```json
{"name":"vloodx_world","arguments":{"op":"owned_oriented_anchor_add","id":9,"first_id":1,"second_id":2,"first_local":{"x":0,"y":0,"z":0},"second_local":{"x":0.04,"y":0,"z":0},"rest_m":0.404,"compliance_m_per_n":0.0001}}
```

Inspect with `owned_oriented_anchor_inspect` (ID 9), remove with
`owned_oriented_distance_remove`. The independent `vloodx_oriented`
tool uses `anchor_add`, `anchor_inspect` and `distance_remove` with the
same arguments. These calls do not change the tick rate or render source.
Use the existing checkpoint operations to persist the exact link state.
The standalone C host and fresh MCP processes are checked by
`scripts/verify-oriented-anchors.py` after the native SDK/MCP release builds.
