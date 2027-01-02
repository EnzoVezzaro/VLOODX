# Earth measured region P2P evidence

Native Blood fixture loads the real [Manhattan USGS 3DEP pack](../../../data/earth/manhattan/README.md), materializes a 16×16×32 m region (36,677 occupied 0.5 m cells), and uses the same seeded sparse physical world and checkpoint machinery as Vloodx. This is the final actual native RGB frame of the initial two-peer experiment.

![Native region after the three accepted moves](region-native.png)

Two native executables each start with independent local files, sign bounded messages, and reconcile real dry solid voxel moves (stable cell IDs). Both try to move the same exposed source; one loses deterministically. They restart and exchange no new events, then restart with two new disjoint operations. Native world digests and occupied cell totals agree at each phase; no-change files remain byte-identical. [Raw initial receipts](peer-restart-receipts.json). Initial one-way packets total 778 bytes per encounter, no-change 684 bytes; reconstruction plus canonical checkpoint hash takes about 68–111 ms in this Cloud run. These measurements exclude connection latency and are not a WAN benchmark. The unoptimized JSON checkpoint is ~19 MB per peer; reduce storage and avoid full replay on no-change encounters before claiming production performance.

This tests actual native cells and source IDs, not full game mining/fragment inventory, shared player rendering, global multiplayer, or secure production network identity. Local fixed test Ed25519 identities and harness-generated encounter nonce are not provisioned player credentials. No claim unrestricted simultaneous physical simulation.

A second actual two-process run adds native player body positions to signed requests and replies. It admits only different actors whose positions are collision-free and within 16 m on the same matching pack/address. The two peers again converge on the same checkpoints, maintain 36,677 occupied cells and deny the duplicate excavation. No-change now exchanges 936/938 signed wire bytes per peer, including actual actor pose; [receipts](peer-presence-restart-receipts.json). This verifies proximity-gated transport in the test harness, not an in-game Internet connection.

The next signed two-process run uses chart-coordinate-derived natural identities and the native LZ4 checkpoint codec. [Compressed restart receipts](peer-compressed-restart-receipts.json). The phase-one durable file shrinks from about 19.24 MB to 592,612 bytes (about 32.5×); decoded checkpoints are validated against exact replay. The no-change path uses the already validated local state rather than rebuilding it after the encounter: 2.0–2.3 μs measured **only for merge selection**, not for startup, signature validation, file verification or TCP. Changed merges took 120–136 ms; the same 36,677 occupied cells remained conserved. No WAN or frame-rate claim.

Actual Tidefall native replay, ordinary controller and HUD, on the surveyed Manhattan chart: 360 ticks, 11.683 m displacement, six paged chunks, window x49→50, exact save/reload. The first capture used the pre-coordinate-ID build with the physical contact correction. A fresh capture is required on the final commit.

![Native starting view](earth-game-before.png)
![Native view after walking](earth-game-after.png)

Coarse whole-planet relief from the separate [NOAA ETOPO5 overview pack](../../../data/earth/global/README.md). This is a data visualization, not a game screenshot or playable globe.

![NOAA elevation and bathymetry overview](global-overview.png)
