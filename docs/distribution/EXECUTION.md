# Distribution execution — v0.8.0 pre-alpha

The owner is advancing engine code separately. This distribution work is based exclusively on the published release commit `8eda1367db323e0be6e712a37ed5449eaab466a3`, not an unreleased PR. No core source changes. No paid listing or promoted social post.

| Channel | Verified status (2026-12-30) |
| --- | --- |
| GitHub Releases | Public v0.8.0 pre-alpha; Linux x64 and macOS ARM64 archives and release checksum downloaded and verified. |
| GitHub Pages | Public landing, Matter Lab and interim Bloodshot film already published. |
| Product Hunt | Owner confirmed launch scheduled for Dec 31 at 00:01 Pacific / 03:01 Eastern. Approved icon and 3 authentic native-render gallery images saved. Public listing not yet live. |
| MCPB | [Published](https://github.com/EnzoVezzaro/vloodx/releases/download/v0.8.0/vloodx-v0.8.0-native.mcpb) on v0.8.0; fresh anonymous download matched SHA. Linux x64 and Apple Silicon M2 runtime smoke passed; specific desktop-client import not tested. |
| MCP Registry | Candidate server.json validated; asset publicly verified. Exact 0.8.0 manual OIDC publication workflow prepared; registry entry still unlisted pending successful run. |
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
- Exact bundle: 3,685,113 bytes, SHA-256 `c9d4293174a1e87fc84f1fddfa9f49bc3561f92e644850fb040f11552fbcc4c4`. Build is deterministic for these pinned bytes and Python ZIP compression implementation. The registry manifest points to the now-published asset; anonymous download returned the exact expected SHA.
- Support not yet proved: import by a specific desktop client. Apple Silicon M2 native launch and the same seven-response JSON-RPC smoke passed with ID 1 and material 2; no user settings or engine code changed. Release metadata is not a certification of every client.

## Registry publication

The one-time manual workflow `.github/workflows/publish-mcp-v080.yml` posts only this exact already-published v0.8.0 package, from main, using narrowly scoped GitHub OIDC. It verifies the package SHA and the official publisher signature, checks for existing identical metadata, rejects a conflicting version, and verifies the public registry entry after publication. No repository token or registry secret is transferred. No automatic PR or tag publishing.

Registry dispatch 52766492989 authenticated via GitHub OIDC and verified the published bundle, then returned a definite 403 because the submitted lower-case owner name did not match the case-sensitive authenticated namespace `io.github.EnzoVezzaro/*`. Correct only the namespace to its authoritative spelling; exact-version public lookup returned 404. No package change and no published listing claim until verified after the corrected dispatch.
