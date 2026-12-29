// Orthographic projection and a deterministic depth reference shared by
// WebGL, CPU rasterization and pixel picking. Smaller clip z is nearer.
export const ISO_Y = .49;
export const ISO_Z = .94;
const VIEW_Z=2*ISO_Y/ISO_Z;
export function projectIso(u,v,z,view) {
    const {ox,oy,scale,depthExtent}=view;
    return [ox+(u-v)*scale,oy+(u+v)*scale*ISO_Y-z*scale*ISO_Z,
        1-2*(u+v+z*VIEW_Z+1)/depthExtent];
}
export function extentFor(w,d,h) { return w+d+h*VIEW_Z+2 }
export function triangleDepth(a,b,c,x,y) {
    const denominator=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);
    if(Math.abs(denominator)<1e-12)return Infinity;
    const u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/denominator;
    const v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/denominator;
    const w=1-u-v;
    return u>=-1e-7&&v>=-1e-7&&w>=-1e-7?u*a[2]+v*b[2]+w*c[2]:Infinity;
}
export function faceDepth(p,x,y) {
    return Math.min(triangleDepth(p[0],p[1],p[2],x,y),triangleDepth(p[0],p[2],p[3],x,y));
}
export function nearestFace(faces,x,y) {
    let nearest=null,depth=Infinity;
    for(const face of faces) {
        if(x<face.minX||x>face.maxX||y<face.minY||y>face.maxY)continue;
        const d=faceDepth(face.p,x,y);
        if(d<depth){depth=d;nearest=face}
    }
    return nearest;
}
// Reference winding-independent software z-buffer. Physical simulation is
// still native; this is only an independent presentation/picking oracle.
export function rasterFace(face,W,H,sx,sy,depth,rgba,owners=null,id=0){
    const p=face.p.map(v=>[v[0]*sx,v[1]*sy,v[2]]);
    const color=face.color;
    const minX=Math.max(0,Math.floor(face.minX*sx)),maxX=Math.min(W-1,Math.ceil(face.maxX*sx));
    const minY=Math.max(0,Math.floor(face.minY*sy)),maxY=Math.min(H-1,Math.ceil(face.maxY*sy));
    for(let y=minY;y<=maxY;y++)for(let x=minX;x<=maxX;x++){
        const d=faceDepth(p,x+.5,y+.5);
        const i=y*W+x;
        if(d>=depth[i])continue;
        depth[i]=d;
        rgba[i*4]=color[0];rgba[i*4+1]=color[1];rgba[i*4+2]=color[2];rgba[i*4+3]=255;
        if(owners)owners[i]=id;
    }
}
