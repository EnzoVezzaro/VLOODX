# Owning native oriented rigid-body authority

An ordinary owning `World` can explicitly transition from a bounded metric dry grid or existing dry cube body authority to the native 120 Hz oriented cuboid solver. It does not create a second active world. The retained material table contains **only** stable ID, source material ID and density; all physical poses, inertia, mass, orientation and angular momentum live in the native oriented body array. The prior grid and independent body arrays are released.

## Explicit migration contract

- `can_migrate_oriented(world)` checks the actual native candidate without mutating the source.
- `migrate_oriented(mut world, allow_open_sides)` with false creates six real static planes at metric extents, requiring every actual oriented collider to fit. Explicit true selects the prior infinite support-floor backend without lateral walls or ceiling; source dimensions then become framing metadata. Invalid bounds or unsupported state fail atomically.
- Up to 32 ordinary dry independent bodies. Direct lattice migration requires a configured metric pitch, no authored bonds or owner topology and ordinary ambient dry solids. Existing dry cube migration preserves that authority's actual bulk density, mass and inertia and its current position, SI velocity and angular velocity; axis-aligned source orientation starts at identity. No apparent density inferred from rendering. Geometry below the floor, unsupported shape/mass/velocity or nonfinite state rejects.
- Wet/mixed, linked fine, pinned/distance-constrained, active weather/flow, and unsupported state are not converted. There is no claim of OBB/continuous-fluid coupling or automatic fracture/constraint migration.

The owning tick is retained; the source tick and source rate are recorded explicitly. Subsequent owning steps delegate once to the actual 120 Hz oriented solver and increment the owning clock only on native success. The nested oriented clock starts at zero relative to migration; `world_tick - origin_tick == native_tick`. Consumers must reconfigure scheduler timing for 120 Hz after migration. The source material and physics state are never re-created from a frame.

## Native inspection, frame and persistence

`owned_oriented_snapshot(world)` returns the native body states, source material table, and both clocks. `owned_oriented_frame(world, OrientedCamera)` uses native OBB surface intersection and closest-depth visibility, with real stable owner IDs and the owning world's actual material palette. The material rows follow ascending exact owner ID for frame decoding. The standalone cuboid renderer retains its existing density-tone mode. Generic lattice/dry/mixed frame and geometry queries reject for oriented authority; use the oriented frame contract (96–640 × 96–480).

Owning world capability kind **5** identifies this authority. Bit13 (8192) means migration is eligible; the requested closed domain still undergoes exact bounds validation; bit14 (16384) means oriented snapshot/frame. Ordinary checkpoint bit4 remains present, while lattice, mixed, dry resize, generic frame and generic geometry-query flags are absent in kind5.

The owning checkpoint schema 5 wraps native oriented schema 1 for explicitly open sides or schema 2 for closed bounds, plus material identities, density and source-clock metadata. Legacy checkpoint encodings are not altered. Restore validates native state, floor, gravity, matching identity order, source bulk density/mass, cubic dimensions and pair parameters before replacing anything. Runtime must use ordinary checkpoint load to obtain a fresh native owning world.

## Verified bounds

Three native tests cover metric dry grid and cube migration, exact source mass/inertia and SI velocity, stable identity, nonzero angular motion, actual open-side motion and floor contact, exact owning checkpoint recovery across 60 native ticks, material-colored native framebuffer parity and explicit rejection of linked, wet, constrained, bonded, invalid closed domain, >32-body and corrupt-density cases. This is a bounded ordinary rigid-body capability, not production-scale OBB contact or mixed OBB. Closed domains use actual rotated-corner contacts against six stationary planes, with finite solver budget and exact pose-fit rejection.
