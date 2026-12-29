# Agent-first integration verification

These captures are from the local native Blood engine running Matter Lab on Apple Silicon, with the v0.7.1 branding. The recorded Chrome audit checks the native raster against the displayed framebuffer and records the observed world state. The C consumer smoke test exercises native world ownership, placement, inspection, motion, material buffers and handle lifetime. The MCP verification exercises an isolated three-dimensional scratch world, stable IDs and invalid requests. The hosted bridge protocol test checks explicit origin and token authorization and native data transfer; the public GitHub Pages deployment is separately verified.

Matter Lab is an optional developer preview. The engine distribution is the CLI, native SDK and MCP server. Previous release evidence remains immutable.
