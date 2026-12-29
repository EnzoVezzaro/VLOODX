# Scalar CPU reference benchmark

Run `blood build vloodx.benchmark.main --release -o build/vloodx-bench`
then `build/vloodx-bench`. Output is native JSON; construction and serialization
are outside the timed region. Each of five repetitions builds a fresh identical
basin, warms one tick, then scans the grid for 100 or 20 ticks. Results measure
the discrete simulation kernel only, not rendering, active-pixel throughput,
or continuous physics.

Observed on Apple M2, 16 GiB, macOS 26.6.2 arm64, Blood 0.0.26, release build:

| Grid | Occupied cells | Scanned cells/tick | Median ms/tick | Range ms/tick |
| --- | ---: | ---: | ---: | ---: |
| 320×320 | 17,147 | 102,400 | 0.135 | 0.135–0.289 |
| 1000×1000 | 167,083 | 1,000,000 | 1.329 | 1.326–1.849 |

[Raw samples](results/m2-scalar-2026-12-29.json).
This is one local run, not a comparative or GPU benchmark. No live FPS claim.
