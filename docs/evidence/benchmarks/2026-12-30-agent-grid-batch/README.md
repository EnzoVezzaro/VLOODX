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
