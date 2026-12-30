# Native locality: material playback and ordinary vapor

Two independent native optimizations on Blood 0.0.26. They were measured separately against main `787729ece8b82d22cd97db427cf5e318bfc821dd`, Linux x86-64 Xeon Platinum 8573C Cloud, not the Apple M2. This is neither a combined speedup nor a display FPS claim.

## Compact material playback
The host accepts a material delta only against the last issued material serial. The authoritative ordinary grid owns one byte baseline (previously hosted separately) and lazy, independent x-row revision stamps; render-mask rebuilds cannot consume them. Changed rows are scanned in ascending linear order. Actual loose/airborne counts use the native dynamic inventory and current support. Dense edits fall back to the original canonical global RLE, including cross-row runs. Stale/missing serials, reset/restore, revision saturation and other authorities take the dense reference path; supported shallow pools retain their original full-packet protocol. The standalone arbitrary-prior API is unchanged. Bounded extra revision storage is at most 96 KiB.

Original independent ABBA: 60 actual model ticks per scene per run, packet construction only. Median and p95 ranges from the two baseline and two candidate repetitions (ms):

| Scene | Baseline median | Candidate median | Baseline p95 | Candidate p95 |
|---|---:|---:|---:|---:|
| 15, 768k lattice (stationary occupancy) | 1.783–1.792 | 0.0374–0.0395 | 2.242–3.377 | 0.0546–0.0602 |
| 17, ordinary active spillway | 0.1193–0.1293 | 0.0431–0.0433 | 0.2202–0.2350 | 0.0648–0.1307 |

480 exact packet hashes (only nondeterministic `step_ns` normalized), identical full final cell/height/east/north hashes, zero water residual. Scene 15: 46,080,000 material cell reads to zero, plus 998,940 actual dynamic metadata reads and 288,000 row probes. Scene 17: 3,041,280 to 746,712 material reads, 264,960 dynamic metadata reads and 42,240 row probes, 14,428 actual movements and 28,272 identical patch words. The original dense material and metadata counters refer to the same pass, not two scans. Scene 17 had one candidate tail outlier; no frame-duration inference.

Rebased standalone atop PR38 `f99bfdeb7c771656d8bd9b785c4b0ac482e9c4c3`: 506/506 native tests. Four-scene paired correctness trace SHA-256 `ab84cf600d62155c122c2cbe5f213f99ce88476181534d81a806866ffc7f4934`: 60+60 ordinary packets, 16+16 supported pool packets per build, all exact; both pools at tick 40 retained actual volume 2048, distinct native packed RGB/owner/depth samples and exact authoritative checkpoints after actual remove/static lift.

## Ordinary fixed-atmosphere vapor
Share the existing exact ordered two-nominal-edge solid index between vapor advection and the subsequent heat pass. Segment movement is bounded and checked; out-of-range, nonfinite and small-world cases retain exhaustive search. The original exact narrow-phase predicate and oriented baffle test remain authoritative. A 32-vapor/256-solid fixture reduced first-pass candidate segment predicates from 8192 to 90 (98.90% fewer calls); no change in contact geometry, thermodynamics, pressure approximation, mass or time step.

Independent 240-tick ABBA, 1024 heterogeneous ordinary solids and 512 water parcels actually heated into vapor by the native scheduler. 120 Hz model step, all 512 parcels active. Individual full-step p50 6.171/6.602 to 1.491/1.517 ms; full-step p95 7.513/9.049 to 2.081/1.943 ms. Vapor/moisture phase p50 4.911/5.167 to 0.2227/0.2227 ms, p95 6.187/7.444 to 0.3964/0.3761 ms. Same allocator work; exact sampled checkpoints, contact counts, stable phase inventory, mass residual zero and unchanged energy residual 0.0001761913299560547 J. No generalized fluid/CFD claim, M2 benchmark or display FPS extrapolation.

## Reproduce
Use pinned Blood 0.0.26. Copy the `.blood.txt` fixtures to `src/` with a temporary `.blood` extension **only in an isolated checkout**, then remove them after compiling. Compare exact baseline and candidate builds using the same fixture and native toolchain. Never run timing beside another build or benchmark. For the old independent timing tables, compare the original base commit with each change separately; for current integration correctness, compare PR38 f99bfde and the combined source.

- Material packet benchmark: `material-row-trace-{base,candidate}.blood.txt` and `material-row-trace-main.blood.txt`; `BLOOD_JOBS=1 blood build vloodx.material_row_trace.main --release -o build/material-trace`. Run four sequential A1/B1/B2/A2 repetitions and compare with `material-row-compare.py` (logs named A1.txt etc.).
- Four-scene correctness: `material-rebase-{base,candidate}.blood.txt` and `material-rebase-main.blood.txt`; build `vloodx.material_rebase.main`. Compare native outputs byte for byte.
- Ordinary vapor independent timing: `ordinary-vapor-trace.blood.txt` and `ordinary-vapor-trace-main.blood.txt`; build `vloodx.ordinary_vapor_trace.main`. Its profiling/allocator fields are diagnostics, while physical checkpoints and contacts must match exactly. For no-timing correctness use `ordinary-vapor-parity.blood.txt` and `ordinary-vapor-parity-main.blood.txt`, build `vloodx.ordinary_vapor_parity.main`, compare exact output bytes.
- Native regression: `BLOOD_JOBS=1 blood test --engine native --release --show-output`; `blood check`; `blood lint`. Independent timing evidence does not replace integration regression or independent review.

## Combined correctness on PR38
Pinned native Blood 0.0.26 Linux release: type-check passed; **507/507 native tests passed** (zero failures, skips or refusals); lint exited zero using the unchanged repository configuration, with existing advisory diagnostics. Both independent workloads were rerun against exact PR38 without combined performance measurement. Four-scene packet/render trace was byte-identical to baseline SHA-256 `ab84cf600d62155c122c2cbe5f213f99ce88476181534d81a806866ffc7f4934` (152 packets each, 32 shallow native framebuffer/owner/depth observations each). The 241-tick ordinary vapor trace using ordinary `step` (no profiler) was byte-identical SHA-256 `554887eea3d2257bfea0d66c5a2ef0e8af4b6a6c5e44a446d6beb84537eb4dcb`; all five sampled checkpoint hashes matched the independent fixture, including final `aa3b7f79f356316cabfde17315ffc28a761e45adb8b84853e4e5417759304569`. Exact 512 vapor/1024 solids, 78,304 thermal contacts, 325,744 solid contacts, 560 water contacts, zero mass residual and unchanged energy residual. These correctness results establish no additional throughput or display-rate claim.
