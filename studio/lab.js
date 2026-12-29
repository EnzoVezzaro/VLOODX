"use strict";
const $=id=>document.getElementById(id);
const canvas=$("view"), ctx=canvas.getContext("2d",{alpha:true});
const gpuCanvas=$("gpu");
const token=document.querySelector('meta[name="vloodx-token"]').content;
const scenarios=[
 ["01","Granular sandbox","72 × 1 × 40","Small 2D grid. Granular matter settles around a solid obstacle."],
 ["02","Fluid barrier","96 × 1 × 48","Water and sand share a basin. Remove a barrier cell to change the flow."],
 ["03","Voxel structures","32 × 32 × 26","Two hollow, individually built voxel structures. Remove support to test connectivity."],
 ["04","Bridge & support","52 × 24 × 26","A connected bridge and load. Remove structural cells; disconnected material falls."],
 ["05","Isometric city","64 × 64 × 32","A voxel district with buildings, glass, parks and streets. Every occupied cell is editable."],
 ["06","City stress test","96 × 96 × 40","The larger district increases world volume, occupancy and rendering work."],
];
const colors=["#000000","#667787","#dfab53","#3bb9d4","#c37f59","#d8c0a0","#76b4c4","#4a5560","#647e57","#9b5044","#e2d6bd","#59875c","#8b6b4b"];
const names=["Empty","Stone","Sand","Water","Brick","Stucco","Glass","Asphalt","Grass","Roof","Trim","Leaves","Wood"];
const shade=(hex,f)=>"#"+[1,3,5].map(i=>Math.round(Math.min(255,parseInt(hex.substring(i,i+2),16)*f)).toString(16).padStart(2,"0")).join("");
const palette=colors.map(h=>[shade(h,1.13),shade(h,.82),shade(h,.62)]);
const rgb=new Map(palette.flat().map(h=>[h,[1,3,5].map(i=>parseInt(h.substring(i,i+2),16)/255)]));
let gl=null,gpuProgram=null,gpuBuffer=null,gpuResolution=null,gpuVertices=new Float32Array(0),gpuCount=0,useGPU=false,gpuName="Canvas 2D";
function initGPU(){
 try{
  gl=gpuCanvas.getContext("webgl2",{alpha:true,antialias:false,preserveDrawingBuffer:false});
  if(!gl)throw Error("WebGL2 unavailable");
  function shader(type,src){let s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
  let vs=shader(gl.VERTEX_SHADER,`#version 300 es
  in vec2 a_pos;in vec3 a_color;out vec3 v_color;uniform vec2 u_resolution;
  void main(){vec2 p=a_pos/u_resolution*2.0-1.0;gl_Position=vec4(p.x,-p.y,0.0,1.0);v_color=a_color;}`);
  let fs=shader(gl.FRAGMENT_SHADER,`#version 300 es
  precision mediump float;in vec3 v_color;out vec4 frag;
  void main(){frag=vec4(v_color,1.0);}`);
  gpuProgram=gl.createProgram();gl.attachShader(gpuProgram,vs);gl.attachShader(gpuProgram,fs);gl.linkProgram(gpuProgram);
  if(!gl.getProgramParameter(gpuProgram,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(gpuProgram));
  gl.useProgram(gpuProgram);gpuBuffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,gpuBuffer);
  let a=gl.getAttribLocation(gpuProgram,"a_pos"),b=gl.getAttribLocation(gpuProgram,"a_color");
  gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,2,gl.FLOAT,false,20,0);
  gl.enableVertexAttribArray(b);gl.vertexAttribPointer(b,3,gl.FLOAT,false,20,8);
  gpuResolution=gl.getUniformLocation(gpuProgram,"u_resolution");
  gpuName="WebGL2";return true
 }catch(e){gl=null;$("renderer").value="canvas";$("renderer").options[0].disabled=true;return false}
}
initGPU();
function vertex(q,c){gpuVertices[gpuCount++]=q[0];gpuVertices[gpuCount++]=q[1];gpuVertices[gpuCount++]=c[0];gpuVertices[gpuCount++]=c[1];gpuVertices[gpuCount++]=c[2]}
function flushGPU(){
 gl.viewport(0,0,gpuCanvas.width,gpuCanvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
 gl.useProgram(gpuProgram);gl.uniform2f(gpuResolution,width,height);
 gl.bindBuffer(gl.ARRAY_BUFFER,gpuBuffer);gl.bufferData(gl.ARRAY_BUFFER,gpuVertices.subarray(0,gpuCount),gl.DYNAMIC_DRAW);
 gl.drawArrays(gl.TRIANGLES,0,gpuCount/5)
}
let state=null,grid=null,faces=[],lastRuns=null,scene=4,rotation=0,zoom=1,panX=0,panY=0;
let busy=false,playing=false,mode="erase",width=0,height=0,transform=null,drag=null,renderMs=0;
let requestCount=0,showGrid=false;
const fmt=n=>Number(n).toLocaleString("en-US");
scenarios.forEach((s,i)=>{
 const b=document.createElement("button");b.className="scene";b.dataset.scenario=i;
 const num=document.createElement("em");num.textContent=s[0];const body=document.createElement("div");
 const label=document.createElement("b");label.textContent=s[1];const dimensions=document.createElement("small");dimensions.textContent=s[2];
 body.append(label,dimensions);b.append(num,body);b.onclick=()=>load(i);$("scenes").append(b);
});
function status(text){$("status").textContent=text}
function setPlaying(value){playing=value;$("play").textContent=value?"Ⅱ Pause":"▶ Play";$("play").classList.toggle("primary",!value)}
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
function updateStats(result){
 const s=result.state;
 $("occupied").textContent=fmt(s.occupied);$("capacity").textContent=fmt(s.width*s.depth*s.height);
 $("tick").textContent=fmt(s.tick);$("nativeMs").textContent=(s.step_ns/1e6).toFixed(3)+" ms";
 $("scanned").textContent=fmt(s.scanned);$("drawMs").textContent=renderMs.toFixed(1)+" ms";
 $("roundtrip").textContent=result.roundtrip_ms.toFixed(1)+" ms";$("removed").textContent=fmt(s.removed)+" erased · "+fmt(s.moves)+" moves / tick";
}
function apply(result,force=false){
 const s=result.state;const changed=force||!state||state.width!==s.width||state.depth!==s.depth||state.height!==s.height||!lastRuns||lastRuns.length!==s.runs.length||s.runs.some((v,i)=>v!==lastRuns[i]);
 state=s;
 if(changed){grid=decode(s);lastRuns=s.runs;render()}
 updateStats(result);
}
async function load(i){
 if(busy)return;setPlaying(false);busy=true;status("Building scenario in native engine…");
 try{
  const result=await call({op:"reset",scenario:i});scene=i;rotation=0;zoom=1;panX=panY=0;
  document.querySelectorAll(".scene").forEach(b=>b.classList.toggle("active",Number(b.dataset.scenario)===i));
  $("sceneName").textContent=scenarios[i][1];$("description").textContent=scenarios[i][3];
  $("viewBadge").textContent=i<2?"ORTHOGRAPHIC 2D":"ISOMETRIC 3D";$("rotate").disabled=i<2;
  $("inspector").textContent="No selection";apply(result,true);status("Native engine ready · click a voxel to edit");
 }catch(e){status(e.message)}finally{busy=false}
}
async function advance(){
 if(busy||!state)return;busy=true;
 try{apply(await call({op:"step",steps:Number($("batch").value),cached:$("solver").value==="cached"}));status("Native simulation active")}
 catch(e){setPlaying(false);status(e.message)}finally{busy=false}
}
async function loop(){
 if(!playing)return;
 await advance();
 if(playing)setTimeout(loop,36);
}
$("play").onclick=()=>{if(playing)setPlaying(false);else if(!busy){setPlaying(true);loop()}};
$("step").onclick=()=>{setPlaying(false);advance()};
$("reset").onclick=()=>load(scene);
$("renderer").onchange=()=>render();
$("solver").onchange=()=>status($("solver").value==="cached"?"Support cached; only active granular/liquid cells are traversed when structures are grounded.":"Reference full scan; same movement rules.");
$("tools").onclick=e=>{const b=e.target.closest("button[data-mode]");if(!b)return;mode=b.dataset.mode;document.querySelectorAll("[data-mode]").forEach(el=>el.classList.toggle("active",el===b));status("Tool: "+mode)};
function cell(x,y,z){return x<0||y<0||z<0||x>=state.width||y>=state.depth||z>=state.height?0:grid[(z*state.depth+y)*state.width+x]}
function orient(x,y){switch(rotation){case 1:return[y,state.width-1-x];case 2:return[state.width-1-x,state.depth-1-y];case 3:return[state.depth-1-y,x];default:return[x,y]}}
function axes(){switch(rotation){case 1:return [[0,1],[-1,0]];case 2:return[[-1,0],[0,-1]];case 3:return[[0,-1],[1,0]];default:return[[1,0],[0,1]]}}
function resize(){
 const rect=canvas.getBoundingClientRect();width=rect.width;height=rect.height;
 const dpr=Math.min(devicePixelRatio||1,2);
 canvas.width=Math.max(1,Math.round(width*dpr));canvas.height=Math.max(1,Math.round(height*dpr));
 gpuCanvas.width=canvas.width;gpuCanvas.height=canvas.height;
 ctx.setTransform(dpr,0,0,dpr,0,0);if(state)render();
}
new ResizeObserver(resize).observe(canvas);
function pointIn(p,px,py){let prev=0;for(let i=0;i<p.length;i++){let a=p[i],b=p[(i+1)%p.length];let cross=(b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]);if(Math.abs(cross)<.00001)continue;let sign=Math.sign(cross);if(prev&&prev!==sign)return false;prev=sign}return true}
function polygon(p,color,hit){
 const xs=p.map(q=>q[0]),ys=p.map(q=>q[1]);if(Math.max(...xs)<0||Math.min(...xs)>width||Math.max(...ys)<0||Math.min(...ys)>height)return;
 if(useGPU){
  const c=rgb.get(color);
  for(const i of [0,1,2,0,2,3])vertex(p[i],c);
 }else{
  ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(...p[0]);for(let i=1;i<p.length;i++)ctx.lineTo(...p[i]);ctx.closePath();ctx.fill();
  if(showGrid){ctx.strokeStyle="#17202c80";ctx.lineWidth=.55;ctx.stroke()}
 }
 faces.push({p,...hit});
}
function render2d(){
 const scale=Math.min((width-48)/state.width,(height-55)/state.height)*zoom;
 const ox=(width-state.width*scale)/2+panX,oy=(height-state.height*scale)/2+panY;
 transform={scale,ox,oy,flat:true};
 ctx.fillStyle="#17202a";ctx.fillRect(ox,oy,state.width*scale,state.height*scale);
 for(let z=0;z<state.height;z++)for(let x=0;x<state.width;x++){const m=cell(x,0,z);if(m){ctx.fillStyle=colors[m];ctx.fillRect(ox+x*scale,oy+(state.height-z-1)*scale,scale+.1,scale+.1);if(showGrid){ctx.strokeStyle="#17202c80";ctx.lineWidth=.45;ctx.strokeRect(ox+x*scale,oy+(state.height-z-1)*scale,scale,scale)}}}
 ctx.strokeStyle="#617180";ctx.lineWidth=1;ctx.strokeRect(ox,oy,state.width*scale,state.height*scale);
}
function renderIso(){
 const uw=rotation%2?state.depth:state.width,vd=rotation%2?state.width:state.depth;
 const scale=Math.min((width-50)/(uw+vd+2),(height-60)/((uw+vd)*.49+state.height*.94+2))*zoom;
 const ox=width/2+(vd-uw)*scale/2+panX;
 const oy=(height-((uw+vd)*.49+state.height*.94)*scale)/2+state.height*scale*.94+panY;
 transform={scale,ox,oy,flat:false};
 const P=(u,v,z)=>[ox+(u-v)*scale,oy+(u+v)*scale*.49-z*scale*.94];
 const [axisU,axisV]=axes();
 // Painter buckets sort exposed voxel faces by view-space depth, not creation order.
 const buckets=Array.from({length:uw+vd+state.height+1},()=>[]);
 for(let z=0;z<state.height;z++)for(let y=0;y<state.depth;y++)for(let x=0;x<state.width;x++){
  let m=cell(x,y,z);if(!m)continue;
  const top=!cell(x,y,z+1),sideU=!cell(x+axisU[0],y+axisU[1],z),sideV=!cell(x+axisV[0],y+axisV[1],z);
  if(!top&&!sideU&&!sideV)continue;
  let [u,v]=orient(x,y);buckets[u+v+z].push({x,y,z,u,v,m,top,sideU,sideV});
 }
 // Cast a subtle ground-plane outline; all colored faces are actual occupied voxels.
 if(!useGPU){ctx.strokeStyle="#516471";ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(...P(0,0,0));ctx.lineTo(...P(uw,0,0));ctx.lineTo(...P(uw,vd,0));ctx.lineTo(...P(0,vd,0));ctx.closePath();ctx.stroke()}
 for(const bucket of buckets)for(const c of bucket){
  const {u,v,z,x,y,m}=c;const hit={x,y,z};
  if(c.sideU)polygon([P(u+1,v,z),P(u+1,v+1,z),P(u+1,v+1,z+1),P(u+1,v,z+1)],palette[m][1],{...hit,normal:[...axisU,0]});
  if(c.sideV)polygon([P(u,v+1,z),P(u+1,v+1,z),P(u+1,v+1,z+1),P(u,v+1,z+1)],palette[m][2],{...hit,normal:[...axisV,0]});
  if(c.top)polygon([P(u,v,z+1),P(u+1,v,z+1),P(u+1,v+1,z+1),P(u,v+1,z+1)],palette[m][0],{...hit,normal:[0,0,1]});
 }
}
function render(){
 if(!state||!grid||width<1||height<1)return;
 let started=performance.now();ctx.clearRect(0,0,width,height);faces=[];
 useGPU=!!gl&&state.depth>1&&!showGrid&&$("renderer").value==="gpu";
 gpuCanvas.style.visibility=useGPU?"visible":"hidden";
 if(useGPU){const cap=state.occupied*3*6*5;if(gpuVertices.length<cap)gpuVertices=new Float32Array(cap);gpuCount=0}
 if(state.depth===1)render2d();else renderIso();
 if(useGPU)flushGPU();
 $("viewBadge").textContent=state.depth===1?"2D · CANVAS":(useGPU?"ISO · WEBGL2":"ISO · CANVAS");
 renderMs=performance.now()-started;$("drawMs").textContent=renderMs.toFixed(1)+" ms";
}
function pick(px,py){
 if(!transform)return null;
 if(transform.flat){let x=Math.floor((px-transform.ox)/transform.scale),z=state.height-1-Math.floor((py-transform.oy)/transform.scale);if(x>=0&&x<state.width&&z>=0&&z<state.height)return{x,y:0,z,normal:[0,0,1]};return null}
 for(let i=faces.length-1;i>=0;i--)if(pointIn(faces[i].p,px,py))return faces[i];
 return null
}
async function edit(px,py){
 if(busy||!state)return;
 const hit=pick(px,py);if(!hit){status("No voxel selected");return}
 const m=cell(hit.x,hit.y,hit.z);
 if(mode==="paint"&&m){hit.x+=hit.normal[0];hit.y+=hit.normal[1];hit.z+=hit.normal[2]}
 // Pause for precise edits; stepping resumes only on Play.
 setPlaying(false);busy=true;
 try{
  const args={op:mode,x:hit.x,y:hit.y,z:hit.z};
  if(mode==="erase")args.radius=Number($("radius").value);
  if(mode==="paint")args.material=Number($("material").value);
  const result=await call(args);
  if(mode==="inspect")$("inspector").textContent=`(${hit.x},${hit.y},${hit.z}) · ${names[result.state.material]} · ID ${result.state.id}`;
  else{apply(result,true);$("inspector").textContent=`(${hit.x},${hit.y},${hit.z}) · ${mode}`}
  status(mode==="inspect"?"Native cell identity inspected":mode==="erase"?"Native world edited. Press Step or Play to simulate collapse.":"Voxel inserted in native world.")
 }catch(e){status(e.message)}finally{busy=false}
}
canvas.addEventListener("pointerdown",e=>{if(e.shiftKey||e.button===1||e.button===2){drag={x:e.clientX,y:e.clientY,panX,panY};canvas.setPointerCapture(e.pointerId);e.preventDefault()}});
canvas.addEventListener("pointermove",e=>{if(drag){panX=drag.panX+e.clientX-drag.x;panY=drag.panY+e.clientY-drag.y;render()}});
canvas.addEventListener("pointerup",e=>{if(drag){drag=null;return}if(e.button===0){let r=canvas.getBoundingClientRect();edit(e.clientX-r.left,e.clientY-r.top)}});
canvas.addEventListener("contextmenu",e=>e.preventDefault());
canvas.addEventListener("wheel",e=>{e.preventDefault();zoom=Math.min(5,Math.max(.55,zoom*Math.exp(-e.deltaY*.001)));render()},{passive:false});
$("zoomIn").onclick=()=>{zoom=Math.min(5,zoom*1.23);render()};
$("zoomOut").onclick=()=>{zoom=Math.max(.55,zoom/1.23);render()};
$("fit").onclick=()=>{zoom=1;panX=panY=0;render()};
$("rotate").onclick=()=>{rotation=(rotation+1)%4;render()};
$("grid").onclick=()=>{showGrid=!showGrid;$("grid").setAttribute("aria-pressed",String(showGrid));$("grid").classList.toggle("active",showGrid);render()};
load(scene);
