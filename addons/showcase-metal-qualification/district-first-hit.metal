// Original platform-specific shader for the isolated first-hit qualification.
// The CPU Blood lattice remains authoritative; input is copied read-only.
#include <metal_stdlib>
using namespace metal;
struct Ray { float ox, oy, oz, dx, dy, dz, near_t, far_t; };
struct Hit { uint code, material, axis, x, y, z, t_bits, pad; };
struct Params { uint width, depth, height, rays; };

// Conservative FP32 decision intervals for the finite, bounded wire rays.
// The host independently tests every record against the f64 CPU DDA.
// These flags never waive a mismatch: they require exact CPU recomputation.
// A time is a subtraction/division of exact f32 inputs; 8 eps covers their
// two rounding operations plus comparison of both candidate times. A
// position also includes rounded t, multiplication and addition; 8 eps
// times |p| + |v*t| + 1 bounds these operations conservatively.
constant float decision_eps=0.00000095367431640625f; // 8 * FLT_EPSILON
constant uint ambiguous_planes=1u;
constant uint ambiguous_floor=2u;
constant uint ambiguous_clip=4u;
constant uint ambiguous_progress=8u;
inline bool close_time(float a,float b) {
    // For our exact finite f32 coordinates, an exact zero plane numerator
    // gives exact zero in both paths. The camera starts on cell boundaries.
    if(a==0.0f && b==0.0f) return false;
    return abs(a-b)<=decision_eps*max(1.0f,max(abs(a),abs(b)));
}
inline bool close_floor(float coordinate,float p,float vt,int low,int high) {
    const float boundary=round(coordinate);
    // Crossing the clamped outer plane cannot change the chosen cell.
    if(boundary<=float(low)||boundary>float(high)) return false;
    return abs(coordinate-boundary)<=decision_eps*(abs(p)+abs(vt)+1.0f);
}

inline Hit trace_first_hit(
    device const uchar *cells,
    device const uint *bricks,
    const Ray r,
    device const uchar *materials,
    constant Params &params)
{
    Hit miss = {0,0,3,0,0,0,as_type<uint>(r.far_t),0};
    if (params.width != 768 || params.depth != 320 || params.height != 352) return miss;
    if (!isfinite(r.ox)||!isfinite(r.oy)||!isfinite(r.oz)||!isfinite(r.dx)||!isfinite(r.dy)||!isfinite(r.dz)||
        !isfinite(r.near_t)||!isfinite(r.far_t)||r.near_t<0.0f||r.far_t<=r.near_t) return miss;
    const int size[3] = {int(params.width),int(params.depth),int(params.height)};
    const float p[3] = {r.ox*2.0f,r.oy*2.0f,r.oz*2.0f};
    const float v[3] = {r.dx*2.0f,r.dy*2.0f,r.dz*2.0f};
    float t = r.near_t, end = r.far_t;
    uint axis = 3, exit_axis = 3;
    for (uint a=0;a<3;++a) {
        const float hi=float(size[a]);
        if (v[a]==0.0f) {
            if (p[a]<0.0f || p[a]>=hi) return miss;
            continue;
        }
        const float t0=(0.0f-p[a])/v[a], t1=(hi-p[a])/v[a];
        const float lo=min(t0,t1), hi_t=max(t0,t1);
        if(close_time(lo,t)||close_time(hi_t,end)) miss.pad|=ambiguous_clip;
        if (lo>t) { t=lo; axis=a; }
        if(hi_t<end) exit_axis=a;
        end=min(end,hi_t);
    }
    if(close_time(t,end)) miss.pad|=ambiguous_clip;
    if (t>=end) return miss;
    int c[3]={0,0,0};
    for (uint a=0;a<3;++a) {
        const float vt=v[a]*t, coordinate=p[a]+vt;
        c[a]=clamp(int(floor(coordinate)),0,size[a]-1);
        if (a==axis) c[a]=v[a]>0.0f?0:size[a]-1;
        else if(t!=0.0f && v[a]!=0.0f && close_floor(coordinate,p[a],vt,0,size[a]-1)) miss.pad|=ambiguous_floor;
    }
    for (uint iter=0;iter<4096;++iter) {
        if(c[0]<0||c[1]<0||c[2]<0||c[0]>=size[0]||c[1]>=size[1]||c[2]>=size[2]) return miss;
        const uint x=uint(c[0]), y=uint(c[1]), z=uint(c[2]);
        const uint b=((z/8)*(params.depth/8)+y/8)*(params.width/8)+x/8;
        const uint i=(z*params.depth+y)*params.width+x;
        if (b>=168960u || i>=86507520u) return miss;
        int stride=1;
        if (bricks[b]==0u) stride=8;
        else {
            const uint code=uint(cells[i]);
            if(code!=0u) {
                return Hit{code,uint(materials[code]),axis,x,y,z,as_type<uint>(t),miss.pad};
            }
        }
        float next=1.0e30f, second=1.0e30f;
        uint ax=0; int next_edge=0;
        for(uint a=0;a<3;++a) {
            if(v[a]==0.0f) continue;
            const int base=c[a]/stride*stride;
            const int edge=v[a]>0.0f?base+stride:base;
            const float u=(float(edge)-p[a])/v[a];
            if(u<next) {second=next;next=u;ax=a;next_edge=edge;}
            else if(u<second) second=u;
        }
        if(second<1.0e29f && close_time(next,second)) miss.pad|=ambiguous_planes;
        // A clip plane computed by this identical axis/edge division is
        // exactly the same expression in both precision paths. Without
        // this exception every ordinary exit would be an ambiguous ray.
        const bool same_exit=exit_axis==ax && next_edge==(v[ax]>0.0f?size[ax]:0);
        if(!same_exit && close_time(next,end)) miss.pad|=ambiguous_clip;
        if(next>=end) return miss;
        if(close_time(t,next)) miss.pad|=ambiguous_progress;
        t=max(t,next);axis=ax;
        for(uint a=0;a<3;++a) {
            const int base=c[a]/stride*stride;
            if(a==ax) c[a]=v[a]>0.0f?base+stride:base-1;
            else if(stride==8) {
                const float vt=v[a]*t, coordinate=p[a]+vt;
                if(t!=0.0f && v[a]!=0.0f && close_floor(coordinate,p[a],vt,base,base+7)) miss.pad|=ambiguous_floor;
                c[a]=clamp(int(floor(coordinate)),base,base+7);
            }
        }
        if(c[ax]<0||c[ax]>=size[ax]) return miss;
    }
    return miss;
}

kernel void qualify_first_hit(
    device const uchar *cells [[buffer(0)]],
    device const uint *bricks [[buffer(1)]],
    device const Ray *rays [[buffer(2)]],
    device const uchar *materials [[buffer(3)]],
    constant Params &params [[buffer(4)]],
    device Hit *hits [[buffer(5)]],
    uint id [[thread_position_in_grid]])
{
    if(id>=params.rays) return;
    hits[id]=trace_first_hit(cells,bricks,rays[id],materials,params);
}
