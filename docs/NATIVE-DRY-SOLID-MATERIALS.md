# Native dry solid materials

Ordinary dry solids have physical identities separate from presentation. Grid `put` accepts the existing stable IDs 1–12 and two additions: steel (20) and quartz (25). After `resize_blocks` loads the dry body authority, mass and inertia are derived from the native body's material density and actual cubic edge, not displayed color or camera scale.

| Material | ID | Dry solver density kg/m³ | 100 mm cube mass kg | New dry pair friction / restitution (homogeneous) |
|---|---:|---:|---:|---|
| Soil (bulk legacy) | 8 | 1300 | 1.30 | 0.25 / 0 (unchanged) |
| Steel | 20 | 7850 | 7.85 | 0.45 / 0.03 |
| Quartz | 25 | 2650 | 2.65 | 0.55 / 0.15 |

The steel density is inherited from the existing native built-in catalogue. Quartz density is based on the USGS mineral reference for crystalline silica, specific gravity 2.65 ([USGS Natural Gemstones](https://pubs.usgs.gov/gip/gemstones/mineral.html)). Density is representative, not a guarantee for each alloy or mineral specimen. Friction and restitution are explicitly **starter game-model parameters**, not laboratory measurement; they depend on real surface preparation, speed and material pairing. Other intrinsic catalogue metadata is likewise illustrative. No constitutive fracture, deformation, hardness, or anisotropic crystal elasticity is implemented by this change.

New dry pair contacts use native mass-weighted impulses and Coulomb-limited dynamic friction. For an expanded material's contact with a legacy material, the latter retains existing response coefficients; pair friction is the mean and restitution is the minimum. Legacy pairs and all legacy density profiles retain their previous values. Floor and boundary response remains inelastic. Steel/quartz bodies use the bounded ordinary contact solver rather than the inelastic aligned-column projection. Expanded dry worlds are limited to 128 bodies total; larger dry grid-to-body migrations, constrained dry bodies and microcell conversion reject explicitly rather than silently switching to another material model.

Use `vloodx_world` MCP `put` / `resize_blocks` / `cube_inspect` and `vloodx_world_put` C ABI; `vloodx_materials` includes quartz. Both native direct grid and dry checkpoints preserve these IDs. The native raster's separate material palette includes actual steel and quartz tags. Sparse and fine-cell tools retain their original material coverage. The separate continuous mixed authority now admits these two solids with actual density, material-specific solid contacts and sensible thermal conductivity/capacity, as described in [mixed material authority](NATIVE-MIXED-MATERIALS.md).

Native acceptance checks use ordinary material blocks: reference mass/inertia, stable IDs and resize scaling, distinct material response, exact checkpoint continuation and pixel ownership/colors, and rejection of unsupported fine, constrained or larger dry workloads.
