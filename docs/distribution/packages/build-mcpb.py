#!/usr/bin/env python3
"""Create the portable MCPB without rebuilding or replacing the released Blood server."""
import hashlib,json,os,tarfile,zipfile,stat,sys,pathlib
from pathlib import Path
root=Path(sys.argv[1]); out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
version='0.8.0';prefix=f'vloodx-v{version}'
expected={'linux-x64':'e01a193edc9534289853543ada9b8c3cae2758fd0a023a21d30d0a5c9d262051','macos-arm64':'d80da781e7ea757df9210d6e8ef099739b8f5f41993029a7b61dd8ee2a9d0a70'}
release_commit='8eda1367db323e0be6e712a37ed5449eaab466a3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files={}
meta={}
for target,digest in expected.items():
 path=root/f'{prefix}-{target}.tar.gz'
 if sha(path)!=digest:raise SystemExit(f'archive digest mismatch: {path.name}')
 with tarfile.open(path) as t:
  def read(name):
   m=t.getmember(f'{prefix}/{name}')
   if not m.isfile():raise SystemExit('not a regular file: '+name)
   return t.extractfile(m).read()
  manifest=json.loads(read('manifest.json'))
  assert manifest['version']==version and manifest['target']==target and manifest['source_commit']==release_commit and manifest['source_dirty'] is False
  binary=read('bin/vloodx-mcp');files[f'server/{target}/vloodx-mcp']=(binary,0o755)
  meta[target]={'archive_sha256':digest,'binary_sha256':hashlib.sha256(binary).hexdigest(),'manifest':manifest}
  for name in ['LICENSE','THIRD-PARTY-NOTICES.md']:
   data=read(name)
   if name in files:assert files[name][0]==data
   else:files[name]=(data,0o644)
launcher=b'''#!/bin/sh
set -eu
SELF_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
case "$(uname -s):$(uname -m)" in
  Linux:x86_64) target=linux-x64 ;;
  Darwin:arm64) target=macos-arm64 ;;
  *) printf '%s\\n' 'Vloodx 0.8.0 MCP bundle supports Linux x86_64 and macOS Apple Silicon only.' >&2; exit 64 ;;
esac
exec "$SELF_DIR/$target/vloodx-mcp" "$@"
'''
files['server/launch']=(launcher,0o755)
manifest={'manifest_version':'0.3','name':'vloodx','display_name':'Vloodx','version':version,'description':'Native physical voxel world engine for agents (pre-alpha).','long_description':'Local stdio MCP for Vloodx 0.8.0, written in Blood. Supports Linux x86_64 and macOS Apple Silicon. Inspect capabilities before executing world operations; only documented scopes are supported. This bundle contains the released native binaries, not Matter Lab.','author':{'name':'Enzo Vezzaro','url':'https://github.com/EnzoVezzaro'},'repository':{'type':'git','url':'https://github.com/EnzoVezzaro/vloodx'},'homepage':'https://enzovezzaro.github.io/vloodx/','documentation':'https://github.com/EnzoVezzaro/vloodx/blob/v0.8.0/agent/mcp/README.md','support':'https://github.com/EnzoVezzaro/vloodx/issues','icon':'icon.png','server':{'type':'binary','entry_point':'server/launch','mcp_config':{'command':'${__dirname}/server/launch','args':[]}},'tools_generated':True,'keywords':['voxel','simulation','developer-tools','blood','mcp'],'license':'MIT','compatibility':{'platforms':['darwin','linux']}}
files['manifest.json']=(json.dumps(manifest,indent=2).encode()+b'\n',0o644)
files['icon.png']=(Path(sys.argv[3]).read_bytes(),0o644)
files['PROVENANCE.json']=(json.dumps(meta,indent=2,sort_keys=True).encode()+b'\n',0o644)
files['README.md']=(b'# Vloodx 0.8.0 pre-alpha MCP bundle\n\nLocal native stdio server. Supports Linux x64 and Apple Silicon macOS only. No network service or extra engine/runtime. Import with a compatible MCPB client, consult the client security prompt and query vloodx_capabilities. The full SDK and CLI remain separate official release packages. This bundle is unsigned; normal host trust policy applies.\n',0o644)
package=out/f'{prefix}-native.mcpb'
with zipfile.ZipFile(package,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name,(data,mode) in sorted(files.items()):
  zi=zipfile.ZipInfo(name,(2026,12,30,0,0,0));zi.create_system=3;zi.external_attr=((stat.S_IFREG|mode)<<16);zi.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(zi,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
(out/'mcpb-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(out/'SHA256SUMS.mcpb.txt').write_text(sha(package)+'  '+package.name+'\n')
print(package,sha(package),package.stat().st_size)
