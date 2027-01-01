# Tidefall · The Living Isles

Offline art candidate for the Apple Silicon title screen. This is a silent Bloodshot film with a six-action **composition study**. It has no game bindings, event handlers, save access or live Vloodx pixels. Never put its compiler or film files in the desktop build. Starting point `8b37f2b383829e53178a3157cf7523418cf629b5`.

## Second visual pass · awaiting pixels

Compare directly with `586ae369` at 960×540 and 320×180. Keep the same six actions, camera beats, text glide and approved engine credit.

| Frame | First render | Required read |
| --- | --- | --- |
| 72 | A pale cliff flattens the figures. | Explorer and dog on the left, warm rim against a cool receding valley. |
| 198 | Limestone loses its edge against the sky. | Dark recessed edge, distinct red underside, intact counters and turquoise curl. Check for clipped highlights. |
| 300 | The near tree hides the falls and the mark shrinks to 378 points. | A 510-point mark above the rail. Read daylight through the arch, two separate drops and a broken sun reflection. Reject floating leaves or a flare over the type. |

The HDR sky is generated once in Blood. The sun, opening and waterfall tests cover projection only. Inspect actual light, silhouettes, occlusion and legibility in the returned frames before approving this pass.

## First pictures on Cloud

Use a fresh production directory outside Vloodx. The following starts at the root of the Vloodx design branch. It writes only to the separate Bloodshot checkout and its own tool caches. No production render is requested.

1. Install Git, Bash, Python 3, `rsvg-convert` (librsvg, locally checked with 2.62.3), and the platform requirements in [the pinned setup guide](https://github.com/anomalyco/bloodshot/blob/a4ad8321fb685638162e38f2cd6b572f6c2b6d7e/docs/setup.md). Linux x86-64 needs AVX2/BMI2, Clang with C23 embed support, FFmpeg 6.1.1+ with development libraries and zscale, glslc, a working Vulkan canvas, UI development headers including Wayland/XCB, fonts and wgpu-native v29.0.1.1. See the guide for paths. The review script selects CPU ray tracing on Linux because the material weathering here excludes Vulkan ray queries. The UI still requires Vulkan. On Apple Silicon use macOS 15+ with Xcode command-line tools and MetalRT.
2. Use a fresh shell with no inherited Blood, toolchain, database or rendering overrides. Run once with enough space for Bloodshot source, packages, the compiler and its build cache.

```bash
P="$PWD/examples/voxel-sandbox/desktop/presentation"
B="$(mktemp -d)/bloodshot"
git init -q "$B"
git -C "$B" fetch --depth=1 https://github.com/anomalyco/bloodshot.git a4ad8321fb685638162e38f2cd6b572f6c2b6d7e
git -C "$B" checkout --detach FETCH_HEAD
bash "$P/review.sh" "$B" first
```

`stage.py` verifies both pins, the tracked upstream diff and the exact SHA-256 of [the approved outlined Vloodx lockup](../../../../docs/brand/vloodx.svg). It rasterizes the original intact for image slot 1 and copies only the six Blood sources to `src/examples/flagship/living_isles/`. The upstream launcher installs Blood **0.0.30** at source pin `c28f09053cb2fdabfd3bd6ee6aa8222ad3614309` via `setup --no-oidn`. Tidefall desktop stays on **0.0.28**. The standalone demo CLI does not compile this film.

The script runs the pinned build, seven Blood tests, full CPU verifier and camera scout. The first stills are 960×540 at 8 samples per pixel. Check `$B/target/isles-{lint,scout}.json`, the actual image count and dimensions and review all three PNGs under `$B/target/isles-first/`. If anything fails, preserve the first complete error, command, platform and compiler version. Do not bypass verification. For an already staged checkout resume from the failed line of [review.sh](review.sh), using the Bloodshot root as working directory. New source revisions get a fresh staging destination.

After checking the first pass, request these separately in the same shell:

```bash
bash "$P/review.sh" "$B" detail
bash "$P/review.sh" "$B" motion
```

`detail` requests four 1920×1080, 48-sample stills. `motion` requests 14 lower-cost transition and seam probes. Preserve PNGs, frame indices, source digest, backend, logs and system font details. No full-length encode is part of the review scripts. For a single correction proof after a rebuild, run from the Bloodshot root, for example on Linux:

```bash
BLOODSHOT_TRACE=cpu BLOODSHOT_SPP=16 ./target/living_isles --still target/menu-r2.png --at f300
```

## Shot list · 60 Hz

One 29-second master avoids a restart between shots. Frame intervals are half-open. The 30 mm lens sees a 24 mm vertical gate with a fixed 960×540 point layout.

| Frames | Direction |
| --- | --- |
| 0–47 | Fade up the real Vloodx lockup on black cherry. Dissolve through to the lookout by 1.07 s. |
| 48–143 | Pass the explorer and seated dog on the left. Rack focus to a stone clearing the timber landing. Hold the low amber sun as the valley cools. |
| 144–202 | Stone meets the inlet at 2.4 s. Spray and a spreading ring cue the title. Five masonry finishes and a recessed edge rise in relief, and the turquoise curl builds from tail to foam. |
| 203–299 | Settle the 3D mark into the sky. The six real actions enter in a 53 ms stagger. Open World takes focus, with the engine credit below. |
| 300–1739 | One 24 s cycle. A 24 cm camera excursion, two waterfall curtains, drifting fog, crossing wave trains, spray and wind through the near canopy. Virtual frame 1740 returns to 300. |

[Main shot and lights](living_isles/main.blood) · [terrain and figures](living_isles/coast.blood) · [masonry and wave](living_isles/letters.blood) · [water and wind](living_isles/tide.blood) · [layout study](living_isles/overlay.blood) · [projection tests](living_isles/checks.blood)

## Art review before integration

- Compare f24 against the actual SVG, and f72, f198 and f300 with Enzo’s Dec 30/31 covers at native size and 320×180. Check the counters, tall T and F, dropped A, red return, wave crossing and foam at both sizes. The references differ slightly. The larger cover guides letter proportions and the menu sheet guides placement.
- Reject clipped shadows, overbright stone, a crest covering the counters, or foliage merging into the masthead. Check whether valley haze separates the arch from the far ridge and whether the pier leads toward the spring. The title is camera-mounted 3D geometry. Look for unwanted shadows and reflections in the inlet.
- Check f143–145 for contact, f158 for the rise and f250–301 for text, rail contrast and focus. Review the f1738–1739 → f300–301 join and a real-time 60 Hz clip before approving motion. A contact sheet cannot prove cadence. The waves are a displaced reflective sheet, the spray is art-directed, and the figures are static lookout sculptures. These are title motifs only.
- Compare the accepted frame with the native [starting valley](../../../../docs/screenshots/tidefall/native-valley.png). On later integration, compare PR102 and candidate captures on the same M2 at 16:10 fullscreen, windowed and fractional scaling. Test keyboard, mouse and physical controller, letterbox misses, all menu edges, skip, pause and save outcomes. Require unchanged gameplay state and timing plus real presentation timestamps over 60 seconds. This film supplies none of those runtime results.

## Live menu acceptance after visual approval

Build every interactive screen in Blood 0.0.30 after frame review. The cinematic study supplies no hit targets. Bind the six actions to real game behavior. Carry the voxel materials through controls, inventory, pause and save/load. Each item and control needs a recognizable silhouette and texture at actual display size. Animate each element deliberately, including selected, disabled, hover and focus changes. Check transitions with keyboard, controller and mouse, including fullscreen changes. HTML, JavaScript and video-only controls do not qualify.

## Attribution

Original Tidefall geometry and choreography based on Enzo’s supplied artwork. The reference sheets are intentionally excluded. Local source hashes start with `cf9696445ac9` (cover) and `a19e33ec7c81` (menu). Vloodx branding follows the [identity guide](../../../../docs/brand/README.md). Film setup adapts [Celadon and Copper Relay](https://github.com/anomalyco/bloodshot/blob/a4ad8321fb685638162e38f2cd6b572f6c2b6d7e/docs/films.md). See [Bloodshot’s MIT notice](BLOODSHOT-LICENSE.txt). No soundtrack, imported game assets or additional fonts.
