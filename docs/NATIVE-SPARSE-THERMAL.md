# Native sparse thermal authority

Every resident sparse cell now carries its own material ID, stable identity,
movement stamp, sensible heat (`heat_mj`) and retained moisture mass
(`moisture_mg`). These fields move with the same actual cell during native
granular transfers. There is no parallel mutable thermal grid.

## Library API

```blood
let .Some(w)=vloodx.chunks.new(32,16,16,4) else {return}
assert vloodx.chunks.put(mut w,15,4,4,4)
assert vloodx.chunks.put(mut w,16,4,4,4)
assert vloodx.chunks.add_heat(mut w,15,4,4,50400)
assert vloodx.chunks.step_coupled(mut w,1000)
let state=vloodx.chunks.thermal_stats(w)
assert state.residual_heat_mj==0
```

- `add_heat`: signed explicit sensible-energy input, in millijoules.
- `add_moisture`: external retained ambient-temperature water, in milligrams,
  limited by material porosity and representative dry mass; this raises the
  same cell's heat capacity. It does not imply moisture diffusion/evaporation.
- `temperature_mc`: derived signed millidegrees Celsius from cell energy
  and material heat capacity; no state is overwritten by this view.
- `step_heat`: advance sensible heat through available occupied faces,
  1..1000 milliseconds per call, with at most 256 resident blocks.
- `step_coupled`: step granular motion and then conduct heat in the same
  world. It requires a resident quota of no more than 256 blocks; explicit
  granular stepping remains separately available.
- `thermal_stats`: resident, paged and logical inventories, declared
  signed energy input, removed heat, introduced/removed moisture and residuals.
  The conserved quantity is sensible heat relative to the declared
  reference, not total thermodynamic energy including latent energy.

## Numerical model

The model uses the shared native material catalogue's specific heat and
thermal conductivity, a representative 1g dry parcel, reference 20°C, and
equal-area 1cm contact geometry. Moisture capacity is derived from catalog
bulk density and porosity using water density, capped at 1g retained per dry
gram. Each occupied face uses harmonic-mean material conductivity and
temperature difference. An integer-millijoule exchange is applied with
exact opposite sign on both cells and capped at pair equilibration; this
prevents an explicit timestep from crossing pair equilibrium. Temperature
is intentionally bounded to 0–80°C, avoiding a claim of modeled freezing,
boiling, combustion or phase transitions in this sparse backend.

At each step, actual resident chunks are scanned for nonzero energy. Only
occupied faces touching that active thermal frontier are collected, deduped
and sorted by global coordinate/axis; each exchange is evaluated once.
New heated cells enter the next step's frontier. There is no scan of the
logical empty world, and no heat flow into an unloaded region. This is
deterministic pairwise sensible conduction, not a scientific CFD solver or
an absolute-time physically calibrated granular simulation.

External moisture is added at the reference temperature: sensible energy
stays conserved while heat capacity changes. Erasing an occupied cell
declares both removed energy and removed moisture in the ledger. Ordinary
movement and paging do not count as external input/removal. A zero
residual measures exact discrete bookkeeping, not physical model error.

## Checkpoints and streaming

Sparse checkpoint schema 3 and page packet schema 2 persist the thermal
cell fields and logical inventory. Old checkpoint schema 1/2 and page
schema 1 payloads load as reference-temperature, zero-extra-moisture
records; old-format packets cannot silently introduce nonzero thermal data.
The loader validates material-dependent bounds and the ledger against
resident and reserved paged heat/moisture. A restored page must match its
outstanding checksum, occupancy and thermal inventory reservation before it
is committed. Unloaded boundaries remain insulated until restored.

## Native verification

Blood 0.0.26 on Apple Silicon:

```sh
blood test -k "sparse heat" --show-output
blood test -k "coupled granular" --show-output
blood test -k "paged thermal" --show-output
blood test -k "material catalogue heat" --show-output
blood test -k "chunk" --show-output
```

The four new behavior fixtures passed: two adjacent bricks exchange heat
across a chunk seam with exact energy conservation and no pair overshoot;
an ordinary falling sand cell crosses a chunk seam carrying stable ID,
sensible heat and retained moisture; a nonresident heated/moist chunk is
insulated, persists through a fresh schema-3 checkpoint and exact packet
restore and then reproduces 20 coupled steps with byte-identical states and
zero residuals; different material heat capacities attain equal temperature
at different energies, and higher catalogue conductivity transfers more
energy. Invalid temperature and moisture additions fail without changing
the ledger. All 23 chunk-selected tests passed, including prior paging,
quota, migration, halo and deterministic replay.

These are shared-authority thermal and granular capabilities in the native
sparse backend. The distinct larger coupled `voxel.World` landscape,
continuously resized body backend, phase-change model, and atmosphere are
not merged into this sparse solver by this change.
