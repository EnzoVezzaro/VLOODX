# Native bounded liquid/solid contact adapter

The native position-based particle reference solver can perform one 120 Hz substep with a caller-owned collection of axis-aligned solid cube bodies. The existing fluid gravity and density projection are unchanged. A native sphere–cube closest-point contact (including actual rounded corners and a deterministic inside-face case) delegates to the existing mass-weighted contact resolver and writes updated liquid positions/velocities and the caller's actual solid positions/velocities. It does not advance the solid integrator separately. The caller controls the common substep clock and world boundaries.

Validated: equal/opposite linear impulse conservation, separation, interior and corner contact, actual movement changes in a mixed ordinary tank, retained cube ID, liquid particle count, nominal volume, and mass. Three new native tests plus five existing particle-fluid tests pass.

This is a bounded CPU reference: at most 4,096 liquid particles and 1,536 solid cubes. The liquid contact envelope is spherical, not a physically exact cube-shaped water parcel. Coupled contact takes place after density projection; repeated iterations do not constitute a validated free-surface CFD solution. No pressure-derived buoyancy, dynamic rotation integration, continuous contact, wetting or thermal transfer is claimed by this adapter.

## Integration gate

The existing grid-native `voxel.World` keeps fluid/thermal state in fixed-lattice records. Its independent cube mode bypasses the old grid step entirely. Mixed-world resize must transactionally migrate stable liquid IDs, parcel mass/volume and enthalpy to one continuous parcel authority; preserve original center and velocity at the resize boundary; distinguish explicit user mass edits from conserved simulation updates; invoke the body and parcel components on the same native scheduler; derive one raster and water surfaces from actual current body/parcel positions rather than stale lattice cells. Large domains need sparse neighbor search in place of the reference all-pairs density projection. The bounded adapter is a building block, not proof of that integration.
