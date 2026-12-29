#!/usr/bin/env python3
"""Verify the engine-language boundary, not physics correctness.

The product's physical state, integrators, contacts, natural material models,
raster, native SDK exports and stdio MCP implementation live in Blood source.
C hosts, Python transport/tests, and browser presentation do not own physics.
"""
from pathlib import Path
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
files=sorted(p for p in (ROOT/"src").rglob("*") if p.is_file())
files+=sorted(ROOT.glob("physics*.blood"))
assert files, "No native engine source"
assert all(p.suffix==".blood" and not p.is_symlink() for p in files), "Non-Blood or symlinked source in core"
manifest=(ROOT/"package.blood").read_text()
dep_sources=re.findall(r'\bsource:\s*\.([A-Za-z]+)',manifest)
assert dep_sources and set(dep_sources)=={"Blood"}, "Non-native dependency source"
assert not re.search(r'\b(?:extern\s+fn|dlopen|@extern)\b', "\n".join(p.read_text() for p in files)), "Unreviewed foreign simulation entrypoint"
required=["voxel.blood","voxel_cube_bodies.blood","contact3d.blood","particle_fluid.blood","voxel_climate.blood","mixed_world.blood","voxel_raster.blood","sdk.blood","mcp_server.blood","world_replay.blood","voxel_checkpoint.blood"]
assert all((ROOT/"src"/name).is_file() for name in required), "Missing native module"
hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
print(json.dumps({"native_blood_files":len(files),"dependency_sources":dep_sources,"source_manifest_sha256":hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest(),"core_boundary":"Blood native; adapters are presentation/transport/host only"},indent=2))
