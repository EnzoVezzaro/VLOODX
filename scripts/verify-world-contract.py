#!/usr/bin/env python3
"""Actual per-world native C/MCP capability discovery and stale-edit guard."""
import ctypes as C
import json
from pathlib import Path
import subprocess
import sys
root=Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32=C.c_uint32,C.c_uint64,C.c_int32
def bind(n,r,*a):
 f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
configure=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
resize=bind('vloodx_world_resize_blocks',u32,u64,u32)
migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
destroy=bind('vloodx_world_destroy',u32,u64)
contract=bind('vloodx_world_contract',u64,u64,C.POINTER(u64),C.c_size_t)
keys=('kind','operations','native_hz','tick','matter_count','grid_cells','solid_body_limit','liquid_parcel_limit')
def get(h):
 s=(u64*2)(41,42)
 assert contract(h,s,2)==8 and list(s)==[41,42]
 a=(u64*8)();assert contract(h,a,8)==8
 return dict(zip(keys,a))
def world(i,op,**args):return {'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':'vloodx_world','arguments':{'op':op,**args}}}
init=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'world-contract','version':'1'}}},{'jsonrpc':'2.0','method':'notifications/initialized'}]
req=init+[world(2,'create',width=8,depth=8,height=8),world(3,'configure_grid',edge_dmm=2500,gravity_mm=9810),world(4,'put',x=2,y=2,z=1,material=4),world(5,'world_contract'),world(6,'resize_blocks',edge_dmm=1250),world(7,'world_contract'),world(8,'put',x=0,y=0,z=0,material=4),world(9,'world_contract'),world(10,'create',width=8,depth=8,height=8),world(11,'configure_grid',edge_dmm=2000,gravity_mm=9810),world(12,'put',x=2,y=2,z=1,material=4),world(13,'put',x=5,y=5,z=2,material=3),world(14,'migrate_mixed',edge_dmm=1000),world(15,'world_contract')]
out=subprocess.run([root/'build/vloodx-mcp'],input='\n'.join(map(json.dumps,req))+'\n',text=True,capture_output=True,check=True,timeout=30)
r={x.get('id'):x['result'] for x in map(json.loads,out.stdout.splitlines()) if 'result' in x}
assert r[8]['isError']
assert enter()==0
h=0
try:
 h=create(8,8,8);assert h and configure(h,2500,9810)==1 and put(h,2,2,1,4)==1
 grid=get(h);assert grid==r[5]['structuredContent'] and grid['kind']==1 and grid['grid_cells']==512
 assert resize(h,1250)==1
 dry=get(h);assert dry==r[7]['structuredContent']==r[9]['structuredContent'] and dry['kind']==2 and dry['grid_cells']==0 and dry['operations']&1==0 and dry['tick']==0
 assert put(h,0,0,0,4)==0 and get(h)==dry
 assert destroy(h)==1;h=0
 h=create(8,8,8);assert h and configure(h,2000,9810)==1 and put(h,2,2,1,4)==1 and put(h,5,5,2,3)==1 and migrate(h,1000)==1
 mixed=get(h);assert mixed==r[15]['structuredContent'] and mixed['kind']==3 and mixed['native_hz']==120 and mixed['operations']&32 and mixed['grid_cells']==0
 print('PASS native C/MCP per-world capability contract and stale grid edit rejection: '+json.dumps({'grid':grid,'dry':dry,'mixed':mixed}))
finally:
 if h:assert destroy(h)==1
 leave()
