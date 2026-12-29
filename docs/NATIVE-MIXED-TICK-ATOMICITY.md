# Mixed native tick admission

A mixed-world tick is committed at exactly 120 Hz. Rejection must not
alter ordinary matter, contact/thermal counters or the owning world
clock. Native direct/batch calls can still commit earlier successful
ticks before a later tick fails; this is deliberately a per-tick
transaction, not an all-or-nothing multi-tick transaction.

The ground-contact solver can reject a finite imported state when its
next geometric penetration exceeds the admitted range. A signed,
structurally valid checkpoint with a second body's downward speed far
outside normal insertion limits is an actual reproducer: previously the
first body moved, the second failed, and the tick was not committed.

The scheduler now first checks the fluid tick, expected mixed tick and
solid count. These are exactly the failure predicates of the coupled
fluid advance adapter (projection-only calls check count). Between these
calls no operation changes the solid count; phase transitions happen only
after the final contact projection. All actual ground predictions then
go into a reusable detached vector. A failed prediction discards this
derived scratch, keeping original authoritative solids and fluid
unchanged. On success the native solver swaps arrays, applies the same
existing contacts/pressure/thermal work and commits the tick. The
owning voxel facade updates its tick/diagnostics only on success.
There is no checkpoint serialization, fluid clone or second simulation
inside the normal tick. Reused ground scratch is not persisted.

Regression test: accepted re-signed checkpoint reproduces actual ground
solver failure; exact checkpoint equality, zero committed physical
ticks, three units of outstanding model-clock credit and a rejected
retry. The same test was run against the pre-fix code and failed on
the first checkpoint equality. C/MCP acceptance exercises both an
owning world with nonzero prior diagnostic counters and a standalone
mixed solver, including actual rejected steps and refunded time.

This is a bounded admission/commit guarantee for the currently explicit
solver rejection paths, not a guarantee against out-of-memory process
termination, arbitrary corrupt in-memory state, or a universal physics
integration convergence theorem. New fallible operations introduced
after commit admission must be independently staged or admitted.

Actual M2 matched sustained 600-tick pairs show baseline median p50 21.452/p95 23.100 ms, atomic candidate median p50 20.946/p95 23.553 ms. All six exact complete checkpoint SHA a88e57d7... and physical ledgers equal. Correctness fix retained; sample tails remain above target and no latency improvement claimed. [Raw M2 evidence](../benchmarks/results/m2-native-mixed-tick-atomicity-2026-12-29.json).
