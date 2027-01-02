# Earth Peers — private regional pilot

The pending Earth 0.9 candidate includes a deliberately small two-player dry-land co-op scope. It does not include a public world server, automatic Internet matchmaking, NAT traversal, world-scale liquidity/fragment synchronization or irreversible global ownership. Every client retains its own native local game checkpoint. A signed completed dry root is exchanged only when the paired players overlap in the same resident 16 m region and are within 16 m of each other. Active fragments are local and pending until collected; the first implementation refuses crafting, AI companions, multiple uncollected roots and unsupported shared matter operations rather than silently duplicating material.

## Pair the two clients

1. Start Tidefall, open **Earth NYC** or **Earth DR** and open Settings/Controls → **Peers**. Each person chooses **Create local identity**. The native random service generates a private seed under their own home directory; share only the separate `tidefall-peer-public.txt` file.
2. On either machine, run the config-only helper with the two public files and the host's private IPv4 address:
   ```sh
   python3 tools/pair-earth.py --host-public host-public.txt \
     --guest-public guest-public.txt --address HOST_PRIVATE_IP:PORT \
     --output ./earth-pair
   ```
   Replace `HOST_PRIVATE_IP:PORT` with the host’s private network address and an available unprivileged port. Copy `host-pair.json` into the host's home directory as `.tidefall-peer-pair.json`, and the guest file to the guest under that same name. The files contain the other player's pinned public key, an invitation nonce and a private address, not either private seed. Loopback works for separate test processes; distinct machines need a reachable trusted private network.
3. Both players must be in the same Earth chart and the same virgin aligned region. Move a short distance inside a 16 m region rather than standing on its edge; this first pilot rejects unrelated solo edits or a pre-existing solo bag instead of overwriting them. The host selects **Connect to paired player** first, then the guest. The signed challenge exchange gives a fresh session nonce; nearby peers appear in the world with physical body collision. The player can dismiss Settings and use the ordinary mine/collect/place controls. 
4. **Disconnect** closes the socket and retains the local journal. **Save game** stores an explicitly separate shared save, and **Load shared save** in Peers restores it, with local material tokens and signed history. Pair files must still match the saved remote key. Do not share the identity JSON or set up public port forwarding.

The pairing and live UI are in active verification; do not publish or label the release as ready until actual native contact, disconnect/reconnect, exact saves and Mac desktop tests on the final revision pass.
