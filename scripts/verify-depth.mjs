import assert from "node:assert/strict";
import {projectIso,extentFor,nearestFace,rasterFace} from "../studio/depth.mjs";
const view={ox:20,oy:20,scale:6,depthExtent:extentFor(12,12,12)};
const p=projectIso(2,2,2,view);
const q=projectIso(3,3,2+2*.49/.94,view);
assert.ok(Math.abs(p[0]-q[0])<1e-8&&Math.abs(p[1]-q[1])<1e-8);
assert.ok(q[2]<p[2],"towards camera is closer");
const quad=(z,color,id)=>({p:[[1,1,z],[8,1,z],[8,8,z],[1,8,z]],minX:1,maxX:8,minY:1,maxY:8,color,id});
const back=quad(.5,[255,0,0],1),front=quad(-.5,[0,255,0],2);
assert.equal(nearestFace([front,back],4,4).id,2);
assert.equal(nearestFace([back,front],4,4).id,2);
function render(faces){const d=new Float32Array(100),r=new Uint8ClampedArray(400);d.fill(Infinity);for(const f of faces)rasterFace(f,10,10,1,1,d,r);return r}
assert.deepEqual(render([front,back]),render([back,front]));
assert.deepEqual([...render([front,back]).slice((4*10+4)*4,(4*10+4)*4+4)],[0,255,0,255]);
const tilted={...back,p:[[1,1,-.8],[8,1,.8],[8,8,.8],[1,8,-.8]]};
assert.equal(nearestFace([tilted,front],2,4).id,1);
assert.equal(nearestFace([tilted,front],7,4).id,2);
assert.deepEqual(render([tilted,front]),render([front,tilted]));
console.log("PASS: projection ray depth, reversed face order, crossing planes and depth-aware picking.");
