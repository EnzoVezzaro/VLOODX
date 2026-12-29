/* Build against the compiler-generated header; the engine owns world state. */
#include "vloodx-sdk.h"
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>

int main(void) {
    assert(blood_thread_enter() == 0);
    assert(vloodx_sdk_version() == 1);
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
    blood_thread_leave();
    printf("Vloodx SDK ABI 1: ordinary sand voxel %" PRIu64 " landed with identity preserved; invalid and retired handles refused.\n",id);
    return 0;
}
