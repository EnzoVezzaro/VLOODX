# Native ordinary grid water: supported surface redistribution

The ordinary lattice water model combines stable liquid voxel identities with an
integer Q8 subcell free-surface displacement and conservative edge flux. A
surface hole one voxel lower than an adjacent wet column can now receive volume
through the exposed free surface if the actual contiguous supported water
intervals share a submerged face. In this new unequal-height path, closed
barriers, vertically disjoint pools, and unsupported falling parcels do not
make pressure connections. Legacy equal-height wave connections retain their
previous behavior and are not a general fluid contact model.

Native surface pressure uses the total elevation, not just wave displacement.
The two incident column displacements account for each transfer with opposite
signs. A low column can rise into its now-empty upper space without creating a
new liquid parcel; donor columns lose exactly that fractional volume. The
rendered top geometry, depth and owner are those of the surviving actual parcel,
at the same conserved native elevation. Gravity still moves actual complete
parcels into empty floor pockets when permitted by lattice occupancy.

A quiet supported connected component settles conservatively to an integer
head difference of at most one Q8 unit when representable. Existing basin and
uniform open-ocean wave behavior remain separately bounded. Ordinary non-basin
checkpoints retain schema 1: the preexisting bed field uses bottom z + 1 for
supported columns and zero for legacy/dry/unsupported metadata. Nonzero
supported beds must agree with actual liquid geometry; the first native
refresh reconstructs valid legacy zero beds.

Qualification: native covered surface holes, ordinary obstacle lift, floor
opening, sealed and vertically disjoint pools, ocean hole, cached/dense
determinism, exact checkpoint restart, and actual raster owner/depth.
The external C/MCP script is `python3 scripts/verify-water-refill.py` after
building the SDK and MCP.

Limits: this is an ordinary supported lattice free-surface approximation,
not unrestricted volumetric CFD. A completely dry column lacking a remaining
liquid parcel cannot represent an arbitrarily thin fractional wet film.
Full-parcel gravity and ordinary hydraulic paths remain separate. Forced flow
with nonzero hydraulic resistance is not extended by this quiet-pool change.
No new liquid identities are synthesized by the fractional solver.
