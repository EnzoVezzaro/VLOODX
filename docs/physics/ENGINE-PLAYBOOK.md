# Vloodx engine physics playbook

Research date: 2026-12-29. This is a **project engineering playbook**, not a
claim that Vloodx has reached feature or numerical parity with mature engines.
The ten entries are a curated cross-section of production, open-source,
2D and web game engines relevant to this project; there is no objective global
"best game engines" ranking. Sources are upstream documentation.

## Ten reference engines and applied decisions

| Engine | Upstream technique | Vloodx decision / evidence |
|---|---|---|
| 1. Unreal Engine / Chaos | Geometry collections hold explicit breakable constraints; actual contact and break events can drive presentation. [Destruction overview](https://dev.epicgames.com/documentation/unreal-engine/destruction-overview), [physics overview](https://dev.epicgames.com/documentation/unreal-engine/physics-in-unreal-engine) | Apply explicit reciprocal authored bonds; disconnected islands release original material IDs. Visual fields are separate from physics. General joints, strain and rigid clusters remain unimplemented. |
| 2. Unity | Fixed-step physics, bounded catch-up, sleeping and targeted solver iterations. [Physics CPU optimization](https://docs.unity3d.com/6000.0/Documentation/Manual/physics-optimization-cpu.html) | Native deterministic unit ticks; browser fixed clock with bounded catch-up. Grounded structural graph is cached; validated dynamic sleeping and iterative constraints remain future work. |
| 3. Godot | Separate static/kinematic/dynamic bodies, fixed physics ticks and render interpolation; dynamic bodies respond through the solver. [Physics introduction](https://docs.godotengine.org/en/stable/tutorials/physics/physics_introduction.html), [interpolation](https://docs.godotengine.org/en/stable/tutorials/physics/interpolation/physics_interpolation_introduction.html) | Authored bonded cells, intact kinematic assemblies and loose dynamic cells explicitly differ. Loose cells have fixed-point velocity/gravity/contact integration. Full interpolation between physical snapshots is pending. |
| 4. O3DE / PhysX | Explicit collider/body modes, material properties, fixed step, CCD and debug views. [Dynamic rigid body](https://docs.o3de.org/docs/user-guide/components/reference/physx/rigid-body/), [global configuration](https://docs.o3de.org/docs/user-guide/interactivity/physics/nvidia-physx/configuring/configuration-global/) | Separate material from body mode; bounded integer cell traversal checks occupancy before transfer and treats game marker misses honestly. True continuous rigid-shape detection remains pending. |
| 5. Bevy / Avian | Modular ECS physics, dynamics, collision queries, constraints and sleeping. [Avian upstream](https://github.com/avianphysics/avian) | Native modules separate bonds, occupancy, translational contacts, choreography, and snapshots. Dynamic-cell index retained; ECS/island scheduler and parallel broadphase future work. |
| 6. Defold | Static/dynamic/kinematic collision objects; friction/restitution and fixed-update lifecycle. [Collision objects](https://defold.com/manuals/physics-objects/), [physics](https://defold.com/manuals/physics/) | Dynamic loose cells resolve bounded axis paths, use dimensionless material rebound and floor friction. Kinematic assembly translates atomically until contact. |
| 7. Phaser / Matter | Explicit sleeping/waking and collision body lifecycle. [Sleep component](https://docs.phaser.io/api-documentation/4.1.0/namespace/physics-matter-components-sleep) | Do not treat touching or a zero-movement frame as permanent attachment. Dynamic fragments remain active until a verified sleep strategy exists. |
| 8. Cocos Creator | Gravity, fixed step, substeps, friction, restitution and configurable collision layers. [Physics settings](https://docs.cocos.com/creator/3.4/en/editor/project/physics-configs.html) | Fixed-step clock is independent of browser draws; bounded catch-up and native cell contacts. No claim of general layer filtering, friction model or collision-matrix parity. |
| 9. GameMaker | Physics update frequency and iteration count distinct from game/render updates. [Update speed](https://manual.gamemaker.io/beta/en/GameMaker_Language/GML_Reference/Physics/The_Physics_World/physics_world_update_speed.htm), [iterations](https://manual.gamemaker.io/beta/en/GameMaker_Language/GML_Reference/Physics/The_Physics_World/physics_world_update_iterations.htm) | Lab clock selects 30/60 native ticks per second, with batch/catch-up bound. Native unit steps remain deterministic; actual throughput depends on viewport cost. |
| 10. Flax | Dynamic rigid bodies have gravity, colliders, CCD options, mass and velocity limits. [Rigid bodies](https://docs.flaxengine.com/manual/physics/rigid-bodies.html) | Loose-cell translational velocity/remainder is persistent, bounded per tick and checked along occupied grid cells. Dynamic mass, rotational inertia, torque, real collision shapes and continuous shape contacts pending. |

Additional specialist physics references: [Box2D simulation](https://box2d.org/documentation/md_simulation.html)
for time-stepping and contacts; [Jolt architecture](https://jrouwe.github.io/JoltPhysicsDocs/5.5.0/)
for islands and iterative constraints; [Rapier rigid bodies](https://www.rapier.rs/docs/user_guides/rust/rigid_bodies/)
for body types, contacts, sleep and continuous collision. These are references,
not imported source code or dependencies.

## Correctness rules, in order

1. **State is authoritative.** All participating material pixels have unique
   IDs. Renderer reads immutable snapshots; an effect cannot invent a contact.
2. **Authored bond ≠ contact.** Reciprocal face constraints are created only
   when authoring joined solid cells. Editing/releasing a cell removes both
   directions; coincidental contact cannot create a weld.
3. **Released cells become dynamic.** Unanchored authored islands are
   released in a support pass, retain material and ID, and enter the dynamic
   index. Loose matter has fixed-point velocity, residual subcell position,
   gravity, bounded axis traversal, contact rebound and tangential damping.
   A cell on a sidewall with empty space below must fall.
4. **No skipped cell on a traversed axis.** Native movement uses discrete
   axis occupancy checks at every traversed cell, not just its endpoint.
   Generic point-like marker paths check intermediate cells; an empty path
   is a miss, not a fabricated contact. A resolved simulation contact can
   cause an authored game event; there is no real-world explosive model.
5. **Grounded versus sleeping.** Authored bonds are cached until edit;
   dynamic cells are not omitted just because they touched a structure.
   Future sleep implementation must wake upon lost support or changed contact.
6. **Fixed simulation ticks.** Reference and optimized implementations must
   match at equal tick histories. Rendering, wall-clock catch-up and cosmetic
   atmosphere may differ; do not equate the UI FPS to solver ticks.
7. **Contracts & observability.** Per-step unique occupancy, conserved material
   counts except explicit editing, reciprocal bonds, finite bounded motion,
   contact IDs, released-cell totals and airborne loose-cell count.
8. **Presentation is not a solver.** Water/tornado/burst cosmetics are artistic
   choreography layered over actual native cell transfers. This solver is a
   discrete game-oriented material model, not stress, fluid dynamics,
   aerodynamic, or deformable-body validation.

## Regression gate

Run `scripts/validate.sh`. The new `scripts/verify-physics.py` test catches
the original "hanging pixels" complaint: three adjacent unbonded pixels may
touch a vertical authored column but all must settle. The prism and fictional
city are exercised to settlement and must retain all matter, with zero
airborne loose cells. Native tests additionally assert reciprocal bond
release, support loss, accelerated loose fall with swept cell stops, real
contact IDs and an empty path miss. Dense/active exact state parity remains
a required gate.

## Next engine gates (not implemented)

- Real shared backend contracts: units, body types, material density,
  restitution/friction, deterministic snapshots and replay. Then a unified
  2D/3D dynamic-body interface.
- Contact manifold and projected iterative solver, angular motion, inertia,
  convex/raster shapes, constraints, support stability and toppling tests.
- Constraint islands, wake-on-contact and lost support, robust sleep;
  spatial chunks/dirty support graph rather than global rebuilds.
- True continuous moving-shape query, broadphase and manifold conformance.
- Sparse occupancy and adaptive material chunks; real large-scene benchmarks
  with CPU/native/transport/browser GPU frame times separately.
- GPU compute only after scalar conformance, visual and timing evidence.

## Planar rigid backend

Scenario 16 runs eight 240 Hz substeps per 30 Hz tick. Disks use SI units,
solid-disk inertia, normal restitution, Coulomb-limited tangent impulses and
24 ordered contact sweeps. A kinetic energy bound limits travel to a quarter
of the smallest radius per subdivision. The solver rejects ticks requiring
more than 128 subdivisions. This reduces crossing risk but does not guarantee
continuous grazing contact. The plane normals must be unit length. The
workshop is isolated from the voxel lattice and accepts step/reset, with no
voxel editing. Arbitrary convex shapes, 3D inertia and voxel coupling remain
open. Run the rigid benchmark in scripts/validate.sh for 2,400 native ticks.
