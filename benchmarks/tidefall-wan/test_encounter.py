"""Two outbound native clients with independently owned dry Earth state."""
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

binary = str(Path(sys.argv[1]).resolve())
grid = str(Path(sys.argv[2]).resolve())
other = str(Path(sys.argv[3]).resolve())

def round_trip(mode, charts, directory):
    relay = subprocess.Popen([binary, "relay"], stdout=subprocess.PIPE, text=True)
    clients = []
    try:
        assert relay.stdout.readline().strip() == "ready"
        for i in range(2):
            path = directory / f"client{i}.save"
            clients.append(subprocess.Popen([binary, mode[i], charts[i], str(path)],
                                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
        results = []
        for client in clients:
            out, err = client.communicate(timeout=35)
            assert client.returncode == 0, (client.returncode, out, err)
            results.append(out.strip())
        assert relay.wait(timeout=3) == 0
        return results
    finally:
        for p in [relay, *clients]:
            if p.poll() is None:
                p.kill()
                p.wait()

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    success = base / "success"; success.mkdir()
    results = [json.loads(s) for s in round_trip(["encounter", "encounter"], [grid, grid], success)]
    assert {r["actor"] for r in results} == {0, 1}
    assert results[0]["digest"] == results[1]["digest"]
    assert results[0]["total"] == results[1]["total"]
    assert all(r["event_count"] == 2 and r["accepted"] == 1 and r["held"] == 1 for r in results)
    assert (success / "client0.save").read_bytes() == (success / "client1.save").read_bytes()
    # Independent OpenSSL RFC8410 Ed25519 verification of the exact durable
    # Blood-generated event body. Public keys only; no user or fixture seed.
    saved = json.loads((success / "client0.save").read_text())
    for index, event in enumerate(saved["events"]):
        public_der = bytes.fromhex("302a300506032b6570032100" + saved[f"key{index}"])
        message = json.dumps(event["body"], separators=(",", ":"), ensure_ascii=False).encode()
        signature = base64.b64decode(event["signature_b64"], validate=True)
        key_file = base / "ed25519-public.der"; key_file.write_bytes(public_der)
        msg_file = base / "event.json"; msg_file.write_bytes(message)
        sig_file = base / "event.sig"; sig_file.write_bytes(signature)
        command = ["openssl", "pkeyutl", "-verify", "-pubin", "-keyform", "DER", "-inkey", str(key_file),
                   "-rawin", "-in", str(msg_file), "-sigfile", str(sig_file)]
        assert subprocess.run(command, capture_output=True).returncode == 0
        sig_file.write_bytes(bytes([signature[0] ^ 1]) + signature[1:])
        assert subprocess.run(command, capture_output=True).returncode != 0
    far = base / "far"; far.mkdir()
    assert round_trip(["encounter", "unrelated"], [grid, grid], far) == ["NO ENCOUNTER"] * 2
    assert not list(far.iterdir())
    different = base / "different"; different.mkdir()
    assert round_trip(["encounter", "encounter"], [grid, other], different) == ["NO ENCOUNTER"] * 2
    assert not list(different.iterdir())
    print(json.dumps({"clients": results, "different_region_rejected": True,
                      "different_chart_rejected": True, "local_checkpoint_equal": True,
                      "openssl_durable_event_parity": True,
                      "scope": "loopback relay only"}))
