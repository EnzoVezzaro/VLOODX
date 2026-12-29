# Native bounded relative-axis angular constraint

An ordinary relative axis cone adds a single unilateral rotational
constraint to actual owning/standalone oriented rigid cuboids. It is
not a full hinge or ball-and-socket position joint. It constrains
maximum angular separation between selected unit axes rigidly attached
to each body; **all translation and relative twist remain free**.
Combine with the existing point-distance connector if a translational
constraint is needed. This sequential split remains bounded and may
reject incompatible hard constraint graphs.

Native Blood APIs:
- `vloodx.cuboid.oriented_angular_limit_add(world,id,first_id,second_id,first_local,second_local,max_angle_rad,compliance_rad_per_nm)`
- `oriented_angular_limit_remove(world,id)`, `oriented_angular_limit(world,id)`,
  `oriented_angular_report(world)`
- The corresponding `vloodx.voxel.owned_oriented_angular_limit_add`,
  `owned_oriented_angular_limit_remove`, `owned_oriented_angular_limit`
  and `owned_oriented_angular_report` operate on the sole migrated authority.

Bounds: 32 oriented bodies, 32 angular rows, one angular row per
unordered pair, separate angular ID namespace. Axes must be finite
body-local unit vectors (norm within 1e-6), maximum separation
0.02–3.12 rad, angular compliance zero (hard) or 1e-9–1 rad/Nm.
Pins have zero generalized inverse inertia; pairs of two pins are
not admitted. No translational mass is invented for this rotational row.

At 120 Hz let actual world axes a=R_a u_a and b=R_b u_b.
Angle = atan2(|a×b|, a·b), C=angle−max. With n=(a×b)/|a×b|,
angular gradients are -n, +n. The native XPBD denominator is
g_aᵀ I_a⁻¹ g_a + g_bᵀ I_b⁻¹ g_b + compliance/dt².
Multiplier is unilateral (lambda<=0); pose corrections apply actual
native world inverse inertia and computed signed increment; native
world angular momentum receives corresponding opposing impulses.
No extra gravity integration or translation impulse is introduced.
The ordinary OBB contact pass operates on the corrected geometry;
a positional contact projection is run only for an angular iteration
that changes pose. Free twist and inactive limits add no correction.
Native solid contacts can still impart their own torque.

The report exposes body-local/world axes, angle, positive excess,
complementarity residual, resisting torque -lambda/dt²,
positive soft stored elastic energy max(0,C)²/(2 compliance),
and rotational kinetic work of the last angular projection.
The 32-iteration budget is fixed, not a convergence guarantee.
Hard excess >1e-5 rad, ambiguous antiparallel correction axis,
oversized per-iteration correction >0.25 rad, invalid angular speed
or incompatible geometry rejects the detached whole tick. Soft
residual is reported explicitly. No claim of exact total energy
conservation or general multibody constrained dynamics.

Optional nested oriented checkpoint schema6 preserves ordered angular
rows, multipliers and last projection accounting, wrapping exact existing
schemas1–5. No angular rows means the previous canonical bytes are returned.
Restore validates IDs, axis/angle/compliance bounds, unilateral multiplier
and hard convergence when appropriate. The owning outer checkpoint format
is unchanged.

Tests: analytic small-angle unequal-inertia couple torque with zero
net angular momentum and no translation; fixed support with free twist
and translation; hard-limit correction and atomic antiparallel failure;
tampered positive multiplier rejection; exact 120-tick continuation;
actual owning floor/pair contacts with local-anchor/connector-failure
metadata, stable bodies/materials and exact owning checkpoint.

## C SDK and local MCP

Global C SDK capability bit 34 and owning per-world operation bit 19.
The owning capability is advertised only on the actual oriented authority.

C exports `vloodx_oriented_angular_limit_add` and
`vloodx_world_owned_oriented_angular_limit_add` accept a handle,
constraint ID, first and second body IDs, a pointer to exactly six
doubles [first local unit axis xyz, second local unit axis xyz], element
count, maximum angle (rad), and angular compliance (rad/Nm).
Corresponding suffixes `angular_limit_remove`, `angular_limit_inspect`,
`angular_report` use normal handle/ID and bounded caller-owned JSON
buffer conventions. Missing IDs/invalid handles return zero; short
output buffers remain untouched and return the required capacity.

Local MCP `vloodx_oriented` operations `angular_limit_add`,
`angular_limit_remove`, `angular_limit_inspect`, `angular_report`.
Owning `vloodx_world` operations use the `owned_oriented_` prefix.
Addition requires explicit `id`, `first_id`, `second_id`,
`first_local` and `second_local` xyz unit vectors,
`max_angle_rad`, `compliance_rad_per_nm`. These local coordinates are
axes, not metric anchor offsets for this operation. Activation does
not advance time. A singular antiparallel axis correction rejects
the native tick with exact prior checkpoint intact.

`scripts/verify-oriented-angular-cone.py` tests actual released native
C and MCP implementations, including stale/invalid operations, singular
tick rollback, prior connector rule preservation, per-world capability,
required-size buffers and exact fresh-process restart.
