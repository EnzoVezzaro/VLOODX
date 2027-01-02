# Internet rendezvous protocol scaffold (loopback)

Tidefall players should enter the same natural Earth by default even from
different networks. Each device owns its local save and simulation. A future
Internet rendezvous service is transient presence, not a world database: it
helps nearby virtual peers find a relay path without uploading their saves.

This isolated Blood 0.0.30 executable verifies the first part of that design.
The client generates an ephemeral Ed25519 key and signs a fixed 160-byte
request including the protocol domain, server's random one-use challenge,
32-byte world and chart-recipe hashes, and coarse **virtual** region coordinates.
The server stores at most 32 in-memory signed presence records for three
seconds, accepts each key no more than once per 100 ms, returns at most eight
compatible peer keys, and never accepts physical edits, real GPS, saves,
account details, exact poses or an inbound peer endpoint. Requests are 224
bytes and responses 257 bytes. The fixture accepts at most six independent
TCP connections, has an overall accept deadline and a 500 ms receive deadline.
A malformed or stalled request closes without a response.

Run from this directory using the staged build commands below.

**Scope:** native local protocol proof, not a public multiplayer release. The
server and clients bind/connect only to loopback. The Blood 0.0.30 upstream
migration guide explicitly calls its crypto and TLS unaudited; this harness
must never be port-forwarded or deployed publicly. No custom encryption is
introduced. Public deployment requires separately qualified, standard
server-authenticated TLS, DNS/endpoint ownership, transport-level global and
per-network admission limits (ephemeral keys can rotate, so per-key limits
alone do not defend against abuse), robust asynchronous connection handling,
opaque relay capability authorization, and two genuinely different Internet
networks with NAT/CGNAT tests. The server response is not independently
authenticated in this loopback fixture and relies on authenticated transport
in a future implementation. A server observing virtual region changes also
needs explicit privacy and retention rules.

Presence is not shared gameplay. The existing fixed-actor dry two-peer pilot
is not a generalized multiplayer ledger. Before strangers share physical
space, a future implementation must validate authenticated per-actor regional
history, ordering and durable cursors across restarts, reconcile contradictory
disconnected claims without duplicating matter or inventory, and establish
live movement/edits through a relay-friendly session. Discovery must never
grant mutation authority by itself. LAN or local TCP evidence is not proof of
Internet multiplayer.

## Player experience and next acceptance gate

Normal multiplayer must automatically discover and admit a nearby compatible
session from the current in-game coordinates. There is one default world,
not a private world per player or a manually entered server address. A
configured, authenticated Internet rendezvous endpoint must be the default
when online; a user must never need to click Connect, exchange pair files,
or be on the same LAN. The old fixed-pair UI can remain only as an explicitly
labeled QA/debug fixture. Disconnected devices can continue locally; the
reconciliation rules must prevent duplicated or lost matter on reconnection.

The next executable gate is actual two-home Internet discovery, automatic
same-region session admission, movement and visible physical edits on both
clients, and exact durable conserved state across movement, disconnect,
restart, and a third peer joining. Incompatible world/chart data, another
virtual region, replay, and unknown peers must not silently join or edit;
test crossing in and out of a region with no manual pairing. No remote
endpoint has been provisioned or configured by this scaffold.

## Second executable gate: relay encounter with native material ledger

The same signed presence protocol now also has an isolated `relay` mode.
Both clients start as outbound TCP connections to localhost, present their
ephemeral identities and virtual coordinates, and receive automatic paired
admission only for a compatible world, chart and coarse region. No manual
pair key, address exchange or client listener is needed. This two-socket
fixture assigns legacy actor 0/1 by lexicographic public key order. A fresh
encounter nonce and both sender/recipient identities are signed into each
bounded delta frame (maximum 16 KiB, 16 events). Durable event signatures use
the **existing native** `earth_event_sign` and `earth_event_verify`; the
receiver also invokes native physical presence and ledger validation before
saving. The relay forwards each signed frame once without storing it; only
the local clients write their independent checkpoint and signed journal.
The harness uses two independent native processes, each creating a conflicting
claim to the same physical cell. Native `earth_inventory_reconcile` denies
one claim and preserves total occupied + held matter. The saved state is
re-read, event signatures and checkpoint are verified, and canonical digest
is reconstructed again. Other-region or chart mismatches return no encounter
before creating physical state; no local save is written.

From this directory, stage the native engine and fixture as a pinned workspace:

```sh
stage="$(mktemp -d)"
BLOOD=blood bash stage.sh "$stage"
(cd "$stage" && blood build tidefall_wan.main --release -o /tmp/tidefall-wan)
python3 test.py /tmp/tidefall-wan
python3 test_encounter.py /tmp/tidefall-wan ../../data/earth/manhattan/earth-grid.json ../../data/earth/cordillera/earth-grid.json
```

This fixture is specifically two participants and dry complete-cell
inventory claims; the server does not host a world and may see unencrypted
test data. For live internet, the transport needs a production-reviewed
TLS implementation (Blood's own TLS documentation is expressly pre-alpha
and unaudited), reliable relay queues and session authorization. This does
not demonstrate NAT traversal, user authentication, encrypted transport,
many-player actor identity, persistent identity across encounters, local
unmerged offline histories, real player movement/fragment mining, cross-chart
geography, or gameplay integration. It demonstrates a narrow native relay
path using the current actor-limited conservation ledger, not global
multiplayer. A future generalized actor ledger must no longer derive durable
ownership from encounter-local actor indices.

Reference Cloud receipt (Blood 0.0.30 native release, PR118
`6c4ca891058c1c9f572f8898dcf5a9f5cbdd4d57`): two separate clients,
36,677 conserved physical cells/tokens, two signed events, one accepted and
one denied, one held token; identical saved state and digest
`d12fc638ea03f7bfe9dc14393473f5adb9980bee2bc7d546ca9508d35dbc456d`.
The two signed relay payloads including length prefix were 1,058 and 1,059
bytes. Both unrelated-region and incompatible real chart tests rejected the
encounter without writing local saves. This receipt includes only loopback.

[Native load and actual regional delta timing](LOAD.md)

[Native incremental ledger and durability measurements](LEDGER.md)

[Direct native multi-actor gossip fixture](GOSSIP.md)

[Session presence and dormant construction overlay](OVERLAY.md)
