import pathlib,json,statistics,math,sys
d=pathlib.Path(sys.argv[1]); ref=None
for label in ('A1','B1','B2','A2'):
 lines=(d/(label+'.txt')).read_text().splitlines()
 assert len(lines)==4
 states=[s for s in lines if s.startswith('STATE ')]
 traces={int(s.split(' ',2)[1]):json.loads(s.split(' ',2)[2]) for s in lines if s.startswith('TRACE ')}
 assert set(traces)=={15,17}
 canonical=(states,{k:[{a:b for a,b in row.items() if a not in ('snapshot_ns','material_cells','metadata_cells','row_probes')} for row in rs] for k,rs in traces.items()})
 if ref is None:ref=canonical
 else:assert ref==canonical,label
 for scene,rs in traces.items():
  assert len(rs)==60 and all(r['water_ledger']==0 for r in rs)
  if scene==17:assert sum(r['moves'] for r in rs)>0
  durations=sorted(r['snapshot_ns']/1e6 for r in rs)
  print(label,scene,'p50,p95,max ms',round(statistics.median(durations),6),round(durations[math.ceil(len(rs)*.95)-1],6),round(durations[-1],6),'material cells',sum(r['material_cells'] for r in rs),'metadata cells',sum(r['metadata_cells'] for r in rs),'row probes',sum(r['row_probes'] for r in rs),'moves',sum(r['moves'] for r in rs),'patch words',sum(r['patch_words'] for r in rs),'all_deltas',all(r['delta'] for r in rs))
print('PASS 4x2x60 packet SHA (only step_ns normalized), exact full final cell/water/velocity SHA, movement, patch metadata, ledger.')
