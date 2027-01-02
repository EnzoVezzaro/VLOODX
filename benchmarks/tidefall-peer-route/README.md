# Experimental regional peer routing

Three independent native Blood processes demonstrate direct discovery across a peer's address directory. The unrelated bootstrap peer has no terrain, inventory, chat or world state. Two clients request signed same-region candidates and establish reciprocal authenticated direct contact after the bootstrap listener closes. The fixture uses loopback only; no claim is made about Internet reachability, NAT traversal or 500 simultaneous game clients.

The local run completed in 0.283 s. Both endpoint clients exchanged 1,524 bytes directly. The bootstrap exchanged 3,513 bytes of address lookup traffic and no world data. See receipt.jsonl for the native results.

The current bounded experimental directory preserves a replay watermark per identity and will refuse new identities once its 512 slots fill, even after expiration. Capacity turnover, fair bounded routing, durable identity and cross-network reachability remain required before desktop production activation.
