/* Build against the compiler-generated header; the engine owns world state. */
#include "vloodx-sdk.h"
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static uint64_t hash_pixels(const uint64_t *pixels, size_t n) {
    uint64_t h=UINT64_C(14695981039346656037);
    for (size_t i=0; i<n; i++) { h ^= pixels[i]; h *= UINT64_C(1099511628211); }
    return h;
}

/* Embedding proof, independent of the web lab. Caller owns every output buffer. */
static void check_live_native_frame(const char *frame_path) {
    enum { WIDTH=320, HEIGHT=240, N=WIDTH*HEIGHT };
    uint64_t a=vloodx_world_create(8,8,8), b=vloodx_world_create(8,8,8);
    assert(a && b && a!=b);
    assert(vloodx_world_configure_grid(b,2500,9810)==1);
    assert(vloodx_world_tick(a)==0 && vloodx_world_tick(b)==0);
    assert(vloodx_world_configure_grid(b,0,9810)==0);
    for (int x=0;x<8;x++) for (int y=0;y<8;y++) {
        assert(vloodx_world_put(a,x,y,0,1)==1);
        assert(vloodx_world_put(b,x,y,0,1)==1);
    }
    assert(vloodx_world_configure_grid(a,2500,9810)==0);
    assert(vloodx_world_put(a,4,4,5,2)==1);
    const uint64_t id=vloodx_world_id(a,4,4,5);
    assert(id);
    uint64_t short_buf=UINT64_C(0xf00dbabe);
    assert(vloodx_world_render_pixels(a,WIDTH,HEIGHT,0,1,1000,0,0,1,NULL,0)==N);
    assert(vloodx_world_render_pixels(a,WIDTH,HEIGHT,0,1,1000,0,0,1,&short_buf,1)==N);
    assert(short_buf==UINT64_C(0xf00dbabe));
    assert(vloodx_world_render_pixels(a,WIDTH,HEIGHT,0,3,1000,0,0,1,NULL,0)==0);
    assert(vloodx_world_render_pixels(a,UINT32_MAX,UINT32_MAX,0,1,1000,0,0,1,NULL,0)==0);
    uint64_t *before=malloc(N*sizeof *before), *after=malloc(N*sizeof *after);
    assert(before && after);
    assert(vloodx_world_render_pixels(a,WIDTH,HEIGHT,0,1,1000,0,0,1,before,N)==N);
    assert(vloodx_world_render_pixels(a,WIDTH,HEIGHT,0,1,1000,0,0,1,after,N)==N);
    assert(memcmp(before,after,N*sizeof *before)==0);
    size_t visible=0;
    for (size_t i=0;i<N;i++) {
        const uint64_t owner=before[i]>>24;
        if (owner) { assert((owner>>2)>=1 && (owner>>2)<=512); visible++; }
    }
    assert(visible>0);
    assert(vloodx_world_step(a,5)==1);
    assert(vloodx_world_tick(a)==5 && vloodx_world_tick(b)==0);
    assert(vloodx_world_id(a,4,4,1)==id);
    assert(vloodx_world_render_pixels(a,WIDTH,HEIGHT,0,1,1000,0,0,1,after,N)==N);
    assert(memcmp(before,after,N*sizeof *before)!=0);
    printf("Headless native frame: %ux%u, %zu owned pixels; actual frame hash %016" PRIx64 " -> %016" PRIx64 "\n",
        WIDTH,HEIGHT,visible,hash_pixels(before,N),hash_pixels(after,N));
    if (frame_path) {
        FILE *file=fopen(frame_path,"wb");
        assert(file && fprintf(file,"P6\n%d %d\n255\n",WIDTH,HEIGHT)>0);
        for (size_t i=0;i<N;i++) { const unsigned char rgb[3]={(unsigned char)(after[i]>>16),(unsigned char)(after[i]>>8),(unsigned char)after[i]};
            assert(fwrite(rgb,1,3,file)==3);
        }
        assert(fclose(file)==0);
    }
    assert(vloodx_world_weather_start(a,0)==0);
    assert(vloodx_world_weather_start(a,1)==1);
    assert(vloodx_world_weather_remaining(a)==600);
    assert(vloodx_world_step(a,5)==1);
    assert(vloodx_world_weather_remaining(a)==595 && vloodx_world_precipitation_supplied(a)>0);
    assert(vloodx_world_weather_stop(a)==1 && vloodx_world_weather_remaining(a)==0);
    assert(vloodx_world_precipitation_supplied(b)==0);
    assert(vloodx_world_destroy(a)==1 && vloodx_world_destroy(b)==1);
    assert(vloodx_world_tick(a)==UINT64_MAX);
    assert(vloodx_world_render_pixels(a,WIDTH,HEIGHT,0,1,1000,0,0,1,&short_buf,1)==0);
    free(before); free(after);
}

static void check_native_cubes(void) {
    const uint64_t h=vloodx_world_create(8,8,8);
    assert(h && vloodx_world_put(h,3,3,1,4)==1);
    const uint64_t stable_id=vloodx_world_id(h,3,3,1);
    assert(vloodx_world_resize_blocks(h,1250)==1 && vloodx_world_cube_count(h)==1);
    uint64_t metadata[2]={0,0};
    double center[4]={0,0,0,0};
    assert(vloodx_world_cube_inspect(h,0,metadata,2,center,4)==1);
    assert(metadata[0]==stable_id && metadata[1]==4 && center[3]==125);
    assert(vloodx_world_cube_move(h,0,stable_id+1,875,875,875)==0);
    assert(vloodx_world_cube_move(h,0,stable_id,NAN,875,875)==0);
    assert(vloodx_world_cube_move(h,0,stable_id,875,875,875)==1);
    assert(vloodx_world_put(h,0,0,0,1)==0 && vloodx_world_material(h,3,3,1)==255);
    assert(vloodx_world_step(h,5)==1 && vloodx_world_cube_inspect(h,0,metadata,2,center,4)==1);
    assert(center[2]<875 && metadata[0]==stable_id);
    assert(vloodx_world_destroy(h)==1);
    uint64_t scene=vloodx_world_create_scenario(17);
    assert(scene && vloodx_world_create_scenario(6)==0 && vloodx_world_destroy(scene)==1);
    printf("Native ordinary cube resize, stable metric move, gravity and fixture verified.\n");
}

int main(int argc,char **argv) {
    assert(blood_thread_enter() == 0);
    assert(vloodx_sdk_version() == 1);
    assert((vloodx_sdk_capabilities()&15)==15);
    uint64_t world = vloodx_world_create(8,8,8);
    assert(world != 0);
    for (int x=0; x<8; x++) for (int y=0; y<8; y++)
        assert(vloodx_world_put(world,x,y,0,1) == 1);
    assert(vloodx_world_put(world,3,3,5,2) == 1);
    uint64_t id = vloodx_world_id(world,3,3,5);
    assert(id != 0 && vloodx_world_material(world,3,3,5)==2);
    assert(vloodx_world_step(world,5)==1);
    assert(vloodx_world_material(world,3,3,1)==2);
    assert(vloodx_world_id(world,3,3,1)==id);
    assert(vloodx_world_material(world,-1,0,0)==255);
    assert(vloodx_world_step(world,6)==0);
    assert(vloodx_world_put(world,3,3,1,3)==0);
    uint8_t materials[512]={0};
    assert(vloodx_world_copy_materials(world,NULL,0)==512);
    assert(vloodx_world_copy_materials(world,materials,sizeof materials)==512);
    assert(materials[(1*8+3)*8+3]==2);
    assert(vloodx_world_erase(world,3,3,1)==1);
    assert(vloodx_world_material(world,3,3,1)==0);
    assert(vloodx_world_destroy(world)==1);
    assert(vloodx_world_destroy(world)==0);
    assert(vloodx_world_material(world,3,3,1)==255);
    check_live_native_frame(argc>1?argv[1]:NULL);
    check_native_cubes();
    blood_thread_leave();
    printf("Vloodx SDK ABI 1: ordinary sand voxel %" PRIu64 " landed with identity preserved; independent handles, natural weather, invalid inputs and native render verified.\n",id);
    return 0;
}
