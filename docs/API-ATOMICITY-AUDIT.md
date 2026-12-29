# Ordinary native API rejection and exact-clock audit

Baseline exact source `9350761c2af10d55cb4bee0fc35c0773fc1963af`, native Linux x86-64 Blood 0.0.26. This is an independent regression harness and a **baseline observation, not a production approval**. Newer changes must rerun the strict acceptance script.

Run after building the native product C SDK and stdio MCP:
```sh
python3 scripts/verify-api-atomicity.py
```

On the baseline:

- PASS: stale grid put/erase, dry resize/move, ordinary weather start/stop and repeated owning oriented/mixed migrations reject after owning OBB conversion. Native checkpoint bytes stay unchanged across both C and MCP calls. Recomputed valid outer SHA does not let inconsistent open-domain flag, origin clock, ID watermark, density, material or body ID pass the actual checkpoint validator. Wrong-type and retired native handles fail closed.
- PASS: nonfinite/overflowing ordinary mixed matter placement, incorrect region token/schema, short token, direct growth and managed quota rejection preserve original checkpoint and resource reservation. Invalid native material lookup and short catalogue buffers leave caller memory unchanged.
- FAIL: a 5 ms partial model clock can be stranded by mixed migration (30→120 Hz), dry resize (30→60 Hz) or empty-grid configure (60→30 Hz). The old physical clock remains at the previous rate even though world authority has changed. The exact scheduler can no longer advance against the mismatched authority. Strict acceptance requires rejecting a pending-credit rate change atomically, then accepting the requested transition with empty credit and rebasing to the correct rate.
- FAIL: changing the catch-up limit with five outstanding ticks and 650 permille phase loses the retained credit. Strict acceptance requires updating the budget without discarding committed, pending or fractional model time.

The harness deliberately keeps those clock assertions failing on the baseline; it must not be removed or changed to a weaker expectation to pass. A later corrective candidate should pass all six independent groups.

Also passed on that exact source: 192/192 external seeded scientific cases; owning native oriented open-side state+frame+checkpoint parity; C/MCP wet soil retention and region quota; all 28 native catalogue views and collider mass; actual headless 3D CLI dense, dry and mixed checkpoints against MCP, malformed command/schema/work-budget/restore rejection without partial stdout.

Native binaries: MCP SHA256 `82ccc58a78a23a39add2f531f7d2e40c6ee811d3ad285422e0b35e792a3256b5`, SDK `197eec30cb90350ffd9669cce48d2bbe8010ce3f42f0afc511d780cefb5568ff`, CLI `9894806dff71ce975a19dd4dd15fe53cde92d1e3daa6fb727d1f71bb230cf4fa`.

Keep scope explicit. At this baseline, owning orientation remains dry and open sides by explicit consent, bounded 32 bodies and special 640x480 native raster; it is not a closed mixed oriented/elastic/streaming engine. Mixed closed-domain resizing is not sparse continuous region paging. Native soil moisture/retention/drainage and vapor parcels are bounded material reference models, not arbitrary soil hydrology or compressible atmospheric CFD. Current headless 3D CLI is a bounded batch contract, not a persistent game entity/asset runtime. Docs/INTEGRATE.md has an outdated sentence describing the standalone mixed solver as lacking vapor transport; its newer native vapor APIs/phase documentation should govern. Full matched performance, production SDK stability, integrated physics, real game consumer, packaging and distribution gates remain as recorded in RELEASE-GATE.md.

Integrated corrective verification on the Mac: all six strict harness groups pass (including the four newly reproduced clock failures). Rate-changing operations reject pending fraction/whole credit atomically; same-rate config retains credit, and empty transitions rebase automatically.
