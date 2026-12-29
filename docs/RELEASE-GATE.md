# Production release gate

This is the ordered release contract for the reusable native Blood world engine, not approval to publish an incomplete version. Keep the existing pre-alpha release unchanged until the agreed production criteria are met. Run `python3 scripts/report-production-gate.py --require-ready` for the fail-closed audit of checked-in evidence; a report is not a substitute for actual exact-candidate tests and release artifacts.

## 1. Qualify each engine increment before merging

- Finish the outstanding native world integration, physical material/contact and persistence capabilities, including native water/ice/vapor phase transitions with preserved mass/identity/enthalpy, and actual earth, metal and crystalline solid material behavior described in [production readiness](PRODUCTION-READINESS.md) and the [matter state gate](MATERIAL-WORLD-GATE.md).
- Keep scientific and functional tests mandatory: ordinary collisions, contact/momentum/energy, support/rotation/constraints, material identity/density, fluid/thermal conservation, exact clocks, region recovery and cross-host checkpoints. Rendering must not mutate the physical state. `scripts/validate.sh` is the repository gate; the scientific seeded and cross-feature tests are required evidence, not substitutes for runtime tests.
- Repeat native benchmarks on Enzo's actual M2 with fixed quality, identical hardware/camera and physical workload. Retain misses and variability. The 100× optimization ambition is not a verified result: claim gains only with repeated identical workloads, hardware, physical/visual quality and exact model semantics. External 1080p60 capture is a separate gate; do not claim full-simulation 120FPS from offscreen raster readbacks. Benchmark the original separate voxel sandbox against Minecraft only after the engine qualifies. See [measured performance plan](PERFORMANCE-120-PLAN.md).
- Validate C SDK, CLI and all local MCP tools independently on actual supported platforms. Do not ship synthetic benchmarks or another engine as native physics.

## 2. Reconcile all open PRs

At the earlier December 29 engineering checkpoint, open PRs were [#12](https://github.com/EnzoVezzaro/vloodx/pull/12) and [#14](https://github.com/EnzoVezzaro/vloodx/pull/14). #12's `0796bb7` patch is already represented by `8cea848` in #14; both have stable patch ID `589b769e28e83b34654084039cd3bac6ae225ebe`. Verify all current heads and open PRs again at release time. Preserve the work and reconcile ancestry/content without applying the same physical change twice. Do not merge a conflicting or stale PR merely to close it: verify it against the exact integrated main candidate.

Incrementally merge independently verified, green PRs to `main` as soon as possible, preserving their exact head and avoiding duplicated patches. PRs #12 and #14–#20 are represented in the incremental merged history by PR21 `693ce28`; final production qualification remains open. Recheck actual PR heads before release. At final release, reconcile any remaining PRs, ensure no unintended open work remains, and rerun full CI on the exact main SHA before tagging. Incremental main merges do not imply production readiness.

## 3. Product documentation and distribution

- Review the main README, website/Pages, roadmap, architecture, SDK/CLI/MCP integration instructions, agent skills and generated header against actual exported capabilities, supported worlds and limitations. Distinguish optional Matter Lab from the engine product.
- Select the release version only after the actual stability decision; update versioned links, installer and changelog consistently. Do not advertise a stable production API if ABI or physical scope remains experimental.
- Build native macOS ARM64 and Linux x64 artifacts from the exact merged source with pinned Blood. Run `scripts/package-release.sh` and validate generated checksums, provenance, install/run/uninstall, SDK linkage and MCP discovery on both platforms. Any other advertised platform needs equivalent evidence.
- Publish the release and deploy Pages only after checks pass. Verify the actual downloadable assets, checksum match, install smoke tests and website links. Document the release SHA, measured benchmark workload, platform, remaining numerical applicability constraints and exact feature scope. Provide a recovery path/previous release if an upgrade fails.
