# Earth measured region P2P evidence

Native Blood fixture loads the real [Manhattan USGS 3DEP pack](../../../data/earth/manhattan/README.md), materializes a 16×16×32 m region (36,677 occupied 0.5 m cells), and uses the same seeded sparse physical world and checkpoint machinery as Vloodx. This is the final actual native RGB frame of the initial two-peer experiment.

![Native region after the three accepted moves](region-native.png)

Two native executables each start with independent local files, sign bounded messages, and reconcile real dry solid voxel moves (stable cell IDs). Both try to move the same exposed source; one loses deterministically. They restart and exchange no new events, then restart with two new disjoint operations. Native world digests and occupied cell totals agree at each phase; no-change files remain byte-identical. [Raw initial receipts](peer-restart-receipts.json). Initial one-way packets total 778 bytes per encounter, no-change 684 bytes; reconstruction plus canonical checkpoint hash takes about 68–111 ms in this Cloud run. These measurements exclude connection latency and are not a WAN benchmark. The unoptimized JSON checkpoint is ~19 MB per peer; reduce storage and avoid full replay on no-change encounters before claiming production performance.

This tests actual native cells and source IDs, not full game mining/fragment inventory, shared player rendering, global multiplayer, or secure production network identity. Local fixed test Ed25519 identities and harness-generated encounter nonce are not provisioned player credentials. No claim unrestricted simultaneous physical simulation.

A second actual two-process run adds native player body positions to signed requests and replies. It admits only different actors whose positions are collision-free and within 16 m on the same matching pack/address. The two peers again converge on the same checkpoints, maintain 36,677 occupied cells and deny the duplicate excavation. No-change now exchanges 936/938 signed wire bytes per peer, including actual actor pose; [receipts](peer-presence-restart-receipts.json). This verifies proximity-gated transport in the test harness, not an in-game Internet connection.

The next signed two-process run uses chart-coordinate-derived natural identities and the native LZ4 checkpoint codec. [Compressed restart receipts](peer-compressed-restart-receipts.json). The phase-one durable file shrinks from about 19.24 MB to 592,612 bytes (about 32.5×); decoded checkpoints are validated against exact replay. The no-change path uses the already validated local state rather than rebuilding it after the encounter: 2.0–2.3 μs measured **only for merge selection**, not for startup, signature validation, file verification or TCP. Changed merges took 120–136 ms; the same 36,677 occupied cells remained conserved. No WAN or frame-rate claim.

Actual Tidefall native replay, ordinary controller and HUD, on the surveyed Manhattan chart: 360 ticks, 11.683 m displacement, six paged chunks, window x49→50, exact save/reload. A second native run with coordinate-derived IDs again passed all 77 game tests and produced byte-identical before/after PPM frames and the same walk/save receipt. The final shared-game build is still under validation.

![Native starting view](earth-game-before.png)
![Native view after walking](earth-game-after.png)

Coarse whole-planet relief from the separate [NOAA ETOPO5 overview pack](../../../data/earth/global/README.md). This is a data visualization, not a game screenshot or playable globe.

![NOAA elevation and bathymetry overview](global-overview.png)

A separate [signed inventory restart experiment](peer-inventory-restart-receipts.json) now tests two independent durable files across four phases: both actors attempt to collect the same exposed cell, then restart without changes; the winner places its token while the other actor collects a different token; the other actor places that token. Each phase converges, only one of the original claims wins, and the physical-cell plus held-cell total remains exactly 36,677. At the end both hold zero tokens and all 36,677 cells are physical again. This tests a static dry-cell ledger and real signed TCP packets, not the native fragment controls or an actual remote avatar.

## Actual gameplay integration, two independent native processes

First, two game instances using the ordinary Tidefall edit and collect controls reproduced the same real terrain root (90896814, dry soil). The second game admitted the signed-ledger-compatible edit into its streamed chart, kept its inventory empty and restored the exact save. Before/after actual receiver view:

![Receiver before actual physical extraction](earth-peer-before.png)
![Receiver after actual physical extraction](earth-peer-after.png)

Next, two distinct native Tidefall executables on the same machine ran the physical controls independently, each with a freshly generated Ed25519 identity and an explicitly pinned remote public key, paired by the test harness. Both attempted to mine and collect the very same soil root. They directly exchanged signed frames carrying their real poses and completed extraction event over TCP; each executed the conservative ledger admission against its own physical session and verified the exact save. The actor with priority retained one real cell, the other retained zero; world 36,676 + held 1 = 36,677. Shared digest c465b511a913d8e8ffb6fef47301ffaae82fe2235237ad3ec5827817de5b4ad6, outgoing 914/916 bytes; each camera rendered 3,820 pixels of the other actor's depth-tested voxel silhouette. [Receipts](game-peer-receipts.json). The simple avatar is a geometry/visibility proof, not final character art. The following captures come directly from the two native processes.

![Player A sees player B](game-peer-a.png)
![Player B sees player A](game-peer-b.png)

This is a **headless two-game-process loopback experiment**, not a desktop multiplayer menu, production discovery or an Internet/LAN test. The actual gameplay placement and repeat encounter extensions are under validation. Actor position is signed but not proof against a dishonest client; durable event signatures bind the source pack, region, actor and bounded reach. The fixture only handles completed dry roots; moving fragments and coupled liquids are not synchronized. The full native engine suite passed 821/821 before the placement-binding addition; the latter separately passed its focused regression. 78 native game tests passed in the two-process build.

The append-only inventory fast-path matched reference outcomes across six A/B runs per variant, with identical digests and counts. [Raw runs](inventory-append-ab.json). Phase-three median on actor A was **112.4 ms reference vs 150.0 ms candidate** under concurrently running builds, despite an earlier single trial of 144.9 vs 48.3 ms. This is not evidence of a reliable performance gain. Keep the conservative reference as the baseline and repeat in a quiet isolated window.

## Second measured region

The [Cordillera Central chart](../../../data/earth/cordillera/README.md) uses Copernicus GLO-30 at 19.117° N, 70.643° W, with source elevations 520.933–531.123 m. The native 360-tick game replay moved 11.683 m, paged four chunks and verified exact save/reload in the separate Dominican region. The same build passed 78 native game tests and the Manhattan walk/shared extraction/avatar proof. 32 m source sampling and native 0.5 m interpolation are clearly distinct; this is not a measured 0.5 m historical surface.

![Actual Cordillera starting view](earth-cordillera-before.png)
![Actual Cordillera after walking](earth-cordillera-after.png)

## Placement and reconnect

The signed native two-process gameplay test now extends the same contact through the ordinary right-click placement on a real supported surface. Same physical identity 90896814 is placed in both worlds, total 36,677 native cells, both inventories zero. [Placement receipts](game-peer-placement-receipts.json).

The actual game controls now drive the optional shared ledger (rather than the test driving it directly). Each game persists its own actor, completed event list, local action pose stamps, verified remote signatures and pinned remote key. Fresh paired reconnect succeeds and excludes an old-nonce replay. [Exact-reload/reconnect receipts](game-peer-resume-receipts.json) show three events, unchanged canonical saves and identical shared digest.

The nonblocking desktop-runtime transport was exercised by two actual native game processes. Both mined offline, authenticated each other with fresh native random challenges and exchanged signed contact deltas. The winning player then placed their token with normal controls. The receiver committed its save and intentionally closed before sending the next acknowledgement; the issuer's cursor was still 1, before the second event was acknowledged. Both processes restarted with their independent saved state, fresh session nonce, and converged with the same 3 events, 36,677 physical cells and both inventories empty. [Controlled disconnect/reconnect receipts](game-peer-live-disconnect-receipts.json). This proves a local TCP loopback failure/recovery case; not Internet discovery. Automatic compressed, stable-flushed saves before acknowledgements are undergoing exact-revision verification. Desktop Peers menu and private pairing instructions are in [Earth Peers](../../TIDEFALL-EARTH-PEERS.md).

With native LZ4 compression, stable file flush and parent-directory sync **before** the authenticated cursor advances, the actual controlled disconnect/restart passed again. Each full local game database is about 1.33 MB (previous plain game saves were about 12 MB), preserving the same canonical state. The polling profiler exposed a 2.15–2.16 s maximum on changed-state ticks despite sub-ms common polls. Removing redundant reference checkpoint hashes and staging a native world copy only when physical cells actually change reduced the observed changed-tick maxima to 315/327 ms in the next exact-outcome trial. [Reference](game-peer-stable-store-reference.json), [optimized](game-peer-stable-store-optimized.json). These are individual comparable native game runs, not a statistical global FPS claim. Background durable save qualification is still open.

The separate profile run isolates the remaining synchronous cost: maximum merge 69.7–134.6 ms, durable save 630–719 ms while other builds were running, so it is not appropriate to claim an always-sub-millisecond update loop. [Raw profile](game-peer-profile-receipts.json). The new candidate stages a cache-free authoritative copy for a native background worker; the main thread commits only a stable-flushed staging file and then advances the cursor. Validation is ongoing.

Native background-save experiment: actual two-game-process mine/collect/place, forced pre-ACK disconnect and exact reconnect again passed. On this run, poll maximum was 10.99/12.18 ms while background stable flush took as long as 632 ms; poll p95 was 0.219/0.296 ms. The game never advances a durable receiver cursor before the stable-flushed native save is committed. Same world digest, 36,677 actual cells, empty bags and exact independent compressed saves. [Background save receipts](game-peer-background-save-receipts.json). This is one scoped run; not a frame-rate or unrestricted network performance claim.

![Actual native Peers panel on the connected test client](game-peer-settings.png)
