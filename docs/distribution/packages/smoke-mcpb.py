import json,zipfile,tempfile,pathlib,subprocess,os,sys,hashlib
p=pathlib.Path(sys.argv[1]).resolve()
assert hashlib.sha256(p.read_bytes()).hexdigest()=='c9d4293174a1e87fc84f1fddfa9f49bc3561f92e644850fb040f11552fbcc4c4', 'not the exact audited v0.8.0 bundle'
with tempfile.TemporaryDirectory(prefix='vloodx mcpb smoke ') as d:
 root=pathlib.Path(d)
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for i in z.infolist():
   f=root/i.filename;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(i));f.chmod((i.external_attr>>16)&0o777)
 meta=json.loads((root/'PROVENANCE.json').read_text())
 for target,m in meta.items():assert hashlib.sha256((root/'server'/target/'vloodx-mcp').read_bytes()).hexdigest()==m['binary_sha256']
 def msg(i,method,params=None):return dict(jsonrpc='2.0',id=i,method=method,params=params or {})
 req=[msg(1,'initialize',dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='vloodx-mcpb-smoke',version='1.0'))),dict(jsonrpc='2.0',method='notifications/initialized'),msg(2,'tools/list'),msg(3,'tools/call',dict(name='vloodx_capabilities',arguments={})),msg(4,'tools/call',dict(name='vloodx_world',arguments=dict(op='create',width=8,depth=8,height=8))),msg(5,'tools/call',dict(name='vloodx_world',arguments=dict(op='put',x=2,y=2,z=3,material=2))),msg(6,'tools/call',dict(name='vloodx_world',arguments=dict(op='step',steps=3))),msg(7,'tools/call',dict(name='vloodx_world',arguments=dict(op='inspect',x=2,y=2,z=0)))]
 proc=subprocess.run([str(root/'server/launch')],input='\n'.join(map(json.dumps,req))+'\n',text=True,capture_output=True,timeout=30,cwd='/tmp')
 assert proc.returncode==0,(proc.returncode,proc.stderr)
 res={x['id']:x for x in map(json.loads,proc.stdout.splitlines()) if 'id'in x}
 assert len(res)==7
 assert all('error' not in x and not x.get('result',{}).get('isError') for x in res.values()),res
 assert res[1]['result']['serverInfo']['name']=='vloodx'
 tools=res[2]['result']['tools']; assert len(tools)==16
 print('initialize',res[1]['result']['serverInfo'],'tools',len(tools))
 for i in [3,4,5,6,7]:
  c=res[i]['result']; print(i,json.dumps(c)[:1000])
 assert res[1]['result']['serverInfo']['version']=='0.8.0'; assert res[7]['result']['structuredContent']['id']==1 and res[7]['result']['structuredContent']['material']==2
 print('PASS: extracted with executable permissions; native Linux stdout is JSON-RPC; capabilities and create/put/step/inspect verified.')
