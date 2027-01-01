# Bulk checkpoint transfer

The public 0.8.4 release already pins Blood 0.0.30. This change uses the existing
native `Bytes.push_bytes` API instead of copying one byte at a time when moving
checkpoint chunks through MCP and importing SDK UTF-8 buffers.

The copy is still bounded. MCP rejects invalid ASCII, wrong offsets and
out-of-order chunks before appending to private buffers. Checksums, canonical
checkpoint bytes, restore validation, ownership, physics and the public API
are unchanged. SDK strings still undergo UTF-8 validation.

## Measured results

Linux x86-64 cloud, Blood 0.0.30, exact main base
`750d081978269eb46c99af8b588a931b583fb01c`, native release builds.

- 100 copies of 256 KiB: median 19.254 ms (scalar) versus 0.769 ms (bulk),
  eight A/B/B/A measurements per variant; 25.05x on the copy itself.
- Native local stdio MCP on a dry voxel fixture, 10,972,926 bytes per
  checkpoint: median append 289.95 ms versus 168.92 ms (1.72x).
- Export median 409.98 ms versus 402.06 ms (1.02x). The observed variance
  does not establish a meaningful export speedup.
- All twelve measured MCP runs produced the same SHA-256
  `191f9e09913dd8a5b040f9ee9178032f0a7c20d352495c5ad80f4ea6989043e2`
  and rejected the malformed and out-of-order append attempts, then
  committed the complete valid checkpoint.

The cloud host was also executing other builds. Timings are noisy; the copy
microbenchmark is not a whole-engine or frame-rate claim. Byte count and
compression format are identical. Raw measurements:
[cloud-checkpoint-bulk-copy-2027-01-01.json](../benchmarks/results/cloud-checkpoint-bulk-copy-2027-01-01.json).

Reproduce the copy benchmark with the pinned compiler:

```sh
blood build vloodx.checkpoint_byte_copy_benchmark.main --release -o build/checkpoint-byte-copy
./build/checkpoint-byte-copy
```

For the MCP comparison, compile the baseline and candidate with the same Blood
toolchain and release settings, then run:

```sh
python3 scripts/benchmark-checkpoint-transfer.py /path/to/base/vloodx-mcp /path/to/candidate/vloodx-mcp --rounds 3
```

The script warms both processes, repeats A/B/B/A, checks hashes and commits the
valid data on each iteration. It measures chunk work through the public MCP
protocol, excluding preparation and commit. Run on an otherwise quiet host
for stronger latency conclusions.
