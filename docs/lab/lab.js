import {unpackFrame,faceAt} from "./native-frame.mjs";
"use strict";
import {ISO_Y,ISO_Z,projectIso,extentFor,nearestFace,rasterFace} from "./depth.mjs";
const $=id=>document.getElementById(id);
const canvas=$("view"), ctx=canvas.getContext("2d",{alpha:true});
const gpuCanvas=$("gpu"),fxCanvas=$("fx"),fx=fxCanvas.getContext("2d");
let token=document.querySelector('meta[name="vloodx-token"]').content;
const hosted=token==="__PAGES_PAIRING__";
let labEndpoint="/api/lab";
let hostedConnected=!hosted, pairing=false;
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
  precision highp float;uniform sampler2D sea;uniform float edgeMeters;uniform vec3 eye;in vec3 tile;in vec3 world;in vec3 v_color;out vec4 frag;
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
      vec2 ground=(world.xy+world.z*vec2(.31,.27))*edgeMeters/.25;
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
      if(abs(n.z)>.45){
        // Sample native displacement around this fragment. No time uniform.
        vec2 texel=1./vec2(textureSize(sea,0)),p=world.xy*texel;
        vec2 dx=vec2(texel.x,0.),dy=vec2(0.,texel.y);
        float h=texture(sea,p).r-.5;
        vec2 slope=vec2(texture(sea,p+dx).r-texture(sea,p-dx).r,
                        texture(sea,p+dy).r-texture(sea,p-dy).r)*.5;
        float swell=length(slope);
        vec2 metres=world.xy*edgeMeters/.25;
        vec2 chop=vec2(patchNoise(metres.xy*vec2(.6,1.7)+h),patchNoise(metres.yx*vec2(.45,1.1)-h))-.5;
        vec3 normal=normalize(vec3(-slope*1.85+chop*(.075+swell*.35),1.));
        vec3 view=normalize(eye);
        vec3 sky=reflect(-view,normal);
        float fresnel=.04+.85*pow(1.-max(dot(normal,view),0.),3.);
        float sun=pow(max(dot(sky,normalize(vec3(-.65,-.52,.64))),0.),125.);
        float shoal=smoothstep(.20,.46,v_color.r);
        vec3 body=mix(vec3(.012,.21,.34),vec3(.08,.72,.69),clamp(v_color.g*.9+h*.6,0.,1.));
        vec3 reflection=mix(vec3(.91,.96,1.),vec3(.20,.55,.80),clamp(sky.z,0.,1.));
        float foam=smoothstep(.19,.39,h+swell*.42+.14*chop.y)*.58+shoal*.11;
        vec3 water=mix(body,reflection,fresnel+.09)+sun*vec3(.96,.93,.76)*.76;
        frag=vec4(mix(water,vec3(.82,.97,.94),foam)*clamp(v_color.g*1.9,.45,1.),1.);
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
  for(const key of ["camera","lattice","eye","iso","edgeMeters"])lighting[key]=gl.getUniformLocation(gpuProgram,key);
  gl.uniform2f(lighting.iso,ISO_Y,ISO_Z);
  timerExt=gl.getExtension("EXT_disjoint_timer_query_webgl2");
  const sea=gl.createTexture();
 gl.bindTexture(gl.TEXTURE_2D,sea);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
 gpuResolution=gl.getUniformLocation(gpuProgram,"u_resolution");
  gpuName="WebGL2";return true
 }catch(e){console.warn("WebGL unavailable",e.message);gl=null;$("renderer").value="canvas";$("renderer").querySelector('[value="gpu"]').disabled=true;return false}
}
let timerExt=null,pendingGPU=null;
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
 gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,state.width,state.depth,0,gl.RED,gl.UNSIGNED_BYTE,Uint8Array.from(waterHeights,h=>Math.min(255,128+h)));
 gl.useProgram(gpuProgram);gl.uniform2f(gpuResolution,width,height);
 gl.uniform4f(lighting.camera,transform.ox,transform.oy,transform.scale,transform.depthExtent);
 gl.uniform1f(lighting.edgeMeters,(state.cell_mm||250)/1000);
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
let frameSerial=0,frameTask=null,nativeImage=null;
function nativeView(){return $("renderer").value==="native"&&!state?.bodies?.length}
function frameRequest(){
 const factor=Math.min(devicePixelRatio||1,1920/width,1280/height,Math.sqrt(1200000/(width*height)));
 return {op:"frame",fw:Math.max(96,Math.floor(width*factor)),fh:Math.max(96,Math.floor(height*factor)),
  pan_x:Math.round(panX*factor),pan_y:Math.round(panY*factor),turn:rotation,
  zoom:Math.max(1,Math.min(16000,Math.round(zoom*1000))),grid:showGrid,shadows:prefs.shadows,detail:Number($("detail").value)};
}
function requestFrame(){
 frameSerial++;
 canvas.setAttribute("aria-busy","true");
 if(frameTask)return;
 frameTask=(async()=>{
  while(nativeView()){
   const serial=frameSerial,started=performance.now(),request=frameRequest();
   const key=JSON.stringify(request);
   if(nativeImage?.key===key)request.base=nativeImage.serial;
   const {state:f}=await call(request);
   if(!nativeView())break;
   if(serial!==frameSerial)continue;
   if(f.tick!==state.tick)throw Error("Frame tick changed · refresh the scene");
   const {rgba,owners}=unpackFrame(f,nativeImage);
   if(canvas.width!==f.width||canvas.height!==f.height){canvas.width=f.width;canvas.height=f.height}
   ctx.putImageData(new ImageData(rgba,f.width,f.height),0,0);
   nativeImage={width:f.width,height:f.height,owners,rgba,key,turn:f.turn,serial:f.serial};
   transform={flat:state.depth===1,scale:f.scale*width/f.width,ox:f.ox*width/f.width,oy:f.oy*height/f.height};
   // Retain a visible top-face selection for existing center-target controls.
   faces=[];
   for(let r=0;r<Math.max(f.width,f.height)&&faces.length===0;r+=2){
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
   const pitch=state.cell_mm?metric(state.cell_mm/f.detail)+" mm surface pitch · "+metric(state.width*state.cell_mm/1000)+" m wide":"";
   $("frameReport").textContent=["Tick "+f.tick+" · "+fmt(f.visible_pixels)+" visible px",f.detail+"× surface LOD · "+fmt(f.fine_faces)+" detail faces",pitch,(f.reused?"Solid layer reused":"Fresh raster")+" · "+(f.delta?"Δ ":"")+fmt(f.pixels.length)+" B",
    f.fine_axis?metric((state.cell_mm||250)/f.fine_axis)+" mm fine · "+fmt(f.edited_blocks)+"/"+fmt(f.fine_chunks)+" edited blocks drawn · "+fmt(f.fine_grains)+" active grains":"Coarse physics · separate microscope"].filter(Boolean).join("\n");
   canvas.dataset.lod=f.detail;canvas.dataset.tick=f.tick;canvas.dataset.renderer="native";
   break;
  }
 })().catch(error=>{setPlaying(false);status(error.message);nativeImage=null}).finally(()=>{
  frameTask=null;canvas.setAttribute("aria-busy","false");
 });
}

let state=null,grid=null,nativeSurfaces=[],nativeFaceCells=0,faces=[],lastRuns=null,scene=12,rotation=0,zoom=1,panX=0,panY=0;
let playing=false,mode="hand",width=0,height=0,transform=null,drag=null,renderMs=0;
let requestCount=0,showGrid=false,loopToken=0,clockLast=0,clockDebt=0;
const fmt=n=>typeof n==="string"&&/^\d{16,}$/.test(n)?BigInt(n).toLocaleString("en-US"):Number(n).toLocaleString("en-US");
const metric=n=>Number(n.toPrecision(9));
const worlds=new Set([8,12,13,15,17]);
const sceneKinds=["Granular · 2D","Fluid · 2D","Structures","Structures","City","Stress test","Sandbox","Atmosphere","Water","Micro · 2D","Micro · 3D","Contacts","Coast","Highlands","Contacts","Islands","Planar · legacy view","Lake"];
scenarios.forEach((s,i)=>{
 const b=document.createElement("button");b.className="scene";b.dataset.scenario=i;
 b.setAttribute("aria-label",s[1]+" · "+s[2]+" · "+sceneKinds[i]);
 b.setAttribute("aria-current","false");
 const preview=document.createElement("span");preview.className="scene-preview";
 if(i===16) {const tag=document.createElement("span");tag.className="scene-planar";tag.textContent="2D";preview.append(tag)}
 else{const img=document.createElement("img");img.src="thumbnails/"+String(i).padStart(2,"0")+".webp";img.alt="";img.loading="lazy";img.width=256;img.height=144;preview.append(img)}
 const num=document.createElement("em");num.textContent=s[0];preview.append(num);
 const body=document.createElement("div");body.className="scene-info";
 const label=document.createElement("b");label.textContent=s[1];
 const kind=document.createElement("span");kind.className="scene-kind";kind.textContent=sceneKinds[i];
 const dimensions=document.createElement("small");dimensions.textContent=s[2];
 body.append(kind,label,dimensions);b.append(preview,body);b.onclick=()=>load(i);$("scenes").append(b);
});
function filterScenes(filter){
 let count=0;
 for(const b of $("sceneFilter").children)b.setAttribute("aria-pressed",String(b.dataset.filter===filter));
 for(const button of $("scenes").children){
  const nature=worlds.has(Number(button.dataset.scenario));
  button.hidden=filter!=="all"&&nature!==(filter==="nature");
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
function setPlaying(value){if(playing!==value){loopToken++;clockLast=performance.now();clockDebt=value?1000/Number($("tickRate").value):0}playing=value;$("play").querySelector("span").textContent=value?"Pause":"Play";
 $("play").title=value?"Pause simulation":"Play simulation";
 $("play").classList.toggle("playing",value);refreshAtmosphere()}
async function call(args){
 if(hosted&&!hostedConnected&&!pairing)throw Error("Connect the native engine to run simulations.");
 const response=await fetch(labEndpoint,{method:"POST",headers:{"Content-Type":"application/json","X-Vloodx-Token":token},body:JSON.stringify(args)});
 // Preserve exact u64 counts beyond the JavaScript safe integer range.
 const result=(args.op.startsWith("micro_")||args.op==="resolution")?JSON.parse((await response.text()).replace(/("(?:occupied|logical_capacity)"\s*:\s*)(\d{16,})/g,'$1"$2"')):await response.json();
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
  if(env.supply_nl)lines.push("Rain · "+env.rain_ticks+" ticks left","Runoff "+fmt(env.runoff_cells)+" cells · Soil "+(env.soil_nl/1e9).toFixed(2)+" L","Stored "+(env.retained_nl/1e9).toFixed(2)+" L · Eroded "+fmt(env.eroded));
  if(s.wind?.length)lines.push("Breeze · "+s.wind.length/2+" samples");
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
 $("airborneCells").textContent=fmt(s.airborne_loose||0);$("contactVoxel").textContent=(s.orb_hit_id||s.contact_id)?fmt(s.orb_hit_id||s.contact_id):"—";
 $("contactAttempts").textContent=fmt(s.contacts||0);$("nativeSurfaceCells").textContent=fmt(nativeFaceCells);$("nativeMeshMs").textContent=(Number(s.surface_ns||0)/1e6).toFixed(2)+" ms";$("removed").textContent=fmt(s.removed)+" erased · "+fmt(s.moves)+" moves / tick"+(s.bodies?.length?" · 240 Hz":s.physical?" · "+(s.cell_mm>=10?metric(s.cell_mm/10)+" cm":s.cell_mm+" mm")+" cells / "+s.physics_hz+" Hz":"");
 const active=s.effect_running??(s.effect_kind&&s.effect_age<s.effect_duration);
 $("effectState").textContent=s.orb_state===1?"ORB / IN FLIGHT":s.orb_state===3?"NO CONTACT / MISSED":s.assembly_state===1?"INTACT / TRANSLATING":s.assembly_state===2?"FRACTURED / INDEPENDENT":active?"NATIVE EFFECT / ACTIVE":s.effect_kind?"EFFECT COMPLETE":"PHYSICAL WORLD";
 if(s.bodies?.length){
  $("effectState").textContent=s.bodies.length+" RIGID DISKS";
  $("effectMoves").textContent=s.rigid_ticks+" substeps · 240 Hz";
  $("inspector").textContent="Wheel 01 · "+s.bodies[0].vx.toFixed(2)+" m/s horizontal · "+s.bodies[0].spin.toFixed(2)+" rad/s";
  return;
 }
 $("effectMoves").textContent=s.assembly_state===2?fmt(s.assembly_fragments)+" original fragments":s.assembly_state===1?fmt(s.assembly_moves)+" grouped moves":fmt(s.effect_total||0)+" force inputs";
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
 state=s;
 if(changed){grid=decode(s);lastRuns=s.runs}
 if(nativeView()){updateStats(result);render();return}
 if(changed){decodeNativeSurfaces(s);shadows=lightField(s)}
 if(changed||waveChanged||s.bodies?.length){decodeWater(s);lastWaterRuns=s.water_runs||[];render(!changed&&waveChanged)}
 updateStats(result);refreshAtmosphere();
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
 mode=next;
 canvas.dataset.tool=mode;
 refreshAtmosphere();
 const aiming=mode==="drop";
 $("throw").setAttribute("aria-pressed",String(aiming));
 $("throw").title=aiming?"Cancel aiming (Esc)":"Select a target in the world";
 $("throw").querySelector("span").textContent=aiming?"Cancel aim":"Aim bomb";
 document.body.classList.toggle("aiming",aiming);
 const hints={paint:"Place "+$("material").selectedOptions[0].text+" on a face",erase:"Erase · "+$("radius").selectedOptions[0].text,inspect:"Click to inspect material and identity",ripple:"Click water to send a ripple",micro_open:"Select a block · Shift for adjacent air",cut_column:"Click to remove a vertical column"};
 document.querySelector(".hint").textContent=hints[mode]||climateTips[mode]||(aiming?"Click a voxel to drop · Esc cancels":mode==="hand"?"Drag to lift · Wheel while holding for depth · Esc cancels":mode==="pan"?"Drag to move the camera · Wheel to zoom":"Click a pixel · Shift-drag to pan · Wheel to zoom");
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
 img.hidden=i===16;
 if(i!==16){img.src=(worlds.has(i)?"previews/":"thumbnails/")+String(i).padStart(2,"0")+".webp";img.alt="Native Blood render of "+scenarios[i][1]}
 $("offlineSceneNote").textContent=i===16?"Planar workshop · connect to view the live simulation.":"Recorded native frame · connect to interact";
}
function load(i){if(hosted&&!hostedConnected){previewScene(i);return Promise.resolve()}return action(()=>resetScene(i))}
async function resetScene(i){
 status("Building scene in Blood…");
 const profile=i!==16&&prefs.edge?{edge_dmm:Math.round(prefs.edge*10),gravity_mm:prefs.gravity}:{};
 const result=await call({op:"reset",scenario:i,divisions:prefs.divisions,...profile});
 const s=result.state,flat=s.depth===1,rigid=!!s.bodies?.length;
 if(rigid&&$("renderer").value==="native"){$("renderer").value="canvas";$("renderer").dataset.restore="native"}
 else if(!rigid&&$("renderer").dataset.restore){$("renderer").value="native";delete $("renderer").dataset.restore}
 document.querySelector('[data-mode="micro_open"]').textContent="Microscope "+prefs.divisions+"×";
 nativeImage=null;scene=i;rotation=0;zoom=prefs.zoom;panX=panY=0;tool(rigid?"pan":"hand");setPalette(i);
 for(const b of document.querySelectorAll(".scene")){
  const selected=Number(b.dataset.scenario)===i;
  b.classList.toggle("active",selected);b.setAttribute("aria-current",String(selected));
  b.setAttribute("aria-pressed",String(b.classList.contains("active")));
 }
 $("sceneName").textContent=scenarios[i][1];$("description").textContent=scenarios[i][3];
 $("rotate").disabled=flat;$("renderer").disabled=rigid;
 for(const id of ["solver","grid","radius","material"])$(id).disabled=rigid;
 for(const button of document.querySelectorAll("[data-mode]")){
  button.disabled=(rigid&&button.id!=="pan")||(flat&&(button.dataset.mode==="ripple"||Object.hasOwn(climateTips,button.dataset.mode)));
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
 if(state.orb_state===1)status(state.drops.length+" falling · "+state.impacts+" contacts");
 else if(state.orb_state===2)status("Prism contact #"+state.orb_hit_id+" · "+fmt(state.effect_total)+" force inputs");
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
for(const id of ["radius","material"])$(id).addEventListener("change",()=>{
 if(mode==="paint"||mode==="erase")tool(mode);
});
$("play").onclick=()=>{if(playing)setPlaying(false);else enqueue(resume)};
$("step").onclick=()=>action(()=>advance());
$("reset").onclick=()=>load(scene);
$("breeze").onclick=()=>action(async()=>{apply(await call({op:"breeze"}));resume()});
$("rainAll").onclick=()=>action(async()=>{apply(await call({op:"effect",kind:5}));resume()});
$("effect").onclick=()=>{
 const kind=Number($("weather").value);
 action(async()=>{
  tool("hand");
  apply(await call({op:"effect",kind}),true);status("Native effect started");resume();
 });
};
$("stopFx").onclick=()=>action(async()=>{
 tool("hand");apply(await call({op:"stop_effect"}));status("Effect stopped · world paused");
});
$("throw").onclick=()=>{
 setPlaying(false);tool(mode==="drop"?"hand":"drop");
 status(mode==="drop"?"Choose a voxel for the arcade prism":"Aim cancelled");
};
document.addEventListener("keydown",e=>{
 if(document.querySelector("dialog[open]")||e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||e.target.closest("input,select,textarea,[contenteditable]"))return;
 if(e.key==="Escape"){
  cancelDrag();tool(state?.bodies?.length?"pan":"hand");return;
 }
 if(!state||drag||e.repeat)return;
 if(e.code==="Space"&&e.target.closest("button,summary,a"))return;
 const button=e.code==="Space"?$("play"):e.key==="."?$("step"):/^[1-6]$/.test(e.key)?$("belt").children[Number(e.key)-1]:null;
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
$("renderer").onchange=()=>{
 if($("renderer").value==="gpu"&&!gl)initGPU();
 if(!nativeView()){
  decodeNativeSurfaces(state);shadows=lightField(state);decodeWater(state);lastWaterRuns=state.water_runs||[];
 }
 if(showGrid&&$("renderer").value==="gpu"){showGrid=false;$("grid").setAttribute("aria-pressed","false");$("grid").classList.remove("active")}
 resize()
};
$("solver").onchange=()=>status($("solver").value==="cached"?"Active-cell traversal enabled":"Dense reference traversal enabled");
for(const id of ["tools","climateTools","belt"])$(id).onclick=e=>{
 const b=e.target.closest("button[data-mode]");if(!b||b.disabled)return;
 tool(b.dataset.mode);status("Tool · "+(b.querySelector("span")?.textContent||b.textContent));
};
const defaults={divisions:100,edge:0,gravity:9810,zoom:1,shadows:true,auto:true};
const prefKey="vloodx.settings.v1";
function readPrefs(){
 try{
  const p=JSON.parse(localStorage.getItem(prefKey));
  if(p&&Number.isInteger(p.divisions??100)&&(p.divisions??100)>=1&&(p.divisions??100)<=10000&&Number.isInteger(p.edge*10)&&p.edge>=0&&p.edge<=1000&&[1620,3710,9810,19620].includes(p.gravity)&&
   [.75,1,1.25,1.5,2].includes(p.zoom)&&typeof p.shadows==="boolean"&&typeof p.auto==="boolean")return {...p,divisions:p.divisions??100};
 }catch{}
 return {...defaults};
}
let prefs=readPrefs();
function draft(){
 const divisions=Number($("divisions").value==="custom"?$("customDivisions").value:$("divisions").value);
 const edge=$("cubeSize").value==="custom"?Math.round(Number($("customEdge").value)*10000)/10:Number($("cubeSize").value);
 return {divisions,edge,gravity:Number($("gravity").value),zoom:Number($("startZoom").value),shadows:$("shadows").checked,auto:$("autoPlay").checked};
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
 $("gravity").value=String(p.gravity);$("startZoom").value=String(p.zoom);
 $("shadows").checked=p.shadows;$("autoPlay").checked=p.auto;describeSettings();
}
let resumeSettings=false;
$("settings").onclick=()=>{
 resumeSettings=playing;
 action(()=>{fillPrefs(prefs);$("settingsDialog").showModal()});
};
$("settingsDialog").onclose=()=>{
 if(resumeSettings)resume();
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
    if(previous.zoom!==prefs.zoom){zoom=prefs.zoom;panX=panY=0}
    if(!nativeView())shadows=lightField(state);render();
   }
  }catch(error){prefs=previous;$("settingsNotice").textContent=error.message;return}
  if(!prefs.auto&&previous.auto)resumeSettings=false;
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
 if(useGPU){const c=rgb.get(color);for(const i of [0,1,2,0,2,3])vertex(p[i],c,i,hit.shadeMaterial??hit.material)}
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
  if(phase)hit.shadeMaterial=phase+10;
  const wave=m===3&&!phase&&top&&waterHeights;
  let level=(x*17+y*13+z*7)%4;
  if(wave){
   const shore=(x>0&&cell(x-1,y,z)!==3)||(x+1<state.width&&cell(x+1,y,z)!==3)||
     (y>0&&cell(x,y-1,z)!==3)||(y+1<state.depth&&cell(x,y+1,z)!==3);
   const base=shore?3:cell(x,y,z-1)!==3?2:cell(x,y,z-2)===3?0:1;
   const slope=waterHeights[y*state.width+x]-(x?waterHeights[y*state.width+x-1]:0);
   level=useGPU?base:Math.max(0,Math.min(3,base+Math.round(slope/32)));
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
 $("detail").disabled=!nativeView()||state.depth===1;
 if(nativeView()){
  useGPU=false;gpuCanvas.style.visibility="hidden";fxCanvas.style.visibility="hidden";
  requestFrame();return;
 }
 frameSerial++;nativeImage=null;canvas.dataset.renderer="legacy";
 fxCanvas.style.visibility="visible";$("frameReport").textContent="Legacy browser renderer";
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
 $("viewBadge").textContent=state.depth===1?"LEGACY · 2D CANVAS":(useGPU?"LEGACY · WEBGL2 DEPTH":"LEGACY · JS CPU DEPTH");
 renderMs=performance.now()-started;$("drawMs").textContent=renderMs.toFixed(1)+" ms";$("pixelScale").textContent=(transform.scale*(transform.flat?1:2)*(canvas.width/width)).toFixed(1)+" device px / cell width"+(state.cell_mm&&scene!==16?" · "+metric(state.width*state.cell_mm/1000)+" m wide":"");refreshAtmosphere();
}
// Cosmetic atmospheric rendering reads native effect phase and position.
// It never writes pixels, velocities, occupancy or any native solver state.
function worldPoint(x,y,z){
 if(transform.flat)return[transform.ox+(x+.5)*transform.scale,transform.oy+(state.height-z-.5)*transform.scale];
 const [u,v]=orient(x,y);return[transform.ox+(u-v)*transform.scale,transform.oy+(u+v)*transform.scale*.49-z*transform.scale*.94]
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
 fx.strokeStyle="#c1eee0";fx.globalAlpha=.72;
 for(let i=0;i<state.wind.length;i+=2){
  const col=state.wind[i],z=state.wind[i+1],x=col%state.width,y=Math.floor(col/state.width);
  fx.beginPath();fx.moveTo(...worldPoint(x,y,z));fx.lineTo(...worldPoint(x+2,y,z));fx.stroke();
 }
 const hits=state.rain_hits||[];
 fx.strokeStyle="#a1deff";fx.lineWidth=1.5;
 for(let i=0;i<hits.length;i+=3){
  const col=hits[i],z=hits[i+1],amount=hits[i+2];
  const [x,y]=worldPoint(col%state.width,Math.floor(col/state.width),z);
  fx.globalAlpha=Math.min(.9,.35+amount/5000000000);
  fx.beginPath();fx.moveTo(x,y);fx.lineTo(x,y-Math.min(42,Math.log1p(amount)*2));fx.stroke();
 }
 fx.restore();
}
function drawAtmosphere(){
 fxFrame=0;fx.clearRect(0,0,width,height);if(!state||!transform)return;
 drawEnvironment();
 if(scene!==16 && state.cell_mm && width>440){
  const pixels=transform.scale*(transform.flat?1:Math.hypot(1,ISO_Y))/state.cell_mm;
  const base=10**Math.floor(Math.log10(116/pixels));
  const mm=[5,2,1].find(k=>k*base*pixels<=116)*base;
  const end=22+mm*pixels,y=height-60;
  fx.save();fx.strokeStyle=fx.fillStyle="#f5fafc";fx.lineWidth=2;
  fx.shadowColor="#101822";fx.shadowBlur=3;fx.font="bold 12px monospace";
  fx.beginPath();fx.moveTo(22,y-5);fx.lineTo(22,y);fx.lineTo(end,y);fx.lineTo(end,y-5);fx.stroke();
  fx.fillText(mm>=1000?metric(mm/1000)+" m":metric(mm)+" mm",22,y-9);
  fx.restore();
 }
 for(const d of state.drops||[]){
  const [x,y]=worldPoint(d.x,d.y,d.z_q/256);
  const r=Math.max(3,transform.scale*.85);
  fx.fillStyle="#ffc272";fx.strokeStyle="#442618";fx.lineWidth=1;
  fx.beginPath();fx.arc(x,y,r,0,Math.PI*2);fx.fill();fx.stroke();
 }
 if(drag?.hit){
  const r=Math.max(6,transform.scale);
  fx.fillStyle=colors[drag.hit.material]||"#ffbd6c";
  fx.strokeStyle="#fff";fx.lineWidth=2;
  fx.fillRect(drag.px-r,drag.py-r,2*r,2*r);
  fx.strokeRect(drag.px-r,drag.py-r,2*r,2*r);
 }
}
function refreshAtmosphere(){if(nativeView())return;if(fxFrame)cancelAnimationFrame(fxFrame);fxFrame=requestAnimationFrame(drawAtmosphere)}

function pick(px,py){
 if(nativeView()){
  const f=nativeImage;if(!f||px<0||py<0||px>=width||py>=height)return null;
  const hit=faceAt(f.owners[Math.floor(py*f.height/height)*f.width+Math.floor(px*f.width/width)],state,f.turn);
  if(hit)hit.material=cell(hit.x,hit.y,hit.z);
  return hit;
 }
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
   $("inspector").textContent=`(${args.x},${args.y},${args.z}) · ${names[s.material]} #${s.id} · ${["bonded","assembly","loose","ice","vapor"][s.mode]||"normal"} · moisture ${s.moisture||0} nL · bonds ${s.bonds||0} · v(${s.vx||0},${s.vy||0},${s.vz||0})`;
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
function cancelDrag(cancelled=true){
 const d=drag;drag=null;
 if(d&&canvas.hasPointerCapture(d.pointer))canvas.releasePointerCapture(d.pointer);
 canvas.classList.remove("grabbing");refreshAtmosphere();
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
   const s=(await call({op:"inspect",x,y,z})).state;
   d.id=s.id;d.hit.material=s.material;if(drag!==d)return;
   status("Holding "+names[s.material]+" #"+s.id+(d.air?" · lift to drop · wheel for depth":" · release on a face"));
   refreshAtmosphere();
  });
 }
});
canvas.addEventListener("pointermove",e=>{
 if(!drag||drag.pointer!==e.pointerId)return;
 if(drag.hit){
  [drag.px,drag.py]=localPoint(e);
  if(drag.air)status("Holding "+names[drag.hit.material]+" · depth offset "+drag.reach+" · release to drop · Esc cancels");
  refreshAtmosphere();return
 }
 panX=drag.panX+e.clientX-drag.x;panY=drag.panY+e.clientY-drag.y;render();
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
  if(d.air){
   const dx=Math.round((e.clientX-d.x)*1000/d.scale),dy=Math.round((e.clientY-d.y)*1000/d.scale);
   const pos=(await call({op:"release",x,y,z,dx,dy,reach:d.reach,turn:d.turn,id:d.id})).state;
   apply(await call({op:"snapshot"}),true);
   $("inspector").textContent="Released #"+pos.id+" · ("+[pos.x,pos.y,pos.z].join(", ")+") · initial v = 0";
   status(prefs.auto||d.playing?"Released under gravity":"Released · press Step or Play");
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
}zoom=Math.min(nativeView()?16:5,Math.max(.02,zoom*Math.exp(-e.deltaY*.001)));render()},{passive:false});
$("zoomIn").onclick=()=>{zoom=Math.min(nativeView()?16:5,zoom*1.23);render()};
$("zoomOut").onclick=()=>{zoom=Math.max(.02,zoom/1.23);render()};
$("fit").onclick=()=>{zoom=1;panX=panY=0;render()};
$("pixel").onclick=()=>{if(!transform)return;const target=1/(canvas.width/width)/(transform.flat?1:2);zoom*=target/transform.scale;panX=panY=0;render();status("Exact one-device-pixel projected cell width. Fit restores overview.")};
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
 $("microDemoStep").hidden=!microIsDemo;
 $("microPlay").hidden=!microIsDemo;
 $("microLayer").disabled=microIsDemo;
 $("microMaterial").disabled=microIsDemo;
 $("microDescription").textContent=microIsDemo?"Independent 2.5 mm grains · real native gravity stepping at 240 Hz. This is a local vertical solver, not a full rotating body engine.":"Live world · Shift-click a face to open adjacent air. Paint a cell, then Alt-click it to release. Close and step to advance.";
}
function drawMicro(s){
 const view=$("microView");
 view.width=s.width;view.height=s.height;
 view.style.aspectRatio=s.width+"/"+s.height;
 view.setAttribute("aria-label",s.width+" by "+s.height+" native microcell slice");
 const c=view.getContext("2d");
 const data=c.createImageData(s.width,s.height);
 let n=0;
 for(let i=0;i<s.runs.length;i+=2){
  const count=s.runs[i],m=s.runs[i+1],hex=baseColors[m];
  const r=parseInt(hex.slice(1,3),16),g=parseInt(hex.slice(3,5),16),b=parseInt(hex.slice(5,7),16);
  for(let j=0;j<count;j++){const at=n++;const q=(microIsDemo?((99-Math.floor(at/100))*100+at%100):at)*4;data.data[q]=m?r:17;data.data[q+1]=m?g:29;data.data[q+2]=m?b:43;data.data[q+3]=255}
 }
 if(n!==s.width*s.height)throw Error("Incomplete native micro slice");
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
$("microDialog").addEventListener("close",()=>{
 stopMicro();if(!microIsDemo&&nativeView())microTail.then(()=>render());
});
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
 pos.x+=Math.min(e.currentTarget.width-1,Math.max(0,Math.floor((e.clientX-r.left)/r.width*e.currentTarget.width)));
 pos.y+=Math.min(e.currentTarget.height-1,Math.max(0,Math.floor((e.clientY-r.top)/r.height*e.currentTarget.height)));
 microCommand({op:e.altKey?"micro_activate":"micro_set",...pos,material:Number($("microMaterial").value)});
};
if(hosted){
 const dialog=$("pairDialog"),button=$("connectEngine");
 const controls=[...document.querySelectorAll("aside section button,aside section select,aside #viscosity,.controls button,.controls select,.camera button,#belt button,#settings")];
 const markDisconnected=()=>{controls.forEach(el=>el.disabled=true);document.body.classList.add("offline-lab");$("offlinePreview").hidden=false;button.hidden=false;$("engineState").textContent="Preview · offline";status("Browse the world library. Connect a native engine to simulate.");previewScene(scene)};
 markDisconnected();
 button.onclick=()=>{ $("pairStatus").textContent=""; dialog.showModal(); };
 $("pairCancel").onclick=()=>dialog.close();
 $("pairForm").addEventListener("submit",async e=>{
  e.preventDefault();
  const key=$("pairToken").value.trim();const port=Number($("pairPort").value);
  if(!/^[A-Za-z0-9_-]{24,64}$/.test(key)||!Number.isInteger(port)||port<1024||port>65535){$("pairStatus").textContent="Enter the token printed by the lab and a valid port.";return}
  token=key;labEndpoint="http://127.0.0.1:"+port+"/api/lab";$("pairConnect").disabled=true;pairing=true;
  try{
   await call({op:"snapshot"});
   hostedConnected=true;controls.forEach(el=>el.disabled=false);
   document.body.classList.remove("offline-lab");$("offlinePreview").hidden=true;
   $("pairToken").value="";dialog.close();button.hidden=true;$("engineState").textContent="Blood 0.0.26 / Native CPU";
   status("Connected to your native Blood process");load(scene);
  }catch(error){token="__PAGES_PAIRING__";$("pairStatus").textContent="Cannot connect: start the local lab with --allow-pages, check the token, and allow local-network access if asked."}
  finally{$("pairConnect").disabled=false;pairing=false}
 });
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
