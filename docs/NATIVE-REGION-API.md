# Region streaming: local MCP and C SDK

The native region operations are available through both public local MCP
`vloodx_chunks` and the additive ABI-1 C SDK. Both adapters invoke the same
native sparse region transaction; no browser or demo supplies cell state.

Read [native region transactions](NATIVE-REGION-TRANSACTIONS.md) for the
authoritative window, persistence ordering, native physical semantics and
scope limits. Public region JSON request schema is **1**. The adapter
aggregate request/response bound is 16 MiB, in addition to the native
maximum 32 page operations and geometric resident window of 256 chunks.
A plan that exceeds public transport limits is explicitly rejected.

## MCP

Local MCP tool: `vloodx_chunks`.

- `prepare_region`: pass `bounds` containing all six inclusive logical
  chunk coordinates `x0,y0,z0,x1,y1,z1`. Optional
  `schema_version:1`. Returns the native plan with `bounds`,
  `world_version`, `tick`, `token`, sorted `incoming` coordinates
  and `outgoing` caller-owned coordinate/packet records. Read-only.
- `switch_region`: supply the same `bounds`, `world_version`,
  `tick`, `token`, and ordered `packets` from the plan. If
  `incoming` is empty, `packets:[]` suffices. Returns the exact
  outgoing records, current bounds, epoch, tick and matter inventory.
  A rejected request does not mutate the world.
- `current_region`: returns `{"bounds": null}` before a window is opened,
  or the currently enforced region bounds.
- `availability`: world-cell coordinates `x,y,z`; returns
  `inside_world`, `available`, and `paged` separately.

Example read-only preparation:

```json
{"op":"prepare_region","schema_version":1,"bounds":{"x0":0,"y0":0,"z0":0,"x1":2,"y1":0,"z1":0}}
```

For the commit, retain outgoing packets durably and supply the acquired
incoming packets in the exact sorted order. No arbitrary filesystem paths
are accepted by these operations. The MCP transport itself may impose
additional message-size limits; rejection is not permission to truncate
a page.

## Native C SDK

Use the generated `vloodx-sdk.h`. Bit 13 of `vloodx_sdk_capabilities()`
identifies sparse atomic region transactions. Region exports:

- `vloodx_sparse_region_schema_version()` returns 1.
- `vloodx_sparse_region_max_bytes()` returns 16,777,216.
- `vloodx_sparse_region_plan(handle,x0,y0,z0,x1,y1,z1,output,len)` returns
  the exact plan JSON byte length, including a size-only query with
  `NULL,0`. A short buffer is untouched; zero is unsupported/invalid.
- `vloodx_sparse_region_current(handle,output,len)` follows the same
  read-only byte-query convention and returns current geometry.
- `vloodx_sparse_availability(handle,x,y,z)` returns flags: bit 0 inside
  logical world, bit 1 available, bit 2 paged. Zero means outside or invalid
  handle.
- `vloodx_sparse_region_switch(handle,input,input_len,output,output_len)`
  accepts UTF-8 JSON of schema version 1:

```json
{
  "schema_version":1,
  "bounds":{"x0":0,"y0":0,"z0":0,"x1":2,"y1":0,"z1":0},
  "world_version":10,
  "tick":0,
  "token":"<exact token from native region plan>",
  "packets":["<first original packet>","<second original packet>"]
}
```

The request must use actual preview metadata, not the example epoch/token.
No NUL terminator is appended or required.

A short commit output returns a **conservative required capacity**
before changing the world (the native preview JSON length plus a bounded
metadata reserve). It is a sizing preflight, not full packet validation.
Call again with at least that capacity; a successful complete call
returns the actual byte length of the committed result, at most the
reserved capacity. Zero means rejected with no mutation. Capacity and
token are revalidated against the current world every time. Do not
interpret success until the full buffer call returns a nonzero actual
result. Caller owns all buffers and durable page storage.

## Verified independent external parity

Blood 0.0.26 release builds of the public shared library and local native
MCP executable were driven independently from CPython's C ABI bindings
and actual stdio JSON-RPC. The identical sparse world produces exact plan
and outgoing packet equality, unchanged checkpoint on partial/corrupt
batch rejection, short-buffer non-mutation, equal committed region results,
equal heat/moisture ledgers, matching closed/paged/available flags, and
byte-identical fresh checkpoint restoration. The matched checkpoint SHA-256:

`d4f5a13d42f917ef2805258676b4b55e5545fba267f2c26a616d3e05fbf44605`

Reproduce after building SDK and MCP:

```sh
python3 scripts/verify-region-runtime.py
```

This parity test is part of `scripts/validate.sh`. The test operates only
on ordinary sparse granular/thermal matter; it does not claim full coupled
landscape paging or native rendering performance.
