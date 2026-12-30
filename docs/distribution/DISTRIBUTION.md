# Distribution and launch execution — Vloodx v0.8.0 pre-alpha

Status: **distribution execution**, with public native MCPB and owner-confirmed Product Hunt schedule; official registry still pending. No spend, ads or unapproved social posting. See [verified channel receipts](EXECUTION.md). This plan applies the HSTACK open-source, docs-content and Product Hunt launch playbooks as a traceable sequence: qualify product → prepare copy/artifacts → independently review → owner authorization → launch → measure → respond. No additional runtime or product telemetry.

## 1. Current product and exact release gate

The native engine is the product. The optional Matter Lab is a showcase. Source/tag v0.8.0 points to `8eda1367db323e0be6e712a37ed5449eaab466a3`; the pre-alpha binary release is published and independently verified. Owner authorized distribution today or tomorrow; the native bundle is now published, the Product Hunt launch is scheduled, and other incomplete routes are distinguished in execution receipts. See the [channel matrix](CHANNELS.md) and [platform asset specs](PLATFORM-ASSET-SPECS.md).

Existing release workflow: [release.yml](../../.github/workflows/release.yml), [package-release.sh](../../scripts/package-release.sh), [install.sh](../../scripts/install.sh). Distribution is unsigned developer pre-alpha on macOS ARM64 and Linux x64; no Windows, Intel macOS or other architectures advertised. Keep experimental ABI 1, native Blood0.0.26, generated header, native CLI and local stdio MCP. The binary installation does not require Blood or Matter Lab. The hosted Lab WebAssembly is single-threaded and does not require native pairing.

### Verified v0.8.0 release receipt

- [Published pre-release](https://github.com/EnzoVezzaro/vloodx/releases/tag/v0.8.0), 2026-12-30 13:33:02 UTC, exact tag commit `8eda1367db323e0be6e712a37ed5449eaab466a3`.
- [Tag package and publish workflow](https://github.com/EnzoVezzaro/vloodx/actions/runs/52759244449) succeeded on Linux x64 and macOS ARM64. Independent Linux package smoke passed; macOS tag package CI passed, not a separate local Mac install claim.
- [Installer](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/install.sh) 7,037 bytes; verified published asset.
- [Linux x64 archive](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/vloodx-v0.8.0-linux-x64.tar.gz) 44,316,947 bytes, SHA-256 `e01a193edc9534289853543ada9b8c3cae2758fd0a023a21d30d0a5c9d262051`.
- [macOS ARM64 archive](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/vloodx-v0.8.0-macos-arm64.tar.gz) 43,940,145 bytes, SHA-256 `d80da781e7ea757df9210d6e8ef099739b8f5f41993029a7b61dd8ee2a9d0a70`.
- [SHA256SUMS](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/vloodx-v0.8.0-SHA256SUMS.txt) matches both archives. [Presentation](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/vloodx-presentation.mp4) and [E2E archive](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/vloodx-v0.8.0-e2e-evidence.tar.gz) publicly downloaded and exact SHA verified, along with exact-source GitHub Pages build.

**Acceptance checklist (v0.8.0 receipt above; repeat for a future release):**
- [x] Exact tag equals approved source, notes and package version; checks green for exact source and both actual OS/architecture targets.
- [x] Release exists as non-draft **pre-release** with actual `vloodx-v0.8.0-macos-arm64.tar.gz`, `vloodx-v0.8.0-linux-x64.tar.gz`, `vloodx-v0.8.0-SHA256SUMS.txt`, `install.sh`.
- [x] Published checksums exactly match downloaded assets. Native package manifest version, source commit, target, experimental ABI1 and capabilities verified; CLI doctor shows 0.8.0. Native MCP initialize serverInfo version 0.8.0; 16 tools, 93 declared owning-world ops, actual supported per-world flags; no unsupported feature inferred from global mask.
- [x] Tag native package CI on both targets and independent Linux install/package smoke; Linux and macOS ARM64 package checks used existing C/MCP/CLI native verification gates. No independent local Mac install claim. No forced agent registration, persistent server or user-level config mutation until explicitly selected. Existing installer has safe extraction/version/checksum controls.
- [x] Exact-source Pages deployment and public presentation verified. Matter Lab is optional standalone WASM; its prior native/Lab gates are separately documented. Browser playback and resolution independent of physical ticks, with separately scoped capabilities; no presented-FPS claim.
- [x] Published evidence archive `vloodx-v0.8.0-e2e-evidence.tar.gz` and presentation `vloodx-presentation.mp4` exact asset checksums; Pages film HTTP accessible, actual footage labeled. Don't label a source archive as released native SDK.
- [ ] Independent release/marketing review reconciles claims, actual asset roster, URLs, platform requirements, legal/licensing and known performance limitations. Owner approved Vloodx distribution and confirmed Product Hunt; separate authorization is required for spend and any platform-required confirmation. Tag/release and listing are separate events.

Record launch gate result in release PR/issue: candidate SHA, actual release URL, asset names/checksums, test link, approval names/date, failed gates. The release gate above is satisfied for the verified receipt; recheck channel rules and owners before scheduling.

## 2. Packaging roadmap (prioritized)

| Route | Priority | Current status | Next technical gate |
|---|---|---|---|
| GitHub Releases + checksum installer | P0 | Verified v0.8.0 native build/installer and two-platform release receipt above | Exact two-platform package, manifest/asset hash, install/upgrade/teardown tests |
| Agent configuration/skills | P0 | Local stdio MCP binary + explicit config/setup + bundled skill | Clean Codex/Claude-compatible setup and removal, strict safe tool schema matching exact installed binary |
| Native C SDK | P0 | Header + dylib/so experimental ABI1 | Include self-contained examples/tests. Publish supported paths and ownership/thread/lease contract; not stable ABI |
| Homebrew maintained tap | P1 | Proposed only | Maintainer-approved `homebrew-vloodx` tap, not Homebrew core while pre-alpha; versioned formula/cask selecting verified Darwin ARM64 asset and checksum. Install only package files via Homebrew prefix; no shell curl installer, auto-agent setup or hidden network. Test clean install/uninstall/upgrade, doctor, C consumer/MCP. Linuxbrew possible only after actual platform tests. Review licensing, formula/bottle rules and publish approval |
| MCP registry / local bundles | P1 | Native MCPB published and Linux/M2 smoke passed; registry pending | Check current official server.json schema and supported distribution formats. Native binary availability is prerequisite; official GitHub-hosted MCPB package route is conditional on schema and platform validation. Candidate namespace `io.github.enzovezzaro/vloodx` only after owner/identity proof and validated versioned bundle, checksum and actual stdio tool discovery; never fabricate an installed registry package. Verify platform declarations, executable path, configured stdio command, supported tool discovery, no secrets/telemetry. Namespace proof by owner and review. Register only after actual package format is eligible and live; don't claim universal client support |
| Developer skills catalog | P1 | Nine public tag skills discovered; isolated vloodx-integrate install verified | Export narrowly scoped integration workflow with exact pinned SDK/MCP paths, inspect-only default, bounded user-intended edits. Validate official catalog format/owner and review before public listing. No hidden shell, credentials, or install side effects |
| Native Linux distro packages | P2 | Proposed only | Start with verified Linux x64 release, optionally Debian packaging in separate PR; deterministic archive, permitted installation prefix, dependency/version/copyright manifest, upgrade/removal/smoke in clean target distro. No apt repository before maintained signed metadata, keys and explicit approval |
| Python/Rust bindings | P2 | No published ecosystem packages claimed | Generated or thin bindings to the same C ABI only; verify platforms and ownership semantics. Don't ship untested npm/PyPI/Cargo version or claim external package exists |
| Windows, macOS Intel, Linux ARM64 | P3 | Unsupported/untested | Native Blood toolchain, FFI/calling convention, threading, build and public SDK/MCP/CLI/package gates on actual target; no emulation-as-support |
| Browser/WASM SDK | P3 | Hosted Lab only | Distinct documented embeddable WASM API, browser ownership/limits, no JS physics fallback, explicit thread limitations, reproducible package and browser tests. A working Lab is not a published browser SDK |
| GPU | Research only | No released GPU backend | Do not advertise; user-requested native Blood implementation and matched physical/render equivalence required |

References: [Homebrew tap guide](https://docs.brew.sh/How-to-Create-and-Maintain-a-Tap), [MCP Registry](https://modelcontextprotocol.io/registry/about), [MCP Registry authentication](https://modelcontextprotocol.io/registry/authentication), [portable MCP bundles](https://blog.modelcontextprotocol.io/posts/2025-11-20-adopting-mcpb/). Registry requirements and platform policies can change; verify again before submitting. Do not package a wrapper that silently substitutes a second solver.

Distribution definition of done: official download + hash + package source identity + reproducible clean install/upgrade/remove + native host proof + documented actual support + explicit owner publication. Listing presence alone isn't distribution.

## 3. Launch phases and approval gates (HSTACK)

| Phase | Deliverable | Gate |
|---|---|---|
| 0. Verify | Actual release/package receipt and live Pages | No broken CTA, no unsupported platform, explicit pre-alpha |
| 1. Prepare | [Launch copy](LAUNCH-COPY.md), [assets/evidence](ASSETS-AND-METRICS.md), concise native quickstart | Human technical review; approved icon and exact captures; no invented screenshots or performance |
| 2. Review | Owner-approved text, platform selection, accounts, dates and links | Confirm official posting rules; no assumption of account access. No spend without separate explicit authorization |
| 3. Launch | One prioritized thread/listing at a time, owner account/manual step if required | Post only after explicit approval of destination/text; use actual link receipt, don't promise homepage placement. Never solicit votes, spam communities or create hidden tracking |
| 4. Support | Respond thoughtfully to genuine questions/issues, collect reproducible reports | A maintainer remains available; if blockers arise, acknowledge publicly and open appropriate issue. Don't overpromise fixes |
| 5. Learn | 7/14/30-day adoption report, next highest-impact product task | Distinguish downloads/traffic from installs, users and performance. Stop channels that produce no meaningful adoption; keep quality over reach |

Suggested sequence after owner approval: GitHub/README → developer social posts → human-written Show HN only if suitable/allowed → Product Hunt after gallery/profile preparation → at most one relevant Reddit/Discord community with permission. Follow the complementary platform matrix for catalog/package-specific prerequisites. Reuse the same evidence, tailor language per audience; no bulk campaign or repetitive cross-posts.

## 4. Contributor experience

A new visitor can open Lab with no signup, read a short native integration guide, download the verified package, inspect the engine version/actual capabilities, reproduce a safe small-world test, and find clear contribution/issue paths. New submissions should identify compiler/architecture/commit and deterministic physical inputs, rather than reporting screenshots alone.

Open source: MIT project, dependencies retain licenses and notices. Do not use Blood branding as an endorsement or assume a future custom domain. Any sponsorship request requires an approved message, verified recipient and separate budget/terms. The existing sponsor banner is a placement offer, not sponsorship proof.

Done: launch kit, verified native package and checksum receipt, Product Hunt schedule, skills CLI discovery/install, and manual official registry publication workflow. Registry listing and remaining channels are pending exact proof; no spend or engine changes.
