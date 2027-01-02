# Session presence and dormant player construction

This native fixture implements the revised world rule separately from
persistent Earth terrain and the previous dry material ledger. It is not
integrated into the player renderer, collision solver, construction
controls or multiplayer network yet.

- The original construction claim stays in its owner's signed local
  history. An authenticated connected session activates the owner's
  winning cells as occupied; an authenticated leave or local lease timeout
  makes those cells dormant and available without changing base terrain.
- Reconnection uses the stable actor key and a strictly higher signed
  session epoch. Untouched dormant claims activate again. An old session
  heartbeat cannot resurrect a closed or expired epoch.
- A new local build is permitted only if the local active overlay has no
  owner at that cell. If it replaces a dormant existing claim, it names
  the exact previous claim hash and causal depth. A signed prior leave
  proof is included when available; crash expiry is recorded as a signed
  builder's local observation, not a global proof another peer went
  offline.
- The durable signed claim graph is rebuilt deterministically in causal
  depth, actor public-key, epoch and sequence order. First admissible
  competing claim wins. Losing branches and superseded claims cannot
  reactivate when their owner later connects. Their material tokens are
  explicitly retired (not refunded or available), and a second use of
  the same token cannot create another cell. Identical replay is
  idempotent; an authentic fork at the same actor/epoch/sequence rejects
  the candidate history.
- During a partition, occupancy views can legitimately differ because
  leases rely on each peer's monotonic receipt clock. When histories
  meet, canonical signed ordering gives deterministic convergence, not
  a strict global real-time ordering or consensus guarantee. Key
  authentication is not an anti-Sybil/anti-cheat protocol.

The executable test uses 3 synthetic actor keys and nine actual held
tokens produced by the benchmark's generalized **native physical** dry
inventory ledger. The baseline terrain does not get edited by the
overlay. A builds two cells, disconnects, B rebuilds one; A reconnects
and only its untouched cell returns. A later crashes; independent B
and C rebuild the second dormant cell under local expiry and converge.
Two separate views also make simultaneous root claims on a new cell,
then reconcile. Stale signed presence, duplicate and fork checks are
included. Final accounting is 3 winning active/dormant claims, 4 retired
material tokens and 2 unspent tokens = 9.

```sh
stage="$(mktemp -d)"
bash stage.sh "$stage"
(cd "$stage" && blood build tidefall_wan.main --release -o /tmp/tidefall-wan)
/tmp/tidefall-wan overlay-test
```

The successful native receipt is `evidence/overlay.jsonl`. Future integration
must reserve/remove held inventory atomically with committed overlay
claims, validate ordinary build range/support and collision against both
persistent terrain and active overlay, serialize signed durable claims
and retired-token receipts, propagate presence and claims over direct
peer links, and make visual/collision updates at a generation-matched
game tick. The current fixture uses valid cells chosen above native
terrain, but it does not yet enforce player inventory or terrain collision
in the actual game. A local, unauthenticated expiry assertion cannot grant
strict global occupancy; partition conflicts must remain explicit and
never duplicate or silently spend material.
