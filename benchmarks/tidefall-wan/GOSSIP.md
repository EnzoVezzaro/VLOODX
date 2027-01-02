# Independent native direct-peer actor fixture

This is the first generalized authenticated actor experiment, not the game
release. Three, eight and sixteen independent native Blood processes each
own their private synthetic Ed25519 identity and durable local database.
The Python harness launches processes and compares outputs; it never
handles world edits, chat or discovery. Each native process listens only
on localhost and dials one known bootstrap neighbor, accepts its
predecessor, and proves possession of its actor key in reciprocal
fresh-nonce signed handshakes. No central relay, world authority, database
or chat service exists. A signed membership record (actor key, fixture
endpoint, world/chart/region) and direct per-link sender/recipient/session/
round envelope bind every forwarded record. The ring relays one newly
learned signed member, two signed native operations and a signed chat
line per round; each node has two direct links rather than an all-to-all
network.

This fixture uses a synthetic, stylized neutral square chart anchored
near Times Square only for geographic placement context. It is **not**
measured Times Square elevation, architecture or a reconstruction. No
real building or street data is used. The existing native dry complete-cell
collection and inventory transaction is reused, with stable actor
public keys replacing the fixed 0/1 identity. For native replay, the
sorted keys provide temporary dense actor indices used by the unchanged
physical transfer function; held ownership is converted back to the actual
public key. Canonical event order is sequence then actor key, independent
of arrival. Unknown member, fork, missing prefix and replay tests pass.
No existing engine API is changed: `actor_ledger.blood` is copied into the
benchmark's engine namespace only by its staging script.

Each actor proposes one claim at the same fictional rock and one at a
different cell, creating an actual deterministic conflict. Exactly one
shared claim wins; every independent claim succeeds. Signed chat is a
synthetic one-line message per actor, not integrated game chat or voice.
All peers build their native state locally. The unpublished trial is
handed through a capacity-one background job channel, where the worker
serializes, certifies, compresses, writes with stable file sync, atomically
renames and syncs the directory before re-reading exact state and sending
a generation-scoped acknowledgment. The fixture client polls while
pending; no game render/tick integration or frame rate is claimed.

```sh
stage="$(mktemp -d)"
bash stage.sh "$stage"
(cd "$stage" && blood build tidefall_wan.main --release -o /tmp/tidefall-wan)
python3 test_gossip.py /tmp/tidefall-wan 3,8,16
```

Each process uses two scheduler threads (BLOOD_THREADS=2). Results in
`evidence/gossip.jsonl`:

| Independent clients | Direct links each | Signed events / accepted | Chat lines | Median gossip | Median unpublished native trial | Median worker wait | Bytes sent each (median) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 2 | 6 / 4 | 3 | 10.18 ms | 3.84 ms | 290 ms | 4,655 |
| 8 | 2 | 16 / 9 | 8 | 43.08 ms | 1.97 ms | 283 ms | 16,296 |
| 16 | 2 | 32 / 17 | 16 | 218.41 ms | 21.10 ms | 919 ms | 34,938 |

Every client conserved 30,720 occupied cells + held tokens, had the same
canonical world digest and signed chat digest, and wrote byte-identical
independent local databases. Restarting all three peers with the same
private fixture identities generated the same signed records and exact
same local database files without duplicated matter.

This is a direct loopback ring with deterministically supplied bootstrap
ports. It is not a distributed Internet rendezvous implementation; no
physical separate devices, NAT, public endpoint, encrypted/authenticated
transport, anti-Sybil guarantee, dynamic topology, full player action
simulation or production durability across power loss is established.
Ring dissemination is O(N) rounds and is intentionally not the final 500
player topology. Next test should use bounded small fanout, per-actor
cursor summaries, duplicate suppression and interest-based direct
neighbor discovery with explicit bootstrap contacts. Use separate
reliable edit/chat stream and expendable pose transport when official
QUIC integration is qualified. Disconnected construction lease and
permanent overlap/tombstone semantics are a **separate** overlay
experiment, not silently inferred from the persistent physical claim
baseline.
