use std::collections::HashMap;
use std::time::Instant;
const EDGE:usize=16;
const CELLS:usize=4096;
#[derive(Clone,Copy,Default,PartialEq,Eq)]
struct Cell{id:u64,material:u8,moved_tick:u64}
struct Chunk{cells:Box<[Cell;CELLS]>,occupied:usize,active:bool}
struct World{
 dims:[usize;3],chunks:Vec<Option<Chunk>>,max_chunks:usize,allocated:usize,occupied:usize,
 active_chunks:usize,next_id:u64,tick:u64,active_cells:Vec<u64>,active_slots:HashMap<u64,usize>,
 last_moves:usize,scanned:usize,
}
impl World{
 fn new(x:usize,y:usize,z:usize,max_chunks:usize)->Self{
  let g=[(x+15)/16,(y+15)/16,(z+15)/16];let n=g[0]*g[1]*g[2];
  Self{dims:[x,y,z],chunks:std::iter::repeat_with(||None).take(n).collect(),max_chunks,allocated:0,occupied:0,
   active_chunks:0,next_id:1,tick:0,active_cells:Vec::new(),active_slots:HashMap::new(),last_moves:0,scanned:0}
 }
 fn key(&self,x:usize,y:usize,z:usize)->usize{let gx=(self.dims[0]+15)/16;let gy=(self.dims[1]+15)/16;((z/16)*gy+(y/16))*gx+(x/16)}
 fn local(x:usize,y:usize,z:usize)->usize{((z%16)*16+(y%16))*16+(x%16)}
 fn linear(&self,x:usize,y:usize,z:usize)->u64{((z*self.dims[1]+y)*self.dims[0]+x)as u64}
 fn coords(&self,k:u64)->[usize;3]{let plane=(self.dims[0]*self.dims[1])as u64;let z=(k/plane)as usize;let rem=(k%plane)as usize;[rem%self.dims[0],rem/self.dims[0],z]}
 fn get(&self,x:usize,y:usize,z:usize)->Cell{
  if x>=self.dims[0]||y>=self.dims[1]||z>=self.dims[2]{return Cell::default()}
  self.chunks[self.key(x,y,z)].as_ref().map_or(Cell::default(),|c|c.cells[Self::local(x,y,z)])
 }
 fn write(&mut self,x:usize,y:usize,z:usize,cell:Cell)->bool{
  if x>=self.dims[0]||y>=self.dims[1]||z>=self.dims[2]{return false}
  let k=self.key(x,y,z);
  if self.chunks[k].is_none(){
   if cell.material==0{return true}if self.allocated>=self.max_chunks{return false}
   self.chunks[k]=Some(Chunk{cells:Box::new([Cell::default();CELLS]),occupied:0,active:true});
   self.allocated+=1;self.active_chunks+=1;
  }
  let c=self.chunks[k].as_mut().unwrap();let i=Self::local(x,y,z);let old=c.cells[i];
  if old.id==cell.id&&old.material==cell.material{return true}
  if old.material==0&&cell.material!=0{c.occupied+=1;self.occupied+=1}
  if old.material!=0&&cell.material==0{c.occupied-=1;self.occupied-=1}
  c.cells[i]=cell;
  let reclaim=c.occupied==0;let active=c.active;
  if reclaim{if active{self.active_chunks-=1}self.chunks[k]=None;self.allocated-=1}
  true
 }
 fn activate(&mut self,x:usize,y:usize,z:usize){
  if self.get(x,y,z).material!=2{return}
  let k=self.linear(x,y,z);if self.active_slots.contains_key(&k){return}
  self.active_cells.push(k);self.active_slots.insert(k,self.active_cells.len()-1);
 }
 fn deactivate(&mut self,k:u64){
  if let Some(i)=self.active_slots.remove(&k){
   let last=self.active_cells.pop().unwrap();
   if i<self.active_cells.len(){self.active_cells[i]=last;self.active_slots.insert(last,i);}
  }
 }
 fn wake_neighbors(&mut self,x:usize,y:usize,z:usize){
  for dz in -1i32..=1{for dy in -1i32..=1{for dx in -1i32..=1{
   let nx=x as i32+dx;let ny=y as i32+dy;let nz=z as i32+dz;
   if nx>=0&&ny>=0&&nz>=0{self.activate(nx as usize,ny as usize,nz as usize);}
  }}}
 }
 fn put(&mut self,x:usize,y:usize,z:usize,m:u8)->bool{
  if m==0||m>12||self.get(x,y,z).material!=0{return false}
  let id=self.next_id;if !self.write(x,y,z,Cell{id,material:m,moved_tick:0}){return false}
  self.next_id+=1;if m==2{self.activate(x,y,z)}self.wake_neighbors(x,y,z);true
 }
 fn erase(&mut self,x:usize,y:usize,z:usize)->bool{
  if self.get(x,y,z).material==0{return false}
  let k=self.linear(x,y,z);if !self.write(x,y,z,Cell::default()){return false}
  self.deactivate(k);self.wake_neighbors(x,y,z);true
 }
 fn move_cell(&mut self,s:[usize;3],d:[usize;3])->bool{
  let source=self.get(s[0],s[1],s[2]);if source.material==0||self.get(d[0],d[1],d[2]).material!=0{return false}
  let moved=Cell{id:source.id,material:source.material,moved_tick:self.tick};
  if !self.write(d[0],d[1],d[2],moved)||!self.write(s[0],s[1],s[2],Cell::default()){return false}
  let sk=self.linear(s[0],s[1],s[2]);let dk=self.linear(d[0],d[1],d[2]);
  if source.material==2{
   if let Some(i)=self.active_slots.remove(&sk){self.active_cells[i]=dk;self.active_slots.insert(dk,i);}else{self.activate(d[0],d[1],d[2]);}
  }
  self.wake_neighbors(s[0],s[1],s[2]);self.wake_neighbors(d[0],d[1],d[2]);true
 }
 fn step(&mut self)->bool{
  if self.tick==u64::MAX{return false}self.tick+=1;self.last_moves=0;self.scanned=0;
  let mut keys=self.active_cells.clone();keys.sort_unstable();
  let sign=if self.tick%2==0{-1i32}else{1i32};
  for k in keys{
   let p=self.coords(k);let c=self.get(p[0],p[1],p[2]);
   if c.material!=2{self.deactivate(k);continue}
   if c.moved_tick==self.tick{continue}
   self.scanned+=1;
   let x=p[0]as i32;let y=p[1]as i32;let z=p[2]as i32;
   let candidates=[[x,y,z-1],[x+sign,y,z-1],[x-sign,y,z-1],[x,y+sign,z-1],[x,y-sign,z-1]];
   let mut moved=false;
   for d in candidates{
    if d[0]<0||d[1]<0||d[2]<0||d[0]>=self.dims[0]as i32||d[1]>=self.dims[1]as i32||d[2]>=self.dims[2]as i32{continue}
    if self.get(d[0]as usize,d[1]as usize,d[2]as usize).material==0&&self.move_cell(p,[d[0]as usize,d[1]as usize,d[2]as usize]){
     self.last_moves+=1;moved=true;break;
    }
   }
   if !moved{self.deactivate(k)}
  }
  true
 }
 fn checksum(&self)->u64{
  let mut h=2166136261u64;
  for z in 0..self.dims[2]{for y in 0..self.dims[1]{for x in 0..self.dims[0]{
   let c=self.get(x,y,z);h=(h*65599+c.id*257+c.material as u64)%2147483647;
  }}}
  h
 }
}
struct Sample{median:u64,p95:u64,p99:u64,total:u64,moves:u64,scanned:u64,occupied:usize,active:usize,chunks:usize,checksum:u64}
fn measure()->Sample{
 let mut w=World::new(32,32,128,32);
 for y in 0..32{for x in 0..32{let _=w.put(x,y,0,1);}}
 for z in 112..120{for y in 8..24{for x in 8..24{let _=w.put(x,y,z,2);}}}
 let _=w.step();let mut times=Vec::new();let mut moves=w.last_moves as u64;let mut scanned=w.scanned as u64;let mut total=0u64;
 for _ in 0..100{let t=Instant::now();let _=w.step();let ns=t.elapsed().as_nanos()as u64;times.push(ns);total+=ns;moves+=w.last_moves as u64;scanned+=w.scanned as u64;}
 times.sort_unstable();
 Sample{median:times[50],p95:times[94],p99:times[98],total,moves,scanned,occupied:w.occupied,active:w.active_cells.len(),chunks:w.allocated,checksum:w.checksum()}
}
fn main(){
 let mut out=Vec::new();
 for _ in 0..5{let s=measure();out.push(format!("{{\"median_step_ns\":{},\"p95_step_ns\":{},\"p99_step_ns\":{},\"total_step_ns\":{},\"moves\":{},\"scanned\":{},\"occupied\":{},\"active_cells\":{},\"chunks\":{},\"checksum\":{}}}",
 s.median,s.p95,s.p99,s.total,s.moves,s.scanned,s.occupied,s.active,s.chunks,s.checksum));}
 println!("[{}]",out.join(","));
}
