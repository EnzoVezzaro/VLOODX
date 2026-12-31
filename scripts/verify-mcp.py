#!/usr/bin/env python3
"""Exercise the compiled native stdio MCP server and compare with native CLI."""
import json
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[1]
server = root / "build/vloodx-mcp"
cli = root / "build/vloodx"
def message(i, method, params=None):
    return {"jsonrpc": "2.0", "id": i, "method": method, "params": params or {}}
def tool(i, arguments):
    return message(i, "tools/call", {"name": "vloodx_simulate", "arguments": arguments})
def world(i, op, **arguments):
    return message(i, "tools/call", {"name":"vloodx_world","arguments":{"op":op,**arguments}})
def journal(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_journal","arguments":{"op":op,**arguments}})
def micro(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_microcells","arguments":{"op":op,**arguments}})
def rigid(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_rigid","arguments":{"op":op,**arguments}})
def mixed(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_mixed","arguments":{"op":op,**arguments}})
def hydro(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_hydro","arguments":{"op":op,**arguments}})
def thermal(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_thermal","arguments":{"op":op,**arguments}})
def mats(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_materials","arguments":{"op":op,**arguments}})
def chunks(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_chunks","arguments":{"op":op,**arguments}})
def cuboid(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_cuboid","arguments":{"op":op,**arguments}})
def xpbd(i,op,**arguments):
    return message(i,"tools/call",{"name":"vloodx_xpbd","arguments":{"op":op,**arguments}})

args = {"width": 48, "height": 32, "steps": 120}
requests = [
    message(1, "initialize", {"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"vloodx-test","version":"1"}}),
    {"jsonrpc":"2.0","method":"notifications/initialized"},
    message(2, "tools/list"),
    tool(3, args),
    tool(4, args),
    tool(5, {**args, "steps": 0}),
    tool(6, {**args, "width": 129}),
    tool(7, {**args, "path":"/tmp/unsafe"}),
    tool(8, {"width":48,"height":32,"steps":-1}),
    message(9, "resources/list"),
    message(10,"resources/read",{"uri":"vloodx://engine/contracts"}),
    message(11,"prompts/list"),
    message(12,"prompts/get",{"name":"verify-world","arguments":{}}),
    message(13,"resources/read",{"uri":"file:///etc/passwd"}),
    message(14,"prompts/get",{"name":"not-a-prompt","arguments":{}}),
    world(15,"create",width=8,depth=8,height=8),
    *[world(20+x*3+y,"put",x=x+2,y=y+2,z=0,material=1) for x in range(3) for y in range(3)],
    world(30,"put",x=3,y=3,z=5,material=2),
    world(31,"inspect",x=3,y=3,z=5),
    world(32,"step",steps=5),
    world(33,"inspect",x=3,y=3,z=1),
    world(34,"create",width=65,depth=8,height=8),
    world(35,"step",steps=6),
    world(36,"put",x=3,y=3,z=1,material=2),
    world(37,"snapshot",path="/tmp/forbidden"),
    world(38,"erase",x=3,y=3,z=1),
    world(39,"inspect",x=3,y=3,z=1),
    world(40,"frame",fw=320,fh=240,turn=1,detail=1),
    world(41,"frame",fw=320,fh=240,turn=1,detail=1),
    world(42,"frame",fw=321,fh=240),
    world(43,"weather_start",mode=1),
    world(44,"step",steps=5),
    world(45,"weather_stop"),
    world(46,"weather_start",mode=99),
    world(47,"create",width=8,depth=8,height=8),
    world(48,"configure_grid",edge_dmm=2500,gravity_mm=9810),
    world(49,"put",material=1,x=2,y=2,z=0),
    world(50,"configure_grid",edge_dmm=1250,gravity_mm=9810),
    world(51,"create",width=8,depth=8,height=8),
    world(52,"put",material=4,x=3,y=3,z=1),
    world(53,"inspect",x=3,y=3,z=1),
    world(54,"resize_blocks",edge_dmm=1250),
    world(55,"cube_inspect",index=0),
    world(56,"cube_move",index=0,id=999,x_mm=875,y_mm=875,z_mm=875),
    world(57,"cube_move",index=0,id=1,x_mm=875,y_mm=875,z_mm=875),
    world(58,"inspect",x=3,y=3,z=1),
    world(59,"put",x=0,y=0,z=0,material=1),
    world(60,"step",steps=5),
    world(61,"cube_inspect",index=0),
    world(62,"scenario",scenario=17,compact=True),
    world(63,"frame",fw=320,fh=240),
    world(64,"water_resistance",value=256,compact=True),
    world(65,"water_focus",x=5,y=5,detailed=False,compact=True),
    world(66,"scenario",scenario=6),
    world(67,"snapshot",compact=True),
    journal(70,"create",width=8,depth=8,height=8),
    journal(71,"put",x=3,y=3,z=1,value=4),
    journal(72,"inspect",x=3,y=3,z=1),
    journal(73,"move",x=3,y=3,z=1,tx=3,ty=3,tz=5,id=1),
    journal(74,"step",value=5),
    journal(75,"save"),
    journal(76,"restore",text="invalid"),
    journal(77,"save"),
    journal(78,"publish"),
    world(79,"snapshot"),
    micro(90,"create",width=1,depth=1,height=2,divisions=10),
    micro(91,"set_block",z=0,material=1),
    micro(92,"set_cell",x=2,y=2,z=15,material=2),
    micro(93,"activate",x=2,y=2,z=15),
    micro(94,"inspect",x=2,y=2,z=15),
    micro(95,"step",steps=120),
    micro(96,"inspect",x=2,y=2,z=10),
    micro(97,"slice",x=0,y=0,z=10,sw=10,sh=10),
    micro(98,"step",steps=121),
    world(100,"create",width=2,depth=2,height=2),
    world(101,"put",x=0,y=0,z=0,material=1),
    micro(102,"link",target="world",divisions=10),
    micro(103,"set_cell",target="world",x=2,y=2,z=15,material=2),
    micro(104,"activate",target="world",x=2,y=2,z=15),
    micro(105,"step",target="world",steps=10),
    world(106,"step",steps=5),
    world(107,"step",steps=5),
    micro(108,"inspect",target="world",x=2,y=2,z=10),
    rigid(110,"create"),
    rigid(111,"plane",nx=0,ny=1,offset=0),
    rigid(112,"disk",x=0,y=2,radius=0.25,mass=1),
    rigid(113,"step",steps=60),
    rigid(114,"snapshot"),
    rigid(115,"plane",nx=0.5,ny=0.5,offset=0),
    mixed(120,"create",bx=2,by=2,bz=2,spacing=0.2),
    mixed(121,"add_solid",id=11,material=4,x=0.5,y=0.5,z=1.0,edge=0.2,density=1600),
    mixed(122,"add_water",id=21,x=1.2,y=1.2,z=1.2),
    mixed(123,"resize_all",edge=0.1),
    mixed(124,"add_water",id=11,x=1,y=1,z=1),
    mixed(125,"step",steps=60),
    mixed(126,"step",steps=60),
    mixed(127,"snapshot"),
    world(130,"create",width=8,depth=8,height=8),
    world(131,"configure_grid",edge_dmm=2500,gravity_mm=9810),
    *[world(200+x*8+y,"put",x=x,y=y,z=0,material=1) for x in range(8) for y in range(8)],
    world(132,"put",x=3,y=3,z=1,material=3),
    world(133,"put",x=4,y=4,z=5,material=2),
    world(134,"weather_start",mode=1),
    world(135,"step",steps=5),
    world(136,"checkpoint_supported"),
    world(137,"checkpoint"),
    world(138,"frame",fw=320,fh=240),
    world(139,"restore_checkpoint",text="bad checkpoint"),
    world(140,"checkpoint"),
    world(141,"frame",fw=96,fh=96),
    world(142,"checkpoint"),
    world(143,"step",steps=5),
    world(144,"checkpoint"),
    world(145,"frame",fw=320,fh=240),
    hydro(300,"create",width=4,height=4),
    hydro(301,"set_column",x=1,y=1,depth_m=0.4),
    hydro(302,"set_column",x=2,y=1,depth_m=0.2),
    hydro(303,"step",steps=5,dt_s=0.01),
    hydro(304,"snapshot"),
    hydro(305,"set_column",x=2,y=2,depth_m=3.0),
    thermal(310,"create",width=4,height=4),
    thermal(311,"put_water",x=1,y=1,mass_g=100,energy_mj=33400000),
    thermal(312,"put_dirt",x=2,y=1,mass_g=100,energy_mj=0),
    thermal(313,"heat",x=1,y=1,delta_mj=1000000),
    thermal(314,"step",steps=10),
    thermal(315,"inspect",x=1,y=1),
    mats(320,"list"),
    mats(321,"get",id=3),
    mats(322,"get",id=29),
    message(323,"tools/call",{"name":"vloodx_capabilities","arguments":{}}),
    chunks(330,"create",width=100000,depth=100000,height=128,max_chunks=8),
    chunks(331,"put",x=15,y=2,z=2,material=4),
    chunks(332,"put",x=16,y=2,z=2,material=5),
    chunks(333,"put",x=10000,y=10000,z=5,material=1),
    chunks(334,"halo_sample",cx=0,cy=0,cz=0,lx=16,ly=2,lz=2),
    chunks(335,"move",x=15,y=2,z=2,tx=17,ty=2,tz=2,id=1),
    chunks(336,"inspect",x=17,y=2,z=2),
    chunks(337,"move",x=17,y=2,z=2,tx=18,ty=2,tz=2,id=999),
    chunks(338,"sleep",x=10000,y=10000,z=5),
    chunks(339,"list_chunks"),
    chunks(340,"wake",x=10000,y=10000,z=5),
    chunks(341,"put",x=20,y=2,z=6,material=2),
    chunks(342,"step",steps=5),
    chunks(343,"inspect",x=20,y=2,z=1),
    chunks(344,"configure_clock",hz=60,max_steps=4),
    chunks(345,"advance",elapsed_ns=8000000),
    chunks(346,"advance",elapsed_ns=9000000),
    chunks(347,"checkpoint"),
    chunks(348,"restore_checkpoint",text="not a valid save"),
    chunks(349,"checkpoint"),
    chunks(360,"evict_chunk",cx=1,cy=0,cz=0),
    chunks(361,"stream_stats"),
    chunks(362,"is_paged",x=16,y=2,z=2),
    chunks(363,"halo_sample",cx=0,cy=0,cz=0,lx=16,ly=2,lz=2),
    chunks(364,"inspect",x=16,y=2,z=2),
    chunks(365,"put",x=19,y=2,z=1,material=1),
    chunks(366,"checkpoint"),
    chunks(367,"restore_chunk",text="wrong packet"),
    chunks(368,"checkpoint"),
    world(400,"create",width=8,depth=8,height=8),
    world(401,"put",x=4,y=4,z=0,material=1),
    world(402,"put",x=4,y=4,z=5,material=2),
    world(403,"checkpoint"),
    world(404,"clock_configure",max_steps=4),
    world(405,"advance_time",elapsed_ns=16666666),
    world(406,"advance_time",elapsed_ns=1),
    world(407,"frame",fw=96,fh=96),
    world(408,"advance_time",elapsed_ns=983333333),
    *[world(410+i,"advance_time",elapsed_ns=0) for i in range(14)],
    world(424,"clock_inspect"),
    world(425,"checkpoint"),
    world(426,"frame",fw=320,fh=240),
    world(427,"clock_inspect"),
    mixed(430,"create",bx=2,by=2,bz=2,spacing=0.2),
    mixed(431,"clock_configure",max_steps=16),
    mixed(432,"advance_time",elapsed_ns=100000000),
    mixed(433,"clock_inspect"),
    world(434,"create",width=8,depth=8,height=8),
    world(435,"configure_grid",edge_dmm=2500,gravity_mm=9810),
    world(436,"advance_time",elapsed_ns=100000000),
    world(437,"clock_configure",max_steps=4),
    world(438,"advance_time",elapsed_ns=100000000),
    cuboid(470,"create"),
    cuboid(471,"add",x=0,y=0,z=0.3,hx=0.2,hy=0.15,hz=0.1,density=1000,angle=0.3,wx=0.8),
    cuboid(472,"add",x=0.1,y=0,z=0.3,hx=0.15,hy=0.1,hz=0.1),
    cuboid(473,"overlap",index=0,other=1),
    cuboid(474,"free_step",index=0,steps=10),
    cuboid(475,"floor_step",index=0,steps=30),
    cuboid(476,"inspect",index=0),
    cuboid(477,"overlap",index=0,other=0),
    mixed(480,"create",bx=2,by=2,bz=2,spacing=0.1),
    mixed(481,"add_water",id=72,x=1.0,y=1.0,z=1.2),
    chunks(500,"create",width=32,depth=16,height=16,max_chunks=4),
    chunks(501,"put",x=15,y=4,z=4,material=8),
    chunks(502,"put",x=16,y=4,z=4,material=4),
    chunks(503,"heat",x=15,y=4,z=4,delta_mj=40000),
    chunks(504,"moisture",x=15,y=4,z=4,amount_mg=100),
    chunks(505,"temperature",x=15,y=4,z=4),
    chunks(506,"evict_chunk",cx=0,cy=0,cz=0),
    chunks(507,"thermal_step",steps=1,dt_ms=1000),
    chunks(508,"temperature",x=16,y=4,z=4),
    chunks(509,"checkpoint"),
    chunks(510,"create",width=16,depth=16,height=32,max_chunks=4),
    chunks(511,"put",x=4,y=4,z=16,material=2),
    chunks(512,"heat",x=4,y=4,z=16,delta_mj=4150),
    chunks(513,"moisture",x=4,y=4,z=16,amount_mg=100),
    chunks(514,"coupled_step",steps=1,dt_ms=1000),
    chunks(515,"temperature",x=4,y=4,z=15),
    world(700,"create",width=8,depth=8,height=8),
    world(701,"configure_grid",edge_dmm=2000,gravity_mm=9810),
    world(702,"put",x=2,y=2,z=0,material=4),
    world(703,"put",x=2,y=2,z=1,material=4),
    world(704,"put",x=5,y=5,z=0,material=3),
    world(705,"put",x=5,y=5,z=2,material=3),
    world(706,"geometry_query",origin_x_m=0.5,origin_y_m=0.5,origin_z_m=1.5,direction_z=-1,limit_m=2),
    world(707,"migrate_mixed",edge_dmm=1000),
    world(708,"mixed_snapshot"),
    world(709,"inspect",x=2,y=2,z=1),
    world(710,"geometry_query",origin_x_m=0.5,origin_y_m=0.5,origin_z_m=1.5,direction_z=-1,limit_m=2),
    world(711,"clock_configure",max_steps=8),
    world(712,"advance_time",elapsed_ns=50000000),
    world(713,"mixed_snapshot"),
    world(714,"resize_blocks",edge_dmm=750),
    world(715,"mixed_heat",id=4,delta_j=1000),
    world(716,"mixed_snapshot"),
    world(717,"checkpoint_supported"),
    world(718,"put",x=0,y=0,z=0,material=1),
    world(720,"create",width=8,depth=8,height=8),
    world(721,"configure_grid",edge_dmm=2000,gravity_mm=9810),
    world(722,"put",x=2,y=2,z=1,material=4),
    world(723,"geometry_query",origin_x_m=0.5,origin_y_m=0.5,origin_z_m=1.5,direction_z=-1,limit_m=2),
    world(724,"resize_blocks",edge_dmm=1000),
    world(725,"geometry_query",origin_x_m=0.5,origin_y_m=0.5,origin_z_m=1.5,direction_z=-1,limit_m=2),
    world(726,"snapshot"),
    xpbd(730,"create"),
    xpbd(731,"add_node",id=1,x=-1,y=0,z=0,pinned=True),
    xpbd(732,"add_node",id=2,x=0,y=0,z=0,pinned=True),
    xpbd(733,"add_node",id=3,x=0.5,y=0.8660254037844386,z=0,pinned=False),
    xpbd(734,"add_distance",id=12,a=2,b=3,rest=1,compliance=0),
    xpbd(735,"add_bend",id=23,a=1,b=2,c=3,rest=1.5707963267948966,compliance=0),
    xpbd(736,"digest"),
    xpbd(737,"add_distance",id=12,a=1,b=3,rest=1,compliance=0),
    xpbd(738,"digest"),
    xpbd(739,"step",steps=3,iterations=32,gravity=0),
    xpbd(740,"node",id=3),
    xpbd(741,"constraint",id=23),
    xpbd(742,"digest"),














]
result = subprocess.run([server], input="\n".join(map(json.dumps,requests))+"\n",
                        capture_output=True, text=True, check=True, timeout=30)
replies = {r["id"]:r for r in map(json.loads,result.stdout.splitlines()) if "id" in r}
assert replies[1]["result"]["protocolVersion"] == "2025-11-25"
assert {"tools","resources","prompts"} <= replies[1]["result"]["capabilities"].keys()
assert {t["name"] for t in replies[2]["result"]["tools"]} == {"vloodx_simulate","vloodx_world","vloodx_journal","vloodx_microcells","vloodx_rigid","vloodx_mixed","vloodx_hydro","vloodx_thermal","vloodx_materials","vloodx_capabilities","vloodx_chunks","vloodx_cuboid","vloodx_xpbd","vloodx_oriented","vloodx_stream","vloodx_regionized","vloodx_seeded"}
a,b,c = [replies[i]["result"]["structuredContent"] for i in (3,4,5)]
assert a == b
assert a["pixels"] != c["pixels"]
assert all(a[k]==c[k] for k in ("stone","sand","water"))
assert sum(a["pixels"].count(i) for i in (1,2,3)) == a["stone"]+a["sand"]+a["water"]
expected=json.loads(subprocess.check_output([cli,"simulate","48","32","120"],text=True))
assert a==expected
for i in (6,7,8):
    assert replies[i]["result"]["isError"]
assert replies[9]["result"]["resources"][0]["uri"]=="vloodx://engine/contracts"
assert "Grid cells" in replies[10]["result"]["contents"][0]["text"]
assert replies[11]["result"]["prompts"][0]["name"]=="verify-world"
assert replies[12]["result"]["messages"]
assert "error" in replies[13], replies[13]
assert "error" in replies[14], replies[14]
before=replies[31]["result"]["structuredContent"];land=replies[33]["result"]["structuredContent"]
assert before["id"]>0 and land["id"]==before["id"] and land["material"]==2
assert replies[32]["result"]["structuredContent"]["tick"]==5
for i in (34,35,36,37):assert replies[i]["result"]["isError"]
assert replies[39]["result"]["structuredContent"]["material"]==0
print("PASS: bounded 3D agent scratch world, editable matter, stable native ID, invalid operations rejected.")
def result(i):
    return replies[i]["result"]["structuredContent"]
a,b=result(40),result(41)
assert a["width"]==320 and a["height"]==240 and a["tick"]==5
assert a["visible_pixels"]>0 and a["pixels"]==b["pixels"]
assert replies[42]["result"]["isError"]
assert result(43)["environment"]["weather_ticks"]==600
assert result(44)["environment"]["weather_ticks"]==595
assert result(44)["environment"]["supply_nl"]>0
assert result(45)["environment"]["weather_ticks"]==0
assert replies[46]["result"]["isError"]
assert result(48)["physical"] and result(48)["cell_mm"]==250
assert result(49)["tick"]==0 and replies[50]["result"]["isError"]
print("PASS: native MCP frame parity, bounded frame and weather inputs, actual rainfall and fresh metric grid.")
assert result(54)["cube_mode"] and result(54)["cube_count"]==1
assert result(55)["id"]==result(53)["id"] and result(55)["edge_mm"]==125
assert result(55)["density_kg_m3"]==1900 and abs(result(55)["mass_kg"]-1900*0.125**3)<1e-9
assert abs(result(55)["inertia_kg_m2"]-result(55)["mass_kg"]*0.125**2/6)<1e-9
assert replies[56]["result"]["isError"] and result(57)["id"]==result(55)["id"]
assert result(57)["z_mm"]==875 and replies[58]["result"]["isError"] and replies[59]["result"]["isError"]
assert result(61)["z_mm"]<875 and result(61)["id"]==result(55)["id"]
assert result(62)["width"]==72 and result(63)["visible_pixels"]>0
assert result(64)["water_resistance"]==256 and result(65)["environment"]["flow"]
assert replies[66]["result"]["isError"] and result(67)["width"]==72
assert result(72)["id"]==1 and result(74)["tick"]==5
assert result(75)==result(77) and replies[76]["result"]["isError"]
assert result(78)["tick"]==result(79)["tick"]==5
assert result(78)["runs"]==result(79)["runs"]
# Fresh MCP process, restore the actual previously generated caller-owned save.
save=result(75)["text"]
extra=requests[:2]+[journal(80,"restore",text=save),journal(81,"save"),journal(82,"publish"),world(83,"snapshot")]
p=subprocess.run([server],input="\n".join(map(json.dumps,extra))+"\n",capture_output=True,text=True,check=True,timeout=30)
ret={r["id"]:r["result"]["structuredContent"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in (80,81,82,83)}
assert ret[81]==result(75) and ret[82]["tick"]==5 and ret[83]["runs"]==result(79)["runs"]
print("PASS: native physical cube ID and metric movement, stale grid guard, ordinary fixture and water tools, persisted journal restored across independent MCP processes.")
assert result(90)["cells_per_axis"]==10 and result(93)["active_particles"]==1
assert result(94)["grain_id"]>0 and result(96)["grain_id"]==result(94)["grain_id"]
assert result(96)["material"]==2 and result(97)["width"]==10
assert replies[98]["result"]["isError"]
assert result(102)["cells_per_axis"]==10 and result(104)["active_particles"]==1
assert replies[105]["result"]["isError"] and result(108)["grain_id"]>0
assert result(113)["ticks"]==60 and result(113)["bodies"][0]["y"]<2
assert result(114)==result(113) and replies[115]["result"]["isError"]
print("PASS: actual native microcell grain settles with stable ID in independent and linked authority; bounded native rigid disk steps under gravity.")
assert result(123)["ticks"]==0 and result(123)["solids"][0]["edge_m"]==0.1
assert result(123)["water"][0]["nominal_edge_m"]==0.1
assert result(123)["solids"][0]["position"]==result(122)["solids"][0]["position"]
assert result(123)["water"][0]["position"]==result(122)["water"][0]["position"]
assert replies[124]["result"]["isError"] and result(127)["ticks"]==120
assert result(127)["solids"][0]["id"]==11 and result(127)["water"][0]["id"]==21
assert abs(result(127)["mass_residual_kg"])<1e-9
assert result(127)["solid_mass_kg"]==result(123)["solid_mass_kg"] and result(127)["water_mass_kg"]==result(123)["water_mass_kg"]
print("PASS: coupled native water/solid scale, mass ledger and stable IDs through separate product MCP runtime.")
assert result(136)["supported"] and result(137)["tick"]==5
assert replies[139]["result"]["isError"] and result(137)==result(140)==result(142)
# Resume another actual native process from the current physical state only,
# with no command history or presentation state. Change frame resolution
# without stepping, then advance the same native number of fixed ticks.
extra=requests[:2]+[world(150,"restore_checkpoint",text=result(137)["text"]),world(151,"frame",fw=96,fh=96),world(152,"checkpoint"),world(153,"step",steps=5),world(154,"checkpoint"),world(155,"frame",fw=320,fh=240)]
p=subprocess.run([server],input="\n".join(map(json.dumps,extra))+"\n",capture_output=True,text=True,check=True,timeout=30)
ret={r["id"]:r["result"]["structuredContent"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in (150,151,152,153,154,155)}
assert ret[152]==result(137) and ret[154]==result(144)
assert ret[155]["pixels"]==result(145)["pixels"]
print("PASS: direct authoritative checkpoint restores exact continuing native state and framebuffer across processes; resolution changes do not change physics or checkpoint.")
assert result(303)["time_s"]>0 and abs(result(303)["volume_m3"]-result(302)["volume_m3"])<1e-10
assert result(303)["depth_m"]!=result(302)["depth_m"] and result(304)==result(303) and replies[305]["result"]["isError"]
assert result(314)["summary"]["energy_residual_mj"]==0
assert result(314)["summary"]["total_water_mg"]==100000 and result(314)["summary"]["total_mass_mg"]==200000
assert result(315)["kind"]==1 and result(315)["mass_g"]==100
assert len(result(320)["materials"])==28 and result(321)["name"]=="water" and replies[322]["result"]["isError"]
assert {c["tool"] for c in result(323)["tools"]}=={t["name"] for t in replies[2]["result"]["tools"]}
assert result(323)["source_only"] and result(323)["not_implemented"]
regional_cap=next(c for c in result(323)["tools"] if c["tool"]=="vloodx_regionized")
assert "64 tiles" in regional_cap["limit"] and "not arbitrary" in regional_cap["limit"]
regional_schema=next(t["inputSchema"] for t in replies[2]["result"]["tools"] if t["name"]=="vloodx_regionized")
assert regional_schema["additionalProperties"] is False
assert set(regional_schema["properties"]["op"]["enum"])=={"status","source_create","prepare","open","snapshot","pose","advance","merge_prepare","merge_commit","checkpoint_prepare","checkpoint_export_chunk","checkpoint_import_begin","checkpoint_import_append","checkpoint_transfer_abort","retire_commit","load_commit"}
print("PASS: native bounded shallow-water flow conserves volume, thermal sample mass/energy ledger, read-only material catalogue, actual MCP capability discovery.")
assert result(330)["world"]["capacity"]==1_280_000_000_000 and result(333)["world"]["allocated_chunks"]==3
assert result(334)["inside_world"] and result(334)["cell"]["id"]==2
assert result(336)["id"]==1 and replies[337]["result"]["isError"]
assert len(result(339)["resident"])==2 and len(result(339)["active"])==1
assert result(343)["id"]==4 and result(343)["material"]==2
assert result(345)["progress"]["steps"]==0 and result(346)["progress"]["steps"]==1
assert result(346)["state"]["world"]["tick"]==6
assert result(347)==result(349) and replies[348]["result"]["isError"]
extra=requests[:2]+[chunks(350,"restore_checkpoint",text=result(347)["text"]),chunks(351,"checkpoint"),chunks(352,"inspect",x=20,y=2,z=0)]
p=subprocess.run([server],input="\n".join(map(json.dumps,extra))+"\n",capture_output=True,text=True,check=True,timeout=30)
ret={r["id"]:r["result"]["structuredContent"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in (350,351,352)}
assert ret[351]==result(347) and ret[352]["id"]==4
print("PASS: native sparse world allocates only used chunks in a trillion-cell logical domain, stable IDs across seam, exact halo, sleep/wake, fixed schedule and fresh-process checkpoint.")
assert result(361)["resident_chunks"]==1 and result(361)["paged_chunks"]==1 and result(361)["logical_cells"]==4
assert result(362)["paged"] and result(363)["inside_world"] and not result(363)["available"]
assert all(replies[i]["result"]["isError"] for i in (364,365,367))
assert result(366)==result(368)
# Host retains both checkpoint manifest and actual evicted data. A new
# process reconstructs reservation and only reopens seam after exact page.
extra=requests[:2]+[chunks(370,"restore_checkpoint",text=result(366)["text"]),
    chunks(371,"is_paged",x=16,y=2,z=2),
    chunks(372,"restore_chunk",text=result(360)["text"]),
    chunks(373,"restore_chunk",text=result(360)["text"]),
    chunks(374,"inspect",x=16,y=2,z=2),chunks(375,"stream_stats")]
p=subprocess.run([server],input="\n".join(map(json.dumps,extra))+"\n",capture_output=True,text=True,check=True,timeout=30)
ret={r["id"]:r["result"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in range(370,376)}
assert ret[371]["structuredContent"]["paged"] and ret[373]["isError"]
assert ret[374]["structuredContent"]["id"]==2 and ret[375]["structuredContent"]["paged_chunks"]==0 and ret[375]["structuredContent"]["logical_cells"]==4
print("PASS: native streamed chunk reservation, unavailable border, unchanged failed restore, exact host-owned page restored across new MCP process.")
assert result(405)["plan"]["steps"]==0 and result(406)["world_tick"]==1
assert result(408)["plan"]["backlog_ticks"]==55 and result(424)["world_tick"]==60
assert result(424)["plan"]["committed_ticks"]==60 and result(424)["plan"]["backlog_ticks"]==0
assert result(424)==result(427)
assert result(432)["world_tick"]==12 and result(433)["native_rate_hz"]==120
assert result(436)["world_tick"]==3 and result(436)["native_rate_hz"]==30 and result(438)["native_rate_hz"]==30 and result(438)["world_tick"]==6
assert result(438)["plan"]["committed_ticks"]==6
# Real external host clock partition versus explicit fixed native simulation ticks.
extra=requests[:2]+[world(450,"restore_checkpoint",text=result(403)["text"]),
    *[world(451+i,"step",steps=5) for i in range(12)],
    world(463,"checkpoint"),world(464,"frame",fw=320,fh=240)]
p=subprocess.run([server],input="\n".join(map(json.dumps,extra))+"\n",capture_output=True,text=True,check=True,timeout=30)
ret={r["id"]:r["result"]["structuredContent"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in (463,464)}
assert ret[463]==result(425) and ret[464]["pixels"]==result(426)["pixels"]
print("PASS: exact rational model clock retains every outstanding tick; different frame sizes and wall-time partition equal explicit native ticks.")
assert result(473)["overlap"] and result(473)["penetration_m"]>0
before=result(471)["bodies"][0]
assert result(474)["body"]["position"]["z"]<before["position"]["z"]
assert result(474)["body"]["orientation"]!=before["orientation"]
assert result(475)["contact_count"]>0 and result(475)["final_penetration_m"]<1e-6
assert abs(result(476)["orientation_norm"]-1.0)<1e-8 and replies[477]["result"]["isError"]
print("PASS: actual native anisotropic oriented cuboid rotates, falls, contacts stationary floor and reads exact OBB overlap.")
# Freeze and melt ordinary water on the real shared native authority.
initial=result(481)["water"][0]
freeze=-initial["enthalpy_j"]
thaw=334000.0001*initial["mass_kg"]
extra=requests[:2]+[mixed(480,"create",bx=2,by=2,bz=2,spacing=0.1),
    mixed(481,"add_water",id=72,x=1.0,y=1.0,z=1.2),
    chunks(500,"create",width=32,depth=16,height=16,max_chunks=4),
    chunks(501,"put",x=15,y=4,z=4,material=8),
    chunks(502,"put",x=16,y=4,z=4,material=4),
    chunks(503,"heat",x=15,y=4,z=4,delta_mj=40000),
    chunks(504,"moisture",x=15,y=4,z=4,amount_mg=100),
    chunks(505,"temperature",x=15,y=4,z=4),
    chunks(506,"evict_chunk",cx=0,cy=0,cz=0),
    chunks(507,"thermal_step",steps=1,dt_ms=1000),
    chunks(508,"temperature",x=16,y=4,z=4),
    chunks(509,"checkpoint"),
    chunks(510,"create",width=16,depth=16,height=32,max_chunks=4),
    chunks(511,"put",x=4,y=4,z=16,material=2),
    chunks(512,"heat",x=4,y=4,z=16,delta_mj=4150),
    chunks(513,"moisture",x=4,y=4,z=16,amount_mg=100),
    chunks(514,"coupled_step",steps=1,dt_ms=1000),
    chunks(515,"temperature",x=4,y=4,z=15),
    world(700,"create",width=8,depth=8,height=8),
    world(701,"configure_grid",edge_dmm=2000,gravity_mm=9810),
    world(702,"put",x=2,y=2,z=0,material=4),
    world(703,"put",x=2,y=2,z=1,material=4),
    world(704,"put",x=5,y=5,z=0,material=3),
    world(705,"put",x=5,y=5,z=2,material=3),
    world(706,"geometry_query",origin_x_m=0.5,origin_y_m=0.5,origin_z_m=1.5,direction_z=-1,limit_m=2),
    world(707,"migrate_mixed",edge_dmm=1000),
    world(708,"mixed_snapshot"),
    world(709,"inspect",x=2,y=2,z=1),
    world(710,"geometry_query",origin_x_m=0.5,origin_y_m=0.5,origin_z_m=1.5,direction_z=-1,limit_m=2),
    world(711,"clock_configure",max_steps=8),
    world(712,"advance_time",elapsed_ns=50000000),
    world(713,"mixed_snapshot"),
    world(714,"resize_blocks",edge_dmm=750),
    world(715,"mixed_heat",id=4,delta_j=1000),
    world(716,"mixed_snapshot"),
    world(717,"checkpoint_supported"),
    world(718,"put",x=0,y=0,z=0,material=1),
    world(720,"create",width=8,depth=8,height=8),
    world(721,"configure_grid",edge_dmm=2000,gravity_mm=9810),
    world(722,"put",x=2,y=2,z=1,material=4),
    world(723,"geometry_query",origin_x_m=0.5,origin_y_m=0.5,origin_z_m=1.5,direction_z=-1,limit_m=2),
    world(724,"resize_blocks",edge_dmm=1000),
    world(725,"geometry_query",origin_x_m=0.5,origin_y_m=0.5,origin_z_m=1.5,direction_z=-1,limit_m=2),
    world(726,"snapshot"),
    xpbd(730,"create"),
    xpbd(731,"add_node",id=1,x=-1,y=0,z=0,pinned=True),
    xpbd(732,"add_node",id=2,x=0,y=0,z=0,pinned=True),
    xpbd(733,"add_node",id=3,x=0.5,y=0.8660254037844386,z=0,pinned=False),
    xpbd(734,"add_distance",id=12,a=2,b=3,rest=1,compliance=0),
    xpbd(735,"add_bend",id=23,a=1,b=2,c=3,rest=1.5707963267948966,compliance=0),
    xpbd(736,"digest"),
    xpbd(737,"add_distance",id=12,a=1,b=3,rest=1,compliance=0),
    xpbd(738,"digest"),
    xpbd(739,"step",steps=3,iterations=32,gravity=0),
    xpbd(740,"node",id=3),
    xpbd(741,"constraint",id=23),
    xpbd(742,"digest"),



    mixed(482,"heat",id=72,delta_j=freeze),mixed(483,"step",steps=1),
    mixed(484,"heat",id=72,delta_j=thaw),mixed(485,"step",steps=1),
    mixed(486,"heat",id=72,delta_j=100000000),mixed(487,"snapshot")]
p=subprocess.run([server],input="\n".join(map(json.dumps,extra))+"\n",capture_output=True,text=True,check=True,timeout=30)
ret={r["id"]:r["result"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in range(480,488)}
ice=ret[483]["structuredContent"];water=ret[485]["structuredContent"]
assert not ice["water"] and ice["solids"][0]["id"]==72 and ice["solids"][0]["ice_fraction"]==1
assert ice["freeze_count"]==1 and ice["solids"][0]["edge_m"]>0.1
assert not water["solids"] and water["water"][0]["id"]==72 and water["thaw_count"]==1
assert all(abs(q["mass_residual_kg"])<1e-9 and abs(q["energy_residual_j"])<1e-6 for q in (ice,water))
assert abs(water["total_water_mass_kg"]-initial["mass_kg"])<1e-9
assert ret[486]["isError"] and ret[487]["structuredContent"]==water
print("PASS: native MCP continuous water freezes into physical expanded ice and thaws retaining identity, mass and enthalpy; rejected heat leaves world unchanged.")
assert result(505)["cell"]["heat_mj"]==40000 and result(505)["cell"]["moisture_mg"]==100
assert result(507)["paged_heat_mj"]==40000 and result(507)["residual_heat_mj"]==0
assert result(508)["temperature_mc"]==20000
assert result(515)["cell"]["id"]==1 and result(515)["cell"]["heat_mj"]==4150 and result(515)["cell"]["moisture_mg"]==100
assert result(514)["total_heat_mj"]==4150 and result(514)["residual_heat_mj"]==0
extra=requests[:2]+[chunks(520,"restore_checkpoint",text=result(509)["text"]),chunks(521,"restore_chunk",text=result(506)["text"]),
    chunks(522,"temperature",x=15,y=4,z=4),chunks(523,"thermal_step",dt_ms=1000,steps=5),chunks(524,"temperature",x=16,y=4,z=4)]
p=subprocess.run([server],input="\n".join(map(json.dumps,extra))+"\n",capture_output=True,text=True,check=True,timeout=30)
ret={r["id"]:r["result"]["structuredContent"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in range(520,525)}
assert ret[522]["cell"]==result(505)["cell"]
assert ret[524]["cell"]["heat_mj"]>0 and ret[523]["total_heat_mj"]==40000
assert ret[523]["total_moisture_mg"]==100 and ret[523]["residual_heat_mj"]==0 and ret[523]["residual_moisture_mg"]==0
print("PASS: native sparse sensible heat and moisture survive page checkpoint, closed seam insulated, restored seam conducts conservatively, granular transport retains actual fields.")
assert result(706)["hit"]["id"]==2 and abs(result(706)["hit"]["distance_m"]-1.1)<1e-9
assert result(707)["mixed_mode"] and result(707)["runs"]==[] and result(707)["physics_hz"]==120
assert result(708)["solids"][0]["id"]==1 and result(708)["water"][1]["id"]==4
assert replies[709]["result"]["isError"]
assert result(710)["hit"]["id"]==2 and abs(result(710)["hit"]["distance_m"]-1.15)<1e-9
assert result(712)["plan"]["steps"]==6 and result(713)["ticks"]==6
assert result(716)["water"][1]["id"]==4 and result(716)["water"][1]["nominal_edge_m"]==0.075
assert result(716)["external_heat_j"]==1000 and abs(result(716)["mass_residual_kg"])<1e-9 and abs(result(716)["energy_residual_j"])<1e-6
assert result(717)["supported"] and replies[718]["result"]["isError"]
assert result(723)["hit"]["id"]==result(725)["hit"]["id"]==1
assert abs(result(725)["hit"]["distance_m"]-1.15)<1e-9 and result(726)["tick"]==0
print("PASS: same active native World migrates once to mixed 120Hz authority, stable IDs/heat/physical resizing, stale grid rejected and mixed selection verified and read-only native geometry follows actual cube size.")
assert result(736)==result(738) and replies[737]["result"]["isError"]
assert result(739)["tick"]==3 and result(739)["max_distance_error_m"]<1e-8 and result(739)["max_bend_error_rad"]<1e-8
assert result(740)["id"]==3 and abs(result(740)["position"]["x"])<1e-8
assert (result(741)["a"],result(741)["b"],result(741)["c"])==(1,2,3)
assert result(742)["sha256"]!=result(736)["sha256"]
print("PASS: native XPBD pinned assembly achieves exact ordinary distance/bending constraints, stable IDs, actual residuals and unchanged rejected edit.")
bad = subprocess.run([cli,"simulate","1024","1024","600"],capture_output=True, text=True, timeout=10)
assert bad.returncode == 2
print("PASS: MCP handshake, tool discovery, deterministic native CLI parity, conservation, invalid inputs, resources, prompts, denied unknown resource/prompt, CLI limits.")
