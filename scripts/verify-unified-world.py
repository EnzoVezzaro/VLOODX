"""One natural, benign coastal world exercising multiple native subsystems without reset."""
import sys, json, hashlib, pathlib
sys.path.insert(0,"studio")
from serve import NativeLab
lab=NativeLab()
out={}
def cmd(op,**kw):return lab.command({"op":op,**kw})["state"]
def inspect(x,y,z):return cmd("inspect",x=x,y=y,z=z)
def snap():return cmd("snapshot")
def dims(s):return [s[k] for k in ("width","depth","height","cell_mm")]
def ledger(s):
 e=s["environment"]
 return e["supply_nl"]-e["air_nl"]-e["soil_nl"]-e["retained_nl"]-e["removed_soil_nl"]-e["runoff_cells"]*15625000000
def quadrants(raw,stride,w,d):
 return sorted(set(int(c%w>=w/2)+2*int(c//w>=d/2) for c in raw[::stride]))
def check(label,fn):
 try:
  out[label]={"pass":True,"result":fn()}
 except Exception as e:
  out[label]={"pass":False,"error":str(e) or repr(e)}
 print(label,json.dumps(out[label]),flush=True)
 return out[label]["pass"]
try:
 initial=cmd("reset",scenario=12,divisions=4)
 out["initial"]={"dimensions":dims(initial),"occupied":initial["occupied"],"tick":initial["tick"]}
 print("initial",out["initial"],flush=True)
 def hand():
  top=inspect(2,2,9); assert top["material"]!=0
  s=cmd("paint",x=2,y=2,z=10,material=4); ident=inspect(2,2,10)["id"]; assert ident>0 and s["occupied"]==initial["occupied"]+1
  q=cmd("release",x=2,y=2,z=10,id=ident,dx=0,dy=-9400,reach=0,turn=0)
  assert q["z"]==20 and q["id"]==ident
  held=inspect(2,2,20); assert held["id"]==ident and held["vz"]==0
  s=cmd("step",steps=1); assert inspect(2,2,20)["vz"]<0
  for _ in range(16):s=cmd("step",steps=5)
  landed=inspect(2,2,10)
  assert landed["id"]==ident and landed["vz"]==0,(landed,ident)
  assert dims(s)==dims(initial) and s["occupied"]==initial["occupied"]+1
  return {"id":ident,"released_z":q["z"],"landed_z":10,"tick":s["tick"],"occupied":s["occupied"]}
 check("hand_gravity",hand)
 def resolution():
  b=snap(); c=inspect(2,2,10)
  r=cmd("resolution",divisions=8)
  a=snap()
  assert dims(a)==dims(b) and a["tick"]==b["tick"] and a["runs"]==b["runs"]
  assert inspect(2,2,10)["id"]==c["id"]
  assert r["cells_per_axis"]==8 and r["cell_um"]==31250
  fit=cmd("frame",fw=640,fh=360,zoom=1000,detail=8)
  assert fit["detail"]==4,fit["detail"]
  f=cmd("frame",fw=640,fh=360,zoom=4000,detail=8)
  assert f["tick"]==a["tick"] and f["detail"]==8 and f["fine_faces"]>0,(f["detail"],f["scale"])
  return {"logical_pitch_um":r["cell_um"],"logical_capacity":r["logical_capacity"],"tick":a["tick"],"faces":f["faces"],"fine_faces":f["fine_faces"],"raster_ms":f["raster_ns"]/1e6,"fit_lod":fit["detail"],"zoom_lod":f["detail"]}
 check("live_resolution_native_raster",resolution)
 def water_thermal():
  s=snap(); water=inspect(175,32,2); assert water["material"]==3
  cmd("ripple",x=175,y=32); a=cmd("step",steps=1); assert a["water_balance_q"]==0
  before=inspect(175,32,2); assert before["material"]==3
  cmd("freeze",x=175,y=32,z=2); ice=inspect(175,32,2); assert ice["id"]==before["id"] and ice["mode"]==3
  conduct=cmd("step",steps=1); assert conduct["environment"]["thermal_contacts"]>0
  cmd("melt",x=175,y=32,z=2); liquid=inspect(175,32,2); assert liquid["id"]==ice["id"] and liquid["mode"]==0
  s2=cmd("step",steps=5); assert s2["occupied"]==s["occupied"]; assert s2["water_balance_q"]==0
  return {"water_id":liquid["id"],"phase_modes":[before["mode"],ice["mode"],liquid["mode"]],"water_balance_q":s2["water_balance_q"],"thermal_contacts":s2["environment"]["thermal_contacts"],"first_conduction_contacts":conduct["environment"]["thermal_contacts"],"tick":s2["tick"],"wave_changed":a["water_runs"]!=s["water_runs"]}
 check("water_thermal",water_thermal)
 def weather():
  s=snap(); cmd("breeze"); t=cmd("step",steps=1); wq=quadrants(t["wind"],2,t["width"],t["depth"]); assert wq==[0,1,2,3]
  cmd("effect",kind=5); q=cmd("step",steps=1)
  rq=quadrants(q["rain_hits"],3,q["width"],q["depth"]); assert rq==[0,1,2,3] and ledger(q)==0
  for _ in range(6):
   q=cmd("step",steps=5); assert ledger(q)==0
  cmd("stop_effect")
  assert dims(q)==dims(initial)
  return {"wind_quadrants":wq,"rain_quadrants":rq,"supply_nl":q["environment"]["supply_nl"],"ledger_residual_nl":ledger(q),"tick":q["tick"],"occupied":q["occupied"],"hydro_steps":q["environment"]["hydro_steps"],"thermal_contacts":q["environment"]["thermal_contacts"]}
 check("whole_world_weather",weather)
 def micro():
  b=snap(); c=inspect(2,2,10)
  f=cmd("micro_open",x=2,y=2,z=10)
  n=f["stats"]["cells_per_axis"]; assert n==8
  if c["material"]==0: raise AssertionError("test cube absent")
  r=cmd("micro_set",x=4,y=4,z=7,material=0)
  assert r["stats"]["occupied"]==f["stats"]["occupied"]-1 and r["stats"]["overrides"]>=1
  a=snap(); assert a["tick"]==b["tick"] and dims(a)==dims(b)
  q=cmd("frame",fw=640,fh=360,zoom=1000,detail=8)
  assert q["fine_overrides"]>=1 and q["edited_blocks"]>=1
  return {"fine_pitch_um":r["stats"]["cell_um"],"overrides":r["stats"]["overrides"],"logical_grains":r["stats"]["occupied"],"edited_blocks":q["edited_blocks"],"coarse_occupied":a["occupied"],"tick":a["tick"]}
 check("one_fine_edit",micro)
 final=snap()
 out["final"]={"dimensions":dims(final),"tick":final["tick"],"occupied":final["occupied"],"water_balance_q":final["water_balance_q"],"schema_save_restore":"not implemented","state_hash":hashlib.sha256(json.dumps({k:final[k] for k in ("runs","water_runs","phase_marks","environment","tick","occupied")},sort_keys=True,separators=(",",":")).encode()).hexdigest()}
 print("final",out["final"],flush=True)
 pathlib.Path("build/world-e2e-report.json").write_text(json.dumps(out,indent=2))
finally:lab.close()
if any(isinstance(v,dict) and v.get("pass") is False for v in out.values()):
    raise SystemExit(1)
