# Native Earth inventory: incremental trial and durability benchmark

Run the actual engine's existing `earth_inventory_merge_owned`,
`earth_inventory_reconcile`, and `earth_inventory_reconcile_unhashed`
against the same Manhattan chart and immutable regional genesis:

```sh
stage="$(mktemp -d)"
bash stage.sh "$stage"
(cd "$stage" && blood build tidefall_wan.main --release -o /tmp/tidefall-wan)
 /tmp/tidefall-wan ledger-profile ../../data/earth/manhattan/earth-grid.json
```

Three samples each, with equal prepared local states excluded from timing,
then exact comparison of full digest, events, accept/deny decisions, held
identities and actual physical checkpoint. Full unhashed state is also
compared to certified state. Every accepted and denied branch conserves
36,677 occupied cells + held tokens. Shared Cloud/loopback environment
described in [LOAD.md](LOAD.md); times are noisy and not a hardware upper
bound.

| Case | Existing certified incremental median | Certified full median | Full unhashed median |
| --- | ---: | ---: | ---: |
| Independent append | 334.58 ms | 249.21 ms | 1.227 ms |
| Later same-source conflict denied | 174.23 ms | 144.15 ms | 1.158 ms |
| Earlier same-source conflict rebuild | 181.18 ms | 146.38 ms | 1.191 ms |
| Duplicate event replay | 150.63 ms | 175.53 ms | 1.169 ms |
| Empty suffix | 1.652 µs | 323.46 ms | 6.402 ms |
| Seven-event independent batch append | 144.02 ms | 139.52 ms | 1.434 ms |

The apparent incremental speed is hidden by whole-region checkpoint
serialization/hashing: current `earth_inventory_merge_owned` calls
`earth_inventory_finish` even for an append. It returns immediately only
for an empty suffix. An older canonical claim must still rebuild from
genesis; duplicate replay is idempotent; losing claim never grants a held
token. The correct optimization is to separate unpublished native trial
state from durable certification, not to skip signatures or conservation.

Checkpoint cadence measured on eight exact canonical prefixes, outside
simulation preparation: writing all eight snapshots cost 2,223.47ms
serialization + 667.84ms compression and 3,553,678 compressed bytes;
final-only snapshot cost 132.02ms + 8.80ms and 444,119 bytes. Final checkpoint
digest identical `2b4da531ec0ccb9dff09ee5a6b27186bec5fee79fc2b255f750255ff451953bd`.
These measurements separate CPU serialization/compression from filesystem sync;
reducing snapshot cadence does **not** permit dropping signed event journal
entries. See `evidence/ledger-profile.jsonl` for all raw samples.

## Production path (not yet implemented)

Reuse existing desktop `peer_save_worker.blood` and `save.blood` durable stage
and commit path: the worker already owns a snapshot, staged file written with
`.Stable` sync, rename and directory sync. Extend, do not replace, that path.

- Keep render/tick state immutable while worker owns a region trial. Tag
  requests with world/chart/region, current generation, and complete actor
  cursor vector. Signed incoming event history is bounded before admission.
- The worker applies validated append suffixes in native Blood when the
  canonical order permits. For an earlier conflicting claim, replay against
  exact immutable genesis and retain both signed events plus deterministic
  denied receipt; no dual ownership or silently discarded history.
- Return candidate state and its base generation to the game at a tick
  boundary. If newer edits, membership, region or cursor changed, reject
  the stale completion and requeue a fresh trial. Do not overwrite later
  player actions. Expose pending preview only; don't credit spendable
  inventory or acknowledge remote receipt as durable until valid committed
  state and journal durability succeed.
- A bounded per-region queue admits at most a fixed number of jobs/bytes.
  Coalesce *snapshot requests*, never signed events/receipts; backpressure
  must visibly pause edits or request a cursor resync, never silently lose
  an operation. Readers may keep rendering the most recent committed state.
- Use write-ahead authenticated journal with fsync policy independent of
  periodic compressed checkpoints. Advance durable cursor only after
  monotonic atomic commit, then send receipt. Crash recovery reloads the
  latest verified checkpoint and replays signed suffixes, rejects fork/gap,
  reconciles contradictory disconnected claims deterministically. A prior
  local winning claim may become rejected on encounter: rollback the exact
  held resource/derived world state and explain it to the player.
- No global server authority or central world database. Durable actor
  identity must be an authenticated public key, not encounter-local actor
  slots 0/1. Neighbor fanout bounded by virtual region interest, direct
  peer links exchange signed journals/chat. Bootstrap contacts only help
  identify peers; no manual pairing in normal UX. NAT and Internet identity
  are separate gates, and optional relay fallback needs explicit approval.
- Tests before game integration: append/full canonical parity, predecessor
  conflict rollback, replay, stale-generation/duplicate receipt, queue
  overflow and bounded work, disk-full/write/sync failure, crash/restart,
  power-loss semantics, cross-region travel, three and more actor identities,
  invalid membership and authenticated game/chat delivery. 500 actors in
  one real-world-scale virtual region requires staged performance evidence;
  the 1024-socket presence fixture is not that test.
