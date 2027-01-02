# Bounded native TCP load benchmark

Every test uses two separate native Blood processes, one single-threaded
round-robin server and one client process with N actual simultaneously open
TCP sockets. Both bind/connect **only to loopback**. The server accepts every
socket before a 1.5s idle hold and an active batch phase, and the client
keeps them open for all rounds. The raw case exchanges 224-byte fixed frames.
The signed case executes the same production-preview presence frame,
Ed25519 verification, bounded per-key rate admission and peer selection
helpers; 16 clients per independent virtual region. One signed nonce per
connection per refresh, 224-byte request, 257-byte reply, plus 32-byte
challenge. A 110 ms interval prevents bypassing the 100 ms refresh limit.
The signed benchmark is presence, not world update throughput. The
separate `test_encounter.py` uses the actual signed native Earth inventory
delta and durable checkpoint.

Run:

```sh
stage="$(mktemp -d)"
bash stage_load.sh "$stage"
python3 load.py "$stage/tidefall-wan-load" --counts 16,64,256,512,1024 --mode both
python3 load.py "$stage/tidefall-wan-load" --counts 64 --mode signed --delay-ms 40
```

The harness caps at 1024; no OS ceiling was reached. On this shared Cloud
host, Debian 13/Linux 6.18.64 x86_64, AMD EPYC 9V74, 9 visible CPUs,
10,206,448 KiB MemTotal, FD soft/hard 16,384, Blood 0.0.30 #b47e811c,
Zig clang wrapper 0.15.2/GCC 14.2, results were:

| Connections | Raw exchanges/s | Raw p95 RTT | Signed exchanges/s | Signed p95 RTT | Signed p99 RTT |
|---:|---:|---:|---:|---:|---:|
| 16 | 6,200 | 8.50ms | 159 | 4.23ms | 4.32ms |
| 64 | 30,074 | 2.61ms | 541 | 15.81ms | 17.90ms |
| 256 | 96,090 | 2.61ms | 2,027 | 29.30ms | 31.55ms |
| 512 | 113,638 | 3.13ms | 3,809 | 26.58ms | 30.06ms |
| 1024 | 127,946 | 6.98ms | 5,670 | 53.89ms | 62.10ms |

All 10 runs had zero response failures. 1024 signed held 1,028 sampled
FDs, 1.408 MB sampled active VmRSS, 9.6 MB wait4 peak RSS, 0.685 CPU
seconds/1.445 active seconds; idle sampled CPU 0. Raw requests run with
40 rounds, signed with eight rounds and pacing, so rates are not equal
saturation measurements. RTT timestamps start just before each request
write and include batched queueing and client receive order, not exclusively
server execution or WAN latency. The Python harness only launches and
observes, recording process CPU/RSS/FD samples through /proc and wait4.
Wait4 max RSS and sampled VmRSS use separate definitions; neither includes
kernel socket buffers. No actual Internet topology, NAT, production users,
host networking changes, or authentication guarantee is established.

## Repeated timing profile and controlled delay

A second signed run instruments each server-side operation separately.
At 1024, verify p50/p95 were 49.19 / 147.42 microseconds, region
admission+bounded peer response 0.951 / 1.533 microseconds, socket send
5.03 / 10.94 microseconds. The client batch p95 varied from 53.89 ms
in the initial run to 178.94 ms under shared-host contention. At 256,
verify p50/p95 were 49.97 / 92.53 microseconds, region lookup 0.981 /
1.923 microseconds, while client p95 varied from 29.30 ms to 179.64 ms.
The region work is not currently the bottleneck. Do not remove durable
event signatures or optimize a sub-microsecond region lookup based on a
noisy batch tail. A later protocol built on independently authenticated
transport can authenticate the peer once and use session/cursor-bound
pose messages; durable edits still need independent signatures.

The final client membership validation repeats 256 and 1024 and checks
expected counts, distinct peer keys, same virtual bucket only and no self
key. All 10,240 signed replies passed. A 64-client explicit 40 ms server
application-delay trial had zero failures, RTT p50 42.84 ms/p95 49.27 ms.
This is an application stall, not packet loss or simulated Internet RTT.

## Actual native region delta timing

Separate-process relay proof on the real Manhattan chart: 36,677
conserved cells/tokens, 2 conflicting signed claims, exactly one accepted,
one held. Two signed messages including framing were 1,058/1,059 bytes;
connect 0.096–0.112 ms, automatic admission 3.96–16.45 ms, signed delta
receive with signature and physical-presence checks 5.81–8.00 ms. Full
canonical conflict reconciliation took 375–680 ms; compressed checkpoint,
signatures and replay readback took 340–352 ms. This expensive rebuild is
not suitable for the render/tick thread. The current fixture is deliberately
two-actor and dry complete-cell, not generalized global gameplay. Native
incremental merge and background durability are the next separate benchmark.

Both durable Blood-signed event bodies were independently verified by
OpenSSL 3.5.10 Ed25519, using public keys only; one-bit altered signatures
were rejected. All result files are in `evidence/`, including precise
timings. These interoperability checks do not audit the Blood crypto APIs.

Official pinned Blood QUIC package v0.0.30 source c28f09053cb2fdabfd3bd6ee6aa8222ad3614309
was independently tested with ngtcp2 1.25.0 official source,
OpenSSL 3.5.10, temporary local prefix: four native focused tests passed
(live loopback streams/datagrams, TLS wrong-host/untrusted cert/ALPN
rejection, dropped-packet recovery and idle timeout, stream reset/key
update). This is upstream package conformance evidence, not Tidefall
QUIC integration nor a production security audit.
