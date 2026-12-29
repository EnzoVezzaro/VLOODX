# Third-party research and port provenance

This PR adds an original Blood material catalogue and a source-port plan. It
does not copy upstream source files, assets, element databases, or shaders.
The following projects were inspected as technical references:

- **hakolao/sandbox** — Apache-2.0. Material definitions/reaction metadata,
  cellular simulation scheduling, and deformable pixel-object architecture.
  Repository: https://github.com/hakolao/sandbox
  License: https://github.com/hakolao/sandbox/blob/master/LICENSE
- **MaxBittker/sandspiel** — MIT. Cellular-automata world state, species
  behaviors, deterministic update concepts, and wind/fluid interactions.
  Repository: https://github.com/MaxBittker/sandspiel
  License: https://github.com/MaxBittker/sandspiel/blob/master/LICENSE
- **tpt-solutions/tpt-physics** — MIT OR Apache-2.0. Discrete Element Method,
  contact mechanics, CFD, heat transfer and fluid-structure coupling.
  Repository: https://github.com/tpt-solutions/tpt-physics
  Licenses: https://github.com/tpt-solutions/tpt-physics/tree/master
- **tpt-solutions/tpt-process** — MIT OR Apache-2.0. Thermodynamic properties,
  phase equilibrium, heat transfer and reaction engineering.
  Repository: https://github.com/tpt-solutions/tpt-process

Excluded from source/data ports:
- **The Powder Toy** — GPL-3.0; behavioral reference only:
  https://github.com/The-Powder-Toy/The-Powder-Toy
- **playforge-coding/sandy-2** — AGPL-3.0-only; scenario reference only:
  https://github.com/playforge-coding/sandy-2
- **R74nCom/Sandboxels** — R74n Content License, all rights reserved; no
  source, data, element definitions, or assets reused:
  https://github.com/R74nCom/sandboxels

The top-level license is not a substitute for auditing each upstream
dependency, asset, dataset, or nested license before a future port. If code is
translated from MIT or Apache-2.0 sources in a later PR, the exact upstream
commit and source paths must be recorded here, required notices retained, and
modified files identified.
