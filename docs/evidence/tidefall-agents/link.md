# Tidefall external MCP session

Tested on Apple M2, 16 GB, macOS 26.6.2, Blood 0.0.30, base `57be7e2`. [Pairing and protocol](../../../examples/voxel-sandbox/desktop/README.md#pair-an-external-mcp-client-on-macos).

Run from `examples/voxel-sandbox/desktop` with the pinned toolchain on PATH.

```sh
BLOOD_JOBS=1 ./build.sh
python3 verify-agents.py ../dist/Tidefall.app/Contents/MacOS/Tidefall
```

78 native tests passed. The native external-link test covers a wrong code, idle polls, a canceled turn, read-only denial, stale token, preview, confirmation, replay rejection, inventory, save round trip and disconnect. The Python test connects the compiled stdio executable to a temporary fixture socket to check wait, malformed coordinates and proposal framing.

A separate two-process run used the actual stdio executable and a native game harness. The harness aimed down, mined and collected a soil block, paired a local scripted client, submitted BUILD HERE, rendered the proposed placement, called the same confirmation function as Y, rejected replay, encoded and restored the game, and compared the cell and stock. These are native 960 × 540 renderer captures from that run. The DeepSeek Harness profile identifies the chosen row only. The scripted peer made the proposal. No live DeepSeek inference, manual keyboard play or graphical window capture is implied.

![Paired session showing unverified model](link-linked.png)
![One soil block proposed over the exposed stone](link-preview.png)
![Soil restored after confirmation and reload](link-restored.png)

In one run with the game harness compiled at optimization level 1, 10,000 consecutive paired idle polls took 81,133,833 ns (8.11 µs mean). The two-process client observed 2.78 ms from sending place to receiving awaiting_player, including a 2 ms harness sleep between polls. These are local transport samples. They exclude model generation and do not measure game FPS.

Grok Build listed `tidefall (op, turn)` against the external bridge using a temporary configuration. Claude Code returned its weekly limit. The OpenCode MiMo free request exited with a limit response and produced no proposal. Individual client compatibility across Orca's registry remains unverified.
