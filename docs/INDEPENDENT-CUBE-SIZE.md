# Independent physical cube sizing (implementation gate)

**Status:** native axis-aligned cube shape/contact contract implemented and tested; not yet wired to the authoritative landscape world or Matter Lab size control.

The physical act of resizing is distinct from camera projection, global lattice pitch, and microcell subdivision. Existing Vloodx voxel worlds still tie cell volume to address spacing. Changing only that spacing would move every object's center and therefore fails the requested behavior. Changing only surface dimensions would leave fake contacts. Neither is allowed.

The native `vloodx.contact3d.CubeBody` contract introduces independent center, extent, material identity and density. `resize_cube` keeps the stable ID, position, linear and angular velocity, updates volume-derived mass and cubic inertia (resizing is an external edit), and does not displace the body. Existing native contact resolution is reused for AABB overlap and floor contact. This is an axis-aligned collider reference, not a rotated rigid-body solver or a separate live world.

## Authoritative integration sequence

1. Extend the current voxel world with sparse native per-ID body pose and collider extent, while keeping material, bonds, thermal, liquid and ID authority in Vloodx. Use a spatial index as an acceleration structure, not as state. Several small bodies may occupy the same former parent cell. No dense expansion of a million-cell landscape.
2. Make size edits transactional at the fixed-step boundary. Preserve centers and stable IDs, emit a mass/volume change ledger, invalidate support and broadphase, and update only affected records. For density-preserving resize, the external edit accounts for changed mass, not phantom material disappearance. For liquids, explicitly distinguish changing physical parcel volume from changing render sampling resolution.
3. Route independent body contact and gravity through the same world scheduler. Use broadphase AABBs, sweep bounds and continuous collision guards, support and sleep/wake invalidation; transfer velocities and material state across chunks without teleportation.
4. Teach the native raster to read actual collider center and extent; retain camera zoom as a projection-only control. Show read-only physical edge until all above are active. Don't silently switch to a second solver or a visual-only shrink.
5. Test aligned and off-grid physical resizing, stable identities, stacks opening gaps and falling, overlapping enlargements resolved through contacts, thermal and water accounting, sparse chunk seams and representative large landscape at matched quality. The 1080p60/4K performance gates in NATIVE-RENDER-PERFORMANCE.md remain separate.

## Current executable evidence

Native unit tests prove a resized ordinary cube keeps its center and material identity, has recalculated mass, and then falls to the new half-edge ground contact in native fixed steps. A two-cube contact test proves shrinking opens a gap and enlarging produces an AABB overlap that the existing native contact resolver separates without moving the cube during the resize transaction. These two tests passed alongside the full native suite (172/172) on Apple Silicon.

This is the first reusable collider component required by the actual feature. It is intentionally not advertised as a finished landscape-wide resize.
