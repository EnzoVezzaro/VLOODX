#include "vloodx-sdk.h"
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
int main(void) {
    assert(blood_thread_enter()==0);
    uint64_t h=vloodx_world_create(24,24,12),m[4]={99,99,99,99};
    double v[4]={99,99,99,99};
    assert(h && vloodx_world_configure_grid(h,2500,9810)==1);
    assert(vloodx_world_medium_cube_contact_report(h,m,4,v,4)==0);
    for(int y=0;y<5;y++)for(int x=0;x<5;x++)for(int z=0;z<5+(x+y)%4;z++)
        assert(vloodx_world_put(h,2+x*3,2+y*3,z,(x+y+z)%2==0?4:1)==1);
    assert(vloodx_world_resize_blocks(h,1250)==1);
    assert(vloodx_world_medium_cube_contact_report(h,m,4,v,4)==0); /* aligned */
    for(uint64_t i=0;i<161;i++){
        uint64_t body[2];double p[4];assert(vloodx_world_cube_inspect(h,i,body,2,p,4)==1);
        double x=p[0]+13+((uint64_t)(p[1]/250)%3)*7;
        double y=p[1]+17+((uint64_t)(x/250)%3)*9;
        assert(vloodx_world_cube_move(h,i,body[0],x,y,p[2])==1);
    }
    assert(vloodx_world_medium_cube_contact_report(h,m,3,v,4)==0);
    assert(vloodx_world_medium_cube_contact_report(h,m,4,v,3)==0);
    for(int i=0;i<4;i++)assert(m[i]==99 && v[i]==99);
    for(int i=0;i<36;i++)assert(vloodx_world_step(h,5)==1);
    assert(vloodx_world_medium_cube_contact_report(h,m,4,v,4)==1);
    assert(m[0]==180&&m[1]==161&&m[2]==0&&m[3]==128);
    assert(v[0]<=.00125&&v[1]<=.001&&v[2]==1e-6&&v[3]==1e-5);
    assert(vloodx_world_tick(h)==180);
    printf("{\"tick\":%" PRIu64 ",\"bodies\":%" PRIu64 ",\"strict_converged\":false,\"penetration_m\":%.17g,\"closing_mps\":%.17g,\"penetration_target_m\":%.17g,\"closing_target_mps\":%.17g,\"max_passes_per_substep\":%" PRIu64 "}\n",m[0],m[1],v[0],v[1],v[2],v[3],m[3]);
    assert(vloodx_world_destroy(h)==1);
    assert(vloodx_world_medium_cube_contact_report(h,m,4,v,4)==0);
    blood_thread_leave();return 0;
}
