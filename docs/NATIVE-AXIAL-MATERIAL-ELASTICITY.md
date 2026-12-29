# Native bounded axial material elasticity

The same actual oriented rigid-body authority now supports a straight,
massless, small-strain axial elastic bar between native body centers. The
connector's cross-sectional area A and undeformed length L determine
compliance by the declared material Young's modulus E:
- stiffness k = E A / L in N/m;
- compliance c = L / (E A) in m/N;
- strain epsilon = (length - L)/L (dimensionless);
- signed axial stress sigma = E epsilon in Pa;
- signed constitutive axial force F = A sigma in N;
- stored elastic energy U = 0.5 E A L epsilon² in J.

Positive sign is tension and negative compression. The existing native
distance XPBD solver applies this actual compliance to the same body
poses/velocities and world mass; the bar has no independent simulation
or hidden body. The constitutive force is reported separately from the
solver's signed force estimate and residual. They coincide at converged
small-strain equilibrium, not necessarily in a coupled iterative
contact solve. Stored energy agrees with the existing spring energy
up to floating arithmetic. No assertion of complete integrator energy
conservation or general constitutive mechanics.

## Nominal v1 coefficients and bounded domain

These are **declared starter-model engineering-scale values**, not
calibrated material measurements or a certified property database.
Stone and wood vary widely; wood is modeled with one nominal
along-grain scalar (not a tensor), quartz with an isotropic surrogate
(not crystal anisotropic stiffness). Other IDs reject rather than
apply an arbitrary generic modulus.

| Actual material ID | Nominal Young modulus |
|---|---:|
| 1 stone | 50 GPa |
| 12 wood | 10 GPa |
| 20 steel | 200 GPa |
| 25 quartz | 70 GPa |

For every coefficient the qualified absolute strain bound is 1e-4
(0.01%), intentionally an explicit modeling restriction, not a claim
of yield or fracture strength. Creation and the completed native
detached tick must remain within this interval. A proposed larger-strain
tick rejects atomically; it does not silently clamp stress, mutate
properties, tear a connector or create fragments. Cross-section is
explicit, at least 1e-8 m² and no greater than the circular section of
radius equal to the smaller endpoint cuboid inscribed radius. Length is
0.02–100 m, also subject to existing native contact/link admission.
Derived compliance must be in the supported native 1e-9–1 m/N range;
stiffer configurations are rejected rather than softened. The existing
64-link/32-body quota applies.

## Native API

`vloodx.materials.axial_elastic_profile(material)` returns a versioned
coefficient; `vloodx.cuboid.oriented_elastic_bar_add(world,id,first_id,second_id,material,area_m2,rest_m)`
creates the ordinary bar with explicitly declared material in a
standalone oriented world (the standalone body itself has no material
catalog identity). The owning call
`vloodx.voxel.owned_oriented_elastic_bar_add(world,id,first_id,second_id,area_m2,rest_m)`
derives the coefficient from the **actual matching material identities
of both endpoints**; different/unsupported materials reject. Inspect
via `oriented_elastic_bar` / `owned_oriented_elastic_bar`, aggregate
via `oriented_elastic_bar_report` / `owned_oriented_elastic_bar_report`.
Remove through existing distance removal; it removes bar metadata too.
The separate caller-defined tensile connector failure rule cannot be
attached to a calibrated-domain bar; this law has no yield/fracture
model, and the limits are not a material failure threshold.

Optional oriented checkpoint schema7 wraps exact prior schemas1–6
and stores material/profile version/area on already existing physical
link identity. Restore recomputes compliance and rejects mismatched
metadata, invalid or large strain, duplicate identity, unrelated link
rule or unsupported profile. Owning restore also checks actual endpoint
materials. Worlds without material bars retain exact original bytes.
No new grid or fluid state.

Native analytical checks for all four profiles exercise both tension and
compression, actual unequal-material stiffness, force/energy and
equal/opposite momentum, 120-tick exact restart, out-of-domain strain
rollback, invalid metadata, and actual owning steel endpoints under
gravity with stable body/material registry. General continuum solids,
true material anisotropy, cross-section deformation, plasticity,
buckling, nonlinear behavior, temperature dependence and fracture
remain unimplemented.

## C SDK and local MCP

Global SDK capability bit 35 and owning per-world operation bit 20.
The owning bit is advertised only on actual oriented authority; a
particular bar still requires matching qualified endpoint materials.

Read native declared coefficients via C
`vloodx_material_axial_elastic_profile(material_id,output,capacity)` or
local MCP `vloodx_materials` operation `axial_elastic_profile` with the
material `id`; unsupported materials return no profile.

C exports `vloodx_oriented_elastic_bar_add(handle,id,first,second,material,area_m2,rest_m)`
and `vloodx_world_owned_oriented_elastic_bar_add(handle,id,first,second,area_m2,rest_m)`.
The owning API derives material; the standalone connector explicitly
declares its own. The suffixes `elastic_bar_remove`, `elastic_bar_inspect`,
`elastic_bar_report` support both authorities, and only the dedicated
remove operation fails on a non-bar generic distance link. The existing
distance removal still removes bar metadata automatically. Reports use
caller-owned JSON sizing/copy buffers; invalid handles/IDs return zero,
short buffers are untouched and return required size.

Local MCP `vloodx_oriented` operations `elastic_bar_add`,
`elastic_bar_remove`, `elastic_bar_inspect`, `elastic_bar_report`.
Owning `vloodx_world` operations have the `owned_oriented_` prefix.
Creation explicitly supplies link `id`, `first_id`, `second_id`,
`area_m2`, `rest_m`; standalone also supplies `material`.
No generic material parameter is applied to owning endpoints.
`scripts/verify-oriented-elastic-bars.py` qualifies actual native
release C/MCP profile parity, atomic high-strain step rejection, material
and geometry guards, stress/force/energy, and exact fresh-process restart.
