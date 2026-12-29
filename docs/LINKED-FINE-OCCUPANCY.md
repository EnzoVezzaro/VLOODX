# Ordinary linked fine occupancy inspection

A linked coarse world may render exact fine material exceptions. Coarse body
occupancy and fine material occupancy are not interchangeable. The scene
inspection ray now traverses the actual edited microcells inside intersected
coarse envelopes and skips empty cells. Unedited uniform blocks still use a
single closed slab. Existing grid, independent-cube and mixed query modes
retain their own native paths.

This is a **read-only material selection query**, not a swept rigid-body
collider. Linked coarse-owned body collision still uses the entire coarse
envelope, including carved fine details; admitting independent fine bodies
inside those envelopes would require coupled ownership/relocation semantics.
The current standalone fine-grain authority supports exact vertical occupancy
and inelastic contact. It is not a general rigid-body collision solver.

Native Blood 0.0.26 ordinary regressions:
- With an upper solid parent and lower floor, a vertical fine-cell passage
  carved through the upper parent was previously reported as the upper
  parent. The new query sees the lower floor; refill/erase and the remaining
  neighboring solid are verified.
- Horizontal fine passage, repaint and a painted cell in an empty parent
  return the actual nearest occupied position.
- A released whole coarse cube falls through a removed whole voxel and
  settles on the surviving floor; its ID and linked occupancy are retained.
- A standalone fine-sized grain falls through a carved fine passage onto a
  lower material floor, retaining its ID and exact occupied cell total.

These tests do not establish that a full-sized body can pass through a smaller
fine hole, and they do not change the underlying linked coarse collision model.
A scene selection hit in an anonymous fine-painted cell can have an ID of zero;
the material and metric position are still authoritative for inspection.
