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
    assert(vloodx_world_model_hz(a)==60 && vloodx_world_model_hz(b)==30);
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

static void check_direct_host_checkpoints(void) {
    uint64_t h=vloodx_world_create(8,8,8);
    assert(h && vloodx_world_put(h,3,3,1,4)==1);
    const uint64_t id=vloodx_world_id(h,3,3,1);
    assert(vloodx_world_move_cell(h,3,3,1,3,3,5,id)==1);
    assert(vloodx_world_step(h,5)==1);
    uint64_t n=vloodx_world_save_checkpoint(h,NULL,0);
    assert(n>0 && n<16777216);
    uint8_t guard=42;
    assert(vloodx_world_save_checkpoint(h,&guard,1)==n && guard==42);
    uint8_t *a=malloc((size_t)n);
    assert(a && vloodx_world_save_checkpoint(h,a,(size_t)n)==n);
    uint64_t copy=vloodx_world_load_checkpoint(a,(size_t)n);
    assert(copy && h!=copy && vloodx_world_tick(copy)==5);
    assert(vloodx_world_step(h,5)==1 && vloodx_world_step(copy,5)==1);
    uint64_t n2=vloodx_world_save_checkpoint(h,NULL,0);
    assert(n2==vloodx_world_save_checkpoint(copy,NULL,0));
    uint8_t *b=malloc((size_t)n2),*c=malloc((size_t)n2);
    assert(b && c && vloodx_world_save_checkpoint(h,b,(size_t)n2)==n2 && vloodx_world_save_checkpoint(copy,c,(size_t)n2)==n2);
    assert(memcmp(b,c,(size_t)n2)==0);
    assert(vloodx_world_load_checkpoint((const uint8_t*)"bad",3)==0);
    assert(vloodx_world_destroy(h)==1 && vloodx_world_destroy(copy)==1);
    free(a);free(b);free(c);
}

static void check_sparse_native_host(void) {
    uint64_t h=vloodx_sparse_create(100000,100000,128,8);
    assert(h && vloodx_sparse_create(10,10,10,257)==0);
    assert(vloodx_world_material(h,0,0,0)==255);
    assert(vloodx_sparse_put(h,15,2,2,4)==1 && vloodx_sparse_put(h,16,2,2,5)==1);
    assert(vloodx_sparse_put(h,10000,10000,5,1)==1);
    uint64_t c[3]={0};
    assert(vloodx_sparse_inspect(h,15,2,2,c,3)==1 && c[0]==1 && c[1]==4);
    uint64_t world[12]={0};
    assert(vloodx_sparse_stats(h,world,12)==12 && world[6]==UINT64_C(1280000000000) && world[3]==3);
    uint64_t halo[4]={0};
    assert(vloodx_sparse_halo_sample(h,0,0,0,16,2,2,halo,4)==1 && halo[0]==3 && halo[1]==2 && halo[2]==5);
    uint8_t guard=51;
    assert(vloodx_sparse_evict_chunk(h,1,0,0,&guard,1)==1048576 && guard==51);
    assert(vloodx_sparse_is_paged(h,16,2,2)==0);
    uint8_t *page=malloc(1048576);
    assert(page);
    const uint64_t page_n=vloodx_sparse_evict_chunk(h,1,0,0,page,1048576);
    assert(page_n && page_n<=1048576 && vloodx_sparse_is_paged(h,16,2,2)==1);
    assert(vloodx_sparse_halo_sample(h,0,0,0,16,2,2,halo,4)==1 && halo[0]==1);
    uint64_t stream[6]={0};
    assert(vloodx_sparse_stream_stats(h,stream,6)==6 && stream[1]==1 && stream[4]==3);
    assert(vloodx_sparse_inspect(h,16,2,2,c,3)==0 && vloodx_sparse_restore_chunk(h,(const uint8_t*)"bad",3)==0);
    uint64_t manifest_n=vloodx_sparse_save_checkpoint(h,NULL,0);
    uint8_t *manifest=malloc((size_t)manifest_n);
    assert(manifest_n && manifest && vloodx_sparse_save_checkpoint(h,manifest,(size_t)manifest_n)==manifest_n);
    uint64_t reopened=vloodx_sparse_load_checkpoint(manifest,(size_t)manifest_n);
    assert(reopened && vloodx_sparse_is_paged(reopened,16,2,2)==1);
    assert(vloodx_sparse_restore_chunk(reopened,page,(size_t)page_n)==1 && vloodx_sparse_restore_chunk(reopened,page,(size_t)page_n)==0);
    assert(vloodx_sparse_inspect(reopened,16,2,2,c,3)==1 && c[0]==2);
    assert(vloodx_sparse_restore_chunk(h,page,(size_t)page_n)==1);
    assert(vloodx_sparse_destroy(reopened)==1);
    free(page);free(manifest);
    assert(vloodx_sparse_move(h,15,2,2,17,2,2,999)==0 && vloodx_sparse_move(h,15,2,2,17,2,2,1)==1);
    assert(vloodx_sparse_put(h,20,2,6,2)==1 && vloodx_sparse_step(h,5)==1);
    assert(vloodx_sparse_inspect(h,20,2,1,c,3)==1 && c[0]==4);
    uint64_t n=vloodx_sparse_save_checkpoint(h,NULL,0);
    uint8_t *a=malloc((size_t)n);
    assert(n>0 && a && vloodx_sparse_save_checkpoint(h,a,(size_t)n)==n);
    uint64_t copy=vloodx_sparse_load_checkpoint(a,(size_t)n);
    assert(copy && copy!=h && vloodx_sparse_inspect(copy,20,2,1,c,3)==1 && c[0]==4);
    assert(vloodx_sparse_step(h,1)==1 && vloodx_sparse_step(copy,1)==1);
    uint64_t n2=vloodx_sparse_save_checkpoint(h,NULL,0);
    uint8_t *b=malloc((size_t)n2),*d=malloc((size_t)n2);
    assert(n2>0 && b && d && vloodx_sparse_save_checkpoint(h,b,(size_t)n2)==n2 && vloodx_sparse_save_checkpoint(copy,d,(size_t)n2)==n2);
    assert(memcmp(b,d,(size_t)n2)==0);
    assert(vloodx_sparse_destroy(h)==1 && vloodx_sparse_destroy(copy)==1);
    free(a);free(b);free(d);
    printf("Native external sparse logical trillion-cell world, stable seam IDs, halo and fresh checkpoint continuation verified.\n");
}
static void check_mixed_host(void) {
    const uint64_t h=vloodx_mixed_create(2,2,2,0.1);
    assert(h && vloodx_world_model_hz(h)==0);
    assert(vloodx_mixed_add_water(h,72,1.0,1.0,1.2,0.0,0.0,0.0)==1);
    assert(vloodx_mixed_add_water(h,72,1.5,1.5,1.5,0.0,0.0,0.0)==0);
    assert(vloodx_mixed_step(h,1)==1);
    const uint64_t n=vloodx_mixed_snapshot(h,NULL,0);
    uint8_t *buf=malloc((size_t)n+1);
    assert(n && buf && vloodx_mixed_snapshot(h,buf,(size_t)n)==n);
    buf[n]=0;
    assert(strstr((const char*)buf,"\"id\":72")!=NULL);
    assert(vloodx_mixed_destroy(h)==1);
    free(buf);
}
static void check_sparse_thermal_host(void) {
    const uint64_t h=vloodx_sparse_create(16,16,32,4);
    assert(h && vloodx_sparse_put(h,4,4,16,2)==1);
    assert(vloodx_sparse_heat(h,4,4,16,4150)==1 && vloodx_sparse_moisture(h,4,4,16,100)==1);
    assert(vloodx_sparse_thermal_step(h,1000,1)==1);
    int64_t cell[3]={0};
    assert(vloodx_sparse_thermal_cell(h,4,4,15,cell,3)==1 && cell[1]==4150 && cell[2]==100);
    const uint64_t n=vloodx_sparse_thermal_stats(h,NULL,0);
    uint8_t *buf=malloc((size_t)n+1);
    assert(n && buf && vloodx_sparse_thermal_stats(h,buf,(size_t)n)==n);
    buf[n]=0;
    assert(strstr((const char*)buf,"\"residual_heat_mj\":0") && strstr((const char*)buf,"\"residual_moisture_mg\":0"));
    free(buf);
    assert(vloodx_sparse_destroy(h)==1);
}
static void check_migrated_host(void) {
    uint64_t h=vloodx_world_create(8,8,8);
    assert(h && vloodx_world_configure_grid(h,2000,9810)==1);
    assert(vloodx_world_put(h,2,2,0,4)==1 && vloodx_world_put(h,2,2,1,4)==1);
    assert(vloodx_world_put(h,5,5,0,3)==1 && vloodx_world_put(h,5,5,2,3)==1);
    uint64_t meta[2]={0}; double hit[7]={0};
    assert(vloodx_world_geometry_query(h,0.5,0.5,1.5,0,0,-1,2,meta,2,hit,7)==1);
    assert(meta[0]==2 && fabs(hit[0]-1.1)<1e-9 && vloodx_world_tick(h)==0);
    assert(vloodx_world_migrate_mixed(h,1000)==1 && vloodx_world_model_hz(h)==120);
    assert(vloodx_world_material(h,2,2,1)==255 && vloodx_world_geometry_query(h,0.5,0.5,1.5,0,0,-1,2,meta,2,hit,7)==1);
    assert(meta[0]==2 && fabs(hit[0]-1.15)<1e-9 && vloodx_world_tick(h)==0);
    assert(vloodx_world_step(h,5)==1 && vloodx_world_step(h,1)==1 && vloodx_world_resize_blocks(h,750)==1);
    assert(vloodx_world_mixed_heat(h,4,1000)==1 && vloodx_world_mixed_snapshot(h,NULL,0)>0);
    assert(vloodx_world_destroy(h)==1);
}
int main(int argc,char **argv) {
    assert(blood_thread_enter() == 0);
    assert(vloodx_sdk_version() == 1);
    assert((vloodx_sdk_capabilities()&2047)==2047);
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
    check_direct_host_checkpoints();
    check_sparse_native_host();
    check_mixed_host();
    check_sparse_thermal_host();
    check_migrated_host();
    blood_thread_leave();
    printf("Vloodx SDK ABI 1: ordinary sand voxel %" PRIu64 " landed with identity preserved; independent handles, natural weather, invalid inputs and native render verified.\n",id);
    return 0;
}
