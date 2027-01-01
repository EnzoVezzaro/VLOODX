# Blood GPU • experimental macOS output packing

The native Blood renderer produces five u64 words per pixel. This standalone
Blood adapter (source compiler pinned to 0.0.30; original M2 benchmark below used 0.0.26) calls Apple Metal Performance Shaders through Objective-C
FFI to copy the first little-endian u32 of each 40-byte record into a contiguous
BGRX surface. The display must ignore X. The adapter cannot advance or edit a
world. It does not accelerate geometry, rasterization or the physics solver.
CPU packing remains the default. An explicit Metal request fails on errors.

## Reproduce on Apple M2

From this directory run

```sh
blood check
blood lint
blood test --engine vm
blood build blood_gpu.main --release --emit cdylib --emit-header gpu.h -o libblood_gpu.dylib
bash tests/verify-m2.sh
```

The last command independently exercises the bgpu-metal bindings on Apple M2.
It downloads the binding sources from the pinned [Timshel snapshot](https://github.com/awburgard/timshel/tree/d7988cc302546d948d040aa5293c7e1216c3a07e/blood-engine/third_party/bgpu)
of [bgpu](https://github.com/Joseluk/bgpu/tree/276f63c6d5ae) into a temporary
directory, verifies file digests before compilation and removes them on exit.
The test requires a real M2 device, a completed blit with offset and an exact
readback. No third-party source ships with this adapter. The presentation
experiment uses direct MPS bindings and does not depend on bgpu.

For the client, build the SDK in the repository root with
`./scripts/build-sdk.sh` and put the dylib under `build/lib/` and
the MCP executable under `build/bin/`. Use the existing Tidefall Python
environment and controller. From examples/voxel-sandbox run

```sh
export TIDE_SDK="$PWD/../../build" TIDE_LOCAL_BUILD=1
./build-controller.sh
python3 -m unittest test_fall_pick test_coast
python3 bench_metal_pack.py ../../addons/blood-gpu/libblood_gpu.dylib
python3 tidefall.py --metal-pack ../../addons/blood-gpu/libblood_gpu.dylib
```

Only load trusted local libraries. The local-build switch labels traces
local-abi1 and verifies the ABI at runtime. Installed releases still require
their existing versioned manifest. The add-on ABI is experimental. Register
the thread with the add-on separately, pass disjoint slices of exactly
40 and 4 bytes per pixel plus one u64 command duration in ns, and check both
the trap code and the return status. Only zero indicates success. The limit
is 2,073,600 pixels. A command duration excludes allocation, upload, readback
and display. Each call currently allocates its resources and waits for the GPU.

## Local M2 observation

Blood 0.0.26, macOS arm64, native SDK based on cb3c695 with the vertical fall
patch. The paired benchmark alternated order on 41 native coastal frames per
size. Each checked every RGB channel, unchanged five-word source and exact
before/after checkpoints. One first call per size is excluded below.
The native suite was running concurrently. These are diagnostic observations,
not controlled throughput results.

| Raster | CPU median / p95 ms | Metal call median / p95 ms | GPU command median ms |
|---|---:|---:|---:|
| 480 × 270 | 0.116 / 0.244 | 2.065 / 9.793 | 0.104 |
| 960 × 540 | 0.447 / 1.294 | 5.868 / 18.106 | 0.347 |

First Metal call at 480 × 270 took 169.56 ms. The CPU path wins here.
The next experiment should reuse a queue and buffers and avoid CPU readback
before considering any change to the default. No 120 Hz display claim.
