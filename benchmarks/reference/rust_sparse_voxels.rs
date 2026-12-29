use std::time::Instant;
const EDGE: usize = 16;
const CELLS: usize = EDGE * EDGE * EDGE;
#[derive(Clone, Copy, Default, PartialEq, Eq)]
struct Cell { id: u64, material: u8, moved_tick: u64 }
struct Chunk { cells: Box<[Cell; CELLS]>, occupied: usize, dirty: u64, active: bool }
struct World {
    dims: [usize; 3], chunks: Vec<Option<Chunk>>, max_chunks: usize, allocated: usize,
    next_id: u64, occupied: usize, dirty: u64, active: usize,
}
impl World {
    fn new(x:usize,y:usize,z:usize,max_chunks:usize)->Self {
        let g=[(x+15)/16,(y+15)/16,(z+15)/16]; let n=g[0]*g[1]*g[2];
        Self{dims:[x,y,z],chunks:std::iter::repeat_with(||None).take(n).collect(),
            max_chunks,allocated:0,next_id:1,occupied:0,dirty:0,active:0}
    }
    fn key(&self,x:usize,y:usize,z:usize)->usize {
        let gx=(self.dims[0]+15)/16; let gy=(self.dims[1]+15)/16;
        ((z/16)*gy+(y/16))*gx+(x/16)
    }
    fn local(x:usize,y:usize,z:usize)->usize { ((z%16)*16+(y%16))*16+(x%16) }
    fn get(&self,x:usize,y:usize,z:usize)->Cell {
        if x>=self.dims[0]||y>=self.dims[1]||z>=self.dims[2]{return Cell::default()}
        self.chunks[self.key(x,y,z)].as_ref().map_or(Cell::default(),|c|c.cells[Self::local(x,y,z)])
    }
    fn put(&mut self,x:usize,y:usize,z:usize,m:u8)->bool {
        if x>=self.dims[0]||y>=self.dims[1]||z>=self.dims[2]||m==0||m>12||self.get(x,y,z).material!=0{return false}
        let id=self.next_id; if !self.write(x,y,z,Cell{id,material:m,moved_tick:0}){return false}
        self.next_id+=1; true
    }
    fn write(&mut self,x:usize,y:usize,z:usize,cell:Cell)->bool {
        if x>=self.dims[0]||y>=self.dims[1]||z>=self.dims[2]{return false}
        let k=self.key(x,y,z);
        if self.chunks[k].is_none(){
            if cell.material==0{return true} if self.allocated>=self.max_chunks{return false}
            self.chunks[k]=Some(Chunk{cells:Box::new([Cell::default();CELLS]),occupied:0,dirty:0,active:true});
            self.allocated+=1;self.active+=1;
        }
        let c=self.chunks[k].as_mut().unwrap();let i=Self::local(x,y,z);let old=c.cells[i];
        if old==cell{return true}
        if old.material==0&&cell.material!=0{c.occupied+=1;self.occupied+=1}
        if old.material!=0&&cell.material==0{c.occupied-=1;self.occupied-=1}
        self.dirty+=1;c.dirty=self.dirty;c.cells[i]=cell;
        let reclaim=c.occupied==0;let active=c.active;
        if reclaim{if active{self.active-=1}self.chunks[k]=None;self.allocated-=1}
        true
    }
    fn erase(&mut self,x:usize,y:usize,z:usize)->bool {
        if self.get(x,y,z).material==0{return false}self.write(x,y,z,Cell::default())
    }
    fn checksum(&self)->u64{
        let mut h=2166136261u64;
        for z in 0..self.dims[2]{for y in 0..self.dims[1]{for x in 0..self.dims[0]{
            let c=self.get(x,y,z);h=(h*65599+c.id*257+c.material as u64)%2147483647;
        }}}h
    }
}
fn lcg(s:&mut u64)->u64{*s=(*s*25173+13849)%65536;*s}
fn main(){
 let mut out=Vec::new();
 for _ in 0..5{
  let mut w=World::new(128,128,64,512);let t=Instant::now();
  for z in 0..64{for y in 0..128{for x in 0..128{
   let v=((x as u64*1103515245+y as u64*12345+z as u64*2654435761)/128)%100;
   if v<18{let _=w.put(x,y,z,((v%12)+1)as u8);}
  }}}
  let build=t.elapsed().as_nanos();let t=Instant::now();let mut q=0u64;let mut seed=0x1234u64;
  for _ in 0..500_000{let a=lcg(&mut seed);let b=lcg(&mut seed);let c=w.get((a%128)as usize,((a/128)%128)as usize,(b%64)as usize);q=q.wrapping_add(c.id^c.material as u64);}
  let query=t.elapsed().as_nanos();let t=Instant::now();
  for i in 0..50_000usize{let x=(i*37)%128;let y=(i*19)%128;let z=(i*11)%64;if w.get(x,y,z).material==0{let _=w.put(x,y,z,7);}else{let _=w.erase(x,y,z);}}
  let edit=t.elapsed().as_nanos();let t=Instant::now();let hash=w.checksum();let scan=t.elapsed().as_nanos();
  out.push(format!("{{\"build_ns\":{},\"query_ns\":{},\"edit_ns\":{},\"scan_ns\":{},\"occupied\":{},\"chunks\":{},\"active_chunks\":{},\"checksum\":{},\"query_checksum\":{}}}",build,query,edit,scan,w.occupied,w.allocated,w.active,hash,q));
 }
 println!("[{}]",out.join(","));
}
