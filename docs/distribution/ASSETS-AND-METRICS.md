# Launch assets, evidence and measurement

**Use the actual approved assets, not invented visuals.** Source is current v0.8.0 published pre-alpha `8eda1367`; actual native package assets, checksums and tag CI were verified on both targets, with independent Linux package smoke. No independent local Mac install claim. See [verified release receipt](DISTRIBUTION.md#verified-v080-release-receipt), [channel matrix](CHANNELS.md), and [platform asset specs](PLATFORM-ASSET-SPECS.md). Asset presence at that tag and earlier native capture provenance must be distinguished.

## Asset inventory

| Asset | Canonical path | Git blob SHA / provenance | Allowed use |
|---|---|---|---|
| Approved fine-voxel droplet/logo lockup | [vloodx.svg](../brand/vloodx.svg) | `820a81723543f5202b79f16dbc216d667497f96f` | Primary mark; original crimson identity |
| Light lockup | [vloodx-light.svg](../brand/vloodx-light.svg) | `ab8cf9a25fc97fa0a9a6ced22b61b4610ccdc351` | Light backgrounds |
| Icon / favicon | [vloodx-icon.svg](../brand/vloodx-icon.svg), [favicon.svg](../brand/favicon.svg) | Approved brand guide; favicon`791a736989e0d694be49dceadf9861cd6c4d6729` | Square listing exports; maintain outline/scale |
| Product banner | [banner.png](../brand/banner.png) | `91a0e9f777baa8a9ea0cb649525843e05e473664` | Primary promotional banner, crop only if legible |
| Real historical Lab desktop | [desktop.jpg](../evidence/2026-12-29-v071-agent-first/desktop.jpg) | `081f36bb4f6a4c20c9a9f661a0b68c56095fc872` | Caption: native engine capture from earlier version, not current version performance |
| Native highlands / archipelago | [landscape-13.png](../evidence/native/landscape-13.png), [landscape-15.png](../evidence/native/landscape-15.png) | `77e2ea98273ee543551d5546734f37a18db2e1ad` / `9dfdbc200525cadbe4e229ae8734f0391552435a` | Actual earlier world raster; no photorealism, shader or FPS promise |
| Final engine native spillway | `native-spillway-1920x1080.png` in the [complete evidence archive](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/vloodx-v0.8.0-e2e-evidence.tar.gz) (published and SHA-verified) | SHA-256 `c1c686065b9eeda3461337fcda290a1ffe7b5492eadcd1141bf117b0afeb5b59`, 173,442 bytes; [manifest](../evidence/2026-12-30-final-main/manifest.json) | Real Blood RGB extraction at tick62, close-up ordinary cube water. Not polished visual or a gameplay screenshot |
| Faultline poster | [vloodx-faultline-poster.png](../media/vloodx-faultline-poster.png) | `6baa86ec1c7e798d76a5086c3d098d1acf45ef84` | Presentation thumbnail, not simulation screenshot |
| Faultline film | [Public MP4](https://enzovezzaro.github.io/vloodx/media/vloodx-presentation.mp4), [QA JSON](../evidence/VLOODX-FAULTLINE-VERIFICATION.json) | SHA-256 `87a214bd7da888436f80762461891db7fe7b57733f43cf39957d4ba5062d058f`, 23,848,301 bytes, 22s/1,320 actual frames 1080p60 Bloodshot c6153d6 | Interim release presentation, combines earlier real captures and labeled concepts. Audio/voxel-wave revision later; film cadence is not engine FPS |
| Native evidence | [Summary](../evidence/2026-12-30-final-main/SUMMARY.md), [raw report](../evidence/2026-12-30-final-main/report.json), [repeat](../evidence/2026-12-30-final-main/common-repeat/report.json), [pooled](../evidence/2026-12-30-final-main/pooled-common.json), [harness](../../scripts/verify-final-main.py) | Exact prior engine d22199, Blood0.0.26 Linux x86-64 Cloud | Technical proof; final tag package CI verified separately |
| Branding guide | [README](../brand/README.md) | Approved original icon and palette | Use crimson/near-black/bone. Do not imply Anomaly/Blood endorsement |

Gallery storyboard: (1) icon and tagline, (2) actual native world, (3) native engine→C ABI/CLI/MCP→optional Lab diagram, (4) stable-ID/checkpoint real evidence, (5) direct-output benchmark with hardware, workload and explicit milliseconds rather than an FPS badge. Optional (6) clearly labeled film. Gallery production and format/export verification are separate asset tasks, not already completed.

## Fact sheet and claim boundaries

- MIT-licensed experimental pre-alpha, native Blood physical-pixel and voxel engine. Native CLI, local stdio MCP and experimental C ABI1. Matter Lab optional, WebAssembly browser runs same native source, single thread.
- Current source discovery: ABI capability mask 1099511627775 (bits0–39), 16 local MCP tools and 93 declared owning-world operations; actual authority/input/memory/thread constraints control availability. Not general function access or a stable ABI.
- Actual native engine acceptance d22199: same independent SDK/MCP/CLI world, stable sand ID66 z5→z1 over stable floor46, native30 Hz, exact final tick12 checkpoint, exact five-word frame/pick. Ten scoped host gates and unified acceptance passed, including 215,768 dry bodies and 10,972,926-byte checkpoint. Distinct authorities remain distinct, not unrestricted fully coupled simulation.
- Native ordinary grid perspective frame/pick, isolated hydrostatic vertical fixture cases, guarded ranked v3 native pre-contact region union where translated final compression rows remain exact. A mismatch rejects; not arbitrary historical provenance, connected-water buoyancy or active flowing wet/thermal halos.
- [Sparse halo measurement](../NATIVE-SPARSE-HALO-READ.md): 512 representative queries (six classes), matched Linux Cloud SDK median29.845→1.189ms (25.1×); MCP65.534→24.552ms (2.67×); exact state. This is one query workload only.
- Final integrated native public FHD C direct buffer vs allocating path: 480 exact receipts, coast p50 416.23→360.36 ms (13.4% lower), wet202.39→147.44 ms (27.1% lower). This is not 60/120 FPS or a broad speed claim. Neither route meets 16.667ms on named workload. Same geometry/render quality; no resolution cut. No GPU, PBR or photorealism claim.
- Common baseline comparison pooled96 per mode: 64-query p50 .3605→.3536ms but p95 .5350→.5672ms; physics20 ticks p50 .05097→.04982ms and p95 .13614→.08245ms; restore median3.1147→3.1091ms but p95 3.8906→4.9314ms (+26.75%) and p99 6.8373→28.4543ms. Two initial spikes not repeated; repeat restore p95 still slower. All192 state hashes exact. No overall performance improvement or restore improvement claim.
- Native evidence used earlier 0.7.5 identifiers before v0.8.0 version/documentation bump; exact tag-package CI and Linux independent package smoke subsequently passed. Film output 60fps does not establish engine 60fps.
- No universal physical accuracy, production-ready/enterprise-grade, full CFD, unlimited per-pixel bodies, arbitrary active-fluid paging, general body physics, stable package API, 100× performance or best-engine claims. No misleading demo/marketing visuals.

## Free-first adoption measurement

Measure platform aggregate data only; no SDK/game runtime telemetry, fingerprinting, tracking pixels, hidden analytics, personal contact scraping or user identifiers. Public release asset download counts are not installs, unique users, or active users. GitHub traffic views/clones/referrers are limited aggregates and access requires appropriate permissions.

| Time | Capture | Decision |
|---|---|---|
| T−1 | Snapshot current stars, forks, open issues, release binary per-asset counts, GitHub 14-day unique visitors/clones and top external referrers if available; missing values recorded unknown | Baseline only; never manufacture zero or exclude previous users |
| T+1 | Verify public post/launch receipts and every canonical link; capture asset download deltas, real developer feedback and errors | Repair install friction/contradictory docs before wider promotion |
| T+7 | Delta stars/forks, per-platform archive downloads, distinct substantive issue/PR reports, reproducible native installation confirmations shared voluntarily | Suggested first target: five real tested integrations/repro reports and two actionable issues/PRs, not guaranteed traffic |
| T+14 | Compare referring sites and aggregate adoption; preserve snapshots before the rolling traffic window expires | Retain channels giving real technical feedback, avoid repetitive posting |
| T+30 | Reassess manual metrics, repeat beta feedback; publish a concise honest update only if substantive | Prioritize product fixes from evidence, no paid promotion without permission |

Use simple public URLs; optional static campaign parameters for a channel (e.g. `?utm_source=product_hunt&utm_medium=community&utm_campaign=v080_prealpha`) are non-personal labels, not a tracking system. Do not claim attributable analytics without an approved actual aggregate data source. The website currently need not collect telemetry for this plan. Record aggregate snapshots/release asset count via official GitHub read-only access, not private token in source. References: [GitHub traffic insights](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository), [release asset API](https://docs.github.com/en/rest/releases/assets). No collection or external action is performed by this planning PR.
