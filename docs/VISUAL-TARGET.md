# Vloodx visual target — authored, playable Caribbean scene

The user's 2026-12-28 reference depicts a richly detailed HD pixel-art
Caribbean coastal plaza: low three-quarter camera, cobblestone streets,
warm masonry and red-tiled roofs, a church, market stalls, palms, fountain,
fortified harbor, distant landscape, animated people and legible HUD. It is
a reference for composition and rendering quality, **never a runtime
background or a texture to paste into the game**. The final world must be
built from original assets and physical geometry.

This is the target for engine capabilities, not a claim that the current
voxel lab already matches the image.

## Architecture needed

- Separate physical cell size from displayed screen pixels, world-space units,
  projected tile sizes and visual texture resolution. Preserve IDs and
  material physics under finer display scales.
- Stream world chunks with deterministic cross-chunk occupancy/support rules.
  The present dense bounded core is a baseline, not a whole open world.
- Build meshes from physical surfaces and original material atlases rather
  than one flat-colored cube per displayed pixel. Materials need color,
  textured masonry, roof tiles, trim, windows, road patterns and water.
  Surface meshing must be regenerated only in dirty chunks after edits.
- Three-quarter orthographic camera, depth-correct rendering, pixel-aware
  sampling, atmospheric distance, sun shadows, ambient occlusion, contact
  shadows, material-specific light and water reflections. Render from state.
- One original consistent architectural/prop/character asset pipeline:
  build houses, church, market awnings, vegetation, furniture, dock and water
  with actual assets. Characters are animated directional sprites or
  articulated physical actors with clear feet contact, not scene cutouts.
- Declarative game runtime above the engine: player controls, collisions,
  interaction triggers, combat/AI and HUD. Keep game-specific content out
  of the physics library.

## Acceptance ladder

1. **Now: physical correctness**. No free pixel hanging beside a wall,
   no fake hit on empty space, no disappear/duplicate material; verify
   material identity, gravity, actual contacts and support changes.
2. **Renderer fidelity**. A single native outdoor plaza with measured
   geometry, palette, original textures and real contact/scene lighting;
   no reference images used in its runtime. Review actual screenshot
   against the reference before scaling.
3. **Playable vertical slice**. Move a character through the plaza,
   around building collision and between markets, fountain and harbor;
   edit geometry and confirm physical and visual changes agree.
4. **Scale**. Benchmark one district under stable view, movement and
   deformation; compare detailed rendering with coarse lab, CPU step
   and render/GPU timings, memory, frame pacing and visible performance.
   Only after visual acceptance expand the open world.

The supplied reference is visual direction. Its image data is not committed
to this public repository.

## Surface and arcade references

- [Soil Studio](https://github.com/achrefelouafi/GrassSystemThreeJS) demonstrates
  layered procedural surface detail. In the Matter Lab shader, world-space
  variation breaks up grass coverage and reveals earth on the sides of turf
  voxels. This shading does not create a new soil material or alter collision.
- [Three.js Water](https://threejs.org/docs/pages/Water.html) illustrates
  normal-based distortion and sunlight. The WebGL lab derives normals from
  the native wave vertices and shades against a sky gradient. Nearby buildings
  are not reflected. The CPU reference displays the same geometry without
  the fragment shader.
- [Andrew Khassapov's Three.js explosion](https://gist.github.com/AndrewKhassapov/eb87dab5af2a3eea246359efed06380c)
  provides a reference for a spinning ring. Faceted highlights follow the
  native prism event center and phase. They add no matter, collision or
  independent simulation. Blood owns every voxel transfer.

For review, rotate River Highlands to inspect soil on the slopes, disturb
water in Tidal Archipelago, and drop a prism in the coastal plaza. Compare
a paused frame with an unchanged redraw. A camera change must not change
the tick, occupied count or native water balance.
