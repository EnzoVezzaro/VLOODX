# Native checkpoint byte compression (experimental, opt-in)

The authoritative world, model clock, identity and checkpoint formats are
unchanged. The host may compress the existing canonical native checkpoint
bytes for storage or transport and decompress them before the normal
native load operation. This is not a new checkpoint schema, active region
paging, automatic persistence or a substitute for native validation.

The pinned Blood 0.0.26 [pure-Blood LZ4 package](https://github.com/anomalyco/blood/tree/v0.0.26/pkg/lz4)
provides independent 4 MiB LZ4 frame blocks, content size and XXH32 checksums.
The narrow codec accepts only one such default frame: no concatenated,
legacy/skippable, dictionary or alternate-flag frames and no trailing bytes.
Raw input is 1 byte through 16 MiB. The encoded hard maximum is raw length
plus 23 bytes and four bytes per 4 MiB block (16 MiB + 39 bytes at the limit).
Decode validates structure, declared length, header checksum and complete
native content checksum into private bounded memory, then copies to caller
output. Corruption detection is not authentication; native checkpoint load
still validates its authoritative envelope and physical state. Valid arbitrary
raw bytes can round-trip; the codec does not certify that bytes are a world.
Hosts retain exclusive storage ownership and must bound disk/network input
before reading it, then validate/read back a packet before retiring a world.

## Standalone experimental C ABI codec version 1

No existing global/per-world mask, native checkpoint, SDK symbol or local
MCP schema is changed. Discover this additive codec via the actual
`vloodx_checkpoint_codec_version()` export; absence means unsupported.
Register the calling thread with the normal Blood host contract. All buffers
are caller-owned, valid non-null for nonzero length, and disjoint. Nothing is
retained by the engine.

| Function | Returns |
|---|---|
| `vloodx_checkpoint_codec_version()` | `1` |
| `vloodx_checkpoint_compress_bound(raw_len)` | Safe output bound, or `0` if empty or >16 MiB |
| `vloodx_checkpoint_compress(input,input_len,output,output_len)` | Actual packed bytes if output capacity ≥ bound; shorter output returns the **bound**, without compression or writes; invalid returns `0` |
| `vloodx_checkpoint_decompress_size(input,input_len)` | Bounded declared raw length after structural/header checks, or `0`; it does not decode or establish complete content validity |
| `vloodx_checkpoint_decompress(input,input_len,output,output_len)` | Verified actual raw bytes; valid short buffer returns exact required raw length with no writes; corrupt/unsupported input returns `0` without caller writes |

Unused output tails are untouched. Compression returns actual packet length,
not the reserved capacity; only the actual packet bytes may be stored. Save
an eligible native World once into a reused 16 MiB-capacity buffer via
`vloodx_world_save_checkpoint` (or sparse save) to avoid the established
size-query + second serialization path; retain only returned actual bytes.
This can trade bounded reusable memory for lower latency. Decompress before
calling the corresponding existing native `load_checkpoint` or managed
session restore, never use the compressed packet as the canonical JSON.
The existing raw and Python zlib Tidefall routes are not replaced by default.
No binary MCP wire change is made; product MCP/CLI native JSON functions
continue unchanged. Arbitrary active coupled paging remains unsupported.

## Tests and matched measurements

Run the pinned native check and ordinary codec selectors:

```sh
blood check
blood test -k 'checkpoint codec native' --release
./scripts/build-sdk.sh
python3 scripts/verify-checkpoint-codec.py --fixture common --mode validate
python3 scripts/verify-checkpoint-codec.py --fixture sparse --mode validate
python3 scripts/verify-checkpoint-codec.py --fixture district --mode validate
python3 scripts/verify-checkpoint-codec.py --fixture large --mode validate
```

The external test uses actual SDK checkpoints and stable native continuation,
short/sentinel/corrupt/truncated/concatenated/oversized rejection. It compares
same native source and decoded bytes plus exact independent physical state.

For matched stage timings, `--mode paired --samples 4 --output <new.json>`
uses raw and sequential fresh-process zlib/LZ4/LZ4/zlib on the same candidate
SDK, excluding identical first warm sample. Measure save once, encode, decode,
load API+host conversion and existing double-save separately, record ratio,
raw SHA and process high-water RSS. `district` authors the same Tidefall
ordinary district blueprint via the real SDK; `large` uses native dry fixture
18; `sparse` preserves true native sparse checkpoint and IDs. Raw output is a
storage baseline, not compression. The zlib baseline is the existing host
codec; native LZ4 and Python zlib timing includes their different host bridge
costs. Compare exact raw and continued physical state before performance.
These measurements do not prove display FPS, cross-platform performance,
scientific fidelity, or a generalized world engine speedup. The following are actual scoped native host measurements, not a global speed or FPS claim.


## Actual Cloud qualification

Exact engine base `a1f3b0a233c8ba1df4a3b6b88fe36c6b309d598d`,
Blood 0.0.26 #9278c48e, Linux x86-64 Cloud, native release SDK,
`BLOOD_THREADS=8`; pinned LZ4 package from Blood tag commit
`5e39bf1df33b6f948a10ad29dc8060682bf0233d`, package lock hash
`blake3:6d27a048483cf7a8c676885c24400c9ccb2d09cab6000352267f04c3ec666c4f`.
No native solver or checkpoint format change. Native `check`, `lint`, both
focused ordinary/sparse codec tests, generated SDK and four existing C
consumers passed. All four external codec fixtures passed exact native load
and continued checkpoint, invalid/short buffers and corrupt/truncated/
concatenated/header-size/checksum rejection with unchanged output. Native
first ordinary test setup used incorrect mm units, was corrected before the
final pass; no codec correctness shortcut. No package or other-architecture
qualification claimed in this lane.

One raw leg plus sequential fresh-process zlib/LZ4/LZ4/zlib, four measured
samples per leg after identical discarded warm iteration; all raw SHA and
restore checkpoints exact. Reported ranges are run medians, not robust tail
estimates (p95/p99 are maxima at this sample count). Stage times include
actual C FFI/host copy for each route; zlib is Python's existing level 1
host codec. File I/O and world authoring are not timed.

| Actual fixture | Raw bytes | zlib1 bytes | Blood LZ4 bytes | zlib encode/decode p50 range (ms) | LZ4 encode/decode p50 range (ms) |
|---|---:|---:|---:|---:|---:|
| ordinary common 16³ | 642,030 | 7,907 | 5,452 | 0.557–0.587 / 0.414–0.420 | 0.200–0.218 / 0.260–0.376 |
| sparse world | 7,391 | 1,024 | 1,529 | 0.030–0.033 / 0.014 | 0.008–0.010 / 0.004–0.005 |
| actual Tidefall district | 4,923,593 | 93,077 | 97,736 | 5.197–5.328 / 3.532–4.340 | 2.087–2.221 / 2.612–2.765 |
| large dry scene (215,768 bodies) | 10,972,926 | 1,117,370 | 1,797,341 | 29.475–30.193 / 16.599–17.824 | 9.735–9.855 / 6.990–7.069 |

LZ4 lowered encode and decode medians in these four workloads but yields
larger packets than zlib in sparse/district/large; the 10.97 MB fixture's
LZ4 packet is about 1.61× its zlib size. Codec-phase process high-water RSS
on the large fixture was ~192,192–192,352 KiB with LZ4 versus
~172,284–172,484 KiB with zlib; district ~77,048–77,236 versus ~67,880 KiB.
These are whole-process high-water observations including native world and
restore, not codec-local allocation counts. The bounded private decode is
intentional to guarantee no caller writes on rejected input. A single reused
16 MiB raw buffer native save on the district took ~26–27 ms versus
~52–54 ms for the existing size-query + second serialization path; large
~47–54 vs ~81–98 ms. This saves a real serialization in eligible callers,
not native restore tail latency or a replacement for measured disk paging.
The raw codec remains opt-in; no default Tidefall or MCP transport changed.

Raw paired and validation receipts: [common](../benchmarks/results/checkpoint-codec-cloud-2026-12-30/common-paired.json),
[sparse](../benchmarks/results/checkpoint-codec-cloud-2026-12-30/sparse-paired.json),
[district](../benchmarks/results/checkpoint-codec-cloud-2026-12-30/district-paired.json),
[large](../benchmarks/results/checkpoint-codec-cloud-2026-12-30/large-paired.json).
Each corresponding `*-validate.json` retains exact original and continued
SHA. This is a native checkpoint transport improvement with file-size/RSS
tradeoffs. It is not a disk eviction benchmark, general performance, FPS, or
all-world physics claim. Real Tidefall cold-eviction pacing remains a
separate gate and the legacy codec stays the default until qualified.
