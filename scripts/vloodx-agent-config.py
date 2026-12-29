#!/usr/bin/env python3
"""Explicit user-local MCP registration with conflict detection and ownership receipt."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

def fail(message):
    raise SystemExit(message)

action, client, server, source = sys.argv[1:]
if client not in {"codex", "claude"} or action not in {"setup", "teardown"}:
    fail("Choose setup|teardown codex|claude.")
if not shutil.which(client):
    fail(f"{client} CLI unavailable; use vloodx-agent config for manual setup.")
home = Path.home()
if client == "codex":
    try:
        import tomllib
    except ImportError:
        fail("Codex setup/teardown requires Python 3.11+; use manual MCP config instead.")
    config = Path(os.environ.get("CODEX_HOME", home / ".codex")).expanduser() / "config.toml"
    skill = home / ".agents/skills/vloodx-integrate"
    key = "mcp_servers"
    add = [client, "mcp", "add", "vloodx", "--", server]
    remove = [client, "mcp", "remove", "vloodx"]
else:
    if os.environ.get("CLAUDE_CONFIG_DIR"):
        fail("Custom Claude config location: use manual MCP config to avoid modifying the wrong scope.")
    config = home / ".claude.json"
    skill = home / ".claude/skills/vloodx-integrate"
    key = "mcpServers"
    add = [client, "mcp", "add", "--scope", "user", "vloodx", "--", server]
    remove = [client, "mcp", "remove", "--scope", "user", "vloodx"]

def entry():
    if config.is_symlink():
        fail("Refusing symlinked client configuration; use manual setup.")
    if not config.exists():
        return None
    try:
        with config.open("rb") as f:
            data = tomllib.load(f) if client == "codex" else json.load(f)
        return data.get(key, {}).get("vloodx")
    except (ValueError, AttributeError, OSError):
        fail("Client configuration cannot be safely interpreted; use manual setup.")

def fingerprint(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()

def invoke(command):
    try:
        subprocess.run(command, check=True, timeout=30)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        fail("Client MCP command failed; inspect its output and use manual configuration if necessary.")

# Receipts contain only a digest of our registration, never user credentials.
state = Path(os.environ.get("XDG_STATE_HOME", home / ".local/state")) / "vloodx"
receipt = state / f"{client}-mcp.json"
if action == "setup":
    if entry() is not None or receipt.exists() or receipt.is_symlink():
        fail("A vloodx registration or receipt already exists; preserve it or remove it explicitly.")
    if not Path(server).is_file() or not os.access(server, os.X_OK):
        fail("Native MCP executable unavailable; run vloodx-agent doctor.")
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if state.is_symlink():
        fail("Refusing symlinked Vloodx state directory.")
    # Preserve project/local/plugin registrations as well. Never inspect or
    # print the returned configuration, which may contain environment secrets.
    probe = subprocess.run([client, "mcp", "get", "vloodx"], capture_output=True, timeout=20)
    if probe.returncode == 0:
        fail("An accessible vloodx registration already exists; use manual setup.")
    # An arbitrary CLI failure is not evidence of absence. Fail closed;
    # unknown client output or version differences require manual setup.
    response=(probe.stdout+probe.stderr).decode("utf-8","replace").lower()
    if "vloodx" not in response or not ("no mcp server" in response or "not found" in response):
        fail("Client could not confirm that vloodx is absent; use manual setup.")
    # The client CLI is the sole writer of its configuration. Ensure the
    # expected local user record was actually created before recording ownership.
    invoke(add)
    record = entry()
    if not isinstance(record, dict) or record.get("command") != server or record.get("args", []) != []:
        fail("Registration could not be verified; inspect the client configuration manually.")
    with receipt.open("x") as f:
        os.chmod(receipt, 0o600)
        json.dump({"config": str(config.absolute()), "command": server, "fingerprint": fingerprint(record)}, f)
    if skill.exists() or skill.is_symlink():
        print(f"Existing skill preserved: {skill}")
    else:
        skill.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, skill)
    print(f"Vloodx MCP registered; skill location: {skill}")
else:
    if receipt.is_symlink() or not receipt.is_file():
        fail("No Vloodx-owned registration receipt; remove manually if appropriate.")
    try:
        owned = json.loads(receipt.read_text())
    except (ValueError, OSError):
        fail("Unreadable registration receipt; refusing removal.")
    record = entry()
    if (owned.get("config") != str(config.absolute()) or owned.get("command") != server
            or not isinstance(record, dict) or record.get("command") != server
            or owned.get("fingerprint") != fingerprint(record)):
        fail("Registration changed or belongs to another version; refusing removal.")
    invoke(remove)
    if entry() is not None:
        fail("Removal could not be verified; registration receipt preserved.")
    receipt.unlink()
    print("Vloodx MCP registration removed. Existing skills and installed runtime preserved.")
