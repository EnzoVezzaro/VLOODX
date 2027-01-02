# Midtown City 0.10.0: immutable optical cache qualification

Base: released main `67e2747325ea9e9854bcbe7a93efe1a712bce223`. The ordinary
Midtown City path renders a 480 × 270 native optical frame with 128 m far range;
the existing game develops and composes it into 960 × 540. These dimensions,
lens, surface materials, physics ticks and cold-page authentication are unchanged.

When the camera moves, the old frustum regenerated the authored finish codes and
chart-derived material for every eligible district chunk. The new session-local
cache reuses those immutable results only. It stores at most 8,192 entries,
each at most 8,192 raw bytes (64 MiB payload plus bounded map/FIFO metadata).
Empty material/finish arrays consume no payload; replacement is deterministic
FIFO. The key is tied to the exact chart hash, base, recipe dimensions, district
version, seed, location, street datum and probe digest. It is not checkpointed.
Every frame still rebuilds its exact frustum, current visited ledger, resident
geometry, dynamic fragments/fluids and authenticated cold page data. Edited
material or local identity is never restored from the optical cache.

## Measure and qualify

From a clean output directory on an actual native macOS or Linux runner:

```sh
TIDEFALL_DISTRICT_PERF=1 BLOOD_JOBS=1 \
  bash examples/voxel-sandbox/desktop/headless.sh /tmp/tidefall-district-perf
```

The benchmark uses the exact shipped slot-4 title route and measured Midtown
chart. It alternates fresh and cached passes, including cold approach and a warm
turned view, ordinary walking, a second turn, held mining with real fragments,
collection/placement, evicted edited pages, save/reload with an empty derived
cache, and restored edits. It checks every one of the 777,600 original raw
RGB/kind/ID/material/depth/distance words, all 648,000 developed words, and all
518,400 composed screen pixels; two frames also compare the actual ordinary
display draw. It reports preview/frustum, cold-page attachment, resident-index,
parallel-ray, pack/develop, composition and real simulation tick timings
separately. The source check is not native performance evidence. Report actual
receipt rows and cold/warm cache hits/misses, not inferred FPS.

## Next: real full-resolution Metal display path

The separate Metal district qualification accelerated a standalone first-hit
fixture only. It did not implement real game state, material lighting, HUD or
full end-to-end frame timing. The current AppKit path blits a single CPU staging
buffer and waits for command completion. Raising that existing low source
resolution alone risks making movement slower.

A later native Blood host should export the actual bounded resident, authenticated
cold and immutable authored optical regions as GPU-ready buffers with dirty
versions, retaining provenance and original numerical depths. Qualify incoming
edits, streaming, actual fragments, water, picking and f64 oracle/fallback first.
Port the existing material/light/develop and native sky work to the GPU surface
without copying every first-hit word back to the CPU. Then use a double/triple
buffer pipeline, real 1920 × 1080 drawable resolution, synchronized per-frame
versions and a fallback when exact parity fails. Read back only bounded pick and
diagnostic receipts. Measure actual interactive game frametime including update,
buffer upload, shading, HUD/composition, presentation and input latency; the
60 FPS budget is 16.67 ms, not a first-hit microbenchmark or an upscaled frame.
No full-resolution hardware renderer or 60 FPS claim is made by this patch.
