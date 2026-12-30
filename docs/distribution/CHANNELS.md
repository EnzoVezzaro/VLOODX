# Distribution channels and launch gates

Checked against primary platform guidance on 2026-12-30. This is the channel checklist; [execution receipts](EXECUTION.md) distinguish verified live, scheduled, and pending routes. No endorsement claim. Vloodx is a native Blood physical-voxel engine for developers and AI agents, not a finished game. Start with free, verifiable installations; do not send untested artifacts or bulk self-promotion.

## Release receipt

[v0.8.0 pre-alpha](https://github.com/EnzoVezzaro/vloodx/releases/tag/v0.8.0) is public, tag 8eda1367db323e0be6e712a37ed5449eaab466a3; official workflow completed Linux x64/macOS ARM64 packaging and publication. The released SHA256SUMS matches both package asset digests. The independently installed Linux push artifact from the same clean commit passed native E2E. [Actual evidence](../evidence/2026-12-30-final-main/SUMMARY.md) and [presentation](https://enzovezzaro.github.io/vloodx/media/vloodx-presentation.mp4) are publicly available. MCPB was published on GitHub; Product Hunt launch is owner-confirmed and scheduled, with no paid promotion. Registry and remaining external channels remain pending.

## P0 — distribution and agent discovery

| Destination | Action and status | Gate / owner action |
|---|---|---|
| [GitHub Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) | Primary distribution. Publish checksum-verified tagged archives, installer and manifest; link release notes, evidence and presentation. **Verified live:** v0.8.0 pre-alpha. | Confirm exact release tag, files, checksum and clean installation. Supported packages: Linux x64 and macOS ARM64 only; no Windows claim. |
| [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) | Existing public landing, docs, hosted Matter Lab and presentation. **Verified live:** exact v0.8.0 Pages deployment and film. | Verify actual deployment, links, WASM lab and download routes. Hosted lab is optional; product is native engine/SDK/MCP. |
| [Own Homebrew tap](https://docs.brew.sh/How-to-Create-and-Maintain-a-Tap) | Prepare a separate first-party tap with release-pinned native formula and checksums; test uninstall/upgrade. | Not submitted. Use tested supported arches; [homebrew-core rules](https://docs.brew.sh/Acceptable-Formulae) make pre-alpha core submission unsuitable now. |
| [Native MCPB](https://blog.modelcontextprotocol.io/posts/2025-11-20-adopting-mcpb/) | [Published native bundle](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/vloodx-v0.8.0-native.mcpb), both exact binary targets. | Linux and M2 native stdio smoke; specific desktop-client import remains untested. No JS engine or hosted server. |
| [Official MCP Registry](https://modelcontextprotocol.io/registry/quickstart) | After public MCPB verification, publish validated server.json referencing [supported package types](https://modelcontextprotocol.io/registry/package-types) and actual release asset; proposed namespace io.github.EnzoVezzaro/vloodx. | Name, namespace ownership, version, install transport and checksum must validate. GitHub owner authentication and publishing approval required. Never invent a registered listing. |
| [Agent Skills](https://agentskills.io/specification) / [skills.sh](https://skills.sh/docs) | Verified official skills CLI 1.13.1 public tag discovery (9) and isolated exact vloodx-integrate install. | Document pinned command; no forced install or telemetry. Directory ranking not claimed. |

## P1 — discovery and launch distribution

| Destination | Action and status | Gate / owner action |
|---|---|---|
| [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry) | Optional native OCI image for headless stdio, not a replacement engine; no container required for ordinary use. | Build and test supported image architecture, checksum/labels, non-root and stdio, license and public-read settings. Confirm free quota; owner authorizes publish. |
| [Glama MCP directory](https://glama.ai/mcp/servers) / [FAQ](https://glama.ai/mcp/faq) | Submit public source repo and exact usable native install once package confirmed. | Listing and hosting are different; hosting optional, no paid service assumed. Owner reviews/claims profile. |
| [awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers/blob/main/CONTRIBUTING.md) | One useful, accurate contribution after native package and discoverable server confirmed. | Maintainer review; follow category/order/contribution rules. No mass PRs. |
| [PulseMCP](https://www.pulsemcp.com/submit) | Current submission uses AI catalog URL, not obsolete form. | Verify requested domain-hosted .well-known/ai-catalog.json and local binary compatibility; owner validates catalog/domain. Conditional. |
| [Product Hunt](https://help.producthunt.com/en/articles/479557-how-to-post-a-product) | First launch owner-confirmed: scheduled December 31, 00:01 Pacific; approved icon, three native scene cards, honest pre-alpha copy. [Launch policy](https://help.producthunt.com/en/articles/17734646-8-launch-faq-and-myths). | Real maker profile, email and account access; free launch only; no purchased votes, coordinated voting or unsupported claims. Owner confirmed schedule; no paid promotion or automated votes. Public launch not yet live. |
| [Show HN](https://news.ycombinator.com/showhn.html) | One real project launch, direct executable or browser Lab without signup; human founder available to answer questions. | Follow [HN guidelines](https://news.ycombinator.com/newsguidelines.html). Enzo writes and submits his own text and replies; no AI-generated or AI-edited posts/comments or automation; no vote solicitation. Do not announce a minor update as repeated Show HN. |
| [DEV Community](https://dev.to/terms) | Human-written technical article: native world ownership, exact five-word frame comparisons, measured limits and reproducible commands, not an advertisement pasted everywhere. | Account, substantive actual article, outreach approval. |
| [itch.io tools](https://itch.io/docs/creators/faq) | Optional free developer *Tool* listing with direct verified binaries and screenshots, not a game listing. | Account, actual tool downloads, applicable AI disclosure and [quality guidelines](https://itch.io/docs/creators/quality-guidelines). Not a substitute for GitHub distribution. |
| LinkedIn, X, YouTube, Instagram/Reels, Facebook developer audiences | Publish original approved platform-specific native footage, short founder posts, technical clips and honest call to action; link to source or Lab. | Draft only. Confirm owner account, current media constraints and consent, do not schedule/post without approval. X needs a 30fps derivative of the 60fps source before upload; use the asset manifest. |
| GitHub topics / relevant open-source and agent Discord communities | Accurate repo metadata and technical discussions where the community permits self-promotion. | Read each community’s guidelines; ask for feedback, do not mass DM, scrape members or imply third-party endorsement. |

## P2 — widen install support only after verification

| Destination | Action and status | Gate / owner action |
|---|---|---|
| [Nix/Nixpkgs](https://wiki.nixos.org/wiki/Nixpkgs/Create_and_debug_packages) | First-party pinned flake once runtime/build requirements are tested; later packaging contribution. | No Nix compatibility claim today. Verify compiler, supported systems and actual clean build. |
| [AUR](https://wiki.archlinux.org/title/AUR_submission_guidelines) | Evaluate correct source or bin PKGBUILD. | Tested makepkg/install/remove, pinned URL/hash, naming/build rules, maintainer account/SSH. Not ready now. |
| First-party Debian package / [Debian mentors](https://mentors.debian.net/intro-maintainers/) | First-party .deb release artifact if actual install works; Debian official later if sustained usage. | Signed compliant package, source-build support, maintainer/sponsor/review; not a promotion shortcut. |
| [GetFoss](https://getfoss.space/submit) | Monitor automatic open-source discovery; no current manual submission form. | Public nonfork repo and platform-specific eligible installer/topics/star thresholds. Current raw archive pre-alpha not assured eligible; defer. |
| [Lobsters](https://lobste.rs/about) | Later, substantive computing article only if eligible owner has genuine participation. | Invitation, new-user and self-promotion restrictions. Not a launch-account shortcut. |
| [Smithery](https://www.smithery.ai/future) | Hold: current acquisition/transition supersedes older directory submission guides. | Reverify supported local-native submission before directing users there; no phantom listing. |
| npm/PyPI/crates.io, Windows, Intel macOS, ARM Linux, hosted service | Optional future adapters/packages/platform builds. | No existing qualified package or unsupported platform claim. Do not use another engine just to enter a catalog. |

## Tracking and review

- A single source of truth for the current release, actual assets, checksums, and supported architecture. A release must pass installation, native E2E, package/version and public link checks. Published video is a project presentation, not a benchmark.
- Distinguish **draft**, **conditional**, **blocked**, **submitted**, **verified live**, and **withdrawn** in the launch ledger. A submission receipt isn't a verified listing. Record date, public URL, evidence and owner.
- Start with GitHub/Pages, Homebrew tap and MCPB/registry, then launch posts only after their gates. Keep direct install instructions and a no-signup browser Lab; offer reproducible issue reports at https://github.com/EnzoVezzaro/vloodx/issues.
- Free-first; no purchases, advertising, influencer outreach, email blasts or tracking SDK. Record publication receipts; ask for platform-specific authorization or identity steps where required.
- Measure adoption with aggregate GitHub release asset downloads, stars/forks/issues and GitHub traffic/referrers when available, plus platform-specific non-invasive campaign parameters and voluntary reproducible issue reports. Use a weekly baseline and denominators, not invented conversion numbers. No hidden telemetry or collection of user scenes.
- Official sources above were checked 2026-12-30. Recheck dynamic terms, submission forms, account constraints, costs, specs and package eligibility on the day of actual execution.
