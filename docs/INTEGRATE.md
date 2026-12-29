# Install and integrate Vloodx

Vloodx is an **agent-first native physical-pixel and voxel engine**. Embed the SDK in a game, editor or simulator, or let a coding agent operate the bounded native world using the MCP server. The CLI is the headless scripting and verification surface. Matter Lab is optional QA tooling; it is neither the product runtime nor a dependency of your application.

> Experimental pre-alpha, native Blood 0.0.26. The exported C ABI is version 1 and experimental. It is not a stable SDK guarantee or a complete Teardown-like engine.

## 1. Install the distribution

Download the matching **versioned** archive and SHA-256 checksums from [Releases](https://github.com/EnzoVezzaro/vloodx/releases). macOS ARM64 and Linux x64 distributions contain:

- `bin/vloodx`: native CLI, machine-readable results.
- `bin/vloodx-mcp`: native stdio MCP server.
- `bin/vloodx-agent`: MCP configuration, opt-in setup and optional lab runner.
- `lib/libvloodx.dylib` (macOS) or `lib/libvloodx.so` (Linux) and `include/vloodx-sdk.h`: experimental native C ABI.
- `agent/skills/`: agent workflows and executable example; `examples/sdk/native_consumer.c`.
- Optional test tools: `build/vloodx-lab`, `studio/`. No need to run these to consume the SDK.

For a user-local install, inspect the version-pinned installer first, then run it:

```sh
curl -fLO https://github.com/EnzoVezzaro/vloodx/releases/download/v0.7.2/install.sh
bash install.sh
export PATH="$HOME/.local/bin:$PATH"
vloodx doctor
```

The installer downloads only the named platform archive, compares its SHA-256 against the release manifest, extracts into `~/.local/share/vloodx/v0.7.2`, and adds the three executable links to `~/.local/bin`. It refuses to replace unrelated files. Set `VLOODX_PREFIX` to choose another user-owned location. It does not modify shell startup files, register MCP, install dependencies or start a server. macOS binaries are unsigned developer builds. The binary archive does not require the Blood compiler to run; Python 3 is used for the optional configuration and lab helper.

## 2. Make an agent ready

```sh
vloodx-agent doctor
vloodx-agent config      # standard MCP client configuration (JSON)
vloodx-agent setup codex # opt-in: register stdio MCP and install integration skill
# Or:
vloodx-agent setup claude
```

For other MCP-capable clients, use the emitted command path and the bundled `agent/skills/vloodx-integrate/SKILL.md`. The setup helper only modifies the selected agent's configuration when explicitly invoked; it preserves an existing skill. 
The product MCP exposes two implemented tools:
- `vloodx_simulate`: isolated deterministic 2D CPU scenario (12–128 per side, 0–600 steps).
- `vloodx_world`: one isolated 3D scratch world per process. Create (1–64 per axis), put/erase one valid voxel, inspect, snapshot, or step 1–5 ticks. It calls the same native voxel core. No project file writes, arbitrary shell execution, or persistent state.

Example agent prompt: “Read the Vloodx integration skill. Discover tools with tools/list. Create an 8 × 8 × 8 scratch world, build a small stone floor, add a sand voxel, step five ticks and inspect its stable identity. Report actual state and limitations.”

See [MCP guide](../agent/mcp/README.md) and [agent skills](../agent/skills/README.md).

## 3. Embed the actual engine

Link the generated header and dynamic library, not Matter Lab. For a C or C++ host:

```c
#include "vloodx-sdk.h"
uint64_t world = vloodx_world_create(8, 8, 8);
vloodx_world_put(world, 3, 3, 5, 2);  /* material 2 is ordinary sand */
vloodx_world_step(world, 5);
vloodx_world_destroy(world);
```

In a real host, register the calling thread with `blood_thread_enter()` (0 = success), check each return value, and end it with `blood_thread_leave()` after releasing owned handles. The [tested consumer](../examples/sdk/native_consumer.c) contains a full supported-floor example, material buffer transfer and retired-handle checks.

Compile the bundled example from the extracted distribution:
```sh
# macOS arm64
cc -Iinclude examples/sdk/native_consumer.c -Llib -lvloodx \
  -Wl,-rpath,'@loader_path/lib' -o example
./example

# Linux x64
cc -Iinclude examples/sdk/native_consumer.c -Llib -lvloodx \
  -Wl,-rpath,'$ORIGIN/lib' -o example
./example
```

| ABI 1 function | Contract |
|---|---|
| `vloodx_sdk_version()` | 1, experimental ABI revision |
| `vloodx_world_create(w,d,h)` | uint64 handle or 0; bounded by native core |
| `vloodx_world_destroy(handle)` | 1 success, 0 invalid/retired/wrong-thread |
| `vloodx_world_put/erase(...)` | 1 success; 0 rejected; single voxel |
| `vloodx_world_step(handle,steps)` | 1 success; 1–5 fixed ticks per call |
| `vloodx_world_material(handle,x,y,z)` | 0 empty, 1–12 materials; 255 invalid |
| `vloodx_world_id(handle,x,y,z)` | stable uint64 ID; 0 empty or invalid |
| `vloodx_world_copy_materials(handle,output,len)` | number of material bytes (x-fastest, then y,z); a short/zero-length buffer returns required size without modification; 0 invalid |

World storage is owned by Vloodx; handles are same-thread and cannot be reused after destroy. Caller-owned buffers are not retained by the library. Rendering is up to the host. The ABI is experimental; renderer, coupled material system, persistence and multithreaded API are still evolving. The header is generated by Blood, not handwritten. Bindings for Python, Rust, JavaScript and other ecosystems may build on this C ABI, but no unverified npm/Cargo/other registry package is claimed.

## 4. Build from source if you need the compiler

Install the pinned [Blood 0.0.26 toolchain](https://github.com/anomalyco/blood/releases/tag/v0.0.26). The source build does not require downloading or running Matter Lab:

```sh
git clone https://github.com/EnzoVezzaro/vloodx.git
cd vloodx
blood --version
mkdir -p build
blood build vloodx.main --release -o build/vloodx
blood build vloodx.mcp_server.main --release -o build/vloodx-mcp
./scripts/build-sdk.sh
./build/vloodx doctor
```

Use `./scripts/validate.sh` for the repository's development/CI suite, not as an installation prerequisite. Use `./scripts/package-release.sh` to build the native developer distribution on macOS ARM64 or Linux x64 (requires the pinned compiler, C compiler and Python 3 for verification). Native Blood modules such as `vloodx.voxel` are available in source; external consumers should prefer the verified ABI and MCP until the package dependency contract is fully stabilized.

## 5. Optional developer preview (Matter Lab)

Run the local dev/test tool when you want to visualize an actual scratch simulation:
```sh
vloodx-agent lab
```
Open http://127.0.0.1:4193/ locally. From a source checkout, first build `blood build vloodx.lab.main --release -o build/vloodx-lab`, then `python3 studio/serve.py --port 4193`.

Alternatively open [hosted Lab UI](https://enzovezzaro.github.io/vloodx/lab/) to browse recorded native world frames without pairing. To make the controls live, select Connect engine, start a new disposable local instance with `vloodx-agent lab --allow-pages`, and manually paste the printed pairing token. The official Pages origin alone may request a loopback connection, and commands remain token-protected. Tokens are not stored in URLs/localStorage or shared with third-party sites. Allow local-network access if prompted by the browser; if unavailable, use the local lab. GitHub Pages serves static UI files only, with no server-side Blood process and no fake JS physics fallback.
