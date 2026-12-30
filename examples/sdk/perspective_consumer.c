/* Ordinary-grid, real native perspective camera. Caller owns every buffer. */
#include "vloodx-sdk.h"
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>

int main(void) {
    assert(blood_thread_enter()==0);
    uint64_t world=vloodx_world_create(8,8,8);
    assert(world && vloodx_world_configure_grid(world,2500,9810));
    assert(vloodx_world_put(world,2,3,3,4));
    uint64_t id=vloodx_world_id(world,2,3,3);
    double camera[12]={0,.875,.875,1,0,0,0,0,1,60,0,4};
    uint64_t pixels[45],info[5],hit[2];
    double location[8];
    assert(vloodx_world_perspective_supported(world)==1);
    assert(vloodx_world_perspective_render(world,3,3,camera,12,0,NULL,0,NULL,0)==45);
    assert(vloodx_world_perspective_render(world,3,3,camera,12,0,pixels,45,info,5)==45);
    assert(info[0]==3 && info[1]==3 && info[2]==0 && pixels[21]==id && pixels[22]==4);
    double depth,range;
    memcpy(&depth,&pixels[23],sizeof depth);memcpy(&range,&pixels[24],sizeof range);
    assert(depth==.5 && range==.5);
    assert(vloodx_world_perspective_pick(world,3,3,camera,12,0,1,1,hit,2,location,8)==2);
    assert(hit[0]==id && hit[1]==4 && location[0]==depth && location[1]==range && location[5]==-1.);
    assert(vloodx_world_tick(world)==0);
    assert(vloodx_world_destroy(world)==1 && vloodx_world_perspective_supported(world)==0);
    blood_thread_leave();
    puts("PASS external C native perspective consumer; same owner, depth, true selection and clock.");
    return 0;
}
