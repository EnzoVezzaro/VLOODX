const $=id=>document.getElementById(id);
const canvas=$("view"),ctx=canvas.getContext("2d"),token=document.querySelector('meta[name="vloodx-token"]').content;
let state=null,mode="hydro",tail=Promise.resolve(),playing=false,runId=0,pickPoints=[];
const info={
 hydro:["CONSERVATIVE FINITE VOLUME","Coastal basin","Water depth • wet/dry shore • bathymetry • conserved volume","Depth-averaged free-surface hydrodynamics solves water depth and both momentum components with gravity, adaptive CFL time steps and reflecting walls. Click a wet tile to redistribute water into an actual propagating disturbance."],
 particles:["POSITION-BASED FLUIDS","3D particle tank","Native particle positions • fixed 120 Hz • compression-only constraint","Original bounded PBF reference with gravity, pressure correction, velocity smoothing and static boundary contacts. Mass and nominal particle volume are conserved; density is approximate."],
 weather:["CONSERVATIVE WARM-RAIN","Atmospheric vertical slice","Vapor blue • cloud white • rain cyan • surface water navy","Temperature and moisture transport, condensation, warm rain falling to the ground and evaporation are native material exchanges. Wind is prescribed, not full weather prediction."],
 earth:["NATIVE GRANULAR CONTACT","Granular earth","Sand and soil • independent grains • contact friction","A bounded dry granular reference with gravity, contact, dissipation and friction. Display cubes represent native grain positions; grain collision uses the documented physical approximation."],
 cfd:["INCOMPRESSIBLE NAVIER–STOKES","Taylor–Green vortex","Vorticity red/blue • velocity arrows • pressure projected in Blood","Scientific reference: 2D periodic staggered MAC grid, conservative momentum flux, viscosity, projected SSPRK3 and mean-zero pressure solve. Compare against the analytical vortex when unmodified; click to add a divergence-free vortex and switch off analytic comparison."],
 thermal:["NATIVE THERMAL ELEMENTS","Ice, liquid, vapor and game heat","Ice • water • vapor • soil • fictional heater","Native heat transport and phase bookkeeping. Water mass and energy exchange are tracked; the game heater is an explicit stylized energy source, not a model of real-world combustion."]
};
function stat(rows){$("stats").replaceChildren(...rows.map(([k,v])=>{const d=document.createElement("div"),s=document.createElement("small"),b=document.createElement("b");s.textContent=k;b.textContent=v;d.append(s,b);return d}))}
const fmt=(v,d=3)=>Number(v).toLocaleString(undefined,{maximumFractionDigits:d});
function status(text){$("status").textContent=text}
function stop(){playing=false;runId++;$("play").textContent="Play"}
async function call(args){const r=await fetch("/api/lab",{method:"POST",headers:{"Content-Type":"application/json","X-Vloodx-Token":token},body:JSON.stringify(args)}),j=await r.json();if(!r.ok)throw Error(j.error||"Native request failed");return j}
// Process one native command at a time. Change the active renderer only
// when the matching reset succeeds, including during playback.
function request(args){
 tail=tail.then(async()=>{
  try{
   const result=await call(args);
   if(args.op==="reset"){
    mode=args.mode;
    const [model,scene,legend,description]=info[mode];
    for(const [id,text] of Object.entries({model,scene,legend,description}))$(id).textContent=text;
    $("windBox").hidden=mode!=="weather";
    document.querySelectorAll("[data-mode]").forEach(b=>b.classList.toggle("active",b.dataset.mode===mode));
   }
   state=result.state;
   if(mode==="weather"){
    const wind=state.summary.wind_mm_s/1000;
    $("wind").value=String(wind);$("windValue").textContent=wind;
   }
   render(state);status("Native Blood state · "+fmt(result.roundtrip_ms,2)+" ms round trip");
  }catch(e){status(e.message);stop()}
 });
 return tail;
}
function load(next){stop();return request({op:"reset",mode:next})}
function poly(points,fill,stroke){ctx.beginPath();for(let i=0;i<points.length;i++)i?ctx.lineTo(...points[i]):ctx.moveTo(...points[i]);ctx.closePath();ctx.fillStyle=fill;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=.7;ctx.stroke()}}
function shade(rgb,f){return "rgb("+rgb.map(c=>Math.max(0,Math.min(255,Math.round(c*f)))).join(",")+")"}
function background(){const g=ctx.createLinearGradient(0,0,1100,620);g.addColorStop(0,"#142c3f");g.addColorStop(1,"#091724");ctx.fillStyle=g;ctx.fillRect(0,0,1100,620)}
function hydro(s){
 const w=s.width,h=s.height,scale=Math.min(950/(w+h),455/((w+h)*.42+9)),ox=550+(h-w)*scale/2,oy=88;
 const P=(x,y,z)=>[ox+(x-y)*scale,oy+(x+y)*scale*.42-z*scale*3.4];
 const H=(x,y)=>s.bed_m[Math.max(0,Math.min(h-1,y))*w+Math.max(0,Math.min(w-1,x))]+s.depth_m[Math.max(0,Math.min(h-1,y))*w+Math.max(0,Math.min(w-1,x))];
 const corner=(x,y)=>{let z=0,n=0;for(let j=-1;j<=0;j++)for(let i=-1;i<=0;i++)if(x+i>=0&&x+i<w&&y+j>=0&&y+j<h){z+=H(x+i,y+j);n++}return z/Math.max(1,n)};
 pickPoints=[];
 let min=Infinity,max=0,speed=0;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const i=y*w+x,d=s.depth_m[i],bed=s.bed_m[i],v=Math.hypot(s.vx_ms[i],s.vy_ms[i]);min=Math.min(min,d);max=Math.max(max,d);speed=Math.max(speed,v);
   const a=P(x,y,corner(x,y)),b=P(x+1,y,corner(x+1,y)),c=P(x+1,y+1,corner(x+1,y+1)),e=P(x,y+1,corner(x,y+1));
   const slope=(H(x+1,y)-H(x-1,y))*.45+(H(x,y+1)-H(x,y-1))*.22;
   const wet=d>0.001;
   const base=wet?[30+Math.min(75,Math.round(v*24)),105+Math.min(48,Math.round(d*40)),156+Math.min(65,Math.round(v*30))]:[153,142,104];
   const lit=Math.max(.72,Math.min(1.5,1+slope*3.5));
   if(x===w-1)poly([b,c,P(x+1,y+1,-.35),P(x+1,y,-.35)],shade(base,.60));
   if(y===h-1)poly([e,c,P(x+1,y+1,-.35),P(x,y+1,-.35)],shade(base,.72));
   poly([a,b,c,e],shade(base,lit));
   if(wet)pickPoints.push({x,y,sx:(a[0]+c[0])/2,sy:(a[1]+c[1])/2});
 }
 stat([["Simulated time",fmt(s.time_s,3)+" s"],["Water volume",fmt(s.volume_m3,6)+" m³"],["Max depth",fmt(max,3)+" m"],["Max speed",fmt(speed,3)+" m/s"],["Native grid",w+"×"+h]]);
}
function cube(project,x,y,z,r,base){
 const A=project(x-r,y-r,z+r),B=project(x+r,y-r,z+r),C=project(x+r,y+r,z+r),D=project(x-r,y+r,z+r);
 const E=project(x+r,y-r,z-r),F=project(x+r,y+r,z-r),G=project(x-r,y+r,z-r);
 poly([B,C,F,E],shade(base,.62));poly([D,C,F,G],shade(base,.79));poly([A,B,C,D],shade(base,1.22));
}
function particle(s,earth=false){
 const b=s.bounds,scale=Math.min(610/(b.x+b.y),430/(Math.max(b.z,1)*.95+(b.x+b.y)*.35)),ox=550,oy=370;
 const P=(x,y,z)=>[ox+(x-y)*scale,oy+(x+y)*scale*.35-z*scale*.95];
 poly([P(0,0,0),P(b.x,0,0),P(b.x,b.y,0),P(0,b.y,0)],"#27394b","#54758b");
 for(let k=0;k<=10;k++){const x=b.x*k/10,y=b.y*k/10;ctx.strokeStyle="#416078";ctx.beginPath();ctx.moveTo(...P(x,0,0));ctx.lineTo(...P(x,b.y,0));ctx.moveTo(...P(0,y,0));ctx.lineTo(...P(b.x,y,0));ctx.stroke()}
 const order=s.positions.map((p,i)=>({p,i})).sort((a,b)=>a.p.x+a.p.y-b.p.x-b.p.y||a.p.z-b.p.z);
 for(const {p,i} of order){
   const q=s.velocities?.[i],speed=q?Math.hypot(q.x,q.y,q.z):0;
   const base=earth?(s.materials[i]===2?[128,92,62]:[190,160,96]):[30,140+Math.min(60,speed*14),216+Math.min(30,speed*9)];
   cube(P,p.x,p.y,p.z,earth?s.radius_m*.9:s.spacing_m*.43,base)
 }
 const t=s.stats;
 if(earth)stat([["Grains",fmt(t.grains??s.positions.length,0)],["Mass",fmt(t.mass_kg)+" kg"],["Time",fmt((t.ticks??0)/(t.physics_hz??240),3)+" s"],["Contacts",fmt(t.grain_contacts+t.boundary_contacts,0)]]);
 else stat([["Particles",fmt(t.particles,0)],["Mass",fmt(t.mass_kg)+" kg"],["Time",fmt(t.ticks/t.physics_hz,3)+" s"],["Mean density",fmt(t.mean_estimated_density_kg_m3,1)+" kg/m³"],["Mean compression",fmt(t.mean_compression_error*100,3)+" %"]]);
}
function atmosphere(s){
 const t=s.summary,w=t.width,h=t.height,dx=980/w,dy=490/h,ox=60,oy=35;
 for(let z=0;z<h;z++)for(let x=0;x<w;x++){
   const a=s.air[z*w+x],cloud=Math.min(1,a.cloud/2500),vapor=Math.min(1,a.vapor/26000),rain=Math.min(1,a.rain/1000);
   const r=18+cloud*175+vapor*15,g=45+cloud*166+vapor*95,b=78+cloud*149+vapor*100;
   ctx.fillStyle=shade([r,g,b],1);ctx.fillRect(ox+x*dx,oy+(h-1-z)*dy,dx+.4,dy+.4);
   if(rain>.015){ctx.fillStyle="rgba(122,218,255,"+Math.min(.95,rain*2)+")";ctx.fillRect(ox+x*dx+dx*.45,oy+(h-1-z)*dy+dy*.2,Math.max(1,dx*.12),dy*.8)}
 }
 for(let x=0;x<w;x++){ctx.fillStyle=s.ground[x]>5000?"#175c82":"#957c53";ctx.fillRect(ox+x*dx,oy+h*dy,dx+1,32)}
 stat([["Time",fmt(t.ticks*t.dt_ms/60000,2)+" min"],["Water quanta",fmt(t.total_water,0)],["Cloud",fmt(t.cloud,0)],["Precipitation",fmt(t.precipitation,0)],["Wind",fmt(t.wind_mm_s/1000,1)+" m/s"]])
}
function thermal(s){
 const t=s.summary||s.stats,w=t.width,h=t.height,dx=980/w,dy=490/h,ox=60,oy=35;
 const cells=s.cells||s.grid;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const c=cells[y*w+x];
  const ice=c.ice_g||c.ice||0,liquid=c.liquid_g||c.liquid||0,vapor=c.vapor_g||c.vapor||0;
  const base=c.heater_active?[237,145,59]:ice>liquid&&ice>vapor?[169,222,246]:vapor>liquid?[180,188,198]:liquid>0?[29,142,205]:[122,90,66];
  const warm=Math.max(0,Math.min(1,(c.temperature_mc||0)/100000));
  ctx.fillStyle=shade(base,1+warm*.25);ctx.fillRect(ox+x*dx,oy+(h-1-y)*dy,dx+.4,dy+.4)
 }
 stat([["Ticks",fmt(t.ticks,0)],["Water mass",fmt(t.total_water_mg/1000,1)+" g"],["Energy",fmt(t.stored_energy_mj,0)+" mJ"],["Phase residual",fmt(t.energy_residual_mj,0)+" mJ"],["Ice/liquid/vapor",fmt(t.ice_mg/1000,1)+"/"+fmt(t.liquid_mg/1000,1)+"/"+fmt(t.vapor_mg/1000,1)+" g"]])
}
function cfd(s){
 const w=s.width,h=s.height,d=500/w,ox=300,oy=36,m=Math.max(.0001,...s.vorticity_s1.map(Math.abs));
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const i=y*w+x,q=s.vorticity_s1[i]/m,k=Math.min(1,Math.abs(q));
  const base=q>=0?[36+165*k,58+37*k,84-22*k]:[36-12*k,58+82*k,84+135*k];
  ctx.fillStyle=shade(base,1);ctx.fillRect(ox+x*d,oy+(h-1-y)*d,d+.5,d+.5)
  if(x%4===2&&y%4===2){
   const vx=s.vx_ms[i],vy=s.vy_ms[i],mag=Math.hypot(vx,vy),a=Math.min(15,mag*13),px=ox+(x+.5)*d,py=oy+(h-y-.5)*d;
   if(mag>.00001){ctx.strokeStyle="#d4edf4ac";ctx.beginPath();ctx.moveTo(px,py);ctx.lineTo(px+vx/mag*a,py-vy/mag*a);ctx.stroke()}
  }
 }
 ctx.fillStyle="#7ccae4";ctx.font="14px system-ui";ctx.fillText("Periodic domain · native vorticity",ox,oy+515);
 stat([["Time",fmt(s.time_s,3)+" s"],["Divergence L2",Number(s.divergence_l2_s1).toExponential(3)+" s⁻¹"],["Velocity L2 error",s.analytical_valid?Number(s.velocity_error_l2_ms).toExponential(3)+" m/s":"not analytic"],["Kinetic energy",fmt(s.kinetic_energy_j,3)+" J"],["Mass",fmt(s.mass_kg,1)+" kg"]])
}
function render(s){background();pickPoints=[];if(mode==="cfd"){cfd(s);return}if(mode==="hydro")hydro(s);else if(mode==="particles")particle(s);else if(mode==="earth")particle(s,true);else if(mode==="weather")atmosphere(s);else thermal(s)}
async function loop(id){if(!playing||id!==runId)return;const n=mode==="weather"?12:mode==="hydro"?2:mode==="thermal"?8:mode==="earth"?8:4;await request({op:"step",steps:n});if(playing&&id===runId)setTimeout(()=>loop(id),mode==="weather"?80:32)}
document.querySelectorAll("[data-mode]").forEach(b=>b.onclick=()=>load(b.dataset.mode));
$("reset").onclick=()=>load(mode);$("step").onclick=()=>{stop();request({op:"step",steps:mode==="weather"?12:mode==="particles"||mode==="earth"?12:4})};
$("play").onclick=()=>{if(playing){stop();return}playing=true;runId++;$("play").textContent="Pause";loop(runId)};
$("wind").onchange=()=>{const v=Number($("wind").value);$("windValue").textContent=v;request({op:"wind",wind:Math.round(v*1000)})};
canvas.onclick=e=>{if((mode!=="hydro"&&mode!=="cfd")||!state)return;let rect=canvas.getBoundingClientRect(),x=(e.clientX-rect.left)*1100/rect.width,y=(e.clientY-rect.top)*620/rect.height;if(mode==="cfd"){let xx=Math.floor((x-300)/500*state.width),yy=Math.floor((536-y)/500*state.height);if(xx>=0&&xx<state.width&&yy>=0&&yy<state.height)request({op:"disturb",x:xx,y:yy});return}let best=null,d=100;for(const p of pickPoints){let v=(p.sx-x)**2+(p.sy-y)**2;if(v<d){d=v;best=p}}if(best)request({op:"disturb",x:best.x,y:best.y});else status("Click a wet tile to disturb the water")};
load("hydro");
