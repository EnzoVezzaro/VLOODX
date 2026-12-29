/* Independent C host against the compiler-generated experimental ABI. */
#include "vloodx-sdk.h"
#include <assert.h>
#include <inttypes.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static uint64_t hash_pixels(const uint64_t *pixels,size_t n) {
    uint64_t h=UINT64_C(14695981039346656037);
    for(size_t i=0;i<n;i++){h^=pixels[i];h*=UINT64_C(1099511628211);}
    return h;
}
int main(void) {
    assert(blood_thread_enter()==0);
    uint64_t h=vloodx_world_create(12,12,20);
    assert(h && vloodx_world_configure_grid(h,2500,9810)==1);
    assert(vloodx_world_put(h,5,5,0,1)==1);
    assert(vloodx_world_put(h,5,5,2,4)==1);
    assert(vloodx_world_put(h,5,5,5,12)==1);
    const uint64_t base=vloodx_world_id(h,5,5,0);
    const uint64_t bob=vloodx_world_id(h,5,5,2);
    const uint64_t anchor=vloodx_world_id(h,5,5,5);
    /* IDs outside JSON's precise integer range must remain exact in C. */
    const uint64_t link=UINT64_C(1152921504606846977);
    uint64_t meta[8]={0};
    double values[5]={0};
    assert(base&&bob&&anchor);
    assert(vloodx_world_cube_pin_state(h,base)==UINT32_MAX);
    assert(vloodx_world_cube_constraint_report(h,meta,8,values,5)==0);
    assert(vloodx_world_resize_blocks(h,1250)==1 && vloodx_world_model_hz(h)==60);
    assert(vloodx_world_cube_pin_state(h,base)==0);
    assert(vloodx_world_cube_pin_state(h,UINT64_MAX)==UINT32_MAX);
    assert(vloodx_world_cube_pin(h,base,2)==0);
    assert(vloodx_world_cube_pin(h,base,1)==1 && vloodx_world_cube_pin(h,anchor,1)==1);
    assert(vloodx_world_cube_pin_state(h,base)==1 && vloodx_world_cube_pin_state(h,bob)==0);
    assert(vloodx_world_cube_move(h,0,base,1375,1375,375)==0);
    assert(vloodx_world_cube_distance_add(h,link,anchor,bob,NAN,.005)==0);
    assert(vloodx_world_cube_distance_add(h,link,anchor,bob,1.25,-.005)==0);
    assert(vloodx_world_cube_distance_add(h,link,anchor,UINT64_MAX,1.25,.005)==0);
    assert(vloodx_world_cube_distance_add(h,link,anchor,bob,1.25,.005)==1);
    assert(vloodx_world_cube_distance_add(h,link,anchor,bob,1.25,.005)==0);
    uint64_t guard_meta[8]={99,99,99,99,99,99,99,99};
    double guard_values[5]={99,99,99,99,99};
    assert(vloodx_world_cube_constraint_report(h,guard_meta,7,guard_values,5)==0);
    assert(vloodx_world_cube_distance_inspect(h,link,guard_meta,3,guard_values,4)==0);
    assert(vloodx_world_cube_distance_inspect(h,link+1,guard_meta,3,guard_values,5)==0);
    for(size_t i=0;i<8;i++)assert(guard_meta[i]==99);
    for(size_t i=0;i<5;i++)assert(guard_values[i]==99);
    assert(vloodx_world_cube_constraint_report(h,meta,8,values,5)==1);
    assert(meta[0]==0 && meta[1]==60 && meta[2]==120 && meta[3]==1 && meta[4]==2 && meta[5]==1 && meta[6]==32);
    assert(vloodx_world_cube_distance_inspect(h,link,meta,3,values,5)==1);
    assert(meta[0]==link && meta[1]==anchor && meta[2]==bob && values[0]==1.25 && values[1]==.005);
    enum { W=240,H=160,N=W*H };
    uint64_t *a=malloc(N*sizeof *a),*b=malloc(N*sizeof *b);
    assert(a&&b);
    assert(vloodx_world_render_pixels(h,W,H,0,1,1000,0,0,1,a,N)==N);
    assert(vloodx_world_tick(h)==0);
    for(unsigned i=0;i<36;i++)assert(vloodx_world_step(h,5)==1);
    assert(vloodx_world_tick(h)==180);
    assert(vloodx_world_cube_constraint_report(h,meta,8,values,5)==1);
    assert(meta[0]==180&&meta[1]==60&&meta[2]==120&&meta[3]==1&&meta[4]==2&&meta[5]==1&&meta[7]==0);
    double extension=values[0], residual=values[1], overlap=values[2], closing=values[3], energy=values[4];
    assert(fabs(extension-.125)<1e-6&&residual<1e-6&&overlap<1e-6&&closing<1e-5);
    assert(vloodx_world_cube_distance_inspect(h,link,meta,3,values,5)==1);
    assert(meta[0]==link&&meta[1]==anchor&&meta[2]==bob&&fabs(values[4]-25)<1e-5);
    double distance=values[2], force=values[4];
    uint64_t body_meta[2]; double center[4];
    assert(vloodx_world_cube_inspect(h,1,body_meta,2,center,4)==1);
    assert(body_meta[0]==bob&&body_meta[1]==4&&fabs(center[2]-250)<1e-5);
    assert(vloodx_world_render_pixels(h,W,H,0,1,1000,0,0,1,b,N)==N);
    assert(memcmp(a,b,N*sizeof *a)!=0 && vloodx_world_tick(h)==180);
    printf("{\"tick\":180,\"native_rate_hz\":60,\"substep_hz\":120,\"base\":%" PRIu64 ",\"bob\":%" PRIu64 ",\"anchor\":%" PRIu64 ",\"length_m\":%.17g,\"force_n\":%.17g,\"extension_m\":%.17g,\"residual_m\":%.17g,\"overlap_m\":%.17g,\"closing_mps\":%.17g,\"energy_j\":%.17g,\"z_mm\":%.17g,\"frame_before\":\"%016" PRIx64 "\",\"frame_after\":\"%016" PRIx64 "\"}\n",base,bob,anchor,distance,force,extension,residual,overlap,closing,energy,center[2],hash_pixels(a,N),hash_pixels(b,N));
    assert(vloodx_world_cube_distance_remove(h,link)==1&&vloodx_world_cube_distance_remove(h,link)==0);
    assert(vloodx_world_cube_pin(h,base,0)==1&&vloodx_world_cube_pin(h,anchor,0)==1);
    assert(vloodx_world_cube_constraint_report(h,meta,8,values,5)==1&&meta[0]==180&&meta[3]==0&&meta[4]==0&&meta[5]==0);
    assert(vloodx_world_destroy(h)==1);
    assert(vloodx_world_cube_pin_state(h,base)==UINT32_MAX);
    assert(vloodx_world_cube_distance_remove(h,link)==0);
    free(a);free(b);
    blood_thread_leave();
    return 0;
}
