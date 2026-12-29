# Native performance and presentation

Apple Silicon, December 29. The ordinary coastal scene (146,353 occupied parent voxels, 983,040-grid capacity) was used for before/after native RPC packet measurements. No physics laws, grid dimensions or solver order changed for the transport optimization.

- Median full step RPC: 9.17 ms / 325,963 JSON bytes.
- Median compact native step RPC: 5.78 ms / 147,316 JSON bytes (36.9% less latency, 54.8% smaller payload). Same tick, material runs, water balance, diagnostics and environment as full snapshot.
- Native camera at 1704×704, high detail: full requests 62–443 ms, up to 9.5MB encoded pixels in this trace. During camera motion, the native 672×278 two-level preview measured 16–24 ms, with full selected detail restored after input settles. This is a quality/latency tradeoff, not a claim of persistent 60FPS full-detail rendering.
- Chrome: initial idle and explicit pause sent zero additional native requests; ordinary material placement auto-settled and paused, then sent zero requests. Camera preview appeared in 103 ms including automated click, and full-detail view in 382 ms. No page errors.
- Planar rigid scene and microcell slice now emit native RGB; actual Chrome screenshots accompany this record. No browser-side scene renderer or WebGL fallback is loaded. The browser copies final native RGB into a display canvas and relays input.
- The physical coastal scene runs at its native 30 Hz clock. A faster presentation does not silently double the simulation speed.

Reproduce: `python3 scripts/verify-raster-transport.py`; run an isolated local Matter Lab and `node scripts/browser-native-performance.cjs <port>` with Playwright and Chrome.
