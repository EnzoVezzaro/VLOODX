# Native Blood peer reconciliation experiment

Two independent native executables each hold 1,048,576 sorted exclusive cell claims in a compact in-memory array. Their histories overlap on 256 of 1,024 claims per selected region. A loopback TCP server and client exchange payloads directly using Blood's `std.sys.Net`; neither uses a central storage service. Both independently resolve the same claims by stable rank and compare SHA-256 results across runs. The rank is a fixture-only conflict rule, not a recommendation for production ownership or anti-cheat.

## Run

From this directory with Blood 0.0.30 (#b47e811c) and Clang 16+:

```sh
blood build --release -o p2p-bench
python3 repeat.py > summary.json
```

The Python harness launches the native programs, checks exit/digest parity and records raw samples and peak Linux RSS; it does not implement the synchronization or network. Run in an isolated local test environment; the server listens only on loopback port 43187. The original fixture uses 8-byte records, not production events. The native code asserts exact results before reporting.

## Measured on Linux x86_64, AMD EPYC 9V74

Three independent repetitions, 12 scan/index samples and 24 serialization-and-merge samples per repetition; three TCP sessions, 30 measured client rounds per size (90 total after excluding each warmup).

| Contact regions | Payload sent per peer | Full-history scan | Indexed selection | Encode/decode/merge (one peer) | TCP RTT median / p95 |
|---:|---:|---:|---:|---:|---:|
| 1 | 8 KiB | 1.480 ms | 2.819 µs | 7.802 µs | 0.088 / 0.867 ms |
| 4 | 32 KiB | 1.321 ms | 6.880 µs | 25.919 µs | 0.230 / 1.232 ms |
| 16 | 128 KiB | 1.355 ms | 31.123 µs | 97.548 µs | 0.492 / 1.652 ms |

Full-history exchange would send 8 MiB of raw payload per peer. 1 region avoids 1,024× that payload and indexed selection is 525× faster than scanning both histories on this workload. The TCP receiver verifies range, peer ID, order and count, resolves claims and returns its payload; the client measures send/read/validate/reconcile on an already established connection. Both independent processes agree on the exact digest (and on 1,792, 7,168 and 28,672 distinct claims); replaying a duplicate produces identical claims in the CPU fixture. Maximum peer RSS was 12,032 KiB. The raw data includes scheduling outliers. These are not global engine speedups, a WAN or M2 benchmark, signed event validation, live voxel physics or proof of mass conservation. Payload counts exclude transport framing; fixture sends a region on each repeated exchange and does not yet implement cursor-based missing-event transfer.

Next: atomically persisted region checkpoints plus causal logs; authenticated peer identity, signed bounded envelopes, version/hash negotiation, retries/delta-only repeat encounters; multi-cell transactions and resource conservation across peers; LAN/WAN latency and loss, then integration with the real Vloodx engine. A deterministic duplicate-source rule alone cannot settle ownership or inventory dependencies.
