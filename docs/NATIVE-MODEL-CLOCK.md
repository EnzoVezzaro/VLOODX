# Native model clock

Physical simulation is not paced by framebuffer resolution or external capture. The Blood `vloodx.scheduler.ExactClock` accumulates integer time credit (elapsed nanoseconds × physical Hertz). Each committed model tick consumes exactly 1,000,000,000 credit units. Fractional phase and bounded catch-up backlog are retained and reported; no wall time is silently discarded. A client may drain outstanding debt with zero new elapsed time. Very large requests and incompatible world rates reject without advancing the scheduler.

- `vloodx.voxel.model_hz`: independent cubes 60 Hz, planar rigid outer step 30 Hz (8 substeps at 240 Hz), physical lattice profile-defined rate, otherwise 60 Hz.
- `advance_voxel`: calls the existing authoritative native voxel step; a different clock rate is rejected.
- `advance_mixed`: calls the reusable native solid/water model at its 120 Hz fixed step.
- `exact_stats`: reports committed model ticks, pending whole ticks, sub-tick phase and rate. Presentation is independent and must not count repeated samples as new physical states.

The three native tests cover the exact 60Hz rational boundary, no lost catch-up time, atomic rejected elapsed input, 60 matching explicit ticks versus differently partitioned wall-clock on the voxel model, and 120 native mixed-world ticks. This is a bounded host clock API, not a guarantee that an overloaded renderer or solver keeps pace with wall time.
