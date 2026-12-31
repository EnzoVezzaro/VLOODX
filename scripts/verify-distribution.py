#!/usr/bin/env python3
"""Test the actual versioned archive and installer against an isolated local prefix."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import ctypes as C

repo=Path(__file__).resolve().parents[1]
archive=Path(sys.argv[1]).resolve()
m=re.fullmatch(r"vloodx-(v\d+\.\d+\.\d+)-(macos-arm64|linux-x64)\.tar\.gz",archive.name)
assert m
version,target=m.groups()
checksum=archive.with_suffix(archive.suffix+".sha256")
assert checksum.read_text().split()==[hashlib.file_digest(archive.open("rb"),"sha256").hexdigest(),archive.name]
with tempfile.TemporaryDirectory(prefix="vloodx-distribution-smoke-") as tmp:
    tmp=Path(tmp)
    home=tmp/"home"; home.mkdir(); (home/".codex").mkdir()
    prefix=tmp/"local install"
    assets=tmp/"assets"; assets.mkdir()
    fake=tmp/"downloader"; fake.mkdir()
    # Substitute only the downloader in this test. The real installer still
    # verifies SHA, extracts, validates the actual CLI, and updates links.
    curl=fake/"curl"
    curl.write_text('#!/bin/sh\nset -eu\nwhile [ "$#" -gt 0 ]; do case "$1" in https://github.com/EnzoVezzaro/vloodx/releases/download/*) url="$1";; -o) shift; out="$1";; esac; shift; done\ncp "$TEST_ASSETS/${url##*/}" "$out"\n')
    curl.chmod(0o755)
    installed_archive=assets/archive.name
    shutil.copyfile(archive,installed_archive)
    sums=assets/f"vloodx-{version}-SHA256SUMS.txt"
    sums.write_text(checksum.read_text())
    env=dict(os.environ, HOME=str(home), CODEX_HOME=str(home/".codex"), XDG_STATE_HOME=str(home/".state"),
             VLOODX_PREFIX=str(prefix), VLOODX_VERSION=version, TEST_ASSETS=str(assets), PATH=f"{fake}:{os.environ['PATH']}")
    def run(args,ok=True,**kwargs):
        r=subprocess.run([str(a) for a in args],env=env,cwd=tmp,capture_output=True,text=True,timeout=120,**kwargs)
        assert (r.returncode==0)==ok,(args,r.returncode,r.stdout,r.stderr)
        return r.stdout
    # Existing unrelated files and link targets must be preserved.
    (prefix/"bin").mkdir(parents=True)
    unrelated=prefix/"bin/vloodx"
    unrelated.write_text("unrelated")
    run(["bash",repo/"scripts/install.sh"],ok=False)
    assert unrelated.read_text()=="unrelated"
    unrelated.unlink()
    # Corrupt download rejected before publication.
    sums.write_text("0"*64+"  "+archive.name+"\n")
    run(["bash",repo/"scripts/install.sh"],ok=False)
    assert not (prefix/"share/vloodx"/version).exists()
    sums.write_text(checksum.read_text())
    # Valid matching checksum is not sufficient to justify unsafe archive paths.
    with tarfile.open(installed_archive,"w:gz") as t:
        info=tarfile.TarInfo(f"vloodx-{version}/../../escape")
        data=b"must not escape";info.size=len(data)
        t.addfile(info,io.BytesIO(data))
    sums.write_text(hashlib.file_digest(installed_archive.open("rb"),"sha256").hexdigest()+"  "+archive.name+"\n")
    run(["bash",repo/"scripts/install.sh"],ok=False)
    assert not (tmp/"escape").exists() and not (prefix/"share/vloodx"/version).exists()
    with tarfile.open(installed_archive,"w:gz") as t:
        info=tarfile.TarInfo(f"vloodx-{version}/bin/link")
        info.type=tarfile.SYMTYPE
        info.linkname="../../../../escape"
        t.addfile(info)
    sums.write_text(hashlib.file_digest(installed_archive.open("rb"),"sha256").hexdigest()+"  "+archive.name+"\n")
    run(["bash",repo/"scripts/install.sh"],ok=False)
    assert not (prefix/"share/vloodx"/version).exists()
    shutil.copyfile(archive,installed_archive);sums.write_text(checksum.read_text())
    run(["bash",repo/"scripts/install.sh"])
    dest=prefix/"share/vloodx"/version
    manifest=json.loads((dest/"manifest.json").read_text())
    assert manifest["version"]==version[1:] and manifest["target"]==target and manifest["abi_version"]==1
    assert manifest["schema"]==1 and re.fullmatch(r"[a-f0-9]{40}",manifest["source_commit"])
    if os.environ.get("GITHUB_ACTIONS")=="true": assert manifest["source_dirty"] is False
    cli=prefix/"bin/vloodx"; agent=prefix/"bin/vloodx-agent"; server=prefix/"bin/vloodx-mcp"
    assert json.loads(run([cli,"doctor"]))["version"]==version[1:]
    world=json.loads(run([cli,"world"],input=(dest/"examples/cli/world-request.json").read_text()))
    assert world["contract"]["tick"]==5 and world["checkpoint"]
    resumed=json.loads(run([cli,"world"],input=json.dumps({"checkpoint":world["checkpoint"],"commands":[{"op":"step","steps":1}]})))
    assert resumed["contract"]["tick"]==6
    print("PASS installed headless native CLI world batch and checkpoint continuation.")
    config=json.loads(run([agent,"config"]))
    assert Path(config["mcpServers"]["vloodx"]["command"]).resolve()==(dest/"bin/vloodx-mcp").resolve()
    # A real packaged native stdio server responds to generic ordinary world
    # requests and exits cleanly when its client's stdin closes.
    request=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"distribution-smoke","version":"1"}}},
             {"jsonrpc":"2.0","method":"notifications/initialized"},
             {"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}},
             {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"create","width":8,"depth":8,"height":8}}},
             {"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"put","x":2,"y":2,"z":3,"material":2}}},
             {"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"step","steps":2}}},
             {"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"vloodx_regionized","arguments":{"op":"status"}}},
             {"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"vloodx_capabilities","arguments":{}}},
             {"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"create","width":8,"depth":8,"height":8}}},
             {"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"shallow_create_pool","obstacle":False}}},
             {"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"shallow_report"}}}]
    camera=dict(width=3,height=3,origin_x_m=0.,origin_y_m=.875,origin_z_m=.875,forward_x=1.,forward_y=0.,forward_z=0.,up_x=0.,up_y=0.,up_z=1.,vertical_fov_deg=60.,near_m=0.,far_m=4.)
    request.extend([{"jsonrpc":"2.0","id":11,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"create","width":8,"depth":8,"height":8}}},
                    {"jsonrpc":"2.0","id":12,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"configure_grid","edge_dmm":2500,"gravity_mm":9810}}},
                    {"jsonrpc":"2.0","id":13,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"put","x":2,"y":3,"z":3,"material":4}}},
                    {"jsonrpc":"2.0","id":14,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"perspective_frame","perspective":camera}}},
                    {"jsonrpc":"2.0","id":15,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"perspective_pick","perspective":camera,"pixel":{"x":1,"y":1}}}},
                    {"jsonrpc":"2.0","id":16,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"create","width":8,"depth":8,"height":8}}},
                    {"jsonrpc":"2.0","id":17,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"shallow_create_hydrostatic_pool","hydrostatic_case_id":1}}},
                    {"jsonrpc":"2.0","id":18,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"shallow_hydrostatic_body"}}}])
    out=run([server],input="\n".join(map(json.dumps,request))+"\n")
    replies={r["id"]:r for r in map(json.loads,out.splitlines()) if "id" in r}
    assert replies[1]["result"]["serverInfo"]["version"]==version[1:]
    expected_tools={"vloodx_simulate","vloodx_world","vloodx_journal","vloodx_microcells","vloodx_rigid","vloodx_mixed","vloodx_hydro","vloodx_thermal","vloodx_materials","vloodx_capabilities","vloodx_chunks","vloodx_cuboid","vloodx_xpbd","vloodx_oriented","vloodx_stream","vloodx_regionized","vloodx_seeded"}
    assert {t["name"] for t in replies[2]["result"]["tools"]}==expected_tools
    print(run([sys.executable,repo/"scripts/verify-seeded-mcp.py","--server",server,"--sdk",dest/"lib"/("libvloodx.so" if target=="linux-x64" else "libvloodx.dylib")]).strip())
    assert replies[6]["result"]["structuredContent"]=={"active":False}
    assert {t["tool"] for t in replies[7]["result"]["structuredContent"]["tools"]}==expected_tools
    assert all(not replies[i]["result"].get("isError") for i in (3,4,5,6,7,8,9,10))
    assert replies[9]["result"]["structuredContent"]["wet_cells"]==9
    assert replies[10]["result"]["structuredContent"]["volume_q"]==2304
    assert all(not replies[i]["result"].get("isError") for i in range(11,19))
    schema=next(t["inputSchema"] for t in replies[2]["result"]["tools"] if t["name"]=="vloodx_world")
    assert len(schema["properties"]["op"]["enum"])==len(set(schema["properties"]["op"]["enum"]))==94
    assert {"perspective_frame","perspective_pick","grid_put_batch","grid_put_batch_status","shallow_create_hydrostatic_pool","shallow_hydrostatic_body","owned_oriented_bond_components"}<=set(schema["properties"]["op"]["enum"])
    assert schema["properties"]["hydrostatic_case_id"]=={"type":"integer","minimum":0,"maximum":3}
    assert replies[18]["result"]["structuredContent"]["physics"]["id"]==34 and replies[18]["result"]["structuredContent"]["physics"]["water_volume_q"]==128
    frame=replies[14]["result"]["structuredContent"];hit=replies[15]["result"]["structuredContent"]["hit"]
    assert frame["tick"]==0 and frame["samples"][4]["owner_id"]==hit["owner_id"]=="1" and hit["depth_m"]==.5 and hit["distance_m"]==.5
    assert frame["samples"][4]["material"]==hit["material"]==4
    # Real external host linked to the *installed* dynamic library/header.
    ext="so" if target=="linux-x64" else "dylib"
    lib=C.CDLL(str(dest/"lib"/f"libvloodx.{ext}"))
    lib.blood_thread_enter.restype=C.c_int
    lib.vloodx_sdk_version.restype=C.c_uint32
    lib.vloodx_sdk_capabilities.restype=C.c_uint64
    assert lib.blood_thread_enter()==0
    try:
        assert lib.vloodx_sdk_version()==manifest["abi_version"]
        assert lib.vloodx_sdk_capabilities()==manifest["capabilities"]==(1<<40)-1
        header=(dest/"include/vloodx-sdk.h").read_text()
        for symbol in ("vloodx_regionized_prepare","vloodx_session_regionized_open","vloodx_regionized_snapshot","vloodx_regionized_pose","vloodx_regionized_advance","vloodx_regionized_merge_prepare","vloodx_regionized_merge_commit","vloodx_regionized_checkpoint","vloodx_session_regionized_retire","vloodx_session_regionized_load"):
            assert symbol+"(" in header and getattr(lib,symbol)
        for symbol in ("vloodx_session_shallow_pool_create","vloodx_session_shallow_migrate","vloodx_world_shallow_snapshot","vloodx_world_shallow_cell","vloodx_world_shallow_pick","vloodx_world_shallow_report","vloodx_world_shallow_remove_water","vloodx_world_shallow_lift_static"):
            assert symbol+"(" in header and getattr(lib,symbol)
        for symbol in ("vloodx_world_perspective_supported","vloodx_world_perspective_render","vloodx_world_perspective_pick"):
            assert symbol+"(" in header and getattr(lib,symbol)
        for symbol in ("vloodx_session_shallow_hydrostatic_pool_create","vloodx_world_shallow_hydrostatic_body"):
            assert symbol+"(" in header and getattr(lib,symbol)
        for symbol in ("vloodx_oriented_bond_components_v1","vloodx_world_owned_oriented_bond_components_v1"):
            assert symbol+"(" in header and getattr(lib,symbol)
        assert (dest/"docs/NATIVE-ORIENTED-CONNECTOR-FAILURE.md").is_file()
        assert "owned_oriented_bond_components" in (dest/"agent/skills/vloodx-integrate/SKILL.md").read_text()
        assert (dest/"docs/NATIVE-SHALLOW-HYDROSTATIC-HOST.md").is_file()
        assert "shallow_create_hydrostatic_pool" in (dest/"agent/skills/vloodx-integrate/SKILL.md").read_text()
        assert (dest/"docs/NATIVE-SHALLOW-HOST.md").is_file()
        assert "shallow_create_pool" in (dest/"agent/skills/vloodx-integrate/SKILL.md").read_text()
        assert (dest/"docs/NATIVE-REGIONIZED-HOST.md").is_file()
        assert "vloodx_regionized" in (dest/"agent/skills/vloodx-integrate/SKILL.md").read_text()
    finally:
        lib.blood_thread_leave()
    consumer=dest/"smoke-native-consumer"
    rpath="@loader_path/lib" if target=="macos-arm64" else "$ORIGIN/lib"
    run([os.environ.get("CC","cc"),"-std=c11","-I"+str(dest/"include"),dest/"examples/sdk/native_consumer.c","-L"+str(dest/"lib"),"-lvloodx","-Wl,-rpath,"+rpath,"-o",consumer])
    run([consumer])
    perspective_consumer=dest/"smoke-native-perspective"
    run([os.environ.get("CC","cc"),"-std=c11","-I"+str(dest/"include"),dest/"examples/sdk/perspective_consumer.c","-L"+str(dest/"lib"),"-lvloodx","-Wl,-rpath,"+rpath,"-o",perspective_consumer])
    run([perspective_consumer])
    seeded_consumer=dest/"smoke-native-seeded"
    run([os.environ.get("CC","cc"),"-std=c11","-I"+str(dest/"include"),dest/"examples/sdk/seeded_consumer.c","-L"+str(dest/"lib"),"-lvloodx","-Wl,-rpath,"+rpath,"-o",seeded_consumer])
    run([seeded_consumer])
    # Re-running for the active version is an idempotent no-op that leaves it untouched.
    before=sorted(str(p.relative_to(dest)) for p in dest.rglob("*"))
    assert "already installed" in run(["bash",repo/"scripts/install.sh"])
    assert cli.is_symlink() and dest.exists() and sorted(str(p.relative_to(dest)) for p in dest.rglob("*"))==before
    # The actual available Codex CLI can be tested safely using a temporary
    # HOME/CODEX_HOME and no messages/model/network use. Never touch user config.
    if shutil.which("codex"):
        existing_skill=home/".agents/skills/vloodx-integrate"
        existing_skill.mkdir(parents=True)
        sentinel=existing_skill/"SKILL.md"
        sentinel.write_text("existing user skill")
        run([agent,"setup","codex"])
        run([agent,"setup","codex"],ok=False)
        receipt=home/".state/vloodx/codex-mcp.json"
        assert receipt.is_file()
        cfg=home/".codex/config.toml"
        original=cfg.read_text()
        installed_command=config["mcpServers"]["vloodx"]["command"]
        assert installed_command in original
        cfg.write_text(original.replace(installed_command,installed_command+"-edited"))
        run([agent,"teardown","codex"],ok=False)
        assert receipt.exists() and cfg.read_text()!=original
        cfg.write_text(original)
        run([agent,"teardown","codex"])
        assert not receipt.exists() and sentinel.read_text()=="existing user skill"
        run([agent,"teardown","codex"],ok=False)
        print("PASS installed native Codex MCP opt-in registration and receipt-owned teardown (isolated HOME).")
    else:
        print("SKIP real Codex CLI registration: client not installed; native stdio lifecycle passed.")
    print("PASS verified package checksum/manifest, unrelated-file preservation, bad checksum and traversal rejection, native staged install, actual CLI/MCP/linked SDK, idempotent reinstall.")
