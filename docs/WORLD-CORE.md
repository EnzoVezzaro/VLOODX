# Scalar reference world: experimental contract v0.1

Vloodx is a reusable physical-pixel engine. This first world is a bounded dense
grid, intentionally a correctness baseline rather than the final storage layout.
The physics.blood continuous integration primitives remain a separate solver.
No GPU, chunking, rigid-body dynamics, force propagation or physical fluid
equations are claimed by this discrete model.

## Coordinate and ownership contract

- Coordinates are integer cell coordinates, x right and y down, origin top left.
  One tick moves a cell at most one neighboring position. Ticks do not yet map to seconds.
- Cell material 0 = empty, 1 = fixed stone, 2 = granular sand, 3 = water-like material.
  No chemical, thermal or incompressible-fluid behavior is modeled.
- `world_new(width,height)` returns an optional World (1..1024 per side).
  The World owns private storage. No raw memory is exposed.
- `insert(mut world,x,y,material)` rejects occupied/out-of-range cells and
  invalid material; `remove` only removes a populated in-bounds cell.
  Identity is monotonically assigned and never recycled within that world.
- `inspect(world,x,y)` returns an optional Cell, including stable identity;
  an in-bounds empty cell has id 0. Inspect does not mutate the simulation.
- `step(mut world)` scans bottom-up, with alternating horizontal order.
  Stone remains fixed; sand attempts down then diagonals into empty cells;
  water also attempts sideways. A per-cell tick stamp prevents double movement.
  Boundaries are closed, there is no displacement of occupied matter, and
  successful transfers preserve ID and material. Water may oscillate at rest.
- `snapshot(world)` returns dimensions, tick, number of transfers in the
  last tick, material counts and a row-major material raster. The raster is
  render data, not a complete persistence format (it does not retain identities).
- `run_demo(width,height,steps)` builds a fresh deterministic basin with a
  floor, barrier opening, sand and water. Limited to 600 steps, 30M scanned
  cell-ticks, 12..1024 side. MCP additionally limits dimensions to 128.
- No floating point arithmetic is used by the cellular update. Determinism is
  asserted locally for same inputs; cross-platform conformance is not yet established.

## Verification

`scripts/validate.sh` builds the actual native binaries and exercises SDK and
protocol behavior. It checks boundaries, stable identity, collision against a
floor, lateral motion, conservation, opening a barrier, and exact replay.

The public Blood interface is experimental. Next: split into sparse chunks with
cross-edge transfer tests, real material registry, support/connectivity and
solver integration. C ABI and renderer remain separate milestones.

The package is a reusable SDK as well as a CLI. The compiler's
`unwired_export` lint assumes an application entry point and flags tested
public library functions not reached by CLI/MCP. Only that rule is disabled;
all other lint rules remain active. SDK entry points require direct tests.
