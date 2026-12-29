// Test-only independent triangle oracle. Production native mode never calls it.
import {projectIso,extentFor,rasterFace} from "../studio/depth.mjs";
import {unpackFrame} from "../studio/native-frame.mjs";
import assert from "node:assert/strict";
export function compare(s,f){
 const {owners,rgba}=unpackFrame(f);
 const {width:W,height:H,turn:t}=f;
 const w=t%2?s.depth:s.width,d=t%2?s.width:s.depth;
 const scale=Math.min((W-50)/(w+d+2),(H-60)/((w+d)*.49+s.height*.94+2));
 const view={scale,ox:W/2+(d-w)*scale/2,oy:H/2+(s.height*.94-(w+d)*.49)*scale/2,depthExtent:extentFor(w,d,s.height)};
 assert(Math.abs(scale-f.scale)<1e-8);
 const depth=new Float64Array(W*H).fill(Infinity),expected=new Uint32Array(W*H);
 const colors=new Uint8Array(W*H*4);
 const palette=[0,0x958879,0xe8be81,0x168fa5,0xd9895b,0xe7c69a,0x46829a,0x646c70,0x7b9d51,0xc85632,0xf6e0bb,0x358452,0xa77850];
 let index=0,faces=0;
 for(let r=0;r<s.surface_runs.length;r+=2){
  const value=s.surface_runs[r+1],end=index+s.surface_runs[r];
  if(!value){index=end;continue}
  for(;index<end;index++){
   const x=index%s.width,y=Math.floor(index/s.width)%s.depth,z=Math.floor(index/(s.width*s.depth));
   const [u,v]=[[x,y],[y,s.width-1-x],[s.width-1-x,s.depth-1-y],[s.depth-1-y,x]][t];
   const P=(a,b,c)=>projectIso(u+a,v+b,z+c,view);
   const corners=[
    [P(0,0,1),P(1,0,1),P(1,1,1),P(0,1,1)],
    [P(1,0,1),P(1,1,1),P(1,1,0),P(1,0,0)],
    [P(0,1,1),P(1,1,1),P(1,1,0),P(0,1,0)]];
   for(const side of [0,1,2]){
    if(!(value&[1,[2,8,4,16][t],[8,4,16,2][t]][side]))continue;
    const p=corners[side],xs=p.map(a=>a[0]),ys=p.map(a=>a[1]);
    const rgb=palette[value>>>5],light=Math.floor((262+(17*x+31*y+47*z)%29)*[100,64,83][side]/100);
    const color=[16,8,0].map(k=>Math.min(255,((rgb>>k&255)*light)>>8));
    rasterFace({p,minX:Math.min(...xs),maxX:Math.max(...xs),minY:Math.min(...ys),maxY:Math.max(...ys),color},W,H,1,1,depth,colors,expected,(index+1)*4+side);
    faces++;
   }
  }
 }
 let mismatches=0,colorsOff=0;
 for(let i=0;i<owners.length;i++){
  if(owners[i]!==expected[i])mismatches++;
  if(expected[i]&&[0,1,2].some(k=>rgba[i*4+k]!==colors[i*4+k]))colorsOff++;
 }
 assert.equal(faces,f.faces);
 console.log("turn",t,"visible",f.visible_pixels,"owner differences",mismatches,"color differences",colorsOff);
 assert(mismatches<=f.visible_pixels*.001&&colorsOff<=f.visible_pixels*.001);
}
