import {updateDisplayFrame,faceAt} from "./native-frame.mjs";
import {sceneMatches,updateSceneCounts,gridCellModeLabel} from "./lab-labels.mjs";
"use strict";
const $=id=>document.getElementById(id);
const canvas=$("view"), ctx=canvas.getContext("2d",{alpha:true});
let token=document.querySelector('meta[name="vloodx-token"]').content;
const hosted=token==="__PAGES_PAIRING__";
let labEndpoint="/api/lab";
let hostedConnected=!hosted, pairing=false;
// Hosted lab: the Blood engine runs in this page as WebAssembly, in a worker.
let engine=null,engineSeq=0;const enginePending=new Map();
function engineCall(args){
 if(!engine){
  engine=new Worker(new URL("engine-worker.mjs",import.meta.url),{type:"module"});
  engine.onmessage=({data})=>{const p=enginePending.get(data.id);enginePending.delete(data.id);if(p)data.error?p.reject(new Error(data.error)):p.resolve(data.text)};
  engine.onerror=event=>{for(const p of enginePending.values())p.reject(new Error(event.message||"Engine worker failed"));enginePending.clear()};
 }
 return new Promise((resolve,reject)=>{const id=++engineSeq;enginePending.set(id,{resolve,reject});engine.postMessage({id,request:JSON.stringify(args)})});
}
const scenarios=[
 ["01","Granular sandbox","72 × 1 × 40","Small 2D grid. Granular matter settles around a solid obstacle."],
 ["02","Fluid barrier","96 × 1 × 48","Water and sand share a basin. Remove a barrier cell to change the flow."],
 ["03","Voxel structures","32 × 32 × 26","Two hollow, individually built voxel structures. Remove support to test connectivity."],
 ["04","Bridge & support","52 × 24 × 26","A connected bridge and load. Remove structural cells; disconnected material falls."],
 ["05","Isometric city","64 × 64 × 32","A voxel district with buildings, glass, parks and streets. Every occupied cell is editable."],
 ["06","City stress test","96 × 96 × 40","The larger district increases world volume, occupancy and rendering work."],
 ["07","Prism burst","64 × 64 × 36","A luminous crystal sculpture disperses into its individual native material voxels."],
 ["08","Storm vortex","72 × 72 × 40","A stylized rotating funnel carries loose matter and decorative voxels through a town."],
 ["09","Living fountain","56 × 56 × 32","Conservative basin pump · fractional depth · approximate sky, scene reflections and refraction in Blood CPU."],
 ["10","Micro glass workshop","192 × 1 × 96","A kinematic glass object made from small pixels translates intact and releases each pixel on contact."],
 ["11","Micro ceramic vase","144 × 56 × 56","A detailed hollow ceramic assembly moves as a unit until blocked, then its original voxels settle independently."],
 ["12","Gravity & contacts","48 × 40 × 32","Three loose voxels touch an intact column but must fall; authored beam constraints remain independent of contact."],
 ["13","Caribbean coastal plaza","192 × 128 × 40","Fine native geometry: colonial church, tiled roofs, market stalls, palms, fountain, seawall and pier."],
 ["14","River highlands","144 × 96 × 72","Dense native terrain with layered hills, river, forest, supported bridge and masonry buildings."],
 ["15","Calibrated cube workshop","48 × 36 × 32","Quarter-meter loose cubes, native gravity, controlled drop, slide and stacking."],
 ["16","Tidal archipelago","160 × 120 × 40","Three tropical islands with broad native wave fields, beaches, rock shelves, foliage and a lighthouse."],
 ["17","Rolling & impacts","16 × 8 m","Planar disks · 240 Hz. A heavy wheel rolls down the incline into three lighter bodies. Step or play to see momentum transfer."],
 ["18","Lake spillway","72 × 32 × 22","A raised lake drains through a notch into a stepped waterfall. Watch the dry plain flood, adjust resistance or release bank soil."],
 ["19","Dry Highlands · cube physics","144 × 96 × 72","Large solid-only native terrain from the Highlands generator. Edit every physical cube edge and settle vertically at 60 Hz; liquid coupling uses separate wet landscapes."],
 ["20","Mixed water & solids","2 × 2 × 2 m","A bounded native tank with sixteen wooden cubes and 200 water parcels. Inspect actual positions, resize, apply measured heat and step the 120 Hz model."],
 ["21","Fractional water · refill","7 × 5 × 5 · 100 mm","Bounded native shallow pool. Remove water and watch surrounding water flow into the vacant column. Actual fractional surfaces and conserved roots at 120 Hz."],
 ["22","Fractional water · obstacle","7 × 5 × 5 · 100 mm","Lift the center static obstacle to a supported dry destination and watch native water fill the vacancy. This bounded model does not simulate moving rigid bodies through water."],
];
const names=["Empty","Stone","Sand","Water","Brick","Stucco","Glass","Asphalt","Soil / grass","Roof","Trim","Leaves","Wood"];
names[20]="Steel";names[25]="Quartz crystal";names[26]="Aluminum";names[27]="Copper";names[28]="Gypsum plaster";
const validMaterial=m=>Number.isInteger(m)&&((m>=0&&m<=12)||m===20||(m>=25&&m<=28));
const shallowScenario=i=>i===20||i===21;
let shallowMode=false,shallowSelected=null,shallowLift=null,shallowLastRead=0;
let frameSerial=0,materialSerial=0,frameTask=null,nativeImage=null,cameraMoving=false,cameraTimer=null;
function cameraMotion(){
 if(!nativeView()){render();return}
 cameraMoving=true;clearTimeout(cameraTimer);render();
 cameraTimer=setTimeout(()=>{cameraMoving=false;render()},170);
}
function nativeView(){return true}
// Fixed quality: neither playback state nor an active gesture can change
// the selected native framebuffer sampling or material LOD.
function materialSurfaceAvailable(s){return !shallowMode&&!!s&&s.depth>1&&!s.cube_mode&&!s.mixed_mode&&!s.oriented_mode&&!s.bodies?.length}
function frameRequest(){
 const factor=Math.min(devicePixelRatio||1,1920/width,1280/height,Math.sqrt(2073600/(width*height)));
 const fw=Math.max(96,Math.floor(width*factor)),fh=Math.max(96,Math.floor(height*factor));
 return {op:"frame",fw,fh,fit_width:fw,fit_height:fh,
   pan_x:Math.round(panX*factor),pan_y:Math.round(panY*factor),turn:rotation,
   zoom:cameraZoom,grid:shallowMode?false:showGrid,shadows:prefs.shadows,detail:shallowMode?1:Number($("detail").value),...(materialSurfaceAvailable(state)&&$("surfaceMaterials").value==="recipe"?{surface_materials:true}:{})};
}
function requestFrame(advanceSteps=0){
 frameSerial++;
 canvas.setAttribute("aria-busy","true");
 if(frameTask)return frameTask;
 frameTask=(async()=>{
  while(nativeView()){
   const serial=frameSerial,started=performance.now(),request=frameRequest();
   const key=JSON.stringify(request);
   if(nativeImage?.key===key)request.base=nativeImage.serial;
   const steps=advanceSteps;advanceSteps=0;
   let f;
   if(steps){
    const result=await call({...request,op:steps>5?"step_live_frame":"step_frame",steps,compact:true,material_base:materialSerial,cached:$("solver").value==="cached"});
    f=result.state.frame;
    applyPlayback(result);
   }else{({state:f}=await call(request))}
   if(!nativeView())break;
   if(serial!==frameSerial&&!cameraMoving)continue;
   if(f.tick!==state.tick)throw Error("Frame tick changed · refresh the scene");
   const decoded=updateDisplayFrame(f,nativeImage);
   const {rgba,owners}=decoded;
   const resized=canvas.width!==f.width||canvas.height!==f.height;
   if(resized){canvas.width=f.width;canvas.height=f.height}
   if(decoded.changed||resized)ctx.putImageData(new ImageData(rgba,f.width,f.height),0,0);
   nativeImage=Object.assign(decoded,{key,turn:f.turn,mixedOwnerIds:f.mixed_owner_ids||[]});
   transform={flat:state.depth===1,scale:f.scale*width/f.width,ox:f.ox*width/f.width,oy:f.oy*height/f.height};
   // Retain a visible top-face selection for existing center-target controls.
   faces=[];
   for(let r=0;!shallowMode&&!state.bodies?.length&&!state.cube_mode&&!state.mixed_mode&&r<Math.max(f.width,f.height)&&faces.length===0;r+=2){
    for(const sign of [-1,1]){
     const row=Math.floor(f.height/2)+r*sign;if(row<0||row>=f.height)continue;
     for(let col=0;col<f.width;col++){
      const tag=owners[row*f.width+col];if(!tag||(tag&3))continue;
      const hit=faceAt(tag,state,f.turn),x=col*width/f.width,y=row*height/f.height;
      faces.push({...hit,minX:x,maxX:x,minY:y,maxY:y});
     }
    }
   }
   nativeFaceCells=f.cells;renderMs=performance.now()-started;
   $("nativeSurfaceCells").textContent=fmt(f.cells);$("submitted").textContent=fmt(f.faces);
   $("viewBadge").textContent="BLOOD CPU · "+f.width+" × "+f.height;
   $("gpuMs").textContent="—";$("drawMs").textContent=(f.raster_ns/1e6).toFixed(2)+" ms";
   $("pixelScale").textContent=(f.scale*(transform.flat?1:2)).toFixed(1)+" buffer px / cell · "+renderMs.toFixed(1)+" ms frame";
   const pitch=state.cube_mode||state.mixed_mode?metric(state.cube_size_mm)+" mm physical edge":state.cell_mm?metric(state.cell_mm/f.detail)+" mm surface pitch · "+metric(state.width*state.cell_mm/1000)+" m wide":"";
   $("frameReport").textContent=["Tick "+f.tick+" · "+fmt(f.visible_pixels)+" visible px",shallowMode?"Native fractional liquid · fixed 1×":state.mixed_mode?"Native mixed material bodies":state.cube_mode?"Independent native body faces":f.detail+"× surface LOD · "+fmt(f.fine_faces)+" detail faces",pitch,(f.reused?"Solid layer reused":"Fresh raster")+" · "+(f.delta?"Δ ":"")+fmt(f.pixels.length)+" B",
    shallowMode?"120 Hz native shallow authority · actual surface height":state.mixed_mode?"120 Hz native mixed authority · nominal liquid parcels":state.cube_mode?"Axis-aligned contacts · 120 Hz substeps":f.fine_axis?metric((state.cell_mm||250)/f.fine_axis)+" mm fine · "+fmt(f.edited_blocks)+"/"+fmt(f.fine_chunks)+" edited blocks drawn · "+fmt(f.fine_grains)+" active grains":"Coarse physics · separate microscope"].filter(Boolean).join("\n");
   canvas.dataset.lod=f.detail;canvas.dataset.tick=f.tick;canvas.dataset.renderer="native";
   canvas.dataset.cameraPreview=String(cameraMoving);canvas.dataset.livePreview=String(playing);

   if(serial!==frameSerial)continue;
   break;
  }
 })().catch(error=>{setPlaying(false);status(error.message);nativeImage=null;materialSerial=0}).finally(()=>{
  frameTask=null;canvas.setAttribute("aria-busy","false");
 });
 return frameTask;
}

let state=null,grid=null,nativeFaceCells=0,faces=[],lastRuns=null,scene=12,rotation=0,panX=0,panY=0,cameraZoom=1000;
let mixedSelection=null;
let playing=false,mode="hand",width=0,height=0,transform=null,drag=null,renderMs=0;
let requestCount=0,showGrid=false,loopToken=0,clockLast=0,clockDebt=0;
const fmt=n=>typeof n==="string"&&/^\d{16,}$/.test(n)?BigInt(n).toLocaleString("en-US"):Number(n).toLocaleString("en-US");
const metric=n=>Number(n.toPrecision(9));
const edgeUnits={mm:1,cm:10,m:1000,um:0.001,in:25.4};
const unitLabel=u=>u==="um"?"µm":u;
let edgeUnit="mm",edgeEditUnit="mm",edgeApplying=false;
const currentEdge=s=>s?.cube_size_mm||s?.cell_mm||250;
const edgeText=(mm,unit=edgeUnit)=>metric(mm/edgeUnits[unit])+" "+unitLabel(unit);
function edgeLimits(){return state?.mixed_mode||state?.cube_resize_hz===120?[20,400]:[1,1000]}
function formatEdgeEditor(mm,unit){
 const input=$("physicalSizeInput"), [min,max]=edgeLimits(),factor=edgeUnits[unit];
 input.min=String(min/factor);input.max=String(max/factor);
 input.step="any";input.setAttribute("aria-label","Physical cube edge in "+unitLabel(unit));
 input.value=Number.isFinite(mm)?String(metric(mm/factor)):"";
}
const worlds=new Set([8,12,13,15,17,18]);
const sceneKinds=["Granular · 2D","Fluid · 2D","Structures","Structures","City","Stress test","Sandbox","Atmosphere","Water","Micro · 2D","Micro · 3D","Contacts","Coast","Highlands","Contacts","Islands","Planar · Blood raster","Lake","Large solid physics","Mixed materials · 120 Hz","Shallow liquid · 120 Hz","Shallow liquid · 120 Hz"];
scenarios.forEach((s,i)=>{
 const b=document.createElement("button");b.className="scene";b.dataset.scenario=i;
 b.setAttribute("aria-label",s[1]+" · "+s[2]+" · "+sceneKinds[i]);
 b.setAttribute("aria-current","false");
 const preview=document.createElement("span");preview.className="scene-preview";
 {const img=document.createElement("img");img.src="thumbnails/"+String(i).padStart(2,"0")+".webp";img.alt="";img.loading="lazy";img.width=256;img.height=144;preview.append(img)}
 const num=document.createElement("em");num.textContent=s[0];preview.append(num);
 const body=document.createElement("div");body.className="scene-info";
 const label=document.createElement("b");label.textContent=s[1];
 const kind=document.createElement("span");kind.className="scene-kind";kind.textContent=sceneKinds[i];
 const dimensions=document.createElement("small");dimensions.textContent=s[2];
 body.append(kind,label,dimensions);b.append(preview,body);b.onclick=()=>load(i);$("scenes").append(b);
});
updateSceneCounts($("sceneTotal"),$("sceneFilter").children,$("scenes").children,worlds);
function filterScenes(filter){
 let count=0;
 for(const b of $("sceneFilter").children)b.setAttribute("aria-pressed",String(b.dataset.filter===filter));
 for(const button of $("scenes").children){
  button.hidden=!sceneMatches(button.dataset.scenario,filter,worlds);
  if(!button.hidden)count++;
 }
 $("sceneCount").textContent=count+" "+(filter==="nature"?"worlds":filter==="labs"?"physics labs":"scenes")+" · native frame previews";
}
$("sceneFilter").onclick=e=>{
 const option=e.target.closest("button[data-filter]");
 if(option)filterScenes(option.dataset.filter);
};
filterScenes("nature");
function status(text){$("status").textContent=text}
// Playback controls wall-clock pacing only. The Blood step itself has a
// fixed native duration; changing speed never changes gravity, dt or quality.
function nativePlaybackHz(s=state){
 if(shallowMode)return 120;
 if(s?.environment?.weather_ticks>0)return s.environment.weather_hz;
 if(s?.bodies?.length)return 30; // eight 240 Hz rigid substeps per world tick
 return Number(s?.physics_hz)||60;
}
function playbackQuantum(s=state){return 1000/(nativePlaybackHz(s)*Number($("tickRate").value))}
function setPlaying(value){
 if(playing!==value){loopToken++;clockLast=performance.now();clockDebt=value?playbackQuantum():0}
 playing=value;canvas.dataset.livePreview=String(value);
 $("liveState").dataset.running=String(value);$("liveState").textContent=value?"LIVE WORLD":"SYNCING WORLD";
}
// Preserve exact u64 counts beyond the JavaScript safe integer range.
const parseReply=(args,text)=>JSON.parse((args.op.startsWith("micro_")||args.op==="resolution")?text.replace(/("(?:occupied|logical_capacity)"\s*:\s*)(\d{16,})/g,'$1"$2"'):text);
async function call(args){
 if(hosted){
  const started=performance.now();
  const result=parseReply(args,await engineCall(args));
  if(result.error)throw new Error(result.error);
  // The local server reports its round trip; report the worker's here.
  result.roundtrip_ms=performance.now()-started;
  requestCount++; return result;
 }
 const response=await fetch(labEndpoint,{method:"POST",headers:{"Content-Type":"application/json","X-Vloodx-Token":token},body:JSON.stringify(args)});
 const result=parseReply(args,await response.text());
 if(!response.ok)throw new Error(result.error||"Native engine error");
 requestCount++; return result;
}
function decode(s){
 const result=new Uint8Array(s.width*s.depth*s.height);let offset=0;
 for(let i=0;i<s.runs.length;i+=2){
  const n=s.runs[i],material=s.runs[i+1];
  if(!Number.isInteger(n)||n<=0||offset+n>result.length||!validMaterial(material)) throw Error("Invalid native raster");
  result.fill(material,offset,offset+n);offset+=n;
 }
 if(offset!==result.length) throw Error("Incomplete native raster");
 return result;
}
function updateStats(result){
 const s=result.state;
 $("nativeClock").textContent=nativePlaybackHz(s)+" Hz native · "+(1000/nativePlaybackHz(s)).toFixed(2)+" ms per tick";
 $("physicalCubeSize").textContent=s.bodies?.length?"Rigid workshop":"Cube "+edgeText(currentEdge(s));
 $("physicalCubeSize").disabled=shallowMode||!!s.bodies?.length;
 $("physicalCubeSize").title=shallowMode?"This bounded shallow model uses a fixed 100 mm physical edge":s.cube_resize_supported?"Edit physical cube edge and unit; centers stay fixed":"Physical resizing requires a supported native world; unsupported worlds remain unchanged.";
 if(s.cube_mode||s.mixed_mode){
  $("environment").hidden=true;document.querySelector(".powers").hidden=true;
  for(const id of ["solver","grid","radius","material","viscosity","microDemoOpen","settings","detail"])$(id).disabled=true;
  for(const el of document.querySelectorAll("[data-mode]"))el.disabled=!(s.mixed_mode?["pan","inspect"]:["pan","hand","inspect"]).includes(el.dataset.mode);
  $("effectState").textContent="INDEPENDENT NATIVE CUBES";$("effectMoves").textContent=fmt(s.cube_count)+" bodies · "+metric(s.cube_size_mm)+" mm edge";
 }
 const env=s.environment;
 $("environment").hidden=shallowMode||s.cube_mode||s.mixed_mode||s.depth===1||!env;
 $("mixedHeatPanel").hidden=!s.mixed_mode;
 if(s.mixed_mode){$("mixedHeatApply").disabled=!mixedSelection;
  if(mixedSelection){const c=[...s.mixed.solids,...s.mixed.water].find(c=>c.id===mixedSelection.id);if(c)showMixedInspection(c);}
 }
 if(env){
  const flow=env.projected?"CFD · 8 × 8":env.detailed?"CFD waiting for open water":env.flow?"Shallow water · 8 × 8":"";
  const lines=[];
  if(flow)lines.push(flow,"Origin "+env.x0+", "+env.y0+" · "+env.wet+"/64 wet","Hydro "+fmt(env.hydro_steps)+" · CFD "+fmt(env.cfd_steps));
  if(env.supply_nl)lines.push("Rain · "+env.rain_ticks+" ticks left","Runoff "+fmt(env.runoff_cells)+" cells · Soil "+(env.soil_nl/1e9).toFixed(2)+" L","Stored "+(env.retained_nl/1e9).toFixed(2)+" L · Eroded "+fmt(env.eroded));
  if(env.runoff_transport_nl)lines.push("Downhill runoff "+(env.runoff_transport_nl/1e9).toFixed(2)+" L · "+fmt(env.runoff_moves)+" moves");
  if(s.wind?.length)lines.push("Breeze · "+s.wind.length/2+" samples");
  if(env.thermal_contacts)lines.push("Heat exchanges "+fmt(env.thermal_contacts));
  $("climateReport").textContent=lines.join("\n");
 }
 $("viscosity").value=String(s.water_resistance||0);
 $("viscosity").disabled=shallowMode||s.cube_mode||s.mixed_mode||!!s.bodies?.length;
 $("tiles").textContent=fmt(s.mesh_tiles||0);
 $("occupied").textContent=fmt(s.occupied);$("capacity").textContent=fmt(s.width*s.depth*s.height);

 $("tick").textContent=fmt(s.tick);$("nativeMs").textContent=(s.step_ns/1e6).toFixed(3)+" ms";
 $("scanned").textContent=fmt(s.scanned);$("drawMs").textContent=renderMs.toFixed(1)+" ms";
 $("roundtrip").textContent=Number.isFinite(result.roundtrip_ms)?result.roundtrip_ms.toFixed(1)+" ms":"—";
 $("releasedCells").textContent=fmt(s.released_total||0);$("looseCells").textContent=fmt(s.loose_cells||0);
 $("airborneCells").textContent=fmt(s.airborne_loose||0);$("contactVoxel").textContent=(s.orb_hit_id||s.contact_id)?fmt(s.orb_hit_id||s.contact_id):"—";
 $("contactAttempts").textContent=fmt(s.contacts||0);$("nativeSurfaceCells").textContent=fmt(nativeFaceCells);$("nativeMeshMs").textContent=(Number(s.surface_ns||0)/1e6).toFixed(2)+" ms";$("removed").textContent=fmt(s.removed)+" erased · "+fmt(s.moves)+" moves / tick"+(s.cube_mode?" · "+metric(s.cube_size_mm)+" mm bodies / 60 Hz":s.bodies?.length?" · 240 Hz":s.physical?" · "+(s.cell_mm>=10?metric(s.cell_mm/10)+" cm":s.cell_mm+" mm")+" cells / "+s.physics_hz+" Hz":"");
 const active=s.effect_running??(s.effect_kind&&s.effect_age<s.effect_duration);
 for(const b of document.querySelectorAll("[data-weather]"))b.setAttribute("aria-pressed",String(!!env?.weather_ticks&&Number(b.dataset.weather)===env.weather_mode));
 if(shallowMode){$("effectState").textContent="NATIVE SHALLOW LIQUID";return}
 if(env?.weather_ticks>0){$("effectState").textContent=(["","RAIN","WIND","RAINSTORM","LONG WAVE","EMBER SHOWER","FROST","SNOWFALL","FOG / DEW","DROUGHT","STRONG WIND","HEATWAVE","ZERO GRAVITY","WARM MINERAL SHOWER"][env.weather_mode]||"WEATHER")+" · NATIVE";$("effectMoves").textContent=(env.weather_ticks/env.weather_hz).toFixed(1)+" s remaining";return}
 $("effectState").textContent=s.orb_state===1?"ORB / IN FLIGHT":s.orb_state===3?"NO CONTACT / MISSED":s.assembly_state===1?"INTACT / TRANSLATING":s.assembly_state===2?"FRACTURED / INDEPENDENT":active?"NATIVE EFFECT / ACTIVE":s.effect_kind?"EFFECT COMPLETE":"PHYSICAL WORLD";
 if(s.mixed_mode){const m=s.mixed;$("effectState").textContent="NATIVE MIXED MATERIALS";$("effectMoves").textContent=fmt(m.solids.length)+" solids · "+fmt(m.water.length)+" water parcels · "+m.ice_mass_kg.toFixed(3)+" kg ice";return}
 if(s.cube_mode){$("effectState").textContent="INDEPENDENT NATIVE CUBES";$("effectMoves").textContent=fmt(s.cube_count)+" bodies · "+metric(s.cube_size_mm)+" mm edge";return}
 if(s.bodies?.length){
  $("effectState").textContent=s.bodies.length+" RIGID DISKS";
  $("effectMoves").textContent=s.rigid_ticks+" substeps · 240 Hz";
  $("inspector").textContent="Wheel 01 · "+s.bodies[0].vx.toFixed(2)+" m/s horizontal · "+s.bodies[0].spin.toFixed(2)+" rad/s";
  return;
 }
 $("effectMoves").textContent=s.assembly_state===2?fmt(s.assembly_fragments)+" original fragments":s.assembly_state===1?fmt(s.assembly_moves)+" grouped moves":fmt(s.effect_total||0)+" force inputs";
}
function applyPlayback(result){
 const packet=result.state,s=packet.snapshot;
 if(packet.material_delta){
  if(!state||state.cube_mode||s.cube_mode||state.mixed_mode||s.mixed_mode||packet.material_base!==materialSerial||grid.length!==s.width*s.depth*s.height)throw Error("Missing native material baseline");
  const patch=packet.material_patch;
  if(!Array.isArray(patch)||patch.length%2)throw Error("Invalid native material patch");
  let last=-1;
  for(let i=0;i<patch.length;i+=2){
   const k=patch[i],m=patch[i+1];
   if(!Number.isInteger(k)||k<=last||k>=grid.length||!validMaterial(m))throw Error("Invalid native material patch");
   last=k;
  }
  for(let i=0;i<patch.length;i+=2)grid[patch[i]]=patch[i+1];
  state=s;lastRuns=null;updateStats({state:s,roundtrip_ms:result.roundtrip_ms});
 }else{apply({state:s,roundtrip_ms:result.roundtrip_ms},true,false)}
 materialSerial=packet.material_serial;
}
function apply(result,force=false,draw=true){
 materialSerial=0;
 const s=result.state;
 const changed=force||!state||state.width!==s.width||state.depth!==s.depth||state.height!==s.height||!lastRuns||lastRuns.length!==s.runs.length||s.runs.some((v,i)=>v!==lastRuns[i]);
 state=s;
 if(s.cube_mode||s.mixed_mode){grid=new Uint8Array(1);lastRuns=[];updateStats(result);if(draw)render();return}
 if(changed){grid=decode(s);lastRuns=s.runs}
 updateStats(result);if(draw)render();
}
// Serialize user actions behind any current native tick. Only automatic
// playback may skip a request. Never let an old response start another loop.
let tail=Promise.resolve(),pending=0;
function enqueue(fn){
 pending++;
 const task=tail.then(async()=>{await fn();await frameTask});
 tail=task.catch(e=>{setPlaying(false);status(e.message)}).finally(()=>pending--);
 return tail;
}
function action(fn){
 setPlaying(false);
 return enqueue(fn).then(()=>{if(state&&(!hosted||hostedConnected)&&!pending&&!document.querySelector("dialog[open]"))resume();});
}
function resume(){
 if(!playing&&pending<=1){setPlaying(true);loop()}
}
const climateTips={
 hydro:"Click water to center the flow solver.",
 cfd:"Click open water. CFD needs 8 × 8 connected wet columns at one level.",
 shower:"Click terrain to supply a 40-tick rain front.",
 freeze:"Click water to freeze it or soil to cool it.",
 melt:"Click ice to melt it or soil to warm it.",
 evaporate:"Click water to create a rising vapor parcel.",
 condense:"Click a vapor parcel to return it to liquid."
};
function tool(next){
 if(shallowMode&&!["pan","inspect","shallow_remove","shallow_lift"].includes(next))next="inspect";
 if(next!=="shallow_lift")shallowLift=null;
 $("climateHint").textContent=climateTips[next]||"Choose a tool and click the landscape.";
 mode=next;
 canvas.dataset.tool=mode;

 const aiming=mode==="drop";
 $("throw").setAttribute("aria-pressed",String(aiming));
 $("throw").title=aiming?"Cancel aiming (Esc)":"Select a target in the world";
 $("throw").querySelector("span").textContent=aiming?"Cancel aim":"Aim bomb";
 document.body.classList.toggle("aiming",aiming);
 const hints={shallow_remove:"Click a water surface to remove its actual volume",shallow_lift:"Select a static obstacle, then a supported dry destination",paint:"Place "+$("material").selectedOptions[0].text+" on a face",erase:"Erase · "+$("radius").selectedOptions[0].text,inspect:"Click to inspect material and identity",ripple:"Click water to send a ripple",micro_open:"Select a block · Shift for adjacent air",cut_column:"Click to remove a vertical column"};
 document.querySelector(".hint").textContent=hints[mode]||climateTips[mode]||(aiming?"Click a voxel to drop · Esc cancels":mode==="hand"?"Drag to lift · Wheel while holding for depth · Esc cancels":mode==="pan"?"Drag to move the camera":"Click a pixel · Shift-drag to pan");
 for(const button of document.querySelectorAll("[data-mode]")){
  const selected=button.dataset.mode===mode;
  button.classList.toggle("active",selected);button.setAttribute("aria-pressed",String(selected));
 }
}
function previewScene(i){
 scene=i;
 for(const b of $("scenes").children){const selected=Number(b.dataset.scenario)===i;b.classList.toggle("active",selected);b.setAttribute("aria-current",String(selected));b.setAttribute("aria-pressed",String(selected))}
 $("sceneName").textContent=scenarios[i][1];$("description").textContent=scenarios[i][3];
 const img=$("offlineSceneImage");
 img.hidden=false;
 {img.src=(worlds.has(i)||i===16?"previews/":"thumbnails/")+String(i).padStart(2,"0")+".webp";img.alt="Native Blood render of "+scenarios[i][1]}
 $("offlineSceneNote").textContent="Recorded native frame · connect to interact";
}
function load(i){if(hosted&&!hostedConnected){previewScene(i);return Promise.resolve()}return action(()=>resetScene(i))}
async function resetScene(i){
 status("Building scene in Blood…");
 const profile=shallowScenario(i)?{cell_mm:100}:i!==16&&i!==19&&prefs.edge?{edge_dmm:Math.round(prefs.edge*10),gravity_mm:prefs.gravity}:{};
 const result=await call({op:"reset",scenario:i,divisions:prefs.divisions,...profile});
 const s=result.state,flat=s.depth===1,rigid=!!s.bodies?.length;
 const pool=shallowScenario(i);
 if(pool){
  const contract=(await call({op:"world_contract"})).state;
  if(contract.kind!==6||contract.native_hz!==120||s.physics_hz!==120)throw Error("Expected native shallow authority");
 }
 shallowMode=pool;shallowSelected=null;shallowLift=null;shallowLastRead=0;
  document.querySelector('[data-mode="micro_open"]').textContent="Microscope "+prefs.divisions+"×";
 clearTimeout(cameraTimer);cameraMoving=false;nativeImage=null;scene=i;rotation=0;panX=panY=0;cameraZoom=1000;mixedSelection=null;tool(shallowMode||s.mixed_mode?"inspect":rigid?"pan":"hand");
 for(const b of document.querySelectorAll(".scene")){
  const selected=Number(b.dataset.scenario)===i;
  b.classList.toggle("active",selected);b.setAttribute("aria-current",String(selected));
  b.setAttribute("aria-pressed",String(b.classList.contains("active")));
 }
 $("sceneName").textContent=scenarios[i][1];$("description").textContent=scenarios[i][3];
 $("rotate").disabled=flat;$("renderer").disabled=rigid;$("microDemoOpen").disabled=false;$("settings").disabled=false;$("detail").disabled=false;closeCubeEditor();
 for(const id of ["solver","grid","radius","material"])$(id).disabled=rigid;
 for(const button of document.querySelectorAll("[data-mode]")){
  button.disabled=(rigid&&button.id!=="pan")||(flat&&(button.dataset.mode==="ripple"||Object.hasOwn(climateTips,button.dataset.mode)));
 }
 for(const id of ["weatherButtons","weatherCooldown","stopFx","throw","bomb"])$(id).hidden=flat||s.assembly_state!==0;
 document.querySelector(".powers").hidden=flat||s.assembly_state!==0;
 $("shallowPanel").hidden=!pool;
 $("shallowProbe").textContent="";
 $("legacyEditSection").hidden=pool;
 $("viscosity").closest("label").hidden=pool;
 for(const id of ["hand","grid","microDemoOpen","settings"])$(id).hidden=pool;
 for(const b of $("belt").querySelectorAll("[data-mode]"))b.hidden=pool&&!["pan","inspect"].includes(b.dataset.mode);
 if(pool){
  for(const id of ["solver","grid","detail","surfaceMaterials","settings","microDemoOpen","releaseMode","radius","material","viscosity"])$(id).disabled=true;
  document.querySelector(".powers").hidden=true;
  for(const b of document.querySelectorAll("[data-mode]"))b.disabled=!["pan","inspect","shallow_remove","shallow_lift"].includes(b.dataset.mode);
  $("shallowRestore").disabled=!readShallowCheckpoint(i);
  $("shallowLift").hidden=i!==21;
 }else {$("releaseMode").disabled=false}
 $("tickRate").value="1";
 $("inspector").textContent="No selection";apply(result,true);
 if(pool)await refreshShallow();
 status(pool?"Native shallow pool · choose Inspect, Remove water or available static lift":s.mixed_mode?"Native mixed tank · select a body to inspect or apply heat":rigid?"Rigid workshop · live simulation":"Native engine live · click a voxel to edit");
}
async function advance(steps=Number($("batch").value)){
 // Wait for any camera-only native response so the advance owns a single
 // state+frame transaction. A gesture during this request redraws only;
 // it must never cause a second physical step.
 if(frameTask)await frameTask;
 await requestFrame(steps);
 if(shallowMode){if(performance.now()-shallowLastRead>350)await refreshShallow();return}
 if(state.orb_state===1)status(state.drops.length+" falling · "+state.impacts+" contacts");
 else if(state.orb_state===2)status("Prism contact #"+state.orb_hit_id+" · "+fmt(state.effect_total)+" force inputs");
 else if(state.orb_state===3)status("Miss · no material on that path");
 else if(state.effect_kind&&!state.effect_running&&!state.effect_total)status("No material moved · try a scene with compatible material");
 else status("Native simulation active");
}
async function loop(generation=loopToken){
 if(!playing||generation!==loopToken)return;
 const quantum=playbackQuantum(),now=performance.now();
 clockDebt+=Math.max(0,now-clockLast);clockLast=now;
 // Retain elapsed time while native frames are pending; report backlog and
 // catch up with bounded native batches, without dropping physical ticks.
 if(clockDebt>1000){
  $("liveState").textContent="LIVE · CATCHING UP";
  $("liveState").title="Native simulation is catching up; no steps are fabricated.";
 }else {$("liveState").textContent="LIVE WORLD";$("liveState").title="Native physics advances continuously";}

 const due=Math.floor(clockDebt/quantum);
 const ordinary=Math.max(2,Number($("batch").value));
 const catchup=clockDebt>250?Math.max(ordinary,Math.min(30,Math.floor(10000000/Math.max(1,state?.step_ns||10000000)))):ordinary;
 const steps=Math.min(catchup,due);
 if(steps>0&&!pending){clockDebt-=steps*quantum;await enqueue(()=>advance(steps))}
 if(playing&&generation===loopToken)setTimeout(()=>loop(generation),Math.max(0,quantum-clockDebt-(performance.now()-clockLast)))
}
$("tickRate").onchange=()=>{clockLast=performance.now();clockDebt=0;};
for(const id of ["radius","material"])$(id).addEventListener("change",()=>{
 if(mode==="paint"||mode==="erase")tool(mode);
});
$("reset").onclick=()=>load(scene);
let weatherBusy=false,weatherReadyAt=0,weatherCooldownTimer=null;
function updateWeatherCooldown(){
 const remaining=Math.max(0,weatherReadyAt-performance.now());
 const disabled=weatherBusy||remaining>0;
 for(const b of document.querySelectorAll("[data-weather]"))b.disabled=disabled;
 $("weatherCooldown").textContent=weatherBusy?"Launching…":remaining>0?Math.ceil(remaining/1000)+"s":"Ready";
 clearTimeout(weatherCooldownTimer);
 if(remaining>0)weatherCooldownTimer=setTimeout(updateWeatherCooldown,Math.min(remaining,120));
}
function startWeather(kind){
 if(shallowMode)return;
 if(weatherBusy||performance.now()<weatherReadyAt)return;
 weatherBusy=true;updateWeatherCooldown();
 return action(async()=>{
  let success=false;
  try{
   apply(await call({op:"weather_start",kind}),true);
   success=true;weatherReadyAt=performance.now()+3000;
   status("Atmospheric simulation · 10 native seconds; new launch replaces the active condition");
  }catch(error){status(error.message)}
  finally{
   weatherBusy=false;updateWeatherCooldown();
   if(success)resume();
  }
 });
}
$("weatherButtons").onclick=e=>{const b=e.target.closest("[data-weather]");if(b&&!b.disabled)startWeather(Number(b.dataset.weather));};
$("stopFx").onclick=()=>action(async()=>{apply(await call({op:"weather_stop"}));status("Weather stopped · world remains live")});
$("throw").onclick=()=>{
 tool(mode==="drop"?"hand":"drop");
 status(mode==="drop"?"Choose a voxel for the arcade prism":"Aim cancelled");
};
document.addEventListener("keydown",e=>{
 if(document.querySelector("dialog[open]")||e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||e.target.closest("input,select,textarea,[contenteditable]"))return;
 if(e.key==="Escape"){
  cancelDrag();tool(shallowMode||state?.mixed_mode?"inspect":state?.bodies?.length?"pan":"hand");return;
 }
 if(!state||drag||e.repeat)return;
 if(e.code==="Space"&&e.target.closest("button,summary,a"))return;
 const button=/^[1-6]$/.test(e.key)?$("belt").children[Number(e.key)-1]:null;
 if(button&&!button.disabled){
  e.preventDefault();button.click();canvas.focus({preventScroll:true});
 }
});
$("bomb").onclick=()=>{
 // Pick a visible column only. The native sweep determines the actual hit.
 let best=null,distance=Infinity;
 for(const f of faces){
  if(f.normal[2]!==1)continue;
  const x=(f.minX+f.maxX)/2,y=(f.minY+f.maxY)/2;
  if(x<0||x>=width||y<0||y>=height)continue;
  const score=(x-width/2)**2+(y-height/2)**2+(f.z===0?width*width:0);
  if(score<distance){best=f;distance=score}
 }
 if(!best){status("No target visible · fit the world and try again");return}
 tool("hand");editHit(best,"drop");
};
$("viscosity").onchange=()=>{
 const viscosity=Number($("viscosity").value);
 enqueue(async()=>{apply(await call({op:"resistance",viscosity}));status("Native flow resistance updated")});
};
$("detail").onchange=()=>render();
$("surfaceMaterials").onchange=()=>render();
$("solver").onchange=()=>status($("solver").value==="cached"?"Active-cell traversal enabled":"Dense reference traversal enabled");
for(const id of ["tools","climateTools","belt"])$(id).onclick=e=>{
 const b=e.target.closest("button[data-mode]");if(!b||b.disabled)return;
 tool(b.dataset.mode);status("Tool · "+(b.querySelector("span")?.textContent||b.textContent));
};
const defaults={divisions:100,edge:0,gravity:9810,shadows:true,auto:true};
const prefKey="vloodx.settings.v1";
function readPrefs(){
 try{
  const p=JSON.parse(localStorage.getItem(prefKey));
  if(p&&Number.isInteger(p.divisions??100)&&(p.divisions??100)>=1&&(p.divisions??100)<=10000&&Number.isInteger(p.edge*10)&&p.edge>=0&&p.edge<=1000&&[1620,3710,9810,19620].includes(p.gravity)&&
   typeof p.shadows==="boolean"&&typeof p.auto==="boolean")return {...p,auto:true,divisions:p.divisions??100};
 }catch{}
 return {...defaults};
}
let prefs=readPrefs();
function draft(){
 const divisions=Number($("divisions").value==="custom"?$("customDivisions").value:$("divisions").value);
 const edge=$("cubeSize").value==="custom"?Math.round(Number($("customEdge").value)*10000)/10:Number($("cubeSize").value);
 return {divisions,edge,gravity:Number($("gravity").value),shadows:$("shadows").checked,auto:true};
}
function needsReset(p){
 return scene!==16&&(prefs.edge!==p.edge||p.edge&&p.gravity!==prefs.gravity);
}
function describeSettings(){
 const p=draft(),edge=p.edge||250;
 for(const [row,input,select] of [["customRow","customEdge","cubeSize"],["divisionRow","customDivisions","divisions"]]){
  $(row).hidden=$(select).value!=="custom";$(input).disabled=$(row).hidden||scene===16;
 }
 $("gravity").disabled=!p.edge||scene===16;
 $("cubeSize").disabled=scene===16;
 $("divisions").disabled=scene===16;
 $("scaleReadout").textContent=scene===16?"The rigid workshop uses fixed SI geometry. Select a voxel scene to change cube size.":
  !$("customEdge").validity.valid||!$("customDivisions").validity.valid?"Use 0.0001–1 m in steps of 0.0001 m and 1–10000 whole divisions.":
  (p.edge||state.physical?[state.width,state.depth,state.height].map(v=>metric(v*edge/1000)).join(" × ")+" m world. ":"25 cm reference grid. ")+
  metric(edge/p.divisions)+" mm per fine cube · "+fmt(p.divisions**3)+" per base cube. Fixed extent. Edited blocks render through 16×, larger ratios use the microscope.";
 $("settingsNotice").textContent=needsReset(p)?"Changing physics rebuilds this scene and clears its edits.":"Live changes keep time and compatible edits. Limit 1,048,576 overrides and 256 edited blocks per frame. Active or sleeping grains lock pitch.";
 $("saveSettings").textContent=needsReset(p)?"Apply & reset scene":"Apply";
}
function fillPrefs(p){
 $("divisions").value=[4,8,16,25,100,1000,2500].includes(p.divisions)?String(p.divisions):"custom";
 $("customDivisions").value=p.divisions;
 $("cubeSize").value=[0,.1,10,50,100,125,250,500,1000].includes(p.edge)?String(p.edge):"custom";
 $("customEdge").value=metric((p.edge||10)/1000);
 $("gravity").value=String(p.gravity);
 $("shadows").checked=p.shadows;describeSettings();
}
let resumeSettings=false;
$("settings").onclick=()=>{
 resumeSettings=playing;
 action(()=>{fillPrefs(prefs);$("settingsDialog").showModal()});
};
$("settingsDialog").onclose=()=>{
 if(resumeSettings||state)resume();
 resumeSettings=false;
};
$("settingsForm").onchange=describeSettings;
$("settingsForm").oninput=describeSettings;
$("defaults").onclick=()=>fillPrefs(defaults);
$("cancelSettings").onclick=()=>$("settingsDialog").close();
$("settingsForm").onsubmit=e=>{
 e.preventDefault();const next=draft(),previous=prefs,reset=needsReset(next);
 action(async()=>{
  prefs=next;
  try{
   if(reset){await resetScene(scene);resumeSettings=false}
   else{
    if(previous.divisions!==prefs.divisions&&scene!==16){
     await call({op:"resolution",divisions:prefs.divisions});
     document.querySelector('[data-mode="micro_open"]').textContent="Microscope "+prefs.divisions+"×";
     if([4,8,16].includes(prefs.divisions))$("detail").value=String(prefs.divisions);
    }

    render();
   }
  }catch(error){prefs=previous;$("settingsNotice").textContent=error.message;return}
  $("settingsDialog").close();
  try{localStorage.setItem(prefKey,JSON.stringify(prefs));status("Settings saved")}
  catch{status("Settings applied for this tab only")}
 });
};
function cell(x,y,z){return x<0||y<0||z<0||x>=state.width||y>=state.depth||z>=state.height?0:grid[(z*state.depth+y)*state.width+x]}
function resize(){
 const rect=canvas.getBoundingClientRect();width=rect.width;height=rect.height;
 if(state)render();
}
new ResizeObserver(resize).observe(canvas);
function render(){
 if(!state||!grid||width<1||height<1)return;
 $("detail").disabled=shallowMode||state.depth===1||state.cube_mode||state.mixed_mode;
 $("surfaceMaterials").disabled=!materialSurfaceAvailable(state);
 requestFrame();
}
function pick(px,py){
 if(state?.bodies?.length)return null;
 const f=nativeImage;if(!f||px<0||py<0||px>=width||py>=height)return null;
 const owner=f.owners[Math.floor(py*f.height/height)*f.width+Math.floor(px*f.width/width)];
 if(state.mixed_mode){
  const index=(owner>>>2)-1,id=f.mixedOwnerIds[index];
  return owner&&typeof id==="string"&&/^\d+$/.test(id)?{mixedId:id}:null;
 }
 if(state.cube_mode){const index=(owner>>>2)-1;return owner&&index>=0&&index<state.cube_count?{bodyIndex:index}:null;}
 const hit=faceAt(owner,state,f.turn);
 if(hit)hit.material=cell(hit.x,hit.y,hit.z);
 return hit;
}
function edit(px,py,openAir=false){
 if(!state||state.bodies?.length)return;
 const hit=pick(px,py);
 if(!hit){status("Click a visible voxel");return}
 if(shallowMode){editShallow(hit,mode);return}
 if(state.mixed_mode){
  if(mode!=="inspect")return;
  const id=Number(hit.mixedId);
  if(!Number.isSafeInteger(id)||id<1){status("Exact owner #"+hit.mixedId+" exceeds bounded Lab command range");return}
  action(async()=>{const c=(await call({op:"mixed_inspect",id})).state;
   mixedSelection={id,scene};showMixedInspection(c);$("mixedHeatApply").disabled=false;status("Native mixed body inspected");});
  return;
 }
 if(state.cube_mode){
  if(mode==="inspect")action(async()=>{const c=(await call({op:"cube_inspect",body_index:hit.bodyIndex})).state;
   $("inspector").textContent=names[c.material]+" #"+c.id+" · "+c.edge_mm+" mm · ("+[c.x_mm,c.y_mm,c.z_mm].map(v=>v.toFixed(1)).join(", ")+") mm";status("Native body inspected");});
  return;
 }
 editHit(hit,mode,openAir);
}
// This panel only reads native ledgers and dispatches supported commands.
const shallowKey=i=>"vloodx.shallow.checkpoint.v1."+i;
const shallowMemory=new Map();
function readShallowCheckpoint(i){
 try{return shallowMemory.get(i)||localStorage.getItem(shallowKey(i))||null}catch{return shallowMemory.get(i)||null}
}
function showShallowCell(hit,c,s){
 const ids=c.fragments.map(f=>"#"+f.id+" / root #"+f.root+" ("+f.q+"Q)");
 $("inspector").textContent="("+[hit.x,hit.y,hit.z].join(", ")+") · "+(names[c.material]||"Empty")+" · "+
  (c.volume_q?c.volume_q+"/256 Q · "+((c.top_m-c.bottom_m)*1000).toFixed(3)+" mm depth · "+ids.join(", "):c.solid_id?"static #"+c.solid_id:"dry");
 if(s)$("shallowProbe").textContent="Native top-down ray at tick "+state.tick+" · "+(s.hit?names[s.hit.cell.material]+" · "+s.hit.distance_m.toFixed(4)+" m":"miss");
}
async function refreshShallow(){
 const pool=(await call({op:"shallow_snapshot"})).state,d=pool.dynamics;
 if(d.hz!==120||d.tick!==state.tick)throw Error("Native shallow ledger tick mismatch");
 shallowLastRead=performance.now();
 $("shallowLedger").textContent=fmt(d.tick)+" ticks · "+d.mass_kg.toFixed(4)+" kg · "+fmt(d.volume_q)+" Q present · "+fmt(d.removed_volume_q)+" Q removed · "+pool.active_roots+" active roots · "+pool.wet_cells+" wet columns";
 $("effectMoves").textContent=d.mass_kg.toFixed(3)+" kg · "+pool.wet_cells+" wet columns";
 if(shallowSelected?.z===pool.layer){
  const hit=shallowSelected,c=pool.cells[hit.y*pool.width+hit.x];
  if(c)showShallowCell(hit,c);
 }
}
function editShallow(hit,op){
 if(!["inspect","shallow_remove","shallow_lift"].includes(op))return;
 const original=scene;
 action(async()=>{
  if(!shallowMode||scene!==original)return;
  const at={x:hit.x,y:hit.y,z:hit.z};
  // Main selection uses exact native framebuffer owner. This additional native
  // ray is explicitly a top-down column probe, not an invented camera ray.
  const c=(await call({op:"shallow_inspect",...at})).state;
  const pitch=state.cell_mm/1000;
  const ray=(await call({op:"shallow_pick",origin_x:(hit.x+.5)*pitch,origin_y:(hit.y+.5)*pitch,origin_z:state.height*pitch+.1,dir_x:0,dir_y:0,dir_z:-1,limit_m:1000})).state;
  shallowSelected=at;showShallowCell(hit,c,ray);
  if(op==="inspect"){status("Native pool cell inspected");return}
  if(op==="shallow_remove"){
   if(!c.volume_q){status("Select water with nonzero native volume");return}
   apply(await call({op:"shallow_remove",...at}),true);
   await refreshShallow();status("Removed actual water volume · native refill continues");return;
  }
  if(!shallowLift){
   if(hit.z!==1||!c.solid_id||!Number.isSafeInteger(c.solid_id)){status("Select a supported static obstacle above the bed");return}
   shallowLift={x:hit.x,y:hit.y,id:c.solid_id};
   status("Selected static #"+c.solid_id+" · now click a supported dry bed");return;
  }
  if(hit.z!==0){status("Choose an open dry bed at height zero");return}
  const target=(await call({op:"shallow_inspect",x:hit.x,y:hit.y,z:1})).state;
  if(target.material!==0||target.volume_q!==0){status("Destination is not dry · select an open supported bed");return}
  const src=shallowLift;
  apply(await call({op:"shallow_lift",...src,tx:hit.x,ty:hit.y}),true);
  shallowLift=null;shallowSelected={x:src.x,y:src.y,z:1};
  await refreshShallow();status("Moved static #"+src.id+" · native refill continues");
 });
}
$("shallowPanel").onclick=e=>{
 const b=e.target.closest("button[data-mode]");if(b&&!b.disabled&&!b.hidden){tool(b.dataset.mode);status("Tool · "+b.textContent)}
};
$("shallowSave").onclick=()=>action(async()=>{
 if(!shallowMode)return;
 const {checkpoint}=(await call({op:"shallow_checkpoint"})).state;
 shallowMemory.set(scene,checkpoint);
 $("shallowRestore").disabled=false;
 try{localStorage.setItem(shallowKey(scene),checkpoint);status("Native checkpoint saved to this browser · tick "+state.tick)}
 catch{status("Native checkpoint saved in this tab only · persistent storage unavailable")}
});
$("shallowRestore").onclick=()=>action(async()=>{
 if(!shallowMode)return;
 const checkpoint=readShallowCheckpoint(scene);if(!checkpoint)return;
 const result=await call({op:"shallow_restore",checkpoint});
 nativeImage=null;materialSerial=0;shallowSelected=null;shallowLift=null;
 $("inspector").textContent="No selection";$("shallowProbe").textContent="";
 apply(result,true);await refreshShallow();status("Native checkpoint restored · live continuation");
});
function showMixedInspection(c){
 const edge=c.edge_m??c.nominal_edge_m;
 $("inspector").textContent="Body #"+c.id+" · "+c.phase+" · "+c.temperature_c.toFixed(2)+" °C · "+c.enthalpy_j.toFixed(3)+" J · "+(c.phase==="vapor"?c.mass_kg.toFixed(6)+" kg · vapor marker":(edge*1000).toFixed(1)+" mm");
}
$("mixedHeatApply").onclick=()=>{
 if(!state?.mixed_mode||!mixedSelection||mixedSelection.scene!==scene)return;
 const id=mixedSelection.id,delta_j=Number($("mixedHeatJ").value);
 if(!Number.isFinite(delta_j)||Math.abs(delta_j)>100000000){status("Enter a valid signed heat energy in joules");return}
 action(async()=>{
  apply(await call({op:"mixed_heat",id,delta_j}),true);
  showMixedInspection((await call({op:"mixed_inspect",id})).state);
  status("Native heat applied · phase changes advance with the live world");
 });
};
function editHit(hit,op,openAir=false){
 if(shallowMode)return;
 const args={op,x:hit.x,y:hit.y,z:hit.z};
 const m=cell(hit.x,hit.y,hit.z);
 if((op==="paint"||op==="micro_open"&&openAir)&&m){
  args.x+=hit.normal[0];args.y+=hit.normal[1];args.z+=hit.normal[2];
 }
 if(op==="erase")args.radius=Number($("radius").value);
 if(op==="paint")args.material=Number($("material").value);
 if(op==="ripple"&&m!==3){status("Select a water surface to ripple");return}
 if(op==="cut_column"&&args.z===0){status("Select a column above the ground layer");return}
 const original=scene;
 action(async()=>{
  if(original!==scene){status("Scene changed · choose a new target");return}
  const result=await call(args),s=result.state;
  if(op==="micro_open"){
   microIsDemo=false;
   $("microLayer").max=s.stats.cells_per_axis-1;
   $("microX").value=$("microY").value="0";
   setMicroMode();drawMicro(s);
   if(!$("microDialog").open)$("microDialog").showModal();
   status("Native microscope opened");return;
  }
  if(op==="inspect"){
   $("inspector").textContent=`(${args.x},${args.y},${args.z}) · ${names[s.material]} #${s.id} · ${gridCellModeLabel(s)} · moisture ${s.moisture||0} nL · bonds ${s.bonds||0} · v(${s.vx||0},${s.vy||0},${s.vz||0})`;
   status("Native cell inspected");return;
  }
  const before=state.occupied;
  apply(result,true);
  $("inspector").textContent=`(${args.x},${args.y},${args.z}) · ${op}`;
  if(Object.hasOwn(climateTips,op)){
   status("Native "+op+" · "+args.x+", "+args.y+", "+args.z);
   if(prefs.auto)resume();
   return;
  }
  if(op==="drop"){status("Arcade prism descending");resume();return}
  if(op==="ripple"){status("Water disturbed");resume();return}
  if(before===s.occupied){status("No editable matter selected");return}
  status("Material changed · native world live");
  if(prefs.auto)resume();
 });
}
function cancelDrag(cancelled=true){
 const d=drag;drag=null;
 if(d&&canvas.hasPointerCapture(d.pointer))canvas.releasePointerCapture(d.pointer);
 canvas.classList.remove("grabbing");
 if(cancelled&&d?.hit){
  enqueue(async()=>{status("Grab cancelled · world unchanged");if(d.playing&&d.scene===scene)resume()});
 }
}
function localPoint(e){
 const r=canvas.getBoundingClientRect();
 return [e.clientX-r.left,e.clientY-r.top];
}
canvas.addEventListener("pointerdown",e=>{
 if(drag||!transform)return;
 const pan=mode==="pan"||(e.shiftKey&&mode!=="micro_open")||e.button===1||e.button===2;
 if(!pan&&(mode!=="hand"||e.button!==0))return;
 const [px,py]=localPoint(e),hit=pan?null:pick(px,py);
 if(!pan&&!hit)return;
 const d={scale:transform.scale,turn:rotation,reach:0,air:$("releaseMode").value==="air",pointer:e.pointerId,x:e.clientX,y:e.clientY,panX,panY,hit,px,py,scene,playing};
 drag=d;canvas.setPointerCapture(e.pointerId);canvas.classList.add("grabbing");e.preventDefault();
 if(hit){
  const {x,y,z}=hit;
  action(async()=>{
   const s=(await call(state.cube_mode?{op:"cube_inspect",body_index:hit.bodyIndex}:{op:"inspect",x,y,z})).state;
   d.id=s.id;d.hit.material=s.material;if(state.cube_mode)d.air=true;if(drag!==d)return;
   status("Holding "+names[s.material]+" #"+s.id+(d.air?" · lift to drop · wheel for depth":" · release on a face"));

  });
 }
});
canvas.addEventListener("pointermove",e=>{
 if(!drag||drag.pointer!==e.pointerId)return;
 if(drag.hit){
  [drag.px,drag.py]=localPoint(e);
  if(drag.air)status("Holding "+names[drag.hit.material]+" · depth offset "+drag.reach+" · release to drop · Esc cancels");
  return
 }
 panX=drag.panX+e.clientX-drag.x;panY=drag.panY+e.clientY-drag.y;cameraMotion();
});
canvas.addEventListener("pointercancel",cancelDrag);
canvas.addEventListener("lostpointercapture",()=>{if(drag)cancelDrag()});
canvas.addEventListener("pointerup",e=>{
 const [px,py]=localPoint(e);
 if(!drag){if(e.button===0&&mode!=="hand"&&mode!=="pan")edit(px,py,e.shiftKey);return}
 if(drag.pointer!==e.pointerId)return;
 const d=drag;cancelDrag(false);
 if(!d.hit)return;
 const dest=pick(px,py);
 action(async()=>{
  if(scene!==d.scene)return;
  if(!d.id){status("No material at grab point");if(d.playing)resume();return}
  const {x,y,z}=d.hit;
  if(!d.reach&&Math.hypot(e.clientX-d.x,e.clientY-d.y)<3){
   status(names[d.hit.material]+" #"+d.id+" · drag to a different face");
   if(d.playing)resume();return;
  }
  if(state.cube_mode){
   const dx=Math.round((e.clientX-d.x)*1000/d.scale),dy=Math.round((e.clientY-d.y)*1000/d.scale);
   const c=(await call({op:"cube_release",body_index:d.hit.bodyIndex,id:d.id,dx,dy,reach:d.reach,turn:d.turn})).state;
   apply(await call({op:"snapshot"}),true);
   $("inspector").textContent="Released #"+c.id+" · "+c.z_mm.toFixed(1)+" mm altitude";
   status("Released native body under gravity");if(d.playing||prefs.auto)resume();return;
  }
  if(d.air){
   const dx=Math.round((e.clientX-d.x)*1000/d.scale),dy=Math.round((e.clientY-d.y)*1000/d.scale);
   const pos=(await call({op:"release",x,y,z,dx,dy,reach:d.reach,turn:d.turn,id:d.id})).state;
   apply(await call({op:"snapshot"}),true);
   $("inspector").textContent="Released #"+pos.id+" · ("+[pos.x,pos.y,pos.z].join(", ")+") · initial v = 0";
   status("Released under native gravity");
   if(d.playing||prefs.auto)resume();
   return;
  }
  if(!dest){status("Surface placement needs a face · cube unchanged");if(d.playing)resume();return}
  const normal=cell(dest.x,dest.y,dest.z)?dest.normal:[0,0,0];
  const tx=dest.x+normal[0],ty=dest.y+normal[1],tz=dest.z+normal[2];
  apply(await call({op:"move",x,y,z,tx,ty,tz,id:d.id}),true);
  status("Moved #"+d.id+" · "+tx+", "+ty+", "+tz);
  if(d.playing||prefs.auto)resume();
 });
});
canvas.addEventListener("contextmenu",e=>e.preventDefault());
canvas.addEventListener("wheel",e=>{e.preventDefault();if(drag?.hit){
 if(drag.air){drag.reach=Math.max(-192,Math.min(192,drag.reach-Math.sign(e.deltaY)));status("Grip depth offset · "+drag.reach+" cells")}
 return;
}},{passive:false});
function closeCubeEditor(){
 if(edgeApplying)return;
 $("cubeSizeEditor").hidden=true;$("physicalCubeSize").hidden=false;
}
$("physicalCubeSize").onclick=()=>{
 if(!state||edgeApplying||shallowMode)return;
 edgeEditUnit=edgeUnit;
 $("physicalSizeUnit").value=edgeEditUnit;
 formatEdgeEditor(currentEdge(state),edgeEditUnit);
 $("physicalCubeSize").hidden=true;$("cubeSizeEditor").hidden=false;
 $("physicalSizeInput").focus();$("physicalSizeInput").select();
};
$("physicalSizeUnit").onchange=()=>{
 const input=$("physicalSizeInput"),raw=input.value.trim(),mm=raw===""?NaN:Number(raw)*edgeUnits[edgeEditUnit];
 edgeEditUnit=$("physicalSizeUnit").value;
 formatEdgeEditor(mm,edgeEditUnit);
 input.focus();input.select();
};
function applyCubeSize(){
 if(edgeApplying||!state||shallowMode)return;
 const raw=$("physicalSizeInput").value.trim(),unit=edgeEditUnit,mm=raw===""?NaN:Number(raw)*edgeUnits[unit];
 const [min,max]=edgeLimits(),dmm=Math.round(mm*10);
 if(!Number.isFinite(mm)||mm<min-1e-9||mm>max+1e-9||Math.abs(mm*10-dmm)>1e-6){
  status("Enter a physical edge between "+edgeText(min,unit)+" and "+edgeText(max,unit)+" (0.1 mm increments).");return;
 }
 edgeApplying=true;
 $("cubeSizeEditor").setAttribute("aria-busy","true");
 for(const id of ["physicalSizeInput","physicalSizeUnit","applyCubeSize"])$(id).disabled=true;
 return action(async()=>{
  let success=false;
  try{
   await frameTask;
   const result=await call({op:"resize_blocks",edge_dmm:dmm});
   if(Math.round(currentEdge(result.state)*10)!==dmm)throw Error("Native engine did not confirm the requested edge.");
   edgeUnit=unit;
   apply(result,true);
   success=true;
   status("Physical edge "+edgeText(currentEdge(state))+" · native contact and gravity; camera unchanged");
  }catch(error){status(error.message)}
  finally{
   edgeApplying=false;
   $("cubeSizeEditor").setAttribute("aria-busy","false");
   for(const id of ["physicalSizeInput","physicalSizeUnit","applyCubeSize"])$(id).disabled=false;
   if(success)closeCubeEditor();
   else {$("physicalSizeInput").focus();$("physicalSizeInput").select()}
   // Resume the existing playback mode, or settle the resized bodies through
   // the same native gravity/contact solver. Never change camera or speed.
   if(success)resume();
  }
 });
}
$("applyCubeSize").onclick=applyCubeSize;
$("physicalSizeInput").addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();applyCubeSize()}else if(e.key==="Escape"){e.preventDefault();closeCubeEditor()}});
function zoomCamera(factor){
 cameraZoom=Math.max(250,Math.min(8000,Math.round(cameraZoom*factor)));
 cameraMotion();
}
$("zoomOut").onclick=()=>zoomCamera(0.8);
$("zoomIn").onclick=()=>zoomCamera(1.25);
$("fit").onclick=()=>{panX=panY=0;cameraZoom=1000;render()};
$("rotate").onclick=()=>{rotation=(rotation+1)%4;render()};
$("focus").onclick=()=>{const active=document.body.classList.toggle("focus-lab");$("focus").setAttribute("aria-pressed",String(active));resize()};
$("grid").onclick=()=>{showGrid=!showGrid;$("grid").setAttribute("aria-pressed",String(showGrid));$("grid").classList.toggle("active",showGrid);render()};
let microTail=Promise.resolve(),microIsDemo=false,microPlaying=false,microRun=0;
function setMicroMode(){
 const n=prefs.divisions;
 for(const axis of ["microX","microY"]){
  $(axis).replaceChildren();
  for(let i=0;i<n;i+=100)$(axis).add(new Option(i+"–"+Math.min(i+99,n-1),i));
 }
 $("microPages").hidden=microIsDemo||n<=100;
 $("microTitle").textContent=microIsDemo?"Grain test":prefs.divisions+"× material microscope";
 $("microDemo").textContent=microIsDemo?"Restart grain test":"Open grain test";
  $("microLayer").disabled=microIsDemo;
 $("microMaterial").disabled=microIsDemo;
 $("microDescription").textContent=microIsDemo?"Independent 2.5 mm grains · real native gravity stepping at 240 Hz. This is a local vertical solver, not a full rotating body engine.":"Live world · Shift-click a face to open adjacent air. Paint a cell, then Alt-click it to release. Close to resume the live world.";
}
function drawMicro(s){
 const view=$("microView");
 view.width=s.width;view.height=s.height;
 view.style.aspectRatio=s.width+"/"+s.height;
 view.setAttribute("aria-label",s.width+" by "+s.height+" native microcell slice");
 const c=view.getContext("2d");
 const data=c.createImageData(s.width,s.height);
 if(!Array.isArray(s.rgb)||s.rgb.length!==s.width*s.height)throw Error("Incomplete native micro raster");
 for(let i=0;i<s.rgb.length;i++){const rgb=s.rgb[i],at=i*4;data.data[at]=rgb>>>16;data.data[at+1]=(rgb>>>8)&255;data.data[at+2]=rgb&255;data.data[at+3]=255}
 c.putImageData(data,0,0);
 const t=s.stats;
 $("microStats").textContent=fmt(t.active_particles)+" active · "+fmt(t.settled_particles)+" sleeping\n"+metric(t.cell_um/1000)+" mm edge · "+t.physics_hz+" Hz\n"+fmt(t.occupied)+" occupied fine cells\n"+fmt(t.logical_capacity)+" logical capacity\n"+fmt(t.allocated_chunks)+" allocated blocks\n"+fmt(t.overrides)+(t.overrides===1?" exact override":" exact overrides");
 if(microIsDemo){
  $("microStats").textContent=fmt(t.active_particles)+" active grains\n"+fmt(t.settled_particles)+" settled\n"+fmt(t.physics_ticks)+" ticks at "+fmt(t.physics_hz)+" Hz\n"+fmt(t.occupied)+" material cells";
  $("microStatus").textContent="Native gravity workshop · each grain is its own 2.5 mm occupied cell.";
 }else{
  const n=t.cells_per_axis;
  $("microLayer").value=s.z%n;
  $("microLayerNo").textContent=s.z%n;
  $("microStatus").textContent="Slice origin "+s.x0+", "+s.y0+", "+s.z+" · click to edit one cell.";
 }

}
function microCommand(args){
 microTail=microTail.then(async()=>{
 try{const s=(await call(args)).state;drawMicro(s);return s}catch(e){$("microStatus").textContent=e.message;return null}
 });return microTail;
}
function stopMicro(){microPlaying=false;microRun++;}
async function runMicro(run){
 if(!microPlaying||run!==microRun||!$("microDialog").open)return;
 const s=await microCommand({op:"micro_demo_step",steps:12});
 if(run!==microRun)return;
 if(!s||s.stats.active_particles===0){stopMicro();return}
 if(microPlaying&&run===microRun)setTimeout(()=>runMicro(run),50)
}
async function openMicroDemo(){
 setPlaying(false);stopMicro();microIsDemo=true;setMicroMode();if(!$("microDialog").open)$("microDialog").showModal();
 const s=await microCommand({op:"micro_demo"});
 if(s){microPlaying=true;microRun++;runMicro(microRun)}
}
$("microClose").onclick=()=>{stopMicro();$("microDialog").close()};
$("microDialog").addEventListener("close",()=>{
 stopMicro();microTail.then(()=>{if(nativeView())render();resume()});
});
$("microDemo").onclick=openMicroDemo;
$("microDemoOpen").onclick=()=>action(openMicroDemo);
function microPosition(){
 return {x:Number($("microX").value),y:Number($("microY").value),z:Number($("microLayer").value)};
}
for(const id of ["microLayer","microX","microY"]){
 $(id).onchange=()=>microCommand({op:"micro_slice",...microPosition()});
}
$("microView").onclick=e=>{
 if(microIsDemo)return;
 const r=e.currentTarget.getBoundingClientRect(),pos=microPosition();
 pos.x+=Math.min(e.currentTarget.width-1,Math.max(0,Math.floor((e.clientX-r.left)/r.width*e.currentTarget.width)));
 pos.y+=Math.min(e.currentTarget.height-1,Math.max(0,Math.floor((e.clientY-r.top)/r.height*e.currentTarget.height)));
 microCommand({op:e.altKey?"micro_activate":"micro_set",...pos,material:Number($("microMaterial").value)});
};
if(hosted){
 const controls=[...document.querySelectorAll("aside section button,aside section select,aside #viscosity,.controls button,.controls select,.camera button,#belt button,#settings")];
 controls.forEach(el=>el.disabled=true);
 $("engineState").textContent="Starting engine";status("Loading the Blood engine in this page...");
 (async()=>{
  try{
   await call({op:"snapshot"});
   hostedConnected=true;controls.forEach(el=>el.disabled=false);
   $("engineState").textContent="Blood 0.0.26 / WebAssembly";
   status("Blood engine running in this page");load(scene);
  }catch(error){
   document.body.classList.add("offline-lab");$("offlinePreview").hidden=false;previewScene(scene);
   $("engineState").textContent="Engine unavailable";status("This browser could not start the Blood WebAssembly engine: "+error.message);
  }
 })();
}else load(scene);

// This optional film is independent of the native scene clock.
const reducedMotion=matchMedia("(prefers-reduced-motion: reduce)");
function syncBrandFilm(){
 const video=$("brandFilm");
 if(reducedMotion.matches||document.hidden||!$("aboutBlood").open){
  video.pause();return;
 }
 if(!video.hasAttribute("src"))video.src="brand-motion.mp4";
 video.play().catch(()=>{video.controls=true});
}
$("aboutBlood").addEventListener("toggle",syncBrandFilm);
reducedMotion.addEventListener("change",syncBrandFilm);
document.addEventListener("visibilitychange",syncBrandFilm);
