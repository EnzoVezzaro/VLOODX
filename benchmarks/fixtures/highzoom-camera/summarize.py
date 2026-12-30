#!/usr/bin/env python3
import json,sys,math,statistics
for path in sys.argv[1:]:
 print(path)
 for line in open(path):
  if not line.startswith('TRACE '):
   if line.startswith(('FIXTURE ','STATE ')): print(line.rstrip())
   continue
  _,zoom,s=line.split(' ',2); rows=json.loads(s); assert len(rows)==60 and [r['tick'] for r in rows]==list(range(32,92)) and all(r['water_ledger']==0 for r in rows)
  summary={}
  for name in ['solver_ns','raster_ns','total_ns']:
   vals=sorted(r[name]/1e6 for r in rows)
   summary[name]={'p50':statistics.median(vals),'p95':vals[math.ceil(len(vals)*.95)-1],'p99':vals[math.ceil(len(vals)*.99)-1],'max':max(vals)}
  print(json.dumps({'zoom':zoom,'ms':summary,'under_16_667ms':sum(r['total_ns']<=16666667 for r in rows),'under_8_333ms':sum(r['total_ns']<=8333333 for r in rows),'actual_workers':sorted(set(r['workers'] for r in rows)), 'live_range':[min(r['live'] for r in rows),max(r['live'] for r in rows)],'water_tags_range':[min(r['water_tags'] for r in rows),max(r['water_tags'] for r in rows)]},sort_keys=True))
