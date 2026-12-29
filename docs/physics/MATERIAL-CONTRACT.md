# Unified material contract

## Purpose

Vloodx currently contains several independently verified physical solvers:
voxel/granular motion, shallow-water hydrodynamics, particle fluids, atmosphere,
thermal enthalpy, and incompressible CFD. Their state representations are
intentionally different. A shared material identity and property contract is
the first step toward coupling them without pretending that every material is
a rigid voxel.

This document defines the contract for the native Blood catalogue introduced
in `src/materials.blood`. It does not claim that every solver consumes the
catalogue yet.

## Material identity and phases

Material IDs are stable content identifiers. ID zero is reserved for empty
space. The first twelve IDs preserve the existing voxel palette; IDs 13–24
add ice, steam, smoke, ash, raw/cooked meat, bone, steel, oil, charcoal,
oxygen and carbon dioxide.

A material has both a family and a phase:

- Families: mineral, aqueous, organic, metallic, gas, residue.
- Phases: solid, powder, liquid, gas.

Fire is not a mass-carrying material. It is a combustion/reaction state that
consumes fuel and oxidizer, transfers heat, and creates products such as smoke,
ash and char. Treating a flame as an ordinary pixel would make mass accounting
and energy release ambiguous.

## Units and meaning

| Property | Unit | Meaning |
|---|---|---|
| Density | g/m³ | Bulk or particle density for the owning solver's stated representation |
| Specific heat | J/(kg K) | Sensible energy per unit mass and temperature |
| Conductivity | mW/(m K) | Heat conduction coefficient |
| Dynamic viscosity | mPa·s | Resistance to shear in a fluid representation |
| Static/dynamic friction | permille | Dimensionless contact coefficients × 1000 |
| Restitution | permille | Normal rebound coefficient × 1000 |
| Porosity | permille | Pore-volume fraction × 1000 |
| Moisture | permille | Water mass fraction × 1000 |
| Ignition threshold | m°C | Negative one means not combustible |
| Latent heat | J/kg | Energy per unit mass for phase change |
| Hardness / tensile strength | Pa | Mechanical resistance metadata |
| Combustion energy | kJ/kg | Starter fuel-energy parameter; zero means inert |

All catalogue values are integer-encoded. They are initial game-simulation
parameters intended to be calibrated against chosen reference datasets and
specific solver resolutions. They are not universal constants, certified
material datasheets, or a promise of engineering accuracy. Density must be
interpreted with the represented material: grain density, bulk soil density,
and porous voxel density are not interchangeable.

## Conservation and coupling requirements

A coupled material system must preserve:

1. **Mass by material/species.** Transfers move existing mass; reactions record
   reactant and product inventories. Phase changes preserve mass.
2. **Momentum where modeled.** Contact and fluid-solid exchange must apply
   equal-and-opposite impulses unless an external force or boundary flux is
   recorded.
3. **Energy.** Sensible heat, latent heat, reaction enthalpy, and boundary
   sources/sinks must be accounted for in one declared unit system.
4. **Identity and provenance.** Splitting, merging, phase change, and reaction
   must have documented ID/lineage semantics.
5. **Water content.** Wet soil, raw tissue, and cooked/dried tissue must not
   create or destroy water silently; moisture is a tracked constituent, not a
   visual tint.

Reaction execution is not part of the initial catalogue implementation.
Before a reaction can mutate a world, its stoichiometric mass balance,
energy source/sink, temperature range, rate law, and product IDs must validate.
A material property alone must never cause an unbounded reaction.

## Solver adapters

The same material definition may be consumed differently by each solver:

- Discrete voxel world: occupancy, stable identity, bonds, fracture and
  derived visual surfaces.
- Granular DEM: grain density, radius, contact stiffness, damping and friction.
- Particle/control-volume fluids: density, viscosity, heat capacity, pressure
  and transport coefficients.
- Thermal cells: mass, enthalpy, heat capacity, conductivity and latent heat.
- Atmosphere: gas density, heat capacity, moisture and species transport.

A solver must declare its effective units, timestep/stability bound, spatial
resolution, boundary conditions, and approximation level. It must not silently
reinterpret a catalogue value in a different unit system.

## Initial catalogue status

Implemented in this PR:
- Typed family and phase enums.
- Integer-valued property schema and explicit units.
- Validation for IDs, positive density/heat capacity, coefficient ranges,
  friction ordering, gas phase consistency and combustible metadata.
- 24 built-in starter definitions, including raw/cooked meat and bone.
- Lookup by stable ID and duplicate rejection.

Not yet implemented:
- Runtime reaction graph and stoichiometric solver.
- Coupling the catalogue into every existing world/solver.
- Dynamic moisture transport, combustion, decomposition, cooking, corrosion,
  pressure, and general phase transport.
- Calibrated physical datasets and solver-specific constitutive models.
