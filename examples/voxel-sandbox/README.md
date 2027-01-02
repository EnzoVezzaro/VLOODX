# Tidefall · The Living Isles

**[Native open world and presentation audit](desktop/README.md)** — run `./desktop/build.sh` with Blood 0.0.30, then `./Tidefall.command`. The native build uses this checkout directly. The Python instructions below apply only to the reference host.

## Legacy benchmark client

An original first-person benchmark game for Vloodx ABI 1.
Linux x64 uses v0.8.1. Apple Silicon uses v0.8.0 while Mac packages are
paused. That SDK lacks the audit, reported as null and a skipped test.
Explore a coastal town, cut a passage through its hills and build across the
water. The native SDK owns the blocks, gravity, IDs, projection, picking,
lighting and raster. A small Blood client controls the player. Python authors
districts and dispatches input. pygame-ce presents the native pixels and HUD.

## Reference host

Use Apple Silicon macOS or x86-64 Linux, Blood 0.0.30 on PATH, Python 3.11+,
pip, authenticated GitHub CLI, tar and shasum. From this directory run

```sh
./build-controller.sh
./sdk.sh python3 -m unittest -v
./Tidefall-reference.command
```

The launcher builds the local Blood controller if missing, checks the SDK
release hashes and installs pygame-ce 2.5.9 (LGPL) under your cache if pygame
is absent. For offline use set TIDE_SDK to the trusted extracted package and
install pygame-ce beforehand. The source archive includes no third-party
binaries, assets or game maps.

### Expedition

Choose **Play expedition** with Enter, the mouse or the A button. Recover
the three purple quartz blocks around the striped market, pier and headland.
The compass points to the nearest specimen in your current district.
Collecting all three unlocks the quarry tool. For instant building with
unlimited materials including water, choose **Creative coast**.

| Action | Keyboard and mouse | SDL gamepad |
|---|---|---|
| Move / sprint | WASD / hold Shift | Left stick / hold L3 |
| Look | Mouse or arrows | Right stick |
| Jump | Space | A |
| Gather or dig | Left click or E | Right trigger |
| Build | Right click or F | Left trigger |
| Select | 1–6, wheel, Q changes page | Bumpers |
| Craft tool | C | X |
| Pause and release cursor | Esc, Tab or P | Start |
| Save | K, F5 or pause menu | Pause menu |
| Menu selection | Up / down and Enter | D-pad and A |

Tap to work on one block. Holding continues to the next block. Changing
targets cancels partial work. Stay within six metres. Water and the base
layer cannot be harvested in Expedition. Gathered material is selected
automatically. A failed edit never spends or awards an item. Each stack
normally holds up to 99. Legacy desktop saves that merge the human and companion bags can retain up to 198 of a material until the excess is spent. You can craft the quarry tool early with two stone and one
wood. It halves gathering time on standard blocks except leaves. F3 toggles
diagnostics. The controller synthesizes short contact sounds in Blood.
Menu and gamepad input use pygame-ce 2.5.9. No physical gamepad is required.

Choose Save journey in the pause menu or press K to write a local save.
By default, saves live under `~/.local/share/tidefall`. Use
`./Tidefall-reference.command --save coral.tide` to select a path. Continue journey
resumes the selected archive. Choosing a fresh start with a save present
uses a separate timestamped path. No autosave on quit. Load trusted local
archives with the same SDK. Format 2 includes district checkpoints, camera,
player, inventory, crystals and model clock phase. Partial work is transient.

Follow the cross streets at local y = 13.75 m or x = 15.75 m to change
district. The HUD shows the current district and the session tick count.
Each district has its own native tick and IDs. Travel uses signed grid keys
with no fixed map edge. Each 24 × 18 × 9 m district contains 48 × 36 × 18
cells. The next district appears on crossing. This is paged travel, with
no sight, contact or fluid transport across districts. Walking into a blocked
entrance fails. The player box fits fully inside each district at transfer.
The border interrupts normal velocity. A cold crossing can stall.

One district advances, one can sleep in memory and one can be under
construction. Approach within 3 m to stage up to 512 placements per call
on the owning thread. On eviction a compressed native checkpoint is written
to a private session directory before releasing the handle. Storage grows
with exploration. A write needs 128 MiB of free space beyond its payload.
Checkpoint or allocation failure raises an error. Without --save, districts last only for the session.

Player contact uses an upright 0.56 × 0.56 × 1.8 m box, axis order XYZ,
4 m/s walking, 6 m/s sprinting, 24 m/s² acceleration, 4.8 m/s initial jump, 9.81 m/s²
gravity and 20 m/s terminal speed. Four 120 Hz substeps per 30 Hz SDK tick
use the latest material plane. The loop keeps elapsed-time debt and limits
catch-up to 32 substeps per display iteration. Contact is one-way. The Blood
controller integrates buoyancy from the exact fraction of its box overlapping
whole water cells. Effective player and water densities are 960 and 1000
kg/m³. Linear damping scales with immersion up to 4/s. These are gameplay
parameters. There is no reciprocal fluid displacement or swimming stroke.
A falling block can immobilize the player until cleared. Crafting is a game
inventory rule and does not represent an engine material conversion.

## Benchmark

```sh
./Tidefall-reference.command --trace edits.json --frames 60
./sdk.sh python3 traverse.py travel.json
./Tidefall-reference.command --pacing window.json --frames 240
```

Use a fresh output path. Default 480 × 270 native pixels scale to a
1152 × 648 window. Set --width and --height up to 1920 × 1080 to change
actual samples. Shadows and surface materials stay on. Compare identical
sizes and frame counts. Record OS, CPU, power and display conditions.

* The edit trace replays excavation, sand placement and a camera route twice.
  It checks the center ID, RGB conversion, five-word frame hashes and final
  native checkpoint. Pick, raster, pack and step are separate. Edits and
  verification are outside timers.
* Travel repeats 64 model ticks, a jump, an east crossing and a return. Each
  sample includes a world tick, material copy, four player steps, staging,
  selection, raster and RGB pack. Nearest-rank p50/p95/p99 include staging
  time. There are only two first crossings and two returns. This short
  route does not time disk eviction. It compares player states, frame hashes
  and the active checkpoint and on Linux runs the full native audit on each final
  view outside timing. Both traces exclude initial authoring and display.
* Pacing times a live camera sweep in a real window. It uses the 32-bit
  presentation pack, HUD, scale, flip and normal 120 cap. Rate and p95 use
  intervals between flip returns, including pacing waits. The first frame
  has no preceding interval. Keep the window visible and untouched.
  Software returns cannot certify monitor scanout or input latency.

The 120 Hz controller rate is independent of achieved presentation cadence.
These workloads measure Tidefall alone.

### Local metric fall and Metal checks

A source build with `TIDE_LOCAL_BUILD=1` uses the trusted ABI 1 SDK in
`$TIDE_SDK/lib` and labels reports `local-abi1`. The default still checks the
pinned distribution. See the [M2 test and benchmark](../../addons/blood-gpu/README.md)
for build paths and optional strict Metal output packing.

In ordinary metric grids loose solids and unsupported sand share the same
vertical fixed-point integrator in air. A clear 5 m drop at 0.5 m per cell,
30 Hz and 9.81 m/s² takes 30 steps, compared with 1.010 s analytically.
Perspective samples, shadows and picks use the signed 1/256-cell vertical
remainder and the original owner ID. Step positions come from Blood.
A pair of rendered frames between physics steps can still be identical.

Occupancy, player collision and edits still operate on grid cells. The
fractional ray path excludes linked microgrids. Horizontal motion, diagonal
grain relaxation on slopes, liquids and non-metric fixtures retain their
existing rules. This is not a continuous general rigid-body solver.

## Experimental seeded world survey

The new native seeded-world SDK supports a 65.536 km square logical world
with a bounded resident volume. This separate survey mode has free-flight
camera controls, ordinary voxel edits, durable travel and restart. It does
not replace Coral Reach or claim player-body physics, quests, mixed fluids
or fully qualified distant rendering. The survey shows a native optical
preview of never-visited genesis terrain; previously visited unavailable
regions remain visibly unresolved. Neither is editable until loaded.
New saves select genesis recipe 2 (gentler land, soil/rock and actual
native wood/leaves); version-1 saves retain their original terrain.

Build the current branch's SDK (the pinned release does not have these
exports):

```sh
# From the repository root
./scripts/build-sdk.sh
mkdir -p build/lib
ln -sf ../libvloodx.so build/lib/libvloodx.so  # Linux; use .dylib on macOS
export TIDE_SDK="$PWD/build" TIDE_LOCAL_BUILD=1
cd examples/voxel-sandbox
python3 -m unittest -v test_seeded_host
python3 seeded_survey.py --folder "$HOME/.local/share/tidefall/seeded-world"
```

Use WASD, Space/Ctrl and mouse to fly; left click excavates the selected
physical voxel, right click places a material (1–8 selects it), F5 saves,
Esc exits. The native engine owns the region, geometry and granular
step. The host writes immutable cold page files before atomically replacing
the save manifest and locks out a second writer. Failure before the manifest
rename leaves the previous save; failure after rename but before directory
sync makes the commit uncertain. Reopen the complete old or new generation;
all referenced page packets are verified and durable before publication. The optional `--snapshot FILE.png`
captures the presented view; the headless CI screenshot is a smoke test,
not a display-performance benchmark. No changes to the pinned-release
game or default launcher.

### Experimental native walking mode

Add `--walk` to `seeded_survey.py` to use a real native 0.56 × 0.56 ×
1.8 m colliding player box with fixed 120 Hz acceleration, gravity and
jump. WASD and Shift walk/sprint, Space jumps, left click excavates.
Right-click places a block only if its actual cell is available and empty
and does not overlap the native player box. F5 and normal exit persist
the last native player state alongside the region checkpoint; free-flight
survey remains available without `--walk`. Unknown frontiers stop travel
without acting as real ground. The host preloads a window containing the
entire player before attempting a boundary crossing. This is a bounded
dry controller, not a fluid/swimming or rigid-body contact model.

The survey requests packed native RGB24 directly, with no full-frame geometry
allocation or byte swizzle in the normal display path. Exact native picking
remains separate. At 1920 × 1080 this changes the frame receipt from 99,532,800
bytes to 6,220,800 bytes. The original six-word audit API remains available.
