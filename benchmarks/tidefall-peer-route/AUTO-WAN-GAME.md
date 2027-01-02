# Native game channel contract (not a public deployment)

The automatic desktop worker currently admits only the explicit loopback
qualification bootstrap and two listeners. The new common contact envelope
does not add a public endpoint or enable Internet play. Keep this distinction
visible in the UI until actual cross-network game sessions pass.

## Direct connection

- Choose shared WGS84 chart, datum/base and region from the actual game
  coordinates. The signed address-only discovery record is not permission to
  modify game state. Pin the peer actor and requested region; a different pack,
  world, region or manifest root is a different scope.
- Automatically exchange signed ephemeral Hello and recipient-encrypted ICE
  offer/answer through a short-lived, authorized address-only mailbox. For the
  two-device qualification this may be an operator-controlled transient
  mailbox; it stores no terrain, inventory, player saves or world state. It
  cannot supply or modify the signed endpoint identities. No manual connection
  button or router changes.
- Qualify one direct UDP ICE pair on the existing selected socket (no relay,
  no socket rebinding), then official Blood pkg/quic sans-I/O transport with
  pinned ngtcp2/OpenSSL and a verified exact peer certificate. Retain consent
  freshness; verify actual selected tuple throughout. On Mac, the Linux
  libnice.so.10 and libsodium.so.23 FFI shims require a tested Darwin
  counterpart and pinned runtime libraries. Do not silently substitute
  unaudited Blood TLS or raw UDP.
- The adapter, after verifying both actors, signed transcript, certificate and
  direct nomination, derives the application nonce with
  auto_earth_nonce_for_verified_direct. Its arguments are results of those
  authenticated checks, not a claim of verification. This pure function
  alone establishes no trust and cannot open a socket.
- Pass the immutable scoped binding to the existing automatic worker. Exchange
  bounded reliable ordered contacts through QUIC (max 65536 bytes per contact),
  not an invented scene database. auto_earth_channel_send signs the actual
  Game contact; auto_earth_channel_receive verifies peer, recipient, scope,
  round, nonce and signature. Keep own local checkpoint before transmit;
  admission through construction_receive still checks native terrain,
  material conservation, actor history, occupancy and replay state. Only
  after actual durable admission is a remote edit reported committed.
- Perishable pose datagrams can be separate and sequenced, but may never carry
  durable construction, inventory, chat or lease authority. A stale pose can
  be dropped; signed durable edits and owner-only lease events must remain
  reliable. Stop on consent failure or scope/generation change; re-discover
  with a fresh signed transcript. No fallback to raw unauthenticated
  transport, relay or an Internet claim based only on STUN reachability.

## Required two-device proof

Two independent actual Tidefall clients, one Mac and one Cloud, must use
separate identities and local databases; each arrives at the same fictional
Midtown chart coordinates through ordinary game state. Prove automatic
discovery, distinct independently observed mapped addresses, direct verified
ICE/QUIC transport on its retained socket, ordinary movement and avatar
visibility, signed normal mine/collect/place/chat, same canonical digest and
durable save/reload. Include disconnect/rejoin/owner lease and conservation
negative checks. Only then describe it as a real Internet game session.

Cloud reachability failure is not a game success. A public host-only
candidate pruned of its redundant reflexive candidate also is not an
independent STUN observation. Symmetric NAT or firewall policy can prevent
direct paths; refuse rather than invent a relay or claim every Internet
network will work without a rendezvous mechanism.
