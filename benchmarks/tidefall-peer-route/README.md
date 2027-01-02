# Experimental regional peer routing

Three independent native Blood processes demonstrate direct discovery across a peer's address directory. The unrelated bootstrap peer has no terrain, inventory, chat or world state. Two clients request signed same-region candidates and establish reciprocal authenticated direct contact after the bootstrap listener closes. The fixture uses loopback only; no claim is made about Internet reachability, NAT traversal or 500 simultaneous game clients.

The local run completed in 0.283 s. Both endpoint clients exchanged 1,524 bytes directly. The bootstrap exchanged 3,513 bytes of address lookup traffic and no world data. See receipt.jsonl for the native results.

Registration v2 binds the original advertisement and lookup to a fresh signed nonce. After all records age out, the shard can accept new identities without renewing an old signed packet; a shard full of live records refuses new admissions. The native test covers 700 historical identities, replay, live-full refusal and fair bounded replies. The separate native three-process v2 receipt records 3,825 bytes of address traffic, unchanged direct transfer of 1,524 bytes per endpoint and zero world data at the unrelated bootstrap. See receipt-v2.jsonl. Cross-network reachability and production desktop integration still remain open.
