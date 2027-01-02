# Tidefall: a virgin Earth at 1:1 scale

**Status:** staged native Earth prototype under development; not a released global multiplayer feature.
**Scope:** a new Earth world mode in Tidefall, powered by Vloodx and written in Blood. Keep the current seeded islands playable and their saves compatible. This proposal does not block the current mining fixes or release.

## The game

Imagine arriving on Earth before any civilization has been built. You recognize the mountains, oceans, islands, rivers and the broad climate of your region. There are no houses, roads, power lines, farms, mines, ports, national borders or pre-built economies. Players start with a common natural planet and the tools to shape it.

A player can spawn near their real-world region (with permission, coarse location only), choose another region, or keep an offline starting area private. From there, travel has physical distance. Walk, sail and eventually build transport. Gather and work materials, shape terrain, build shelter, discover farming and manufacturing, exchange goods, settle together and construct towns. The civilizations, trade routes, institutions and conflict between settlements are player-created, not a scripted recreation of existing nations.

The distinctive part is not the map alone. It is **real geography + destructible physical matter + local-first multiplayer**. Vloodx owns the physical rules; Tidefall supplies game mechanics, interface and community rules. Matter Lab remains a development viewer, not the product.

## What one-to-one means

- Use Earth coordinates, real metres, a planet-scale ellipsoid and geographic distances. A kilometre in the game is a kilometre in the world. No compressed continents, teleporting between arbitrary island districts or shrinking physics when the camera zooms out.
- Real measured large-scale elevations, coastlines and river networks where source data supports them. Preserve the geographic placement, orientation and scale of mountains, oceans and islands.
- The planet is a **counterfactual natural Earth**, not a scientifically exact snapshot of the pre-human past. Modern datasets include dams, cities, landfills, cleared forests, altered rivers and industrial terrain. Remove artificial features and infer plausible natural cover, marking reconstructed areas. No honest claim that we know what every square metre looked like before humans.
- Source resolution and game resolution are separate. A 30 m elevation sample does not tell us the shape of every 6.25 cm fragment. Generate deterministic, locally plausible microterrain constrained by measured heights, hydrology and material fields. Never present generated detail as a surveyed fact.
- Initial scope is near-surface terrain and a bounded atmosphere/ocean model. Deep strata, orbit, tectonics and microscopic chemistry are separate research. Existing Earth gravity and the living matter models remain approximations to validate, not a claim of exact physics.

## Geography and licenses

Google Earth illustrates the experience we want; its proprietary imagery, elevation and 3D tiles cannot be extracted or converted into this game's terrain. See the [Google Maps Tile API policies](https://developers.google.com/maps/documentation/tile/policies) and [Google Earth data-layer restrictions](https://developers.google.com/maps/documentation/earth/learn-about-data-layers). Do not download or trace Google content, bypass access controls, or bake it into a distributable voxel world. There is an alternative based on open geographic data.

| Layer | Candidate source | Role and constraints |
|---|---|---|
| Whole globe overview | [NOAA ETOPO 2022](https://www.ncei.noaa.gov/products/etopo-global-relief-model), [metadata/CC0](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.dem%3Aetopo_2022) | 15 arc-second relief, land and seafloor; source IDs and bedrock/ice versions. Excellent first low-resolution baseline. |
| Land | [Copernicus DEM GLO-30/GLO-90](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM), [GLO-30 licence](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf) | Free global 30/90 m digital surface model, with attribution and licence conditions. Contains tree/building elevation biases; not directly virgin terrain. |
| Detailed local bare earth | [USGS 3DEP](https://www.usgs.gov/3d-elevation-program) and other verified regional public terrain datasets | Use bare-earth DTM where available, with provenance/vertical datum checks. U.S. coverage does not imply global metre-resolution coverage. |
| Oceans | [GEBCO 2026](https://www.gebco.net/data-products/gridded-bathymetry-data/gebco2026-grid), [terms](https://www.gebco.net/data-products/gridded-bathymetry/terms-of-use) | Global 15 arc-second depth, source confidence; not a detailed surveyed seabed everywhere and not for navigation. |
| Rivers and drainage | [HydroRIVERS](https://www.hydrosheds.org/products/hydrorivers), [HydroSHEDS](https://www.hydrosheds.org/products/hydrosheds) | Large-channel topology, flow and watersheds. Commercial use permitted subject to product-specific attribution/redistribution terms. Correct artificial reservoirs/deviations where justified; synthesize small channels. |
| Vegetation and land cover | [ESA WorldCover](https://esa-worldcover.org/en/data-access) | 10 m observational land cover (2020/2021), CC BY 4.0. Treat cities/cropland as a mask to replace, not as civilization or proof of historic biomes. Use climate, soil and elevation to infer natural vegetation. |
| Soil | [ISRIC SoilGrids](https://isric.org/explore/soilgrids/) | 250 m CC BY 4.0 predictions of soil texture, bulk density and other properties over six depth intervals. Inferred values and uncertainty, not precise local measurements. |
| Climate | [ERA5 single levels](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview), [licence](https://cds.climate.copernicus.eu/stac-browser/collections/reanalysis-era5-single-levels) | CC BY 4.0 historical reanalysis for climate statistics and starting weather. Derive reproducible climate envelopes; no need to distribute decades of raw weather. |
| Coastline overview | [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) | Public-domain physical layers for globe/cartographic checks, not detailed survey geometry. Do not import political boundaries. |

[FABDEM](https://research-information.bris.ac.uk/en/datasets/fabdem-v1-2/) is worth studying for forest/building removal but carries a CC BY-NC-SA 4.0 licence. Do not bundle it or use it to generate a commercially distributable world without an appropriate licence. Use open bare-earth sources and independently derive a terrain correction where necessary.

Each downloaded source must have a manifest: dataset/version, licence, attribution, extent, source URI/hash, horizontal/vertical reference, measurement or inference flag, uncertainty and transformation history. Data rights are separate from Vloodx's MIT code licence. Decide redistribution rights before distributing tiles to peers. No paid APIs, purchases or bulk acquisition as part of this PR.

## Scale and capacity

Order-of-magnitude estimates, not measured engine capacity. Earth's surface is approximately 510 million km²; the existing Tidefall logical flat extent is 65.536 km square at 0.5 m cells, with 256 m vertical extent. This Earth mode expands the surface by about 119,000 times and needs planetary vertical coordinates.

| Representation | Approximate amount | Why it matters |
|---|---:|---|
| 15 arc-second global grid (43,200 × 86,400) | 3.73 billion samples; 7.46 GB at 2 bytes/sample | A globe backdrop is manageable. GEBCO's actual netCDF global grid is reported about 7 GB uncompressed. |
| Land area at 30 m square samples | 166 billion samples; 330 GB at 2 bytes/sample | Use compressed source tiles, region subsets and lazy download, not a giant game installer. |
| Planet surface at 0.5 m columns | 2.04 quadrillion columns; 2 PB at 1 byte/column | Cannot materialize the whole planet even as a flat surface. |
| 100 m thick layer at 0.5 m cubic cells, over that surface | 408 quadrillion positions; 408 PB at 1 byte/cell | Full volumetric enumeration is the wrong model; uniform strata must be implicit or compressed. |
| Example 128 × 128 × 16 m near-player box | 2.1 million 0.5 m positions | This is addressable, not a requirement to simulate every cell at every tick. Measure active matter/visible surfaces independently. |

Keep an optional tiny globe map in the installer. Fetch only the local regional pack and neighboring coarse tiles, store it content-addressed with a disk budget, and generate local details. Cache limits must be user-visible. Edited state and signed transaction history are not disposable cache. A default target of under 1 GB initial region download and a configurable 5 GB local data cache is a hypothesis to test, not a promise.

## Planetary representation in Blood

The present flat seeded world already has versioned generation, sparse resident windows, page transport, checkpoints, native picking and the multiscale fragment work documented in [TIDEFALL-OPEN-WORLD.md](TIDEFALL-OPEN-WORLD.md). Reuse these contracts rather than clone a second engine.

1. **Canonical planet address.** Use WGS84 geodetic latitude/longitude/height and double-precision Earth-centred Earth-fixed global coordinates. Keep millimetre/integer or metric local coordinates for physics near a player with a floating origin and local tangent basis. Six cubed-sphere faces and a hierarchical cell key provide seam-safe indexes at poles and the antimeridian. [S2's cell hierarchy](https://s2geometry.io/devguide/s2cell_hierarchy) is a reference; independently implement the equivalent address math in Blood. Test round-trip, neighbour relationships, polar seams, world wrap, geoid/ellipsoid conversion and consistent local down.
2. **Layers.** Immutable, versioned Earth pack -> height/river/soil/biome tiles -> deterministic virgin voxel recipe with consistent cross-tile seeds -> sparse native 3D physical chunks. Coarse elevation templates store 2.5D surfaces; caverns and edited terrain use true 3D storage. Use DAG/RLE/uniform material regions, indexed fragment storage, compressed packets, explicit edited-empty cells and measured bounds. Rendering uses projected hierarchy, not a second source of physical state. A [quantized terrain tile](https://cesium.com/learn/ion-sdk/ref-doc/QuantizedMeshTerrainData.html) is a reference for streaming a distant surface, never a physics substitute.
3. **Physics.** Resolve material for active regions in Blood, including gravity along local down, terrain, fluid continuity, bulk/small fragments, soil moisture, heat, rainfall, erosion, vegetation and contact. Dormant regions keep authoritative object and matter ledgers. Slowly evolving backgrounds use explicit coarser time/space models; on activation reconcile the totals and elapsed time. Do not restore a destroyed building or invent material from a coarse render.
4. **Bounded regional resources.** Replace prototype fixed global fragment limits with region-aware admission, derived spatial indexes and sleeping/streamed matter. Soft budgets should slow new work or refine only the affected areas, not globally block every player. Never silently discard fragments or make a flat texture stand in for a cavity.

## Local-first P2P multiplayer

The primary architecture proposed here is **not a centralized game database**. Every player has a local durable database. The same Earth pack and seed identify the initial world. A client can play offline, produce physical changes and retain them in its local database. When players enter each other's area (or an explicitly authorized nearby group), they exchange only the relevant region histories, not a whole planet or another player's private database.

There is an unavoidable distinction between a shared **base planet** and **shared mutable history**. While disconnected, two peers can independently alter the same tree or mineral deposit. If both changes are accepted blindly, resources duplicate. Local-first can give independent progress and eventual reconciliation; it cannot simultaneously guarantee a globally agreed exclusive inventory during a partition. That is a product choice, not a flaw to hide.

**Proposed protocol:**

- **Immutable content:** content-addressed Earth/recipe tiles and presentation assets; manifest-pinned hashes. Peers can seed chunks or use an HTTP mirror. Optional [IPFS-style content addressing](https://docs.ipfs.tech/concepts/content-addressing/) and pinning are transfer/storage references, not a required runtime. License restrictions still apply. Availability requires replication or a fallback; a content hash is not storage or proof of permission.
- **Local ledger:** native Blood append-only events with world/region key, causal parent/version, player public key, stable matter IDs, validated operation, tick, input/output hashes, and signed receipt. Compacted checkpoints with authenticated roots plus an incremental event tail. Store ownership and inventory transitions with unique IDs; do not pass arbitrary execution between peers. Encrypt personal save data; share only authorized regional data.
- **Contact handshake:** mutual authentication, world/recipe version, distance/relevance proof in world coordinates, region summary roots, missing event/range exchange, bounded checkpoint download if necessary. Validation happens in each client's Blood engine. Synchronize visible overlap, not player address book, precise home location, or unrelated undiscovered private world.
- **Merge rules:** independent edits to different matter can combine if their simulated boundary interactions validate. Deduplicate identical IDs/events. Concurrent incompatible edits to the same matter must not both succeed; choose a documented deterministic ordering on signed event DAGs, replay affected region, reject or quarantine conflicts and reconcile dependent inventory. Never silently create, erase or duplicate matter. Immutable metadata can use CRDTs; physical state is not a generic last-write-wins CRDT.
- **Shared live contact:** elect or agree on a temporary region/session authority (a peer or opted-in regional host) with a lease, monotonic epoch, deterministic tick and replica acknowledgments. Replicate event log; clients predict locally for responsiveness and reconcile at authority. Cross-region handoff transfers a single stable owner and uses idempotent commit receipts. If peers partition, incompatible operations remain tentative; no claim of globally irreversible asset transfers offline. On reconnect reconcile or keep branches explicitly separate if validation fails.
- **Trust:** signatures identify who signed an update, not whether their simulation was honest. A modified client can invent operations. Re-execute or validate against prior verified state, use bounded work and verified rules, and allow witnesses/optional quorum for valuable shared assets. Consensus such as [Raft](https://raft.github.io/) is a crash-fault model for a trusted replica group, not a magical solution for adversarial peers. If players want irreversible global ownership or economy, require reachable trusted witnesses/region authority for final settlement. Pure offline creative mode can remain local.
- **Availability:** players may volunteer to host/replicate region packs or authorized snapshots, with explicit opt-in bandwidth/disk limits. Peers can disconnect; the persistent world needs redundancy, optional relay/bootstrap services and recovery when the original builder is offline. Default play should work with local data and no paid central server. A federated hosted option can improve availability or public-world safety without making it mandatory.
- **Privacy:** real-world spawn proximity is optional and coarse. Let the player choose a city/region manually, use a stable safe spawn not a precise device/home coordinate, disclose what is shared, and avoid putting precise personal locations in P2P ledgers. Relays when direct connectivity reveals unwanted IP information. Include moderation and rate/resource limits in public worlds.

## Game systems to build

- Natural materials and biomes, caves, mineral strata, freshwater, oceans and weather; region-specific ecology with beginner-safe access to resources.
- Fundamental tools, surveying, mining with persistent physical debris, collection without loss, processing, building from aggregates and smaller components, crafting that consumes actual materials, storage and repair.
- Farming, forestry, cooking, energy, transport and trade as skill/material progression rather than existing cities or scripted nations. Construct roads, settlements and industries from player decisions.
- Optional cooperative land permits/claims that are player-defined and visible to interacting peers. No preexisting ownership borders. Discuss grief protection, first occupation, abandonment and recovery, conflict resolution and offline settlement before exposing a public economy.
- Emergent societies via local markets and voluntary group rules. No mandatory real-money or blockchain economy; game resources and identities are sufficient. Design for the experience of building with friends, not surveillance or exact real-world location tracking.

## Implementation sequence and evidence

| Phase | Definition of done |
|---|---|
| 0 — data & coordinate proof | License manifest, WGS84 conversions and globe tiling in Blood; validate elevations, distances, face seams, antimeridian and poles with known points. No gameplay promise. |
| 1 — georeferenced local terrain | Use a limited region around Manhattan/Lower East Side and a second geologically distinct region in the Dominican Republic; no buildings or roads. Build reproducible tile importer/virgin recipe, topography and coastline checks, native world persisting excavation, correct picking/depth and boundary continuity. Download only regional source subsets. |
| 2 — globe traversal | Continuous globe map, multiple distant regions and ocean travel at 1:1, stable coordinates, geodesic distance, origin rebasing and page activation; certify seam transitions without regenerating modified land. Demonstrate local disk/memory and first load versus repeat cache. |
| 3 — local-first peer proof | Two independent databases, start disconnected, modify different cells, meet and exchange histories, prove same overlapping region checkpoint. Deliberately conflict on one rock and one trade; verify causal resolution, no duplication and recovery after disconnect. Signed events, malformed packet limits, tampering rejection, version mismatch and retries. |
| 4 — living region pilots | Trees, soil, water/temperature/air and sustained realistic fragments; multiple people share a coast/river, build shelter and exchange materials. Test both peers reconnecting and authoritative handoff while matter moves. No discarded mass. |
| 5 — public/federated world | Measure 2, 10, 100 then 1,000 connected clients across scattered and crowded regions. Only claim the tested count. Add voluntary replication, durable recovery, moderation, permission tools, resource/bandwidth caps. Demonstrate progression from untouched region to a persistent settlement. |

## Performance acceptance and open decisions

Benchmark native generation, source tile bytes/cache hit, compressed mutable state, physical active/sleeping counts, memory peak/p95, particle/fragment contact cost, renderer p50/p95/p99 and actual FPS, page hitch, network bandwidth per peer, reconciliation latency, rollback cost, recovery after a node disappears, and exact mass/energy/ownership invariants. Target 1080p60+ and the ongoing 100× scoped research ambition; no global speedup or player count until tested.

Decisions to discuss: whether the base planet is contemporary geography with synthetic natural restoration or a dated counterfactual; day/night and long-distance travel speeds; exact near-player activation radius and minimum physical material unit; privacy-safe regional spawn; conflict priority and offline resource finality; whether public worlds require a trusted witness service while private worlds remain peer-only. Initial Earth seed/data version must remain stable; changes to the sources cannot overwrite a player's home or excavation.

The draft now contains native WGS84 and metre-chart geometry, an actual 1 km USGS bare-earth input and 800 m tangent chart, a bounded seeded-region physical prototype, and [initial real-cell signed P2P restart receipts](evidence/earth-initial/README.md). The larger streamed chart now passes native gameplay walking, region paging and exact save/reload. The [global overview archive](../data/earth/global/README.md) gives a coarse reference over all latitudes and longitudes, not physical terrain everywhere. Signed peer checkpoints now use native compression; the unchanged-encounter merge selection is constant-time after local validation. Stable cell IDs are independent of paging order. A bounded dry-inventory ledger reconciles two claims to one real cell and can transactionally admit the result into an actual streamed Earth session; it refuses overlapping unjournaled edits, dynamic matter and unsafe player positions. This is core functionality, not yet a production multiplayer connection. A separate actual two-process headless game proof now runs the existing mine/collect controls, exchanges signed nearby contact frames and renders a remote physical avatar, with converged inventory and world state. The second Dominican regional chart uses a licensed Copernicus DSM at measured elevation; it is not bare-earth reconstruction. The desktop selection and live placement are still under validation. This is not the full planet or general multiplayer. The earlier [native TCP benchmark](../benchmarks/tidefall-p2p/README.md) remains a separate synthetic reference. Preserve saved islands and the current released game.


## An agent inside Tidefall

Add a **Connect agent** action to the game, building on Vloodx's existing MCP rather than maintaining a second physics API. Each player can choose Codex, Claude Code, OpenCode or another MCP client; a scoped local session should expose inspection and bounded construction or editing actions. The player sees the selected region, requested operation and preview before committing changes, and can revoke the session. Agents obey the same material, inventory, ownership, collision and replication rules as human players. No raw file/database access, remote shell, secret sharing or blanket permission. Agent-created changes become ordinary validated events in the local history. Test a small structure built from existing inventory, a rejected out-of-scope edit, a disconnect and recovery, and synchronization of that structure with another peer. This is a proposed interaction, not an implemented menu.

## v0.9 release gates

- [x] Verify actual public source elevation and content identity; global WGS84/ECEF/local metric transform, dateline/pole tests.
- [x] Materialize a real bounded region in the native physical world; signed separate-peer conservative dry cell transaction, conflicting source rejection, restart and delta-only proof.
- [x] Native chart page generation and preservation across measured-region seam; save wrapper binds chart identity.
- [x] Native headless Earth-mode gameplay with normal controller, geographic HUD, cross-window walking, exact save/load (11.68 m, 6 pages).
- [ ] Re-run the final exact revision and verify desktop macOS startup/menu/save and island regression.
- [x] Native signed same-source region proximity, restart, delta-only exchange; dry cell/token reconciliation and admission into streamed chart.
- [x] Actual two-process native gameplay: completed dry fracture/collection, signed contact, converged inventory, receiver excavation and visible depth-tested remote avatar on loopback.
- [ ] Verify native regular placement, long-lived reconciliation/reconnect, accessible in-game host/join controls, and safe regional handoff. The current test only synchronizes completed dry roots.
- [ ] Real two-machine connection and reconnect, performance/persistence bounds and exact CI; no release claim until verified. Fine planetary geographic tiles beyond the prototype and production secure identity need separately measured scope.
