# Original multiplayer plaza: bounded native gameplay fixture

This opt-in QA mode shares the measured Midtown bare-earth chart (WGS84 40.758 N, 73.9855 W) but does **not** model existing structures, infrastructure or interiors. The original ground-level geometric seating/planter strips are built solely through normal native movement, mining, picking up each material root and placing it on a real terrain face. No stock or world-state injection; default Earth and user saves are untouched.

The 8 or 16 native game clients each start with empty stock, perform six disjoint signed ordinary mining/collection/placement operations, and converge through the existing bounded direct ring. The benchmark requires distinct client identities, all six accepted contributions from each client, identical overlay and physical certificates, no material left in any bag, acknowledgement of durable independent saves, and real avatar pixels. It preserves the current native one-region support and lease rules.

## Reproduce

Build the existing native mesh headless target:

    TIDEFALL_CONSTRUCTION_MESH=1 BLOOD_JOBS=1 examples/voxel-sandbox/desktop/headless.sh /tmp/tidefall-mesh

Then choose 8, or separately 16, processes:

    python3 benchmarks/tidefall-peer-route/test_plaza_game.py /tmp/tidefall-mesh/tidefall-replay data/earth/midtown/earth-grid.json 8 /tmp/tidefall-plaza-8 --capture

The harness launches native processes with distinct home directories and direct loopback sockets, using no data relay. The receipt records process counts, peak sampled RSS, chart hash, per-client counters, and identical digests. It fails closed on errors and keeps logs. No external internet throughput or 500-client result is inferred.

Optional capture saves 60 actual 960x540 frames from the converged local native view. It records a real camera pan at 30 frames per simulated second (four 120 Hz ticks each), with remote poses from the signed snapshot, not independently moving remote actors. Encode silently with a video tool if desired; no audio is supplied and no claim is made of live network motion.

## Explicit vertical and palette limitations

The current preview starts with empty stock, accepts mine roots only for material 1 (stone) and 8 (soil), accepts an unoccupied target over native terrain only, and rejects rays blocked by active overlay cells. Thus the shared preview does not yet support stacking on constructed blocks, verified glass/tile acquisition, luminous signage, durable cross-region owner continuity beyond the current gated handoff, or large building interiors. The separate 216-block offline display plaza is evidence of ordinary local construction, not multiplayer overlay equivalence.

A bounded implementation follow-up should introduce a versioned signed claim with target, material token, support provenance (native terrain cell ID or accepted predecessor overlay claim ID), face and actor pose. Validate nearest eligible face, reach, body overlap, support adjacency and material authenticity. Replay in canonical dependency order; missing/conflicted supports and spent/duplicate/invalid tokens must fail consistently without material duplication. Dependency invalidation must be deterministic. Palette expansion must consume actual verified mined/crafted material tokens, never grant materials for visuals. Maintain v1 readers and saves, gate v2 opt-in, and test reordered/replayed claims, conflicting roots/supports, lease expiry/reconnect, persistence, rejection of forged material tokens, real native movement/picking/collision and multi-client identical certificates. Preserve the explicit lease rule: a genuinely disconnected owner releases occupancy so others can claim contested space; reconnect does not restore a lost claim. Crossing a region while still connected must preserve the owner lease and funded construction, so distinguish handoff from disconnect in the existing versioned departure/arrival protocol. Do not introduce perpetual land ownership.

This fixture changes no construction, transport, ledger or rendering engine implementation and does not claim those future capabilities.
