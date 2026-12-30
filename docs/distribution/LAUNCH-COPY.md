# Vloodx launch kit — v0.8.0 pre-alpha

**Status:** launch copy library; Product Hunt schedule confirmed by owner, other social posts/drafts not submitted. v0.8.0 pre-alpha was published on 2026-12-30 at 13:33:02 UTC from exact source/tag `8eda1367db323e0be6e712a37ed5449eaab466a3`. Native assets/checksums, tag package CI on both supported architectures, independent Linux package smoke, Pages and presentation/evidence downloads were verified. [Release receipt](DISTRIBUTION.md#verified-v080-release-receipt). Owner authorized distribution; no unsolicited partner outreach, ads, paid placement or unapproved social posts. See [execution receipts](EXECUTION.md). See [channel matrix](CHANNELS.md) and [platform asset specs](PLATFORM-ASSET-SPECS.md).

## Position and audience

**Every pixel is matter.** Vloodx is an open-source, agent-first physical-pixel and voxel engine written in Blood. Build addressable matter, drive supported native simulation from a CLI or local MCP server, and embed the same engine through its experimental C ABI. Matter Lab is an optional showcase, not the product or a dependency.

Primary audiences, in order:
1. Systems/game-engine developers building experiments with voxel worlds, physical materials and deterministic workflows.
2. Coding-agent developers who want a bounded, inspectable native world API rather than a simulated UI automation.
3. Educators and open-source contributors exploring physical models and rendering. Explicitly not safety-critical engineering or a photorealistic product.

**One CTA:** try the browser Lab without setup, then run the native SDK/agent quickstart or contribute one reproducible ordinary-world fixture. Don't split initial outreach across unrelated gamer/consumer channels.

### Canonical links

- [Vloodx website](https://enzovezzaro.github.io/vloodx/)
- [Matter Lab](https://enzovezzaro.github.io/vloodx/lab/) (native Blood compiled to WebAssembly, not JS physics)
- [GitHub project](https://github.com/EnzoVezzaro/vloodx)
- [Releases](https://github.com/EnzoVezzaro/vloodx/releases); [v0.8.0 pre-alpha](https://github.com/EnzoVezzaro/vloodx/releases/tag/v0.8.0)
- [Integration guide](../INTEGRATE.md), [MCP guide](../../agent/mcp/README.md), [README](../../README.md)
- [Native acceptance and measured limitations](../evidence/2026-12-30-final-main/SUMMARY.md)
- [Public presentation](https://enzovezzaro.github.io/vloodx/media/vloodx-presentation.mp4), [film verification](../evidence/VLOODX-FAULTLINE-VERIFICATION.json)

Do not advertise a custom domain or a registry listing unless it is actually verified under maintainer control. Vloodx is independent from Anomaly and Blood; credit the actual language without implying endorsement.

## Product Hunt draft

- Product: **Vloodx**
- Tagline (under 60 characters): **A physical-pixel engine for developers and AI agents**
- Description: "Build addressable worlds from matter, not just scenery. Vloodx is an MIT-licensed native Blood voxel engine with a CLI, local MCP server and experimental C SDK. Try the optional browser Lab, inspect real state, and run reproducible simulations. Experimental pre-alpha, with documented limits."
- Price: free/open source (MIT). No invented commercial tier, promotion code or discounts.
- Website: canonical Pages URL above. Repo and verified release are secondary links.
- Tags: select the closest offered Developer Tools, Open Source and Gaming/AI tags in the live form, not invented labels. Maker: Enzo Vezzaro, using his own verified personal profile.
- Action: native quickstart, optional instant Lab.

**Maker comment (draft, post only after owner approval):**

> Hi Product Hunt, I'm Enzo. I wanted an engine where individual pieces of matter are addressable, and where coding agents can interact with an actual simulation instead of generating fake visual effects.
>
> Vloodx is built in Blood, with a native C SDK, CLI and local MCP server. I kept the browser Lab optional because the engine should work independently of its showcase. This version also includes native ordinary-grid camera frames and picking, bounded regional ownership, and supported isolated hydrostatic fixtures.
>
> It's an early pre-alpha. Our tests compare real state and frames, not just screenshots, and we publish the slow cases as well as the wins. The full-HD perspective path is still too slow for a 60 FPS claim, and checkpoint restore has a latency-tail issue we're tracking.
>
> I would especially love feedback from engine developers: what is the first ordinary-world integration you would want to try, and what API or benchmark would make this useful in your own project?

Gallery checklist: square logo (export from approved icon), 1 hero/banner, actual native Lab screenshot (label capture vintage), 1 architecture/SDK flow diagram, actual native spillway screenshot from evidence archive with technical caption, optional presentation poster/MP4. Check current official dimensions/format requirements in the submission form; don't stretch or manufacture screenshots. Use alt descriptions and legible text on mobile. Do not use generated concept sections as engine screenshots; film clearly distinguishes them. Current film is an interim approved release asset; improved audio/wave sequence may replace it after verification, not represented as already complete.

Product Hunt references: [build a product page](https://help.producthunt.com/en/articles/17834537-4-build-your-product-page) and [launch FAQ](https://help.producthunt.com/en/articles/17734646-8-launch-faq-and-myths). Confirm live form limits, eligibility and launch date before scheduling. No upvote requests, purchased support, reciprocal votes, duplicate launch, or claim of homepage featuring.

## Show HN: human-written submission checklist

Do not copy or adapt AI-drafted Show HN titles, posts or comments. HN's current [guidelines](https://news.ycombinator.com/newsguidelines.html) prohibit generated or AI-edited contributions; the maintainer must write them personally, not use an AI rewrite. This is a factual preparation checklist only.

- Read [Show HN guidelines](https://news.ycombinator.com/showhn.html). Confirm it is the first substantial public introduction, not a duplicate feature/update post; the project must be directly tryable.
- Use the project repository or no-signup Lab URL, if verified. The maintainer chooses the title and writes the introduction and replies independently.
- Facts available to the maintainer for independent evaluation: pre-alpha MIT native Blood engine; C SDK, CLI, local MCP; optional WASM Lab; exact checkpoint/native frame proof; paired FHD direct-buffer performance remains slower than realtime; pooled restore-tail and query-p95 regressions. Source: [native evidence summary](../evidence/2026-12-30-final-main/SUMMARY.md).
- Consider what motivated the project, what is novel or still rough, and the specific feedback sought. No generated copy, automated posts or replies, vote solicitation, or repeated submission.

## LinkedIn draft

I wanted to build a world engine where every piece of matter has an identity, and AI coding agents can work with the actual simulation.

Vloodx is written in Blood and ships a native C SDK, CLI and local MCP server. Matter Lab is only a way to explore the engine. The project is MIT-licensed and still pre-alpha.

We test real native state, checkpoints and rendered frames. Some workloads are getting faster; others, including Full-HD perspective and checkpoint tail latency, still need work. The benchmarks and limits are open.

If you're working on engines, simulations or agent tools, I'd love to hear what you'd build with it.

https://github.com/EnzoVezzaro/vloodx

**Optional Spanish variant**

Cada píxel es materia. Vloodx es un motor experimental de simulación voxel, escrito en Blood y diseñado para desarrolladores y agentes de IA. Expone un SDK nativo C, CLI y MCP local. Matter Lab es solo la plataforma de pruebas. Es código abierto bajo MIT y todavía está en pre-alfa. Publicamos también las limitaciones y las pruebas que no alcanzan su objetivo. Me encantaría escuchar críticas de otros desarrolladores de motores y simulaciones.

## GitHub/social announcement (draft, verified binary release; approval required)

> Vloodx v0.8.0 pre-alpha is available. Native Blood physical-pixel and voxel simulation, experimental C SDK, CLI, local MCP, and optional browser Matter Lab. Inspect stable IDs, supported native worlds, exact checkpoints and native camera pixels. MIT, open benchmarks and known limits. Try it: https://enzovezzaro.github.io/vloodx/ · Download: https://github.com/EnzoVezzaro/vloodx/releases/tag/v0.8.0

Short version: "Every pixel is matter. Vloodx is an experimental native Blood voxel engine with a C SDK, CLI and local MCP. Try the optional browser Lab: https://enzovezzaro.github.io/vloodx/lab/"

## Community outreach (draft, not broadcast)

**Reddit title:** Building a native physical-pixel engine in Blood — feedback on SDK and simulation state

**Body:** "I'm the maintainer of Vloodx, an MIT pre-alpha voxel/physical-pixel engine. I'm testing stable material IDs, deterministic native checkpoints and a bounded local MCP interface. Here's a real engine frame and the [source/evidence](https://github.com/EnzoVezzaro/vloodx). My current problem is the public perspective frame budget and restore-tail latency. What would you prioritize in the API contract or benchmark? Feedback welcome; I don't want to present this as a finished game engine."

Choose one relevant community where self-promotion is explicitly allowed (e.g. a current game-dev showcase/engine thread). Review actual local rules first. Do not mass-post, DM moderators unprompted, cross-post identical text, or use multiple accounts. [Reddit spam policy](https://support.reddithelp.com/hc/en-us/articles/360043504051-Spam).

**Discord introduction, only if a current showcase channel invites it:**

> Hi, I'm Enzo, building Vloodx, a native Blood voxel/physical-pixel engine. It exposes a C SDK, CLI and local MCP server; the optional Lab runs the real native engine. It's MIT pre-alpha. I would appreciate feedback on the bounded world API and native benchmark methodology. Source: https://github.com/EnzoVezzaro/vloodx

Before posting in any language/engine Discord, verify actual community link, channel rules, relevance and moderator approval if required. No automatic outreach or scraped contact lists.

## Developer-agent CTA

Verified v0.8.0 native release quickstart:

```sh
curl -fLO https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/install.sh
# Inspect the script before executing; pin the selected version.
VLOODX_VERSION=v0.8.0 bash install.sh
export PATH="$HOME/.local/bin:$PATH"
vloodx doctor
vloodx-agent config
```

Optional explicit agent registration: `vloodx-agent setup codex` or `vloodx-agent setup claude`; no setup is automatic. Start prompt: "Read the Vloodx integration skill, discover actual MCP tools/capabilities, create a small ordinary native grid, put a stone floor and a sand cell, advance fixed ticks, report stable IDs and checkpoint. Do not assume unsupported world operations."

The current native release was verified; before posting, recheck the links/checksums and actual destination rules. For future versions without a verified release, link only to the published repository, optional Lab and source build guide. Never treat source tarballs as a prebuilt SDK.
