# Open-source physics ports into native Blood

## Objective

Use mature open-source projects as implementation references and, where their
licenses permit, carefully selected source-port candidates. Vloodx remains a
native Blood engine: no Rust, C++, JavaScript, or foreign physics runtime is
added to the shipped core. Port algorithms and public behavior into tested
Blood modules; do not transplant whole applications, renderers, build systems,
or GPU host frameworks.

A port is complete only when the Blood implementation has:
- a documented mathematical/behavioral contract;
- source and license provenance;
- deterministic reference scenarios;
- conservation and stability assertions;
- native benchmarks with hardware and timestep metadata;
- parity tests against a small, independently specified fixture set.

## Priority source projects

| Priority | Upstream | License | Source area | Port target | Decision |
|---|---|---|---|---|---|
| P0 | [hakolao/sandbox](https://github.com/hakolao/sandbox) | Apache-2.0 | `sandbox/src/matter/matter_definition.rs`, `matter_state.rs`, `sim/ca_simulator.rs`, `object/physics_components.rs`, `object/deformation_utils.rs` | `src/materials.blood`, reaction registry, later deformable pixel/bond modules | Primary material/reaction and deformable-pixel reference. Port semantics, not Vulkan/Egui/Rapier host stack. |
| P0 | [MaxBittker/sandspiel](https://github.com/MaxBittker/sandspiel) | MIT | `crate/src/species.rs`, `crate/src/lib.rs` | Discrete material behavior, deterministic update scheduling, gas/wind interactions | Primary cellular-automata behavior reference. Preserve MIT notice if any code is translated. |
| P1 | [tpt-solutions/tpt-physics](https://github.com/tpt-solutions/tpt-physics) | MIT OR Apache-2.0 | `tpt-phys-dem`, `tpt-phys-cfd`, `tpt-phys-fsi`, `tpt-phys-electro-thermal` | DEM contacts, heat transfer, CFD and fluid-structure coupling | Specialist numerical-method reference. Port one verified method at a time; check each crate's stated maturity and limitations. |
| P1 | [tpt-solutions/tpt-process](https://github.com/tpt-solutions/tpt-process) | MIT OR Apache-2.0 | thermodynamics, phase equilibrium, fluid, heat-transfer and reaction crates | Future material thermodynamics/reaction validation | Use as a source of equations and reference fixtures, not as a game-world solver. |
| Reference only | [The Powder Toy](https://github.com/The-Powder-Toy/The-Powder-Toy) | GPL-3.0 | pressure, heat, particle and material interactions | Behavioral test cases and feature taxonomy | Do not copy or translate source into Vloodx unless the repository explicitly adopts compatible copyleft terms. |
| Reference only | [playforge-coding/sandy-2](https://github.com/playforge-coding/sandy-2) | AGPL-3.0-only | water/oil/fire/lava, weather, soil, plants, creatures | Scenario ideas and test cases only | Excluded from source ports because AGPL-3.0-only is not the chosen permissive-port path. |
| Excluded | [R74nCom/Sandboxels](https://github.com/R74nCom/sandboxels) | R74n Content License, all rights reserved | hundreds of elements and reactions | No source/data port | Do not copy code, element definitions, names/descriptions, or assets without separate permission. |

License labels above were checked against the upstream repository license files or manifests during this research. Re-check the exact commit and dependency licenses before every future source translation. A repository's top-level license does not automatically cover third-party code, assets, datasets, or dependencies.

## Port sequencing

### P0 — Material identity and constitutive properties

- [x] Introduce the shared typed material metadata catalogue in Blood.
- [x] Preserve the current voxel palette IDs and add starter entries for ice, steam, smoke, ash, meat, bone, steel, oil and combustion products.
- [ ] Replace hard-coded material classifiers in voxel, granular, fluid and thermal solvers with explicit adapters.
- [ ] Add versioned material serialization and custom material registration through the public SDK/MCP boundary.

### P0 — Reaction model

- [ ] Implement declarative reaction rules with reactants, products, directional/contact conditions, temperature range, rate law and energy change.
- [ ] Validate mass and elemental composition before execution.
- [ ] Track reaction mass and energy ledgers; no invisible creation/deletion.
- [ ] Port bounded contact-reaction semantics from the Apache-2.0 sandbox reference.
- [ ] Add water/ice/steam phase transition fixtures and wetting/drying of soil.
- [ ] Add combustion fuel/oxidizer accounting, with smoke/ash/char products.
- [ ] Add cooking, drying and decomposition as separate organic-material state transitions.

### P1 — Discrete matter behaviors

- [ ] Port selected Sandspiel-style powder/liquid/gas update rules to a deterministic native Blood scheduler.
- [ ] Replace frame-random behavior with seeded, reproducible per-cell randomness.
- [ ] Add per-material movement/dispersion and density displacement rules.
- [ ] Test order independence, no double updates, stable identity and exact mass counts.

### P1 — Mechanical and thermal coupling

- [ ] Translate selected DEM contact laws from tpt-phys-dem (Hertz normal force, damping, Coulomb-limited tangential friction).
- [ ] Add heat conduction between DEM contacts with energy conservation.
- [ ] Add bounded fluid-solid momentum exchange; do not port placeholder FSI traction as validated stress.
- [ ] Add connected/deformable pixel constraints and fracture.

### P2 — Numerical parity and performance

- [ ] Create small golden scenarios per port, with exact units and solver settings.
- [ ] Compare scalar Blood results against independently calculated analytic cases.
- [ ] Add native release benchmarks for each solver and mixed material scenes.
- [ ] Only then evaluate SIMD/GPU implementations.

## License and provenance policy

- Keep Vloodx core free of AGPL/GPL source ports unless the project deliberately
  changes its distribution license after owner review.
- For MIT ports, preserve copyright and permission notices in a dedicated
  `THIRD_PARTY_NOTICES.md` or per-source notice.
- For Apache-2.0 ports, preserve the license, applicable NOTICE content,
  copyright attribution, and mark modified files; include patent terms.
- Prefer independent implementations from published equations when possible.
- Never copy element databases, art, textures, names/descriptions, or code from
  a repository whose license does not permit the intended use.
- Record upstream repository URL, commit SHA, file path, source license, port
  date, and local destination for every translated source unit.
