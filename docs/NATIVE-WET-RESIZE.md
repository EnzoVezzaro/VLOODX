# Native physical size editing in bounded wet worlds

The owning public `resize_blocks` operation now routes an eligible bounded
ordinary wet grid through the existing transactional native mixed migration.
This is the same actual owning World, not a newly generated landscape or a
camera/viewport change. Its current live IDs, SI centers/velocities, tick and
material identities are retained; the obsolete grid authority is retired
only after the complete replacement evaluates successfully. The first wet
edit consumes the current grid representation, subsequent edits operate on
the same native mixed bodies/parcels. No scene reset is involved.

A physical edge edit changes real native solid collider edge and liquid
nominal spacing in metres (20–400 mm qualified mixed range). The original
metric grid pitch, domain extent and logical dimensions stay fixed. Density
is preserved and changed volume is an explicit external mass and enthalpy
edit, not hidden material creation; native mass/energy delta and residuals
remain observable. Centers and velocities remain fixed at commit; actual
later native steps determine motion/support/contact. Enlargement that cannot
fit existing centers in the closed native domain rejects atomically instead
of silently moving matter. Screen resolution/camera is not an input.

Eligibility is deliberately bounded by the existing mixed native solid and
liquid capacities, ordinary supported material/phase, 20–400 mm original
pitch and metric domain ≤80 m per axis. Unsupported authored topology/bonds,
linked finer storage, retained moisture, ice/vapor lattice phases, active
water-column/hydrology state (including sea/basin/flow), weather/fronts/zones,
unsupported owner/thermal state or oversized landscapes continue to reject
without mutation. In particular a full large ocean or river terrain is not
a qualified automatic mixed migration. It must not be falsely advertised as
resizable through this path. Existing mixed retained pore-water state now
reports `cube_resize_supported=false` rather than promising an edit its native
solver rejects. Uncoupled dry body resize behavior is unchanged.

Native host `resize_target_hz(world)` returns 120 for eligible/current mixed
resize, 60 for dry resize and zero for unsupported authority. Hosts owning
an exact rational clock must rebase to that rate atomically with the physical
operation (cannot silently discard pending fractional clock credit). Local
MCP uses this preflight; direct C SDK callers can query native World model
rate after successful operation. The active owning World contract and
snapshot capability now reveal actual wet admission.

Native tests exercise the public operation on an ordinary bounded wet grid:
shrink and enlarge actual native edge without changing centers/domain/tick,
stable IDs, native mass/energy edit ledger, exact checkpoint restore and
subsequent actual gravity/pressure motion; unsupported basin, authored bonds
and floor-clipping growth preserve exact native checkpoint.
