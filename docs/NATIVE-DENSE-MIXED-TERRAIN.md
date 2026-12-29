# Dense mixed terrain scaling

The bounded native solver now supports 1,536 ordinary solid colliders and 4,096 liquid parcels. A disposable spatial occupancy index accelerates validated solid/liquid seeding: the bucket width covers all existing collider edges and the incoming edge, and candidates undergo the unchanged exact overlap test. Motion, resize and phase migration invalidate the derived index. Liquid pressure neighborhoods reuse sorted coarse candidates within a bucket, preserving the original exact radial filter and accumulation order. Neither optimization creates duplicate authoritative poses or skips physical interactions.

The fixture is a contiguous 32 × 32 stepped solid bed with four liquid layers (1,024 solids and 4,096 liquid parcels), imported from the native voxel World into its actual continuous authority, resized physically to 80mm and thermally coupled for 60 native ticks. Freeze creates one actual ice collider, preserving the original liquid identity. The native tests also cover checkpoint/restore continuation, index rebuild after movement, overlap rejection and liquid capacity.

Reproduce on the pinned native compiler: `blood build vloodx.mixed_dense_benchmark.main --release -o build/mixed-dense`, then execute it. On the M2, three alternating runs for each binary compared the same fixture, compiler and quotas; baseline was the previous solver with only caps raised. Median migration went 8.230 → 3.161 ms (62% faster). Median p50 step went 34.543 → 32.428 ms, median p95 37.793 → 33.971 ms. All six native final state digests were identical:
`203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890`.
The final state has 1,025 solids and 4,095 liquid parcels, exact zero mass residual, energy residual 0.00005233 J, 215,440 thermal and 449,308 fluid contacts.

**Performance limitation:** the dense fixture does not meet the 8.33 ms budget for 120 Hz or 16.67 ms for 60 Hz. This measures native physics only, not display FPS. It demonstrates larger bounded actual simulation and deterministic equivalence, not a realtime dense landscape, arbitrary voxel count or validated CFD. Further solver-level optimization is necessary.
