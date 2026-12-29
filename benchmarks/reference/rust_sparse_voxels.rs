use std::time::Instant;

const EDGE: usize = 16;
const CELLS: usize = EDGE * EDGE * EDGE;

#[derive(Clone, Copy, Default, PartialEq, Eq)]
struct Cell { id: u64, material: u8 }

struct Chunk { cells: Box<[Cell; CELLS]>, occupied: usize, dirty: u64, active: bool }

struct World {
    dims: [usize; 3],
    chunks: Vec<Option<Chunk>>,
    max_chunks: usize,
    next_id: u64,
    occupied: usize,
    dirty: u64,
    active: usize,
}

impl World {
    fn new(x: usize, y: usize, z: usize, max_chunks: usize) -> Self {
        let grid = [(x + EDGE - 1) / EDGE, (y + EDGE - 1) / EDGE, (z + EDGE - 1) / EDGE];
        Self { dims:[x,y,z], chunks:vec![None; grid[0]*grid[1]*grid[2]], max_chunks,
            next_id:1, occupied:0, dirty:0, active:0 }
    }
    fn key(&self,x:usize,y:usize,z:usize)->usize {
        let gx=(self.dims[0]+EDGE-1)/EDGE; let gy=(self.dims[1]+EDGE-1)/EDGE;
        ((z/EDGE)*gy+(y/EDGE))*gx+(x/EDGE)
    }
    fn local(x:usize,y:usize,z:usize)->usize { ((z%EDGE)*EDGE+(y%EDGE))*EDGE+(x%EDGE) }
    fn get(&self,x:usize,y:usize,z:usize)->Cell {
        if x>=self.dims[0] || y>=self.dims[1] || z>=self.dims[2] { return Cell::default(); }
        self.chunks[self.key(x,y,z)].as_ref().map_or(Cell::default(),|c|c.cells[Self::local(x,y,z)])
    }
    fn put(&mut self,x:usize,y:usize,z:usize,material:u8)->bool {
        if x>=self.dims[0] || y>=self.dims[1] || z>=self.dims[2] || material==0 || material>12 { return false; }
        let id=self.next_id; self.next_id+=1;
        self.write(x,y,z,Cell{id,material})
    }
    fn write(&mut self,x:usize,y:usize,z:usize,cell:Cell)->bool {
        if x>=self.dims[0] || y>=self.dims[1] || z>=self.dims[2] { return false; }
        let key=self.key(x,y,z);
        if self.chunks[key].is_none() {
            if cell.material==0 { return true; }
            if self.chunks.iter().filter(|c|c.is_some()).count()>=self.max_chunks { return false; }
            self.chunks[key]=Some(Chunk{cells:Box::new([Cell::default();CELLS]),occupied:0,dirty:0,active:true});
            self.active+=1;
        }
        let c=self.chunks[key].as_mut().unwrap();
        let i=Self::local(x,y,z); let old=c.cells[i];
        if old==cell { return true; }
        if old.material==0 && cell.material!=0 { c.occupied+=1; self.occupied+=1; }
        if old.material!=0 && cell.material==0 { c.occupied-=1; self.occupied-=1; }
        self.dirty+=1; c.dirty=self.dirty; c.cells[i]=cell;
        if c.occupied==0 { if c.active { self.active-=1; } self.chunks[key]=None; }
        true
    }
    fn erase(&mut self,x:usize,y:usize,z:usize)->bool {
        if self.get(x,y,z).material==0 { return false; }
        self.write(x,y,z,Cell::default())
    }
    fn move_cell(&mut self,s:[usize;3],d:[usize;3])->bool {
        let c=self.get(s[0],s[1],s[2]);
        if c.material==0 || self.get(d[0],d[1],d[2]).material!=0 { return false; }
        if !self.write(d[0],d[1],d[2],c) { return false; }
        self.write(s[0],s[1],s[2],Cell::default())
    }
    fn checksum(&self)->u64 {
        let mut h=0xcbf29ce484222325u64;
        for z in 0..self.dims[2] { for y in 0..self.dims[1] { for x in 0..self.dims[0] {
            let c=self.get(x,y,z);
            h=(h ^ c.id.wrapping_mul(257) ^ c.material as u64).wrapping_mul(0x100000001b3);
        }}}
        h
    }
}

fn main() {
    let mut samples=Vec::new();
    for _ in 0..5 {
        let mut w=World::new(128,128,64,512);
        let start=Instant::now();
        // Same deterministic workload is mirrored in the Blood benchmark.
        for z in 0..64 { for y in 0..128 { for x in 0..128 {
            let v=((x as u64*1103515245 + y as u64*12345 + z as u64*2654435761) >> 7) % 100;
            if v<18 { let _=w.put(x,y,z,((v%12)+1) as u8); }
        }}}
        let build=start.elapsed().as_nanos();
        let query=Instant::now();
        let mut q=0u64;
        let mut seed=0x12345678u64;
        for _ in 0..500_000 {
            seed=seed.wrapping_mul(6364136223846793005).wrapping_add(1);
            let x=(seed as usize)%128;
            let y=((seed>>17) as usize)%128;
            let z=((seed>>33) as usize)%64;
            let c=w.get(x,y,z);
            q=q.wrapping_add(c.id ^ c.material as u64);
        }
        let query_ns=query.elapsed().as_nanos();
        let edit=Instant::now();
        for i in 0..50_000usize {
            let x=(i*37)%128; let y=(i*19)%128; let z=(i*11)%64;
            if w.get(x,y,z).material==0 { let _=w.put(x,y,z,7); } else { let _=w.erase(x,y,z); }
        }
        let edit_ns=edit.elapsed().as_nanos();
        let scan=Instant::now();
        let checksum=w.checksum();
        let scan_ns=scan.elapsed().as_nanos();
        samples.push(format!("{{\"build_ns\":{},\"query_ns\":{},\"edit_ns\":{},\"scan_ns\":{},\"occupied\":{},\"chunks\":{},\"active_chunks\":{},\"checksum\":{},\"query_checksum\":{}}}",
            build,query_ns,edit_ns,scan_ns,w.occupied,w.chunks.iter().filter(|c|c.is_some()).count(),w.active,checksum,q));
    }
    println!("[{}]",samples.join(","));
}
