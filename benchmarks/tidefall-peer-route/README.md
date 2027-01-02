# Experimental regional peer routing

Three independent native Blood processes demonstrate direct discovery across a peer's address directory. The unrelated bootstrap peer has no terrain, inventory, chat or world state. Two clients request signed same-region candidates and establish reciprocal authenticated direct contact after the bootstrap listener closes. The fixture uses loopback only; no claim is made about Internet reachability, NAT traversal or 500 simultaneous game clients.

The local run completed in 0.283 s. Both endpoint clients exchanged 1,524 bytes directly. The bootstrap exchanged 3,513 bytes of address lookup traffic and no world data. See receipt.jsonl for the native results.

Registration v2 binds the original advertisement and lookup to a fresh signed nonce. After all records age out, the shard can accept new identities without renewing an old signed packet; a shard full of live records refuses new admissions. The native test covers 700 historical identities, replay, live-full refusal and fair bounded replies. The separate native three-process v2 receipt records 3,825 bytes of address traffic, unchanged direct transfer of 1,524 bytes per endpoint and zero world data at the unrelated bootstrap. See receipt-v2.jsonl. Cross-network reachability and production desktop integration still remain open.

## Concurrent native gameplay qualification

The following measured results are from the GitHub-hosted Ubuntu fixture for commit
`091c685f692a5b9b63e873b6268945de3b3614a3` (four logical CPUs,
[run 53323352891](https://github.com/EnzoVezzaro/vloodx/actions/runs/53323352891)).
Each independent process has a distinct signed identity and local durable game
store, executes ordinary movement, mining, collection and construction from
finite stock, and exchanges signed native game records with direct neighbors.
The benchmark driver provides only process start/readiness barriers, not world
state. Each group has up to 16 players in a contiguous 16 m region; adjacent
group leaders exchange and independently replay the signed neighboring
construction records.

| Concurrent clients | Regions | Sampled aggregate RSS | Wall time | Exchange p95 | Exchange p99 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 32 | 2 | 724 MiB | 2.39 s | 14.4 ms | 67.2 ms |
| 64 | 4 | 1,420 MiB | 4.46 s | 30.4 ms | 96.5 ms |
| 128 | 8 | 3,013 MiB | 8.84 s | 64.3 ms | 183.9 ms |
| 256 | 16 | 5,982 MiB | 16.33 s | 121.0 ms | 335.1 ms |

All four stages passed; the 256 stage recorded 30 directed adjacent-region
link observations (15 undirected edges), 480 neighbor-event observations, no disconnects and equality of
physical/overlay digests per region. The 500-stage preflight refused to start:
16,433,369 KiB conservatively estimated versus 14,773,692 KiB available. The
job deliberately fails on an incomplete scale sequence; success of earlier
stages does not imply 500 clients.

Aggregate RSS counts shared mappings more than once. The subsequent
benchmark records PSS, private memory and cgroup delta as independent
measurements. It retains a resource margin and reserve; an unavailable
measurement falls back to RSS. These figures describe colocated native
processes, not hundreds of separate computers, visual rendering for every
client, a full city, public Internet traversal, or real-time frame rates.

## Region traversal

In the same exact run, three independent native games exercised a player's
normal 225 movement ticks crossing from one chart region into its adjacent
region (local x 411.25 m to 416.60 m). The original player's identity was
unchanged; a signed departure removed the old avatar while the earlier
construction remained visible under the player's active lease. The new region
showed the arriving player and construction; both local databases restored.
This narrowly verifies ordinary movement with zero unspent material.
Cross-region transport of unspent material and automatic public Internet
discovery are additional requirements, not established by this fixture.

## Public Internet qualification is separate

A new client cannot discover any other client without at least one reachable
initial peer or a discovery mechanism. This design permits interchangeable
peer-owned address-only bootstrap directories. They do not host the world,
game state, inventory, chat or an authoritative player database. A player
continues to own their database. Candidate peers are selected by shared chart
region; the gameplay connection itself must be directly authenticated.

The loopback tests deliberately do not expose a public listener. Before an
Internet default can be enabled, the implementation needs a reviewed
encrypted transport, bounded candidate addresses, reciprocal proof of
endpoint ownership, connection limits and NAT traversal tests on genuinely
different networks. Discovery must never allow an untrusted advertisement
to cause public-mode dials to arbitrary private, loopback, link-local or
reserved addresses. If neither peer is reachable and direct traversal fails,
the UI must report unavailability rather than pretend the games are shared.
A relay would be a separate architectural decision, not an invisible fallback.

Upstream Blood 0.0.30 has two materially different transport options:
[native Blood TLS](https://github.com/anomalyco/blood/blob/v0.0.30/pkg/tls/README.md)
explicitly declares itself unaudited pre-alpha and unsuitable for production,
while [Blood QUIC](https://github.com/anomalyco/blood/blob/v0.0.30/pkg/quic/README.md)
uses ngtcp2/OpenSSL through a C shim. Neither should be described as a
qualified all-Blood public gameplay transport merely because a loopback test
passes. Retain engine/game/ledger code in Blood, review the secure transport
boundary explicitly, and use no bespoke cryptography.

### 500-client measured milestone

The subsequent exact native run
[c0c8d4e, job 165141094541](https://github.com/EnzoVezzaro/vloodx/actions/runs/53324644956/job/165141094541)
completed **all seven required stages**, including 384, 448, and 500.
The final stage held 500 independent processes alive across 32 contiguous
region charts. Each received the same certified construction and physical
history as the other members of its region, with independent persistent
identity and DB. No disconnections; 31 adjacent-region edges (62 directed
link observations), 969 neighbor-event observations, 4,246,990 neighboring
bytes. Final wall time 32.90 s; sampled aggregate RSS 12,782,264 KiB,
PSS 10,591,617 KiB (10.10 GiB), private 10,587,576 KiB.
P50 0.231 ms, p95 245.425 ms, p99 606.679 ms of the native local exchange
rounds on a four-logical-CPU runner; this is not gameplay latency measured
across the Internet. Three selected clients rendered real frames; all 500
executed native game simulation. The resource guard retained its 25% measured
margin and 10%/512 MiB reserve; no forced override.

A separate same-build actual two-client qualification exercised the
desktop automatic region worker, native gameplay and renderer under loopback
with independent identities and local durable saves. Both clients discovered
the shared chart automatically, had three direct contacts, two accepted
construction events/claims, matching physical and overlay digests, and
29,403 changed remote-avatar pixels. Bootstrap traffic was 3,880 address-only
bytes (no world data); neither the AppKit UI nor public Internet/NAT has been
qualified by this headless test. These are meaningful component milestones,
not evidence of a complete city or production Internet multiplayer release.
