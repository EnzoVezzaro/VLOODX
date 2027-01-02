# Tidefall: presence-based construction occupancy

Product decision, 2 January 2027. This supersedes permanent ownership of
player-built terrain in the shared Earth design. All players begin in the
same virtual Earth. Their local client retains its own save; no world server
owns construction or inventory.

## Rules

- While a builder is online, their construction occupies its virtual Earth
  coordinates. Nearby compatible peers observe it and cannot build into its
  occupied cells. Occupancy applies to actual constructed volume, not an
  arbitrary surrounding land parcel.
- On a signed departure, or after an authenticated presence lease expires,
  the construction ceases to occupy shared space. Its owner retains a local
  record, not an exclusive claim. Other players can build there normally.
- On return, the previous builder restores only unoccupied, undisplaced
  portions of the saved construction. Cells built over during their absence
  are permanently lost to that previous construction, even if the later
  builder subsequently disconnects. Do not resurrect lost cells during
  another reconnect or replay. Ordinary physics and support still apply.
- A construction snapshot is not a second inventory. Active occupancy,
  dormant saved construction, and permanent displacement must be accounted
  for once; reconnecting must never mint resources. Terrain edits and the
  physical material ledger are separate from these presence-based claims.

## Protocol requirements

Use signed stable player identities, session epochs, bounded presence leases,
and explicit departure records. Bind every occupancy event to world/chart,
region, actor, epoch and a canonical operation identity. Apply idempotently;
reject old epoch replays, unsigned claims, malformed bounds and duplicate
material spends. Persist displacement records in each participating client's
local history, and reconcile incremental regional changes during encounters.
Do not infer global wall-clock ordering or promise immediate agreement across
an Internet partition. While disconnected, conflicting edits are provisional;
when histories meet, all peers use the same documented deterministic ordering.
Do not silently override a live construction in an already observed session.

## Required acceptance

1. Two clients encounter automatically at the same Earth coordinates; build
   a shared structure and observe identical occupied cells.
2. One builder leaves cleanly, then separately loses connectivity. Test
   signed leave and lease expiry: formerly occupied cells are buildable.
3. A second builder occupies only part of the vacated area. Rejoin the first:
   untouched cells return; overwritten cells remain lost, including after
   the second builder leaves and after both clients restart.
4. Rejoin and replay the same packets multiple times; old epochs and
   duplicate operations cannot restore displaced cells or duplicate matter.
5. Conflicting unseen claims during a partition converge reproducibly
   independent of arrival order. Record provisional conflicts and explain
   any loss to the player rather than silently changing inventory.
6. Ramp actual separate native client processes through 2, 8, 16 and onward
   toward 500, with independent local storage, authenticated region gossip,
   real construction and chat. Report latency, memory, failure and convergence
   separately from rendered FPS and from cross-network NAT traversal.

This is a design and acceptance contract, not evidence that the released
client implements the rule yet.
