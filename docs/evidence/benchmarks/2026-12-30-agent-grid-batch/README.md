# Ordinary native agent grid batch evidence

- Original PR41 source base: `dc7105f2f91e39b5e986d0fd6437573e5355d02d`.
- Qualified batch source: `e5103061e15d7fcc052273e35b009aeb20697cf7` (isolated local commit).
- Actual candidate and old-API baseline executable SHA-256: `8e65e6bb993e325c6bb1f9ea6d4a54194a190671808a53994723f3759bc1bb02`.
- Exact same candidate binary used for both original API variants and new batch.
- Blood 0.0.26 (#9278c48e), Linux Cloud CPU, release build, no GPU.
- Command: `python3 scripts/benchmark-agent-grid-batch.py --rounds 12 --sizes 1 64 512 --output evidence.json`.
- Raw JSON SHA-256: `29ac8fa55ec0d9c41116b5e17d4d9c5958308843af08bb97c2fd4590dc710949`.
- 108 timed trials, nine warmups, nine separate allocation profiles; exact parity every trial.
- See [contract and measured results](../../../AGENT-GRID-BATCH.md). No engine-wide speed/FPS claim.

## Independent final-head comparison

Reconciled PR #42 engine commit `3774e22803761758732d981fe0763552b8d701d9` against clean main `917e35f2eed23521b8c5bc6ca4861720c125cddc`. Both compiled independently using Blood 0.0.26 in Cloud release mode. The two subsequent documentation files do not change engine source.

- Baseline executable SHA-256: `8af259caae172913b33fc51e4437878a9f00234eeeafe0beca9ea4e7caf8b1e1`.
- Candidate executable SHA-256: `7eab7ec28087d8fcc774eaa421dc4ef309528b1a78d93e091679dcb8637b3bc4`.
- 108 timed trials, nine warmups, nine separate allocation profiles (126 total); exact state, checkpoint, native RGB/owner, stable IDs and subsequent continuation; atomic invalid operations rejected.
- [Raw independent exact-head trials](results-exact-main.json); SHA-256 `e15078ea5f1730862ed25d2a4869d6275e374aef3cea49e2a9cc1dca78bf9296`.

512 edits: full / compact / batch median 115.606 / 73.709 / 1.279 ms (90.4× / 57.6×); p95 and p99 are the 12-sample maxima 163.800 / 102.574 / 4.123 ms (39.7× / 24.9×); total wire bytes 4,874,780 / 3,406,474 / 32,856 (148.4× / 103.7×). This independent comparison does not claim global engine or M2 FPS performance.
