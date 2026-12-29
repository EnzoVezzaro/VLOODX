---
name: vloodx-material-physics
description: Define, validate, and reason about physical materials and cross-system interactions in Vloodx.
---

# Vloodx material physics

Read `docs/physics/MATERIAL-CONTRACT.md` and
`docs/physics/PORTING-PLAN.md` before changing material behavior.

## Core rules

- A material ID is stable content identity, never a storage index.
- Use the shared `vloodx.materials.Material` schema and explicit integer units.
- Keep material family separate from thermodynamic phase.
- Fire is a combustion/reaction state, not a mass-carrying material.
- Meat/tissue is organic matter with tracked moisture and thermal properties;
  cooking, drying, freezing, burning and decomposition are distinct transitions.
- A property catalogue does not implement a solver. Never claim that a material
  burns, flows, fractures or cooks until a native system and tests do so.
- Do not let a solver reinterpret density, heat capacity, viscosity, friction,
  or enthalpy without an explicit unit conversion and representation contract.

## Conservation checklist

Before implementing a material interaction, define:
1. reactant and product mass (including gas and residue);
2. momentum exchange and external forces;
3. sensible and latent energy;
4. boundary sources/sinks;
5. stable identity/lineage after split, merge or phase change;
6. deterministic rate and scheduling rules;
7. analytic or golden tests and a native benchmark.

## Porting checklist

Use only the source projects and license decisions recorded in
`docs/physics/PORTING-PLAN.md`. Never translate GPL/AGPL code into the core
without explicit license approval. Preserve MIT/Apache notices and record
exact upstream commit/file provenance for any translated code.
