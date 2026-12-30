# Distribution execution — v0.8.0 pre-alpha

The owner is advancing engine code separately. This distribution work is based exclusively on the published release commit `8eda1367db323e0be6e712a37ed5449eaab466a3`, not an unreleased PR. No core source changes. No paid listing or promoted social post.

| Channel | Verified status (2026-12-30) |
| --- | --- |
| GitHub Releases | Public v0.8.0 pre-alpha; Linux x64 and macOS ARM64 archives and release checksum downloaded and verified. |
| GitHub Pages | Public landing, Matter Lab and interim Bloodshot film already published. |
| Product Hunt | Private draft created, approved icon and 3 authentic native-render gallery images saved. No date booked or public launch yet. Owner chooses date and confirms final scheduling. |
| MCPB | Locally built from both actual public archives, verified SHA and manifest, Linux x64 native stdio smoke passed; Apple Silicon Mach-O verified, host client install not tested. Pending release asset upload. |
| MCP Registry | Candidate server.json validates against the official schema. Do not publish until the exact MCPB is publicly downloadable, checksum verified, and publisher authorization confirmed. |
| Other official channels | See CHANNELS.md. No claim of submission without receipt or listing without live link. |

## Gallery

The three 1270×760 images are presentation layouts of existing tagged native CPU scene-library previews, not synthetic screenshots or new performance measurements. Scene numbers and occupied cells are taken from `docs/lab/previews/manifest.json` in v0.8.0. Approved 240×240 icon comes from `docs/brand/favicon.png`. No engine rendering changes and no terminal mockup.

## Native MCP Bundle

The purpose is one portable local MCP install artifact, not a duplicate engine. The native stdio executables are byte-for-byte copies of the public release archive members. The small launcher checks OS/architecture and delegates with `exec`, with no physics, network service or additional runtime. Windows, macOS Intel and Linux ARM64 are not supported by this package. No signed-bundle or clean desktop-host claim.

See the official [MCPB manifest](https://github.com/modelcontextprotocol/mcpb/blob/main/MANIFEST.md) and [registry specification](https://github.com/modelcontextprotocol/registry/blob/main/docs/reference/server-json/generic-server-json.md). The exact release archive and binary hashes are embedded in the bundle PROVENANCE.json. Reproduce:

```bash
# directory containing both already-verified v0.8.0 public release archives
python3 docs/distribution/packages/build-mcpb.py /path/to/archives /tmp/mcpb docs/distribution/assets/thumbnail.png
python3 docs/distribution/packages/smoke-mcpb.py /tmp/mcpb/vloodx-v0.8.0-native.mcpb
```

- Linux smoke: unpack in a directory with spaces; preserve executable bits; verify both native binary digests; JSON-RPC initialize reported vloodx 0.8.0, tools/list returned 16 native tools; capabilities query, ordinary 8×8×8 world creation, put, step and inspect returned stable ID 1 and material 2 at the ground. No network or weapon-specific operations.
- Schema check: official MCPB 0.3 manifest and registry server schema 2025-12-11 validated with JSON Schema.
- Exact bundle: 3,685,113 bytes, SHA-256 `c9d4293174a1e87fc84f1fddfa9f49bc3561f92e644850fb040f11552fbcc4c4`. Build is deterministic for these pinned bytes and Python ZIP compression implementation. The registry manifest deliberately points to the intended release asset, pending actual publication verification.
- Support not yet proved: import by a specific desktop client or local Mac runtime; the underlying public native Mac release was already built through official CI. Release metadata is not a certification of every client.
