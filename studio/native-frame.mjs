// Lossless transport only. RGB, owner and face are final Blood raster outputs.
function digit(s,i){
 const n=s.charCodeAt(i)-48;
 if(n<0||n>63)throw Error("Invalid frame digit");
 return n;
}
function word(s,i){return digit(s,i)|(digit(s,i+1)<<6)|(digit(s,i+2)<<12)|(digit(s,i+3)<<18)}
export function unpackFrame(frame){
 const {width,height,pixels}=frame;
 if(!Number.isInteger(width)||!Number.isInteger(height)||width<96||height<96||
    width*height>1200000||typeof pixels!=="string"||pixels.length%9)throw Error("Invalid native frame");
 const rgba=new Uint8ClampedArray(width*height*4),owners=new Uint32Array(width*height);
 let at=0,visible=0;
 for(let i=0;i<pixels.length;i+=9){
  const end=at+1+digit(pixels,i),rgb=word(pixels,i+1),owner=word(pixels,i+5);
  if(end>owners.length)throw Error("Oversized native frame");
  if(owner)visible+=end-at;
  while(at<end){
   owners[at]=owner;
   rgba[at*4]=rgb>>>16;rgba[at*4+1]=(rgb>>>8)&255;rgba[at*4+2]=rgb&255;rgba[at*4+3]=255;
   at++;
  }
 }
 if(at!==owners.length||visible!==frame.visible_pixels)throw Error("Incomplete native frame");
 return {rgba,owners};
}
export function faceAt(owner,s,turn){
 if(!owner)return null;
 const i=(owner>>>2)-1;
 const side=owner&3;
 const normal=side===0?[0,0,1]:[[1,0,0],[0,1,0],[-1,0,0],[0,-1,0]][(turn+side-1)%4];
 return {x:i%s.width,y:Math.floor(i/s.width)%s.depth,z:Math.floor(i/(s.width*s.depth)),normal};
}
