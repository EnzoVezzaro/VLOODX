"use strict";
import {ISO_Y,ISO_Z,projectIso,extentFor,nearestFace,rasterFace} from "./depth.mjs";
const $=id=>document.getElementById(id);
const canvas=$("view"), ctx=canvas.getContext("2d",{alpha:true});
const gpuCanvas=$("gpu"),fxCanvas=$("fx"),fx=fxCanvas.getContext("2d");
const token=document.querySelector('meta[name="vloodx-token"]').content;
const scenarios=[
 ["01","Granular sandbox","72 × 1 × 40","Small 2D grid. Granular matter settles around a solid obstacle."],
 ["02","Fluid barrier","96 × 1 × 48","Water and sand share a basin. Remove a barrier cell to change the flow."],
 ["03","Voxel structures","32 × 32 × 26","Two hollow, individually built voxel structures. Remove support to test connectivity."],
 ["04","Bridge & support","52 × 24 × 26","A connected bridge and load. Remove structural cells; disconnected material falls."],
 ["05","Isometric city","64 × 64 × 32","A voxel district with buildings, glass, parks and streets. Every occupied cell is editable."],
 ["06","City stress test","96 × 96 × 40","The larger district increases world volume, occupancy and rendering work."],
 ["07","Prism burst","64 × 64 × 36","A luminous crystal sculpture disperses into its individual native material voxels."],
 ["08","Storm vortex","72 × 72 × 40","A stylized rotating funnel carries loose matter and decorative voxels through a town."],
 ["09","Living fountain","56 × 56 × 32","A continuous native water-cell pump with a deeper, physically authored basin."],
 ["10","Micro glass workshop","192 × 1 × 96","A kinematic glass object made from small pixels translates intact and releases each pixel on contact."],
 ["11","Micro ceramic vase","144 × 56 × 56","A detailed hollow ceramic assembly moves as a unit until blocked, then its original voxels settle independently."],
 ["12","Gravity & contacts","48 × 40 × 32","Three loose voxels touch an intact column but must fall; authored beam constraints remain independent of contact."],
 ["13","Caribbean coastal plaza","192 × 128 × 40","Fine native geometry: colonial church, tiled roofs, market stalls, palms, fountain, seawall and pier."],
 ["14","River highlands","144 × 96 × 72","Dense native terrain with layered hills, river, forest, supported bridge and masonry buildings."],
 ["15","Calibrated cube workshop","48 × 36 × 32","Quarter-meter loose cubes, 30 Hz native gravity, controlled drop, slide and stacking."],
 ["16","Tidal archipelago","160 × 120 × 40","Three tropical islands with broad native wave fields, beaches, rock shelves, foliage and a lighthouse."],
 ["17","Rolling & impacts","16 × 8 m","Planar disks · 240 Hz. A heavy wheel rolls down the incline into three lighter bodies. Step or play to see momentum transfer."],
 ["18","Lake spillway","72 × 32 × 22","A raised lake drains through a notch into a stepped waterfall. Watch the dry plain flood, adjust resistance or release bank soil."],
];
const baseColors=["#000000","#667787","#dfab53","#3bb9d4","#c37f59","#d8c0a0","#76b4c4","#4a5560","#647e57","#9b5044","#e2d6bd","#59875c","#8b6b4b"];
let colors=baseColors;
const names=["Empty","Stone","Sand","Water","Brick","Stucco","Glass","Asphalt","Grass","Roof","Trim","Leaves","Wood"];
const shade=(hex,f)=>"#"+[1,3,5].map(i=>Math.round(Math.min(255,parseInt(hex.substring(i,i+2),16)*f)).toString(16).padStart(2,"0")).join("");
let palette=[],rgb=new Map(),rgbBytes=new Map();
let staticFaces=0,staticFloats=0,waterSurfaces=[],landSurfaces=[];
let shadows=null,shadeLookup=new Map();
let phaseMarks=new Map();
let waterHeights=null,lastWaterRuns=null;
const themes={
  6:["#000000","#343957","#ffaa55","#58caff","#d18c72","#bfafd8","#75e8ff","#252941","#425566","#bc66df","#ffd58c","#6084aa","#8d76a0"],
  7:["#000000","#758b9b","#bdcbd2","#559bc8","#aa907b","#d5c8ac","#81b2c8","#3d4854","#51664e","#715557","#d0d2bd","#597b66","#877665"],
  8:["#000000","#395b75","#d3ae77","#2ac4ed","#b47958","#c2cbd2","#72e6f8","#253f54","#527e56","#867ca1","#cbe2ea","#65aa78","#847255"],
  9:["#000000","#596777","#d3ac67","#3cb8d6","#df8e4f","#a9d9df","#56c9d9","#283b46","#557956","#be6d63","#f6e4b6","#78ae7c","#956c52"],
 10:["#000000","#596675","#e3bb85","#3bb9d4","#ce9b6e","#6bc4dc","#8de7ed","#394451","#68835d","#2c73a4","#ffe5b2","#59875c","#8b6b4b"],
 12:["#000000","#8d8173","#e5bb7b","#168d9f","#df9064","#e3bb87","#316578","#626b6b","#78944e","#c75835","#eee0bd","#388054","#956e4b"],
 13:["#000000","#737570","#d6ba7a","#3b87a1","#b38b67","#b3a38b","#799aae","#606b66","#6e9051","#a85c44","#cbb69a","#41784b","#8c6a47"]
};
function setPalette(id){
 colors=themes[id]||baseColors;
 palette=[...colors,"#afe8fc","#e9e9f4","#59472f"].map((h,m)=>Array.from({length:4},(_,v)=>{
 const noise=(v-1.5)*(m===11||m===9?.055:.025);
 return m===3?[shade(h,1.04+noise*3),shade(h,.89+noise),shade(h,.79+noise)]:[shade(h,1.12+noise),shade(h,.84+noise),shade(h,.64+noise)];
 }));
 if([12,13,15,17].includes(id)){
  palette[3]=["#166b87","#17889a","#28a9ab","#7ad8c5"].map(h=>[h,shade(h,.83),shade(h,.69)]);
 }
 const swatches=palette.flat(2);
 shadeLookup=new Map(swatches.map(h=>[h,shade(h,.63)]));
 swatches.push(...shadeLookup.values());
 rgbBytes=new Map(swatches.map(h=>[h,[1,3,5].map(i=>parseInt(h.substring(i,i+2),16))]));
 rgb=new Map(swatches.map(h=>[h,[1,3,5].map(i=>parseInt(h.substring(i,i+2),16)/255)]));
}
setPalette(6);
const lighting={};
let gl=null,gpuProgram=null,gpuBuffer=null,gpuResolution=null,gpuVertices=new Float32Array(0),gpuCount=0,useGPU=false,gpuName="Canvas 2D";
function initGPU(){
 try{
  gl=gpuCanvas.getContext("webgl2",{alpha:true,depth:true,antialias:false,preserveDrawingBuffer:false});
  if(!gl||gl.getParameter(gl.DEPTH_BITS)<16)throw Error("WebGL2 depth buffer unavailable");
  function shader(type,src){let s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
  let vs=shader(gl.VERTEX_SHADER,`#version 300 es
  in vec3 a_pos;in vec3 a_color;in vec3 a_tile;uniform vec4 camera;uniform vec3 lattice;uniform vec2 iso;out vec3 world;out vec3 tile;out vec3 v_color;uniform vec2 u_resolution;
  void main(){vec2 p=a_pos.xy/u_resolution*2.0-1.0;gl_Position=vec4(p.x,-p.y,a_pos.z,1.0);v_color=a_color;tile=a_tile;
    // Invert projectIso so material coordinates survive camera movement.
    vec2 screen=(a_pos.xy-camera.xy)/camera.z;
    float depth=(1.-a_pos.z)*.5*camera.w-1.;
    float slope=2.*iso.x/iso.y;
    float z=(depth*iso.x-screen.y)/(iso.y+slope*iso.x);
    float sum=depth-slope*z;
    vec2 uv=.5*vec2(sum+screen.x,sum-screen.x);
    if(lattice.z==1.)uv=vec2(lattice.x-uv.y,uv.x);
    else if(lattice.z==2.)uv=lattice.xy-uv;
    else if(lattice.z==3.)uv=vec2(uv.y,lattice.y-uv.x);
    world=vec3(uv,z);}`);
  let fs=shader(gl.FRAGMENT_SHADER,`#version 300 es
  precision highp float;uniform vec3 eye;in vec3 tile;in vec3 world;in vec3 v_color;out vec4 frag;
  float grain(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));
    q+=dot(q,q.yzx+19.19);
    return fract((q.x+q.y)*q.z);
  }
  float patchNoise(vec2 p){
    vec2 i=floor(p),a=smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(grain(i),grain(i+vec2(1,0)),a.x),
      mix(grain(i+vec2(0,1)),grain(i+1.),a.x),a.y);
  }
  void main(){
    vec2 uv=tile.xy;
    int m=int(tile.z+.5);
    float f=1.;
    float detail=1.-smoothstep(.09,.32,max(fwidth(uv.x),fwidth(uv.y)));
    vec3 n=normalize(cross(dFdx(world),dFdy(world)));
    if(m==8){
      // A turf cap and a granular cut face, anchored to world coordinates.
      vec2 ground=world.xy+world.z*vec2(.31,.27);
      float clump=patchNoise(ground*.43);
      float grit=grain(floor(ground*4.));
      float cap=abs(n.z)>.6?1.:smoothstep(.65,.86,uv.y+.16*(grit-.5));
      float cover=cap*smoothstep(.04,.39,clump+.12*(grit-.5));
      vec3 earth=vec3(.60,.37,.20)*(.68+.52*clump+.24*(grit-.5));
      float light=clamp(v_color.g*1.95,.35,1.15);
      frag=vec4(mix(earth*light,v_color*(.77+.36*clump+.21*grit),cover),1.);
      return;
    }
    if(m==9){ // paired barrel tiles
      f=.92+.12*sin(uv.x*12.566)+.09*step(.86,uv.y);
    }else if(m==1||m==4||m==7||m==10){
      vec2 joint=fract(vec2(uv.x+step(.5,uv.y)*.5,uv.y*2.));
      f=mix(.76,1.04,step(.055,joint.x)*step(.10,joint.y));
    }else if(m==12){
      f=.98+.075*sin(uv.y*23.+sin(uv.x*4.))-.19*step(.93,uv.x);
    }else if(m==6){
      f=.9+.3*step(.76,fract(uv.x+.65*uv.y));
    }else if(m==3){
      // Native wave vertices supply the slope. Static fine-scale variation
      // only affects reflected sky color, never height or wave timing.
      if(abs(n.z)>.45){
        n*=sign(n.z);
        vec2 p=world.xy;
        float band=patchNoise(p*vec2(.23,.51));
        float fine=patchNoise(p*vec2(.69,1.64));
        vec3 normal=normalize(vec3(n.xy*1.85+vec2(band-.5,fine-.5)*.28,1.));

        vec3 sky=reflect(-normalize(eye),normal);
        float fresnel=.055+.55*pow(1.-clamp(dot(normal,normalize(eye)),0.,1.),3.);
        float sun=pow(max(dot(sky,normalize(vec3(-.76,-.84,1.))),0.),92.);
        vec3 body=v_color*(.79+.27*band+.11*fine);
        vec3 reflection=mix(vec3(.91,.95,1.),vec3(.18,.48,.74),clamp(sky.z,0.,1.));
        frag=vec4(mix(body,reflection,fresnel)+vec3(.66,.85,.83)*sun*.21,1.);
        return;
      }
    }
    frag=vec4(v_color*mix(1.,f,detail),1.);
  }`);
  gpuProgram=gl.createProgram();gl.attachShader(gpuProgram,vs);gl.attachShader(gpuProgram,fs);gl.linkProgram(gpuProgram);
  if(!gl.getProgramParameter(gpuProgram,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(gpuProgram));
  gl.useProgram(gpuProgram);gpuBuffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,gpuBuffer);
  let a=gl.getAttribLocation(gpuProgram,"a_pos"),b=gl.getAttribLocation(gpuProgram,"a_color");
  gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.FLOAT,false,36,0);
  gl.enableVertexAttribArray(b);gl.vertexAttribPointer(b,3,gl.FLOAT,false,36,12);
  const tile=gl.getAttribLocation(gpuProgram,"a_tile");
  gl.enableVertexAttribArray(tile);gl.vertexAttribPointer(tile,3,gl.FLOAT,false,36,24);
  for(const key of ["camera","lattice","eye","iso"])lighting[key]=gl.getUniformLocation(gpuProgram,key);
  gl.uniform2f(lighting.iso,ISO_Y,ISO_Z);
  timerExt=gl.getExtension("EXT_disjoint_timer_query_webgl2");
  gpuResolution=gl.getUniformLocation(gpuProgram,"u_resolution");
  gpuName="WebGL2";return true
 }catch(e){console.warn("WebGL unavailable",e.message);gl=null;$("renderer").value="canvas";$("renderer").options[0].disabled=true;return false}
}
let timerExt=null,pendingGPU=null;
initGPU();
function vertex(q,c,i,m){gpuVertices[gpuCount++]=q[0];gpuVertices[gpuCount++]=q[1];gpuVertices[gpuCount++]=q[2];gpuVertices[gpuCount++]=c[0];gpuVertices[gpuCount++]=c[1];gpuVertices[gpuCount++]=c[2];
 gpuVertices[gpuCount++]=i===1||i===2?1:0;
 gpuVertices[gpuCount++]=i>=2?1:0;
 gpuVertices[gpuCount++]=m;
}
function readGPU(){
 if(gl.isContextLost()){pendingGPU=null;return}
 if(!gl.getQueryParameter(pendingGPU,gl.QUERY_RESULT_AVAILABLE)){requestAnimationFrame(readGPU);return}
 const ns=gl.getQueryParameter(pendingGPU,gl.QUERY_RESULT);
 $("gpuMs").textContent=useGPU&&ns>0&&!gl.getParameter(timerExt.GPU_DISJOINT_EXT)?(ns/1e6).toFixed(2)+" ms":"—";
 gl.deleteQuery(pendingGPU);pendingGPU=null;
}
function flushGPU(reuse){
 gl.viewport(0,0,gpuCanvas.width,gpuCanvas.height);gl.clearColor(0,0,0,0);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LESS);gl.depthMask(true);gl.clearDepth(1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 gl.useProgram(gpuProgram);gl.uniform2f(gpuResolution,width,height);
 gl.uniform4f(lighting.camera,transform.ox,transform.oy,transform.scale,transform.depthExtent);
 gl.uniform3f(lighting.lattice,state.width,state.depth,rotation);
 const [u,v]=axes();
 gl.uniform3f(lighting.eye,u[0]+v[0],u[1]+v[1],2*ISO_Y/ISO_Z);
 gl.bindBuffer(gl.ARRAY_BUFFER,gpuBuffer);if(!reuse)gl.bufferData(gl.ARRAY_BUFFER,gpuVertices.byteLength,gl.DYNAMIC_DRAW);
 const start=reuse?staticFloats:0;
 gl.bufferSubData(gl.ARRAY_BUFFER,start*4,gpuVertices.subarray(start,gpuCount));
 const measure=timerExt&&!pendingGPU;
 if(measure){pendingGPU=gl.createQuery();gl.beginQuery(timerExt.TIME_ELAPSED_EXT,pendingGPU)}
 gl.drawArrays(gl.TRIANGLES,0,gpuCount/9);
 if(measure){gl.endQuery(timerExt.TIME_ELAPSED_EXT);requestAnimationFrame(readGPU)}
}
let state=null,grid=null,nativeSurfaces=[],nativeFaceCells=0,faces=[],lastRuns=null,scene=12,rotation=0,zoom=1,panX=0,panY=0;
let playing=false,mode="erase",width=0,height=0,transform=null,drag=null,renderMs=0;
let requestCount=0,showGrid=false,effectStamp=performance.now(),breakTick=-1,orbTrail=[],loopToken=0,clockLast=0,clockDebt=0;
const fmt=n=>Number(n).toLocaleString("en-US");
scenarios.forEach((s,i)=>{
 const b=document.createElement("button");b.className="scene";b.dataset.scenario=i;
 const num=document.createElement("em");num.textContent=s[0];const body=document.createElement("div");
 const label=document.createElement("b");label.textContent=s[1];const dimensions=document.createElement("small");dimensions.textContent=s[2];
 body.append(label,dimensions);b.append(num,body);b.onclick=()=>load(i);$("scenes").append(b);
});
function status(text){$("status").textContent=text}
function setPlaying(value){if(playing!==value){loopToken++;clockLast=performance.now();clockDebt=value?1000/Number($("tickRate").value):0}playing=value;$("play").querySelector("span").textContent=value?"Pause":"Play";
 $("play").title=value?"Pause simulation":"Play simulation";
 $("play").classList.toggle("playing",value);refreshAtmosphere()}
async function call(args){
 const response=await fetch("/api/lab",{method:"POST",headers:{"Content-Type":"application/json","X-Vloodx-Token":token},body:JSON.stringify(args)});
 const result=await response.json();
 if(!response.ok)throw new Error(result.error||"Native engine error");
 requestCount++; return result;
}
function decode(s){
 const result=new Uint8Array(s.width*s.depth*s.height);let offset=0;
 for(let i=0;i<s.runs.length;i+=2){
  const n=s.runs[i],material=s.runs[i+1];
  if(!Number.isInteger(n)||n<=0||offset+n>result.length||material<0||material>12) throw Error("Invalid native raster");
  result.fill(material,offset,offset+n);offset+=n;
 }
 if(offset!==result.length) throw Error("Incomplete native raster");
 return result;
}
function decodeNativeSurfaces(s){
 nativeSurfaces=[];landSurfaces=[];waterSurfaces=[];nativeFaceCells=0;
 if(s.depth===1)return;
 if(!Array.isArray(s.surface_runs))throw Error("Native binary lacks surface packets; use updated Matter Lab server.");
 let cursor=0,capacity=s.width*s.depth*s.height;
 for(let i=0;i<s.surface_runs.length;i+=2){
  const count=s.surface_runs[i],packed=s.surface_runs[i+1];
  if(!Number.isInteger(count)||count<1||cursor+count>capacity||!Number.isInteger(packed)||packed<0||packed>415)throw Error("Invalid native surface packet");
  if(packed){const material=Math.floor(packed/32),mask=packed%32;if(!material||!mask)throw Error("Invalid native exposed face");nativeSurfaces.push({start:cursor,end:cursor+count,material,mask});nativeFaceCells+=count}
  cursor+=count;
 }
 landSurfaces=nativeSurfaces.filter(r=>r.material!==3);
 waterSurfaces=nativeSurfaces.filter(r=>r.material===3);
 if(cursor!==capacity)throw Error("Incomplete native surface packet");
}
// One light sample per visible cell. Trace a fixed world-space sun
// direction through the supplied occupancy, independent of camera rotation.
function lightField(s){
 const shadow=new Uint8Array(grid.length);
 if(!prefs.shadows)return shadow;
 const plane=s.width*s.depth;
 for(const run of nativeSurfaces)for(let i=run.start;i<run.end;i++){
  const x=i%s.width,y=Math.floor(i/s.width)%s.depth,z=Math.floor(i/plane);
  const limit=Math.min(s.height-z-1,s.width-1-x,y);
  for(let j=1;j<=limit;j++){
   const m=grid[i+j*(plane+1-s.width)];
   if(m&&m!==3&&m!==6){shadow[i]=1;break}
  }
 }
 return shadow;
}
function decodeWater(s){
 waterHeights=new Int16Array(s.width*s.depth);
 if(!Array.isArray(s.water_runs))return;
 let n=0;
 for(let i=0;i<s.water_runs.length;i+=2){
   const count=s.water_runs[i],h=s.water_runs[i+1];
   if(!Number.isInteger(count)||count<1||n+count>waterHeights.length||!Number.isInteger(h))throw Error("Invalid native wave field");
   waterHeights.fill(h,n,n+count);n+=count;
 }
 if(n!==waterHeights.length&&s.water_runs.length)throw Error("Incomplete native wave field");
}
function updateStats(result){
 const s=result.state;
 const env=s.environment;
 $("environment").hidden=s.depth===1||!env;
 if(env){
  const flow=env.projected?"CFD · 8 × 8":env.detailed?"CFD waiting for open water":env.flow?"Shallow water · 8 × 8":"";
  const lines=[];
  if(flow)lines.push(flow,"Origin "+env.x0+", "+env.y0+" · "+env.wet+"/64 wet","Hydro "+fmt(env.hydro_steps)+" · CFD "+fmt(env.cfd_steps));
  if(env.supply_mm3)lines.push("Rain · "+env.rain_ticks+" ticks left","Runoff "+fmt(env.runoff_cells)+" cells · Soil "+(env.soil_mm3/1e6).toFixed(2)+" L","Stored "+(env.retained_mm3/1e6).toFixed(2)+" L · Eroded "+fmt(env.eroded));
  if(env.thermal_contacts)lines.push("Heat exchanges "+fmt(env.thermal_contacts));
  $("climateReport").textContent=lines.join("\n");
 }
 $("viscosity").value=String(s.water_resistance||0);
 $("viscosity").disabled=!!s.bodies?.length;
 $("tiles").textContent=fmt(s.mesh_tiles||0);
 $("occupied").textContent=fmt(s.occupied);$("capacity").textContent=fmt(s.width*s.depth*s.height);

 $("tick").textContent=fmt(s.tick);$("nativeMs").textContent=(s.step_ns/1e6).toFixed(3)+" ms";
 $("scanned").textContent=fmt(s.scanned);$("drawMs").textContent=renderMs.toFixed(1)+" ms";
 $("roundtrip").textContent=result.roundtrip_ms.toFixed(1)+" ms";
 $("releasedCells").textContent=fmt(s.released_total||0);$("looseCells").textContent=fmt(s.loose_cells||0);
 $("airborneCells").textContent=fmt(s.airborne_loose||0);$("contactVoxel").textContent=s.orb_hit_id?fmt(s.orb_hit_id):"—";
 $("contactAttempts").textContent=fmt(s.contacts||0);$("nativeSurfaceCells").textContent=fmt(nativeFaceCells);$("nativeMeshMs").textContent=(Number(s.surface_ns||0)/1e6).toFixed(2)+" ms";$("removed").textContent=fmt(s.removed)+" erased · "+fmt(s.moves)+" moves / tick"+(s.bodies?.length?" · 240 Hz":s.physical?" · "+s.cell_mm/10+" cm cells / 30 Hz":"");
 const active=s.effect_running??(s.effect_kind&&s.effect_age<s.effect_duration);
 $("effectState").textContent=s.orb_state===1?"ORB / IN FLIGHT":s.orb_state===3?"NO CONTACT / MISSED":s.assembly_state===1?"INTACT / TRANSLATING":s.assembly_state===2?"FRACTURED / INDEPENDENT":active?"NATIVE EFFECT / ACTIVE":s.effect_kind?"EFFECT COMPLETE":"PHYSICAL WORLD";
 if(s.bodies?.length){
  $("effectState").textContent=s.bodies.length+" RIGID DISKS";
  $("effectMoves").textContent=s.rigid_ticks+" substeps · 240 Hz";
  $("inspector").textContent="Wheel 01 · "+s.bodies[0].vx.toFixed(2)+" m/s horizontal · "+s.bodies[0].spin.toFixed(2)+" rad/s";
  return;
 }
 $("effectMoves").textContent=s.assembly_state===2?fmt(s.assembly_fragments)+" original fragments":s.assembly_state===1?fmt(s.assembly_moves)+" grouped moves":fmt(s.effect_total||0)+" relocated";
}
function apply(result,force=false){
 const s=result.state;
 const marks=s.phase_marks||[],previous=state?.phase_marks||[];
 const phaseChanged=marks.length!==previous.length||marks.some((v,i)=>v!==previous[i]);
 if(force||phaseChanged){
  phaseMarks=new Map();
  for(let i=0;i<marks.length;i+=2)phaseMarks.set(marks[i],marks[i+1]);
 }
 const waveChanged=!lastWaterRuns||lastWaterRuns.length!==(s.water_runs||[]).length||(s.water_runs||[]).some((v,i)=>v!==lastWaterRuns[i]);const changed=force||phaseChanged||!state||state.width!==s.width||state.depth!==s.depth||state.height!==s.height||!lastRuns||lastRuns.length!==s.runs.length||s.runs.some((v,i)=>v!==lastRuns[i]);
 if(s.effect_age!==state?.effect_age)effectStamp=performance.now();
 if(s.assembly_state===2&&state?.assembly_state===1)breakTick=s.tick;
 if(s.orb_state===1 && (s.orb_age!==state?.orb_age||state?.orb_state!==1)){
  if(s.orb_age===0)orbTrail=[];
  orbTrail.push([s.orb_x,s.orb_y,s.orb_z]);orbTrail=orbTrail.slice(-12)
 }else if(!s.orb_state)orbTrail=[];
 state=s;
 if(changed){grid=decode(s);decodeNativeSurfaces(s);shadows=lightField(s);lastRuns=s.runs}
 if(changed||waveChanged||s.bodies?.length){decodeWater(s);lastWaterRuns=s.water_runs||[];render(!changed&&waveChanged)}
 updateStats(result);refreshAtmosphere();
}
// Serialize user actions behind any current native tick. Only automatic
// playback may skip a request. Never let an old response start another loop.
let tail=Promise.resolve(),pending=0;
function enqueue(fn){
 pending++;
 const task=tail.then(fn);
 tail=task.catch(e=>{setPlaying(false);status(e.message)}).finally(()=>pending--);
 return tail;
}
function action(fn){
 setPlaying(false);
 return enqueue(fn);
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
 $("climateHint").textContent=climateTips[next]||"Choose a tool and click the landscape.";
 mode=next;refreshAtmosphere();
 const aiming=mode==="drop";
 $("throw").setAttribute("aria-pressed",String(aiming));
 $("throw").title=aiming?"Cancel aiming (Esc)":"Select a target in the world";
 $("throw").querySelector("span").textContent=aiming?"Cancel aim":"Aim bomb";
 document.body.classList.toggle("aiming",aiming);
 document.querySelector(".hint").textContent=aiming?"Click a voxel to drop · Esc cancels":"Click a pixel · Shift-drag to pan · Wheel to zoom";
 for(const button of document.querySelectorAll("[data-mode]")){
  const selected=button.dataset.mode===mode;
  button.classList.toggle("active",selected);button.setAttribute("aria-pressed",String(selected));
 }
}
function load(i){return action(()=>resetScene(i))}
async function resetScene(i){
 status("Building scene in Blood…");
 const profile=i!==16&&prefs.edge?{cell_mm:prefs.edge,gravity_mm:prefs.gravity}:{};
 const result=await call({op:"reset",scenario:i,...(prefs.divisions===1000?{divisions:1000}:{}),...profile});
 const s=result.state,flat=s.depth===1,rigid=!!s.bodies?.length;
 document.querySelector('[data-mode="micro_open"]').textContent="Microscope "+prefs.divisions+"×";
 scene=i;rotation=0;zoom=prefs.zoom;panX=panY=0;breakTick=-1;orbTrail=[];tool("erase");setPalette(i);
 for(const b of document.querySelectorAll(".scene")){
  b.classList.toggle("active",Number(b.dataset.scenario)===i);
  b.setAttribute("aria-pressed",String(b.classList.contains("active")));
 }
 $("sceneName").textContent=scenarios[i][1];$("description").textContent=scenarios[i][3];
 for(const id of ["rotate","renderer"])$(id).disabled=flat;
 for(const id of ["solver","grid","radius","material"])$(id).disabled=rigid;
 for(const button of document.querySelectorAll("[data-mode]")){
  button.disabled=rigid||(flat&&(button.dataset.mode==="ripple"||Object.hasOwn(climateTips,button.dataset.mode)));
 }
 for(const id of ["effect","weather","stopFx","throw","bomb"])$(id).hidden=flat||s.assembly_state!==0;
 document.querySelector(".powers").hidden=flat||s.assembly_state!==0;
 $("weather").value=String(i===7?2:i===8?3:i===17?6:1);
 $("tickRate").value=s.physical?"30":"60";
 $("inspector").textContent="No selection";apply(result,true);
 status(rigid?"Rigid workshop · Play, step or reset":"Native engine ready · click a voxel to edit");
}
async function advance(steps=Number($("batch").value)){
 apply(await call({op:"step",steps,cached:$("solver").value==="cached"}));
 if(state.orb_state===1)status("Prism descending · "+state.orb_age+" / 16");
 else if(state.orb_state===2)status("Prism contact #"+state.orb_hit_id+" · "+fmt(state.effect_total)+" material transfers");
 else if(state.orb_state===3)status("Miss · no material on that path");
 else if(state.effect_kind&&!state.effect_running&&!state.effect_total)status("No material moved · try a scene with compatible material");
 else status("Native simulation active");
}
async function loop(generation=loopToken){
 if(!playing||generation!==loopToken)return;
 const quantum=1000/Number($("tickRate").value),now=performance.now();
 clockDebt=Math.min(quantum*5,clockDebt+Math.max(0,now-clockLast));clockLast=now;
 const steps=Math.min(Number($("batch").value),Math.floor(clockDebt/quantum));
 if(steps>0&&!pending){clockDebt-=steps*quantum;await enqueue(()=>advance(steps))}
 if(playing&&generation===loopToken)setTimeout(()=>loop(generation),Math.max(2,quantum-clockDebt))
}
$("play").onclick=()=>{if(playing)setPlaying(false);else enqueue(resume)};
$("step").onclick=()=>action(()=>advance());
$("reset").onclick=()=>load(scene);
$("effect").onclick=()=>{
 const kind=Number($("weather").value);
 action(async()=>{
  tool("erase");
  apply(await call({op:"effect",kind}),true);status("Native effect started");resume();
 });
};
$("stopFx").onclick=()=>action(async()=>{
 tool("erase");apply(await call({op:"stop_effect"}));status("Effect stopped · world paused");
});
$("throw").onclick=()=>{
 setPlaying(false);tool(mode==="drop"?"erase":"drop");
 status(mode==="drop"?"Choose a voxel for the arcade prism":"Aim cancelled");
};
document.addEventListener("keydown",e=>{
 if(e.key==="Escape"&&mode==="drop"&&!document.querySelector("dialog[open]"))tool("erase");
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
 tool("erase");editHit(best,"drop");
};
$("viscosity").onchange=()=>{
 const viscosity=Number($("viscosity").value);
 enqueue(async()=>{apply(await call({op:"resistance",viscosity}));status("Native flow resistance updated")});
};
$("renderer").onchange=()=>{
 if(showGrid&&$("renderer").value==="gpu"){showGrid=false;$("grid").setAttribute("aria-pressed","false");$("grid").classList.remove("active")}
 render()
};
$("solver").onchange=()=>status($("solver").value==="cached"?"Active-cell traversal enabled":"Dense reference traversal enabled");
for(const id of ["tools","climateTools"])$(id).onclick=e=>{
 const b=e.target.closest("button[data-mode]");if(!b||b.disabled)return;
 tool(b.dataset.mode);status("Tool · "+b.textContent);
};
const defaults={divisions:100,edge:0,gravity:9810,zoom:1,shadows:true,auto:true};
const prefKey="vloodx.settings.v1";
function readPrefs(){
 try{
  const p=JSON.parse(localStorage.getItem(prefKey));
  if(p&&[100,1000].includes(p.divisions??100)&&[0,50,100,125,250,500,1000].includes(p.edge)&&[1620,3710,9810,19620].includes(p.gravity)&&
   [.75,1,1.25,1.5,2].includes(p.zoom)&&typeof p.shadows==="boolean"&&typeof p.auto==="boolean")return {...p,divisions:p.divisions??100};
 }catch{}
 return {...defaults};
}
let prefs=readPrefs();
function draft(){
 return {divisions:Number($("divisions").value),edge:Number($("cubeSize").value),gravity:Number($("gravity").value),zoom:Number($("startZoom").value),shadows:$("shadows").checked,auto:$("autoPlay").checked};
}
function needsReset(p){
 return scene!==16&&(prefs.divisions!==p.divisions||prefs.edge!==p.edge||p.edge&&p.gravity!==prefs.gravity);
}
function describeSettings(){
 const p=draft(),edge=p.edge||250;
 $("gravity").disabled=!p.edge||scene===16;
 $("cubeSize").disabled=scene===16;
 $("divisions").disabled=scene===16;
 $("scaleReadout").textContent=scene===16?"The rigid workshop uses fixed SI geometry. Select a voxel scene to change cube size.":
  (p.edge||state.physical?[state.width,state.depth,state.height].map(v=>v*edge/1000).join(" × ")+" m world. ":"25 cm reference grid. ")+
  (edge/p.divisions)+" mm per fine cube · "+fmt(p.divisions**3)+" per base cube. Subdivision preserves world size. Open the microscope to edit fine cubes.";
 $("settingsNotice").textContent=needsReset(p)?"Changing physics rebuilds this scene and clears its edits.":"Saved on this browser for future scenes.";
 $("saveSettings").textContent=needsReset(p)?"Apply & reset scene":"Apply";
}
function fillPrefs(p){
 $("divisions").value=String(p.divisions);$("cubeSize").value=String(p.edge);$("gravity").value=String(p.gravity);$("startZoom").value=String(p.zoom);
 $("shadows").checked=p.shadows;$("autoPlay").checked=p.auto;describeSettings();
}
$("settings").onclick=()=>action(()=>{fillPrefs(prefs);$("settingsDialog").showModal()});
$("settingsForm").onchange=describeSettings;
$("defaults").onclick=()=>fillPrefs(defaults);
$("cancelSettings").onclick=()=>$("settingsDialog").close();
$("settingsForm").onsubmit=e=>{
 e.preventDefault();const next=draft(),previous=prefs,reset=needsReset(next);
 action(async()=>{
  prefs=next;
  try{
   if(reset)await resetScene(scene);
   else{
    if(previous.zoom!==prefs.zoom){zoom=prefs.zoom;panX=panY=0}
    shadows=lightField(state);render();
   }
  }catch(error){prefs=previous;$("settingsNotice").textContent=error.message;return}
  $("settingsDialog").close();
  try{localStorage.setItem(prefKey,JSON.stringify(prefs));status("Settings saved")}
  catch{status("Settings applied for this tab only")}
 });
};
function cell(x,y,z){return x<0||y<0||z<0||x>=state.width||y>=state.depth||z>=state.height?0:grid[(z*state.depth+y)*state.width+x]}
function orient(x,y){switch(rotation){case 1:return[y,state.width-1-x];case 2:return[state.width-1-x,state.depth-1-y];case 3:return[state.depth-1-y,x];default:return[x,y]}}
function axes(){switch(rotation){case 1:return [[0,1],[-1,0]];case 2:return[[-1,0],[0,-1]];case 3:return[[0,-1],[1,0]];default:return[[1,0],[0,1]]}}
function resize(){
 const rect=canvas.getBoundingClientRect();width=rect.width;height=rect.height;
 const dpr=Math.min(devicePixelRatio||1,2);
 canvas.width=Math.max(1,Math.round(width*dpr));canvas.height=Math.max(1,Math.round(height*dpr));
 gpuCanvas.width=canvas.width;gpuCanvas.height=canvas.height;fxCanvas.width=canvas.width;fxCanvas.height=canvas.height;fx.setTransform(dpr,0,0,dpr,0,0);
 ctx.setTransform(dpr,0,0,dpr,0,0);if(state)render();
}
new ResizeObserver(resize).observe(canvas);
let refDepth=null,refImage=null,refOwners=null;
function polygon(p,color,hit){
 let minX=Infinity,minY=Infinity,maxX=-Infinity,maxY=-Infinity;
 for(const q of p){minX=Math.min(minX,q[0]);minY=Math.min(minY,q[1]);maxX=Math.max(maxX,q[0]);maxY=Math.max(maxY,q[1])}
 if(maxX<0||minX>width||maxY<0||minY>height)return;
 if(useGPU){const c=rgb.get(color);for(const i of [0,1,2,0,2,3])vertex(p[i],c,i,hit.material)}
 faces.push({p,minX,minY,maxX,maxY,color:rgbBytes.get(color),...hit});
}
function renderReference(){
 const W=canvas.width,H=canvas.height;
 if(!refImage||refImage.width!==W||refImage.height!==H){refImage=ctx.createImageData(W,H);refDepth=new Float32Array(W*H);refOwners=new Uint32Array(W*H)}
 refImage.data.fill(0);refDepth.fill(Infinity);if(showGrid)refOwners.fill(0);
 for(let i=0;i<faces.length;i++)rasterFace(faces[i],W,H,W/width,H/height,refDepth,refImage.data,showGrid?refOwners:null,i+1);
 if(showGrid){
  for(let y=0;y<H-1;y++)for(let x=0;x<W-1;x++){
   let i=y*W+x,n=refOwners[i];if(n&&((refOwners[i+1]&&refOwners[i+1]!==n)||(refOwners[i+W]&&refOwners[i+W]!==n))){
    refImage.data[i*4]*=.72;refImage.data[i*4+1]*=.72;refImage.data[i*4+2]*=.72
   }
  }
 }
 ctx.putImageData(refImage,0,0)
}
function render2d(){
 const scale=Math.min((width-48)/state.width,(height-55)/state.height)*zoom;
 const ox=(width-state.width*scale)/2+panX,oy=(height-state.height*scale)/2+panY;
 transform={scale,ox,oy,flat:true};
 ctx.fillStyle="#17202a";ctx.fillRect(ox,oy,state.width*scale,state.height*scale);
 for(let z=0;z<state.height;z++)for(let x=0;x<state.width;x++){const m=cell(x,0,z);if(m){ctx.fillStyle=colors[m];ctx.fillRect(ox+x*scale,oy+(state.height-z-1)*scale,scale+.1,scale+.1);if(showGrid){ctx.strokeStyle="#17202c80";ctx.lineWidth=.45;ctx.strokeRect(ox+x*scale,oy+(state.height-z-1)*scale,scale,scale)}}}
 if(state.bodies?.length){
  ctx.save();ctx.translate(ox,oy+state.height*scale);ctx.scale(4*scale,-4*scale);
  ctx.beginPath();ctx.rect(0,0,state.width/4,state.height/4);ctx.clip();
  for(const {nx,ny,offset} of state.planes){
   ctx.save();ctx.translate(nx*offset,ny*offset);ctx.rotate(Math.atan2(-nx,ny));
   ctx.fillStyle="#45596c";ctx.fillRect(-24,-24,48,24);
   ctx.fillStyle="#adc0cf";ctx.fillRect(-24,-.045,48,.045);ctx.restore();
  }
  for(const b of state.bodies){
   ctx.save();ctx.translate(b.x,b.y);ctx.rotate(b.angle);
   ctx.beginPath();ctx.arc(0,0,b.radius,0,2*Math.PI);ctx.fillStyle=b.id===1?"#ffb564":"#74caba";ctx.fill();
   ctx.fillStyle="#182331";ctx.fillRect(0,-.04,b.radius,.08);
   ctx.beginPath();ctx.arc(0,0,b.radius*.22,0,2*Math.PI);ctx.fill();ctx.restore();
  }
  ctx.restore();
 }
 ctx.strokeStyle="#617180";ctx.lineWidth=1;ctx.strokeRect(ox,oy,state.width*scale,state.height*scale);
}
function waveCorner(x,y,z,du,dv,axisU,axisV){
 if(!waterHeights||cell(x,y,z+1)===3)return 0;
 const sx=du?1:-1,sy=dv?1:-1;
 let total=0,count=0;
 for(let a=0;a<=1;a++)for(let b=0;b<=1;b++){
  const xx=x+a*sx*axisU[0]+b*sy*axisV[0],yy=y+a*sx*axisU[1]+b*sy*axisV[1];
  if(cell(xx,yy,z)===3&&cell(xx,yy,z+1)!==3){total+=waterHeights[yy*state.width+xx];count++}
 }
 // Keep shore vertices fixed when an adjacent same-level surface is absent.
 return count===4?Math.max(-.45,Math.min(.45,total/(count*256))):0;
}
function renderIso(reuse){
 const uw=rotation%2?state.depth:state.width,vd=rotation%2?state.width:state.depth;
 const scale=Math.min((width-50)/(uw+vd+2),(height-60)/((uw+vd)*.49+state.height*.94+2))*zoom;
 const ox=width/2+(vd-uw)*scale/2+panX;
 const oy=(height-((uw+vd)*.49+state.height*.94)*scale)/2+state.height*scale*.94+panY;
 transform={scale,ox,oy,flat:false,depthExtent:extentFor(uw,vd,state.height)};
 const P=(u,v,z)=>projectIso(u,v,z,transform);
 const [axisU,axisV]=axes();
 // Mesh visibility is extracted by Blood, not inferred in JavaScript.
 // The camera merely selects the two facing sides from native face masks.
 const uBit=[2,8,4,16][rotation],vBit=[8,4,16,2][rotation];
 if(!reuse){
  draw(landSurfaces);
  staticFaces=faces.length;staticFloats=gpuCount;
 }
 draw(waterSurfaces);
 function draw(runs){
 for(const run of runs)for(let index=run.start;index<run.end;index++){
  const m=run.material,mask=run.mask;
  const top=(mask&1)!==0,sideU=(mask&uBit)!==0,sideV=(mask&vBit)!==0;
  if(!top&&!sideU&&!sideV)continue;
  const x=index%state.width,y=Math.floor(index/state.width)%state.depth,z=Math.floor(index/(state.width*state.depth));
  const [u,v]=orient(x,y);const hit={x,y,z,material:m};
  const phase=phaseMarks.get(index);
  const wave=m===3&&!phase&&top&&waterHeights;
  let level=(x*17+y*13+z*7)%4;
  if(wave){
   const shore=(x>0&&cell(x-1,y,z)!==3)||(x+1<state.width&&cell(x+1,y,z)!==3)||
     (y>0&&cell(x,y-1,z)!==3)||(y+1<state.depth&&cell(x,y+1,z)!==3);
   const base=shore?3:cell(x,y,z-1)!==3?2:cell(x,y,z-2)===3?0:1;
   const slope=waterHeights[y*state.width+x]-(x?waterHeights[y*state.width+x-1]:0);
   level=Math.max(0,Math.min(3,base+Math.round(slope/16)));
  }
  const pal=palette[phase?phase+10:m][level];
  const tone=face=>shadows[index]?shadeLookup.get(pal[face]):pal[face];
  const T=(a,b)=>P(u+a,v+b,z+1+(wave?waveCorner(x,y,z,a,b,axisU,axisV):0));
  if(sideU)polygon([P(u+1,v,z),P(u+1,v+1,z),T(1,1),T(1,0)],tone(1),{...hit,normal:[...axisU,0]});
  if(sideV)polygon([P(u,v+1,z),P(u+1,v+1,z),T(1,1),T(0,1)],tone(2),{...hit,normal:[...axisV,0]});
  if(top)polygon([T(0,0),T(1,0),T(1,1),T(0,1)],tone(0),{...hit,normal:[0,0,1]});
 }
}
}
function render(wavesOnly=false){
 if(!state||!grid||width<1||height<1)return;
 let started=performance.now();ctx.clearRect(0,0,width,height);
 const reuse=wavesOnly&&useGPU&&state.depth>1&&!!gl&&!showGrid&&$("renderer").value==="gpu";
 if(reuse)faces.length=staticFaces;else faces=[];
 useGPU=!!gl&&state.depth>1&&!showGrid&&$("renderer").value==="gpu";
 gpuCanvas.style.visibility=useGPU?"visible":"hidden";
 if(useGPU){const cap=nativeFaceCells*3*6*9;if(gpuVertices.length<cap)gpuVertices=new Float32Array(cap);gpuCount=reuse?staticFloats:0}
 if(state.depth===1)render2d();else renderIso(reuse);
 $("submitted").textContent=fmt(faces.length);
 if(!useGPU||!timerExt)$("gpuMs").textContent="—";
 if(useGPU)flushGPU(reuse);else if(state.depth>1)renderReference();
 $("viewBadge").textContent=state.depth===1?"2D · CANVAS":(useGPU?"ISO · WEBGL2 DEPTH":"ISO · CPU DEPTH");
 renderMs=performance.now()-started;$("drawMs").textContent=renderMs.toFixed(1)+" ms";$("pixelScale").textContent=(transform.scale*(transform.flat?1:2)*(canvas.width/width)).toFixed(1)+" device px / cell width";refreshAtmosphere();
}
// Cosmetic atmospheric rendering reads native effect phase and position.
// It never writes pixels, velocities, occupancy or any native solver state.
function worldPoint(x,y,z){
 if(transform.flat)return[transform.ox+(x+.5)*transform.scale,transform.oy+(state.height-z-.5)*transform.scale];
 const [u,v]=orient(x,y);return[transform.ox+(u-v)*transform.scale,transform.oy+(u+v)*transform.scale*.49-z*transform.scale*.94]
}
function rand(i){const n=Math.sin(i*127.1+311.7)*43758.5453;return n-Math.floor(n)}
function glow(x,y,r,color,alpha){
 if(r<=0.1)return;fx.globalAlpha=alpha;let g=fx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,color);g.addColorStop(.2,color);g.addColorStop(1,color+"00");fx.fillStyle=g;fx.fillRect(x-r,y-r,r*2,r*2);fx.globalAlpha=1;
}
function ring(cx,cy,z,r,phase,color,opacity,thickness=1){
 fx.save();fx.globalAlpha=opacity;fx.strokeStyle=color;fx.lineWidth=thickness;fx.beginPath();
 for(let j=0;j<=64;j++){const a=j/64*Math.PI*2+phase;const q=worldPoint(cx+Math.cos(a)*r,cy+Math.sin(a)*r,z);if(j===0)fx.moveTo(...q);else fx.lineTo(...q)}
 fx.stroke();fx.restore()
}
function prismAtmosphere(progress,age){
 const x=state.effect_x,y=state.effect_y,z=state.effect_z,s=transform.scale;
 const [px,py]=worldPoint(x,y,z+2);
 const alpha=Math.max(0,1-progress);
 fx.save();fx.globalCompositeOperation="screen";
 glow(px,py,s*(4+progress*12),"#6fe2ff",alpha*.54);
 glow(px,py,s*(2+progress*5),"#ffe2a4",alpha*.38);
 for(let i=0;i<3;i++)ring(x,y,z+i*.4,2+progress*23+i*2.2,age*.1,["#a4f9ff","#ffdd9e","#6da9ed"][i],alpha*(.95-i*.2),Math.max(.8,s*.16));
 // Faceted light around the native event. No independent debris state.
 for(let i=0;i<26;i++){
  const angle=i*Math.PI/13+progress*.34;
  const radius=3+progress*22;
  const q=worldPoint(x+Math.cos(angle)*radius,y+Math.sin(angle)*radius,z+2);
  const size=Math.max(2,s*1.45)*Math.sqrt(alpha);
  fx.save();fx.translate(...q);fx.rotate(angle+progress*4);
  fx.globalAlpha=alpha*.92;
  fx.fillStyle=i%3?"#87f7ff":"#ffcc78";
  fx.beginPath();fx.moveTo(0,-size);fx.lineTo(size*.58,0);fx.lineTo(0,size);fx.lineTo(-size*.58,0);fx.closePath();fx.fill();
  fx.strokeStyle="#fff6cf";fx.lineWidth=.8;fx.stroke();fx.restore();
 }
 for(let i=0;i<90;i++){
  const a=rand(i+1)*Math.PI*2,r=(2+rand(i+3)*4)+progress*(7+rand(i+11)*18);
  const zoff=3+Math.sin(progress*Math.PI)*(rand(i+27)*13);
  const p=worldPoint(x+Math.cos(a)*r,y+Math.sin(a)*r,z+zoff),q=worldPoint(x+Math.cos(a)*(r-.9),y+Math.sin(a)*(r-.9),z+zoff-1);
  fx.globalAlpha=alpha*(.36+rand(i+73)*.55);fx.strokeStyle=i%4===0?"#ffce97":"#80eaff";fx.lineWidth=Math.max(.5,s*.17);fx.beginPath();fx.moveTo(...q);fx.lineTo(...p);fx.stroke();
  if(i%5===0)glow(p[0],p[1],s*.75,"#9bf2ff",alpha*.5)
 }
 fx.restore()
}
function stormAtmosphere(progress,age){
 const x=state.effect_x,y=state.effect_y,s=transform.scale;
 const p=worldPoint(x,y,0);
 fx.save();
 const radius=s*14;
 const shadow=fx.createRadialGradient(p[0],p[1],0,p[0],p[1],radius);
 shadow.addColorStop(0,"#080f1bb0");shadow.addColorStop(1,"#080f1b00");fx.fillStyle=shadow;fx.fillRect(p[0]-radius,p[1]-radius,radius*2,radius*2);
 const fade=Math.min(1,(1-progress)*6+.1);
 // Layered helical wisps projected from the same native vortex center.
 for(let i=0;i<20;i++){
  const z=i*1.65+1.5,r=2.8+z*.23+Math.sin(i*.38)*.8;
  const phase=age*.38+i*.42;
  for(let j=0;j<16;j++){
   const a=phase+j/16*Math.PI*2;
   const noise=(rand(i*31+j+2)-.5)*2;
   const q=worldPoint(x+Math.cos(a)*(r+noise),y+Math.sin(a)*(r+noise),z+Math.sin(a+i)*.8);
   const puff=(1.3+z*.033+rand(i*11+j)*.8)*s;
   const color=j%5===0?"#c4dce9":j%3===0?"#7894a4":"#a8beca";
   glow(q[0],q[1],puff,color,fade*(.055+rand(i*19+j)*.07))
  }
  ring(x,y,z,r,phase,i%5===0?"#dbeaf0":"#adc4d1",fade*(.037+Math.sin(i*.4+.1)*.016),Math.max(.8,s*.12));
 }
 fx.globalCompositeOperation="screen";
 for(let i=0;i<45;i++){
  let z=1+rand(i+110)*30;const a=age*.47+i*.61+z*.18,r=2.5+z*.27;
  const a1=a-.14;const p=worldPoint(x+Math.cos(a)*r,y+Math.sin(a)*r,z),q=worldPoint(x+Math.cos(a1)*r,y+Math.sin(a1)*r,z-.4);
  fx.strokeStyle=i%4===0?"#d1e7ec":"#a6bac2";fx.globalAlpha=fade*(.11+rand(i)*.35);fx.lineWidth=Math.max(.55,s*.12);fx.beginPath();fx.moveTo(...q);fx.lineTo(...p);fx.stroke()
 }
 for(let i=0;i<16;i++){
  const a=i/16*Math.PI*2+age*.16,r=9+rand(i+78)*4;
  const p=worldPoint(x+Math.cos(a)*r,y+Math.sin(a)*r,1+rand(i+21)*2);
  glow(p[0],p[1],s*2.7,"#b5a990",fade*.15)
 }
 fx.restore()
}
function fountainAtmosphere(progress,age){
 const x=state.effect_x,y=state.effect_y,s=transform.scale;
 fx.save();fx.globalCompositeOperation="screen";
 for(let i=0;i<5;i++)ring(x,y,1,4+((age*.6+i*2)%12),0,"#7fe6ff",.25*(1-progress),Math.max(.8,s*.1));
 for(let i=0;i<42;i++){
  const a=i*2.399,phase=((age*.12+rand(i+81))%1),r=2+phase*10,z=2+Math.sin(phase*Math.PI)*18;
  const p=worldPoint(x+Math.cos(a)*r,y+Math.sin(a)*r,z),q=worldPoint(x+Math.cos(a)*(r-.65),y+Math.sin(a)*(r-.65),z+1.1);
  fx.globalAlpha=.45*(1-progress*.6);fx.strokeStyle="#a2f7ff";fx.lineWidth=Math.max(.5,s*.14);fx.beginPath();fx.moveTo(...q);fx.lineTo(...p);fx.stroke()
 }
 fx.restore()
}
let fxFrame=0;
function drawEnvironment(){
 if(transform.flat)return;
 fx.save();
 if(mode==="hydro"||mode==="cfd"){
  fx.lineWidth=1.3;
  fx.strokeStyle=state.environment?.projected?"#ffda88":"#90fff4";
  for(const {x,y,z,u,v} of state.flow_samples||[]){
   const [a,b]=worldPoint(x,y,z);
   const [c,d]=worldPoint(x+u,y+v,z);
   const scale=Math.min(12,1/Math.max(.01,Math.hypot(u,v)));
   fx.beginPath();fx.moveTo(a,b);fx.lineTo(a+(c-a)*scale,b+(d-b)*scale);fx.stroke();
   fx.fillStyle=fx.strokeStyle;fx.fillRect(a-1,b-1,2,2);
  }
 }
 const hits=state.rain_hits||[];
 fx.strokeStyle="#a1deff";fx.lineWidth=1.5;
 for(let i=0;i<hits.length;i+=3){
  const col=hits[i],z=hits[i+1],amount=hits[i+2];
  const [x,y]=worldPoint(col%state.width,Math.floor(col/state.width),z);
  fx.globalAlpha=Math.min(.9,.35+amount/5000000);
  fx.beginPath();fx.moveTo(x,y);fx.lineTo(x,y-Math.min(42,Math.log1p(amount)*2));fx.stroke();
 }
 fx.restore();
}
function drawAtmosphere(now){
 fxFrame=0;fx.clearRect(0,0,width,height);if(!state||!transform)return;
 const active=state.effect_running??(state.effect_kind&&state.effect_age<state.effect_duration);
 drawEnvironment();
 if(state.orb_state===1){
  fx.save();fx.globalCompositeOperation="screen";const s=transform.scale;
  for(let i=1;i<orbTrail.length;i++){
   const a=worldPoint(...orbTrail[i-1]),b=worldPoint(...orbTrail[i]);fx.globalAlpha=i/orbTrail.length*.65;fx.strokeStyle="#ffcf82";fx.lineWidth=Math.max(.9,s*.35);fx.beginPath();fx.moveTo(...a);fx.lineTo(...b);fx.stroke()
  }
  const p=worldPoint(state.orb_x,state.orb_y,state.orb_z);glow(p[0],p[1],Math.max(12,s*2.7),"#ff9748",.8);glow(p[0],p[1],Math.max(4,s*.65),"#fff2b7",1);fx.restore()
 }
 if(active){
  const phase=state.effect_age+(playing?Math.min(.92,Math.max(0,(now-effectStamp)/80)):0);
  const progress=state.effect_kind===3?(phase%state.effect_duration)/state.effect_duration:phase/state.effect_duration;
  if(state.effect_kind===1)prismAtmosphere(progress,phase);
  else if(state.effect_kind===2)stormAtmosphere(progress,phase);
  else if(state.effect_kind===3)fountainAtmosphere(progress,phase)
 }
 if(breakTick>=0&&state.assembly_state===2&&state.tick-breakTick<12){
  const age=state.tick-breakTick;const q=worldPoint(scene===9?118:107,scene===9?0:28,scene===9?47:24);
  fx.save();fx.globalCompositeOperation="screen";glow(q[0],q[1],(3+age*.2)*transform.scale,"#c9f0ff",.55*(1-age/12));
  fx.restore()
 }
 if(playing&&(active||state.orb_state===1))fxFrame=requestAnimationFrame(drawAtmosphere)
}
function refreshAtmosphere(){if(fxFrame)cancelAnimationFrame(fxFrame);fxFrame=requestAnimationFrame(drawAtmosphere)}

function pick(px,py){
 if(!transform)return null;
 if(transform.flat){let x=Math.floor((px-transform.ox)/transform.scale),z=state.height-1-Math.floor((py-transform.oy)/transform.scale);if(x>=0&&x<state.width&&z>=0&&z<state.height)return{x,y:0,z,normal:[0,0,1]};return null}
 return nearestFace(faces,px,py)
}
function edit(px,py,openAir=false){
 if(!state||state.bodies?.length)return;
 const hit=pick(px,py);
 if(!hit){status("Click a visible voxel");return}
 editHit(hit,mode,openAir);
}
function editHit(hit,op,openAir=false){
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
   $("inspector").textContent=`(${args.x},${args.y},${args.z}) · ${names[s.material]} #${s.id} · ${["bonded","assembly","loose","ice","vapor"][s.mode]||"normal"} · moisture ${s.moisture||0} mm³ · bonds ${s.bonds||0} · v(${s.vx||0},${s.vy||0},${s.vz||0})`;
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
  status(prefs.auto?"Material changed · settling":"Material changed · press Step or Play");
  if(prefs.auto)resume();
 });
}
canvas.addEventListener("pointerdown",e=>{if((e.shiftKey&&mode!=="micro_open")||e.button===1||e.button===2){drag={x:e.clientX,y:e.clientY,panX,panY};canvas.setPointerCapture(e.pointerId);e.preventDefault()}});
canvas.addEventListener("pointermove",e=>{if(drag){panX=drag.panX+e.clientX-drag.x;panY=drag.panY+e.clientY-drag.y;render()}});
canvas.addEventListener("pointerup",e=>{if(drag){drag=null;return}if(e.button===0){let r=canvas.getBoundingClientRect();edit(e.clientX-r.left,e.clientY-r.top,e.shiftKey)}});
canvas.addEventListener("contextmenu",e=>e.preventDefault());
canvas.addEventListener("wheel",e=>{e.preventDefault();zoom=Math.min(5,Math.max(.02,zoom*Math.exp(-e.deltaY*.001)));render()},{passive:false});
$("zoomIn").onclick=()=>{zoom=Math.min(5,zoom*1.23);render()};
$("zoomOut").onclick=()=>{zoom=Math.max(.02,zoom/1.23);render()};
$("fit").onclick=()=>{zoom=1;panX=panY=0;render()};
$("pixel").onclick=()=>{if(!transform)return;const target=1/(canvas.width/width)/(transform.flat?1:2);zoom*=target/transform.scale;panX=panY=0;render();status("Exact one-device-pixel projected cell width. Fit restores overview.")};
$("rotate").onclick=()=>{rotation=(rotation+1)%4;render()};
$("focus").onclick=()=>{const active=document.body.classList.toggle("focus-lab");$("focus").setAttribute("aria-pressed",String(active));resize()};
$("grid").onclick=()=>{showGrid=!showGrid;$("grid").setAttribute("aria-pressed",String(showGrid));$("grid").classList.toggle("active",showGrid);render()};
let microTail=Promise.resolve(),microIsDemo=false,microPlaying=false,microRun=0;
for(const axis of ["microX","microY"]){
 for(let i=0;i<1000;i+=100)$(axis).add(new Option(i+"–"+(i+99),i));
}
function setMicroMode(){
 $("microPages").hidden=microIsDemo||prefs.divisions===100;
 $("microTitle").textContent=microIsDemo?"Grain test":prefs.divisions+"× material microscope";
 $("microDemo").textContent=microIsDemo?"Restart grain test":"Open grain test";
 $("microDemoStep").hidden=!microIsDemo;
 $("microPlay").hidden=!microIsDemo;
 $("microLayer").disabled=microIsDemo;
 $("microMaterial").disabled=microIsDemo;
 $("microDescription").textContent=microIsDemo?"Independent 2.5 mm grains · real native gravity stepping at 240 Hz. This is a local vertical solver, not a full rotating body engine.":"Live world · Shift-click a face to open adjacent air. Paint a cell, then Alt-click it to release. Close and step to advance.";
}
function drawMicro(s){
 const c=$("microView").getContext("2d");
 const data=c.createImageData(100,100);
 let n=0;
 for(let i=0;i<s.runs.length;i+=2){
  const count=s.runs[i],m=s.runs[i+1],hex=baseColors[m];
  const r=parseInt(hex.slice(1,3),16),g=parseInt(hex.slice(3,5),16),b=parseInt(hex.slice(5,7),16);
  for(let j=0;j<count;j++){const at=n++;const q=(microIsDemo?((99-Math.floor(at/100))*100+at%100):at)*4;data.data[q]=m?r:17;data.data[q+1]=m?g:29;data.data[q+2]=m?b:43;data.data[q+3]=255}
 }
 if(n!==10000)throw Error("Incomplete native micro slice");
 c.putImageData(data,0,0);
 const t=s.stats;
 $("microStats").textContent=fmt(t.active_particles)+" active · "+fmt(t.settled_particles)+" sleeping\n"+t.cell_um/1000+" mm edge\n"+fmt(t.occupied)+" occupied fine cells\n"+fmt(t.logical_capacity)+" logical capacity\n"+fmt(t.allocated_chunks)+" allocated blocks\n"+fmt(t.overrides)+(t.overrides===1?" exact override":" exact overrides");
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
function stopMicro(){microPlaying=false;microRun++;$("microPlay").textContent="Play micro"}
async function runMicro(run){
 if(!microPlaying||run!==microRun||!$("microDialog").open)return;
 const s=await microCommand({op:"micro_demo_step",steps:12});
 if(run!==microRun)return;
 if(!s||s.stats.active_particles===0){stopMicro();return}
 if(microPlaying&&run===microRun)setTimeout(()=>runMicro(run),50)
}
async function openMicroDemo(){
 setPlaying(false);stopMicro();microIsDemo=true;setMicroMode();if(!$("microDialog").open)$("microDialog").showModal();
 await microCommand({op:"micro_demo"})
}
$("microClose").onclick=()=>{stopMicro();$("microDialog").close()};
$("microDialog").addEventListener("close",stopMicro);
$("microDemo").onclick=openMicroDemo;
$("microDemoOpen").onclick=()=>action(openMicroDemo);
$("microDemoStep").onclick=()=>{stopMicro();microCommand({op:"micro_demo_step",steps:12})};
$("microPlay").onclick=()=>{if(microPlaying){stopMicro();return}microPlaying=true;microRun++;$("microPlay").textContent="Pause micro";runMicro(microRun)};
function microPosition(){
 return {x:Number($("microX").value),y:Number($("microY").value),z:Number($("microLayer").value)};
}
for(const id of ["microLayer","microX","microY"]){
 $(id).onchange=()=>microCommand({op:"micro_slice",...microPosition()});
}
$("microView").onclick=e=>{
 if(microIsDemo)return;
 const r=e.currentTarget.getBoundingClientRect(),pos=microPosition();
 pos.x+=Math.min(99,Math.max(0,Math.floor((e.clientX-r.left)/r.width*100)));
 pos.y+=Math.min(99,Math.max(0,Math.floor((e.clientY-r.top)/r.height*100)));
 microCommand({op:e.altKey?"micro_activate":"micro_set",...pos,material:Number($("microMaterial").value)});
};
load(scene);
