// Original platform-specific shader for the isolated first-hit qualification.
// The CPU Blood lattice remains authoritative; input is copied read-only.
#include <metal_stdlib>
using namespace metal;
struct Ray { float ox, oy, oz, dx, dy, dz, near_t, far_t; };
struct Hit { uint code, material, axis, x, y, z, t_bits, pad; };
struct Params { uint width, depth, height, rays; };

kernel void qualify_first_hit(
    device const uchar *cells [[buffer(0)]],
    device const uint *bricks [[buffer(1)]],
    device const Ray *rays [[buffer(2)]],
    device const uchar *materials [[buffer(3)]],
    constant Params &params [[buffer(4)]],
    device Hit *hits [[buffer(5)]],
    uint id [[thread_position_in_grid]])
{
    if (id >= params.rays) return;
    const Ray r = rays[id];
    const Hit miss = {0,0,3,0,0,0,as_type<uint>(r.far_t),0};
    hits[id] = miss;
    if (params.width != 768 || params.depth != 320 || params.height != 352) return;
    if (!isfinite(r.ox)||!isfinite(r.oy)||!isfinite(r.oz)||!isfinite(r.dx)||!isfinite(r.dy)||!isfinite(r.dz)||
        !isfinite(r.near_t)||!isfinite(r.far_t)||r.near_t<0.0f||r.far_t<=r.near_t) return;
    const int size[3] = {int(params.width),int(params.depth),int(params.height)};
    const float p[3] = {r.ox*2.0f,r.oy*2.0f,r.oz*2.0f};
    const float v[3] = {r.dx*2.0f,r.dy*2.0f,r.dz*2.0f};
    float t = r.near_t, end = r.far_t;
    uint axis = 3;
    for (uint a=0;a<3;++a) {
        const float hi=float(size[a]);
        if (v[a]==0.0f) {
            if (p[a]<0.0f || p[a]>=hi) return;
            continue;
        }
        const float t0=(0.0f-p[a])/v[a], t1=(hi-p[a])/v[a];
        const float lo=min(t0,t1);
        if (lo>t) { t=lo; axis=a; }
        end=min(end,max(t0,t1));
    }
    if (t>=end) return;
    int c[3]={0,0,0};
    for (uint a=0;a<3;++a) {
        c[a]=clamp(int(floor(p[a]+v[a]*t)),0,size[a]-1);
        if (a==axis) c[a]=v[a]>0.0f?0:size[a]-1;
    }
    for (uint iter=0;iter<4096;++iter) {
        if(c[0]<0||c[1]<0||c[2]<0||c[0]>=size[0]||c[1]>=size[1]||c[2]>=size[2]) return;
        const uint x=uint(c[0]), y=uint(c[1]), z=uint(c[2]);
        const uint b=((z/8)*(params.depth/8)+y/8)*(params.width/8)+x/8;
        const uint i=(z*params.depth+y)*params.width+x;
        if (b>=168960u || i>=86507520u) return;
        int stride=1;
        if (bricks[b]==0u) stride=8;
        else {
            const uint code=uint(cells[i]);
            if(code!=0u) {
                hits[id]=Hit{code,uint(materials[code]),axis,x,y,z,as_type<uint>(t),0};
                return;
            }
        }
        float next=1.0e30f;
        uint ax=0;
        for(uint a=0;a<3;++a) {
            if(v[a]==0.0f) continue;
            const int base=c[a]/stride*stride;
            const int edge=v[a]>0.0f?base+stride:base;
            const float u=(float(edge)-p[a])/v[a];
            if(u<next) {next=u;ax=a;}
        }
        if(next>=end) return;
        t=max(t,next);axis=ax;
        for(uint a=0;a<3;++a) {
            const int base=c[a]/stride*stride;
            if(a==ax) c[a]=v[a]>0.0f?base+stride:base-1;
            else if(stride==8) c[a]=clamp(int(floor(p[a]+v[a]*t)),base,base+7);
        }
        if(c[ax]<0||c[ax]>=size[ax]) return;
    }
}
