/* Native seeded-world consumer; the host owns page packets, not physics. */
#include "vloodx-sdk.h"
#include <assert.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char *checkpoint(uint64_t h, uint64_t *n) {
    *n=vloodx_seeded_checkpoint(h,NULL,0);
    assert(*n && *n<=50331648);
    char *p=malloc((size_t)*n+1);
    assert(p && vloodx_seeded_checkpoint(h,(uint8_t *)p,*n)==*n);
    p[*n]=0;
    return p;
}

static char *plan(uint64_t h,uint64_t cx) {
    uint64_t n=vloodx_seeded_region_plan(h,cx,0,0,cx,0,0,NULL,0);
    assert(n && n<16777216);
    char *p=malloc((size_t)n+1);
    assert(p && vloodx_seeded_region_plan(h,cx,0,0,cx,0,0,(uint8_t*)p,n)==n);
    p[n]=0;
    return p;
}

/* Copy a quoted JSON string verbatim, including escapes. This fixture
   intentionally handles only the SDK-produced plan's named string fields. */
static char *quoted(const char *json,const char *key) {
    const char *p=strstr(json,key);
    assert(p);
    p+=strlen(key);
    assert(*p=='"');
    const char *end=p+1;
    while (*end && *end!='"') {
        if (*end=='\\') { ++end; assert(*end); }
        ++end;
    }
    assert(*end=='"');
    size_t n=(size_t)(end-p)+1;
    char *out=malloc(n+1);
    assert(out);
    memcpy(out,p,n);
    out[n]=0;
    return out;
}
static char *request(uint64_t h,uint64_t cx,const char *p,const char *packet) {
    uint64_t stats[12];
    assert(vloodx_seeded_stats(h,stats,12)==12);
    char *token=quoted(p,"\"token\":");
    size_t capacity=strlen(token)+strlen(packet)+512;
    char *out=malloc(capacity);
    assert(out);
    int n=snprintf(out,capacity,
        "{\"schema_version\":1,\"bounds\":{\"x0\":%" PRIu64 ",\"y0\":0,\"z0\":0,\"x1\":%" PRIu64 ",\"y1\":0,\"z1\":0},"
        "\"world_version\":%" PRIu64 ",\"tick\":%" PRIu64 ",\"token\":%s,\"packets\":[%s]}",
        cx,cx,stats[7],stats[8],token,packet);
    assert(n>0 && (size_t)n<capacity);
    free(token);
    return out;
}

static void travel(uint64_t h,const char *r) {
    uint64_t before_n,after_n;
    char *before=checkpoint(h,&before_n);
    uint8_t sentinel=0x9c;
    uint64_t need=vloodx_seeded_region_switch(h,(const uint8_t*)r,strlen(r),&sentinel,1);
    assert(need>1 && sentinel==0x9c);
    char *after=checkpoint(h,&after_n);
    assert(before_n==after_n && memcmp(before,after,before_n)==0);
    free(before);free(after);
    uint8_t *result=malloc((size_t)need);
    assert(result);
    uint64_t actual=vloodx_seeded_region_switch(h,(const uint8_t*)r,strlen(r),result,need);
    assert(actual && actual<=need);
    free(result);
}

static uint64_t *surface(uint64_t h,uint64_t *n) {
    uint64_t sentinel=UINT64_C(0x123456789abcdef0);
    *n=vloodx_seeded_surface(h,&sentinel,1);
    assert(*n>=4 && sentinel==UINT64_C(0x123456789abcdef0));
    uint64_t *p=malloc((size_t)*n*sizeof *p);
    assert(p && vloodx_seeded_surface(h,p,*n)==*n);
    assert(p[0]==1 && *n==4+8*p[3]);
    return p;
}

int main(void) {
    assert(blood_thread_enter()==0);
    const uint64_t ctx=vloodx_session_create(2,524288);
    assert(ctx);
    assert(vloodx_seeded_genesis_height_versioned(1,7,131072,131072,512,16,0)==vloodx_seeded_genesis_height(7,131072,131072,512,16,0));
    assert(vloodx_seeded_genesis_height_versioned(2,7,131072,131072,512,16,0));
    assert(!vloodx_seeded_genesis_height_versioned(3,7,131072,131072,512,16,0));
    assert(!vloodx_session_seeded_create_versioned(ctx,3,7,131072,131072,512,2,0,0,0,0,0,0));
    const uint64_t a=vloodx_session_seeded_create(ctx,7,131072,131072,512,2,0,0,0,0,0,0);
    assert(a);
    uint64_t stats[12],cell[3],other[3];
    assert(vloodx_seeded_stats(a,stats,12)==12 && stats[6]==UINT64_C(8796093022208));
    assert(vloodx_seeded_availability(a,16,0,0)==1);
    assert(!vloodx_sparse_inspect(a,0,0,0,other,3));
    assert(vloodx_seeded_inspect(a,0,0,0,cell,3) && cell[0]);
    assert(vloodx_seeded_inspect(a,1,0,0,other,3) && other[0]);
    assert(!vloodx_seeded_erase(a,0,0,0,cell[0]+1));
    assert(vloodx_seeded_erase(a,0,0,0,cell[0]));
    assert(vloodx_seeded_step(a));
    char *p=plan(a,1);
    char *page_a=quoted(p,"\"packet\":");
    char *r=request(a,1,p,"");
    travel(a,r);
    free(p);free(r);
    assert(vloodx_seeded_availability(a,0,0,0)==5);
    assert(!vloodx_seeded_inspect(a,0,0,0,cell,3));
    assert(vloodx_seeded_inspect(a,16,0,0,cell,3) && cell[0] && cell[0]!=other[0]);

    uint64_t n,words;
    char *saved=checkpoint(a,&n);
    const uint64_t b=vloodx_session_seeded_load(ctx,(const uint8_t*)saved,n);
    assert(b && a!=b);
    uint64_t *pa=surface(a,&words),words_b;
    uint64_t *pb=surface(b,&words_b);
    assert(words==words_b && memcmp(pa,pb,words*sizeof *pa)==0);
    free(pa);free(pb);
    assert(!vloodx_session_seeded_create(ctx,7,32,32,32,1,0,0,0,0,0,0));
    p=plan(b,0);
    r=request(b,0,p,"\"bad\"");
    const uint64_t cap=vloodx_seeded_region_switch(b,(const uint8_t*)r,strlen(r),NULL,0);
    assert(cap && cap<16777216);
    uint8_t *buf=malloc((size_t)cap);
    assert(buf && !vloodx_seeded_region_switch(b,(const uint8_t*)r,strlen(r),buf,cap));
    free(buf);free(r);
    uint64_t unchanged_n;
    char *unchanged=checkpoint(b,&unchanged_n);
    assert(unchanged_n==n && memcmp(saved,unchanged,n)==0);
    free(unchanged);
    r=request(b,0,p,page_a);
    travel(b,r);
    free(r);free(p);free(page_a);
    assert(vloodx_seeded_inspect(b,0,0,0,cell,3) && cell[0]==0 && cell[1]==0);
    assert(vloodx_seeded_inspect(b,1,0,0,cell,3) && memcmp(cell,other,sizeof cell)==0);
    assert(vloodx_seeded_availability(a,0,0,0)==5);
    unchanged=checkpoint(a,&unchanged_n);
    assert(unchanged_n==n && memcmp(saved,unchanged,n)==0);
    free(unchanged);free(saved);
    assert(vloodx_session_release(ctx,b));
    assert(!vloodx_seeded_inspect(b,1,0,0,cell,3));
    const uint64_t c=vloodx_session_seeded_create(ctx,849,48,32,33,12,0,0,0,1,1,2);
    assert(c);
    double camera[12]={4.25,4.25,16.25,0,0,-1,0,1,0,60,0,16.25};
    uint64_t pixels[54],oversized[55],meta[5],other_meta[5],hit[6],guard=UINT64_C(0x123456789abcdef0);
    double geometric[5],depth;
    assert(vloodx_seeded_perspective_render(c,3,3,camera,12,&guard,1,meta,5)==54);
    assert(guard==UINT64_C(0x123456789abcdef0));
    assert(vloodx_seeded_perspective_render(c,3,3,camera,12,pixels,54,meta,5)==54);
    oversized[54]=UINT64_C(0x123456789abcdef0);
    assert(vloodx_seeded_perspective_render(c,3,3,camera,12,oversized,55,other_meta,5)==54);
    assert(oversized[54]==UINT64_C(0x123456789abcdef0) && memcmp(pixels,oversized,sizeof pixels)==0 && memcmp(meta,other_meta,sizeof meta)==0);
    assert(!vloodx_seeded_perspective_render_quality_v1(c,3,3,camera,12,1,&guard,1,other_meta,5));
    assert(guard==UINT64_C(0x123456789abcdef0));
    assert(vloodx_seeded_perspective_render_quality_v1(c,3,3,camera,12,2,oversized,54,other_meta,5)==54);
    assert(memcmp(meta,other_meta,sizeof meta)==0);
    for (size_t i=0;i<9;i++) assert(memcmp(pixels+6*i+1,oversized+6*i+1,5*sizeof(uint64_t))==0);
    assert(vloodx_seeded_perspective_pick(c,3,3,camera,12,1,1,hit,6,geometric,5));
    memcpy(&depth,&pixels[28],sizeof depth);
    assert(hit[0]==1 && pixels[25]==1 && pixels[26]==hit[4] && depth==geometric[0]);
    assert(vloodx_seeded_inspect(c,hit[1],hit[2],hit[3],cell,3) && cell[0]==hit[4]);
    double frontier[12]={15.25,4.25,16.25,1,0,0,0,0,1,60,0,8};
    assert(vloodx_seeded_perspective_pick(c,1,1,frontier,12,0,0,hit,6,geometric,5));
    assert(hit[0]==2 && hit[1]==32 && hit[4]==0 && geometric[0]==0.75);
    assert(vloodx_seeded_inspect(c,31,0,0,cell,3) && cell[0]);
    assert(vloodx_seeded_erase(c,31,0,0,cell[0]));
    double vista[12]={15.75,.25,.25,1,0,0,0,0,1,60,0,8};
    uint64_t preview_words[6],preview_meta[6];
    assert(vloodx_seeded_perspective_render_quality_v2(c,1,1,vista,12,6,preview_words,6,preview_meta,6)==6);
    assert(preview_words[1]==3 && preview_words[2]==0 && preview_meta[5]==1);
    assert(vloodx_seeded_perspective_pick(c,1,1,vista,12,0,0,hit,6,geometric,5));
    assert(hit[0]==2 && hit[4]==0 && hit[1]==32);
    /* High-resolution preview selects certified brick skipping. Oversized
       output is the independent no-skip frame/copy oracle. */
    const uint64_t large_words=640*360*6;
    uint64_t *large=malloc(large_words*sizeof *large),*reference=malloc((large_words+1)*sizeof *reference);
    assert(large && reference);
    reference[large_words]=UINT64_C(0x123456789abcdef0);
    uint64_t large_meta[6],ref_meta[6];
    assert(vloodx_seeded_perspective_render_quality_v2(c,640,360,camera,12,6,large,large_words,large_meta,6)==large_words);
    assert(vloodx_seeded_perspective_render_quality_v2(c,640,360,camera,12,6,reference,large_words+1,ref_meta,6)==large_words);
    assert(reference[large_words]==UINT64_C(0x123456789abcdef0) && memcmp(large,reference,large_words*sizeof *large)==0 && memcmp(large_meta,ref_meta,sizeof large_meta)==0);
    const uint64_t rgb_n=640*360*3;
    uint8_t *rgb=malloc(rgb_n),sentinel=123;
    uint64_t rgb_meta[6]={99,99,99,99,99,99};
    assert(rgb);
    assert(vloodx_seeded_perspective_rgb_v1(c,640,360,camera,12,6,&sentinel,1,rgb_meta,6)==rgb_n && sentinel==123 && rgb_meta[0]==99);
    assert(vloodx_seeded_perspective_rgb_v1(c,640,360,camera,12,6,rgb,rgb_n,rgb_meta,6)==rgb_n);
    assert(memcmp(rgb_meta,large_meta,sizeof rgb_meta)==0);
    for(uint64_t i=0;i<rgb_n/3;i++){
        uint64_t color=large[i*6];
        assert(rgb[i*3]==(uint8_t)(color>>16) && rgb[i*3+1]==(uint8_t)(color>>8) && rgb[i*3+2]==(uint8_t)color);
    }
    free(rgb);
    free(large);free(reference);
    /* Full HD selects the coarser certified hierarchy in both output formats. */
    const uint64_t fhd_pixels=1920*1080;
    uint64_t *fhd=malloc(fhd_pixels*6*sizeof *fhd);
    uint8_t *fhd_rgb=malloc(fhd_pixels*3);
    assert(fhd && fhd_rgb);
    assert(vloodx_seeded_perspective_render_quality_v2(c,1920,1080,camera,12,6,fhd,fhd_pixels*6,large_meta,6)==fhd_pixels*6);
    assert(vloodx_seeded_perspective_rgb_v1(c,1920,1080,camera,12,6,fhd_rgb,fhd_pixels*3,rgb_meta,6)==fhd_pixels*3);
    assert(memcmp(large_meta,rgb_meta,sizeof rgb_meta)==0);
    for(uint64_t i=0;i<fhd_pixels;i++){
        uint64_t color=fhd[i*6];
        assert(fhd_rgb[i*3]==(uint8_t)(color>>16) && fhd_rgb[i*3+1]==(uint8_t)(color>>8) && fhd_rgb[i*3+2]==(uint8_t)color);
    }
    /* Memoization is explicit native RGB presentation, not a new tick.
       First two identical requests admit the cache; the third must be
       byte-exact, with metadata unchanged and no short-buffer writes. */
    uint8_t *memo=malloc(fhd_pixels*3);
    uint64_t memo_meta[6]={99,99,99,99,99,99};
    assert(memo);
    sentinel=123;
    assert(vloodx_seeded_perspective_rgb_memoized_v1(c,1920,1080,camera,12,6,&sentinel,1,memo_meta,6)==fhd_pixels*3);
    assert(sentinel==123 && memo_meta[0]==99);
    for(int i=0;i<3;i++){
        memset(memo,0xa5,fhd_pixels*3);
        assert(vloodx_seeded_perspective_rgb_memoized_v1(c,1920,1080,camera,12,6,memo,fhd_pixels*3,memo_meta,6)==fhd_pixels*3);
        assert(memcmp(memo,fhd_rgb,fhd_pixels*3)==0 && memcmp(memo_meta,rgb_meta,sizeof memo_meta)==0);
    }
    free(memo);
    free(fhd);free(fhd_rgb);
    double tilecam[12]={-8,8,12,1,0,-.35,0,0,1,65,.05,40};
    uint64_t refused_words[54],refused_meta[6];
    for(size_t i=0;i<54;i++) refused_words[i]=UINT64_C(0xabc);
    for(size_t i=0;i<6;i++) refused_meta[i]=UINT64_C(0xdef);
    assert(!vloodx_seeded_perspective_tiles_v1(c,3,3,tilecam,12,2,refused_words,54,refused_meta,6));
    for(size_t i=0;i<54;i++) assert(refused_words[i]==UINT64_C(0xabc));
    for(size_t i=0;i<6;i++) assert(refused_meta[i]==UINT64_C(0xdef));
    assert(vloodx_session_release(ctx,c));
    const uint64_t finite=vloodx_session_seeded_create_versioned(ctx,2,849,32,32,32,8,0,0,0,1,1,1);
    assert(finite);
    uint64_t finite_before_n,finite_after_n;
    char *finite_before=checkpoint(finite,&finite_before_n);
    const size_t tile_n=97*61*6;
    uint64_t *tile=malloc(tile_n*sizeof *tile),*tile_ref=malloc(tile_n*sizeof *tile_ref);
    assert(tile && tile_ref);
    assert(vloodx_seeded_perspective_tiles_v1(finite,97,61,tilecam,12,2,&guard,1,refused_meta,6)==tile_n);
    assert(guard==UINT64_C(0x123456789abcdef0) && refused_meta[0]==UINT64_C(0xdef));
    for(int i=0;i<2;i++){
        if(i){tilecam[0]=8;tilecam[1]=8;tilecam[2]=15.5;tilecam[5]=-.45;}
        assert(vloodx_seeded_perspective_tiles_v1(finite,97,61,tilecam,12,2,tile,tile_n,refused_meta,6)==tile_n);
        assert(vloodx_seeded_perspective_render_quality_v2(finite,97,61,tilecam,12,2,tile_ref,tile_n,large_meta,6)==tile_n);
        assert(memcmp(tile,tile_ref,tile_n*sizeof *tile)==0 && memcmp(refused_meta,large_meta,sizeof large_meta)==0);
    }
    char *finite_after=checkpoint(finite,&finite_after_n);
    assert(finite_before_n==finite_after_n && memcmp(finite_before,finite_after,finite_before_n)==0);
    free(tile);free(tile_ref);free(finite_before);free(finite_after);
    assert(vloodx_session_release(ctx,finite));
    const uint64_t top=vloodx_seeded_genesis_height_versioned(2,849,131072,131072,512,65536,65536);
    const uint64_t cz=(top+6)/16,z0=(cz>2?cz:2)-2;
    const uint64_t streamed=vloodx_session_seeded_create_versioned(ctx,2,849,131072,131072,512,16,4095,4095,z0,4096,4096,z0+3);
    assert(streamed);
    double streamcam[12]={32768,32768,top*.5+3,.764,-.55,-.14,0,0,1,65,.05,45};
    const size_t stream_n=97*61*6;
    uint64_t *stream_words=malloc(stream_n*sizeof *stream_words),*stream_ref=malloc(stream_n*sizeof *stream_ref);
    uint64_t stream_meta[6],stream_ref_meta[6];
    assert(stream_words && stream_ref);
    uint64_t scp_n,scp_after_n;
    char *scp=checkpoint(streamed,&scp_n);
    for(uint32_t flags=2;flags<=6;flags+=4){
        assert(vloodx_seeded_perspective_window_tiles_v1(streamed,97,61,streamcam,12,flags,stream_words,stream_n,stream_meta,6)==stream_n);
        assert(vloodx_seeded_perspective_render_quality_v2(streamed,97,61,streamcam,12,flags,stream_ref,stream_n,stream_ref_meta,6)==stream_n);
        assert(memcmp(stream_words,stream_ref,stream_n*sizeof *stream_words)==0 && memcmp(stream_meta,stream_ref_meta,sizeof stream_meta)==0);
    }
    /* Actual full-HD perspective inside a known resident air window:
       RGB optimized tiles must match the independent owner/depth words. */
    uint64_t *stream_full=malloc(fhd_pixels*6*sizeof *stream_full);
    uint8_t *stream_rgb=malloc(fhd_pixels*3);
    assert(stream_full && stream_rgb);
    const uint64_t rgb_ctx=vloodx_session_create(1,262144);
    assert(rgb_ctx);
    const uint64_t stream_rgb_world=vloodx_session_seeded_load(rgb_ctx,(const uint8_t*)scp,scp_n);
    assert(stream_rgb_world);
    for (int i=0;i<2;i++){
        if(i){streamcam[0]+=.18;streamcam[1]+=.08;streamcam[3]=.99;streamcam[4]=.05;streamcam[5]=-.05;streamcam[11]=30;}
        assert(vloodx_seeded_perspective_window_tiles_v1(streamed,1920,1080,streamcam,12,6,stream_full,fhd_pixels*6,stream_meta,6)==fhd_pixels*6);
        assert(vloodx_seeded_perspective_rgb_v1(stream_rgb_world,1920,1080,streamcam,12,6,stream_rgb,fhd_pixels*3,stream_ref_meta,6)==fhd_pixels*3);
        assert(memcmp(stream_meta,stream_ref_meta,sizeof stream_meta)==0 && stream_meta[3]>0 && stream_meta[5]>0);
        for (uint64_t j=0;j<fhd_pixels;j++){
            uint64_t color=stream_full[j*6];
            assert(stream_rgb[j*3]==(uint8_t)(color>>16) && stream_rgb[j*3+1]==(uint8_t)(color>>8) && stream_rgb[j*3+2]==(uint8_t)color);
        }
    }
    uint64_t rgb_cp_n;
    char *rgb_cp=checkpoint(stream_rgb_world,&rgb_cp_n);
    assert(scp_n==rgb_cp_n && memcmp(scp,rgb_cp,scp_n)==0);
    free(rgb_cp);assert(vloodx_session_release(rgb_ctx,stream_rgb_world));
    assert(vloodx_session_destroy(rgb_ctx));
    free(stream_full);free(stream_rgb);
    char *scp_after=checkpoint(streamed,&scp_after_n);
    assert(scp_n==scp_after_n && memcmp(scp,scp_after,scp_n)==0);
    free(scp);free(scp_after);free(stream_words);free(stream_ref);
    assert(vloodx_session_release(ctx,streamed));
    const uint64_t walker=vloodx_session_seeded_create(ctx,7,32,16,16,2,0,0,0,0,0,0);
    assert(walker);
    for (uint64_t z=1;z<16;z++) for(uint64_t y=0;y<16;y++) for(uint64_t x=0;x<16;x++) {
        assert(vloodx_seeded_inspect(walker,x,y,z,cell,3));
        if(cell[0]) assert(vloodx_seeded_erase(walker,x,y,z,cell[0]));
    }
    double state[8]={1.25,2.25,1.5,0,0,0,0,0},next[8],short_state=71.0;
    assert(vloodx_seeded_player_probe(walker,state[0],state[1],state[2])==1);
    assert(!vloodx_seeded_player_step(walker,state,8,0,0,0,0,&short_state,1) && short_state==71.0);
    uint64_t walk_size;
    char *walk_before=checkpoint(walker,&walk_size);
    for(int i=0;i<120;i++){
        assert(vloodx_seeded_player_step(walker,state,8,0,0,0,0,next,8));
        memcpy(state,next,sizeof state);
    }
    assert(state[6]==1.0 && state[2]>=.5 && state[2]<.500001);
    assert(vloodx_seeded_player_step(walker,state,8,0,0,1,0,next,8) && next[2]>state[2] && next[5]>0.0);
    char *walk_after=checkpoint(walker,&unchanged_n);
    assert(unchanged_n==walk_size && memcmp(walk_before,walk_after,walk_size)==0);
    assert(!vloodx_seeded_player_put(walker,state[0],state[1],state[2],2,4,1,1));
    assert(!vloodx_seeded_player_put(walker,state[0],state[1],state[2],16,4,1,1));
    char *refused=checkpoint(walker,&unchanged_n);
    assert(unchanged_n==walk_size && memcmp(walk_before,refused,walk_size)==0);
    free(refused);
    assert(vloodx_seeded_player_put(walker,state[0],state[1],state[2],4,4,1,1));
    assert(vloodx_seeded_inspect(walker,4,4,1,cell,3) && cell[0] && cell[1]==1);
    assert(vloodx_seeded_player_probe(walker,state[0],state[1],state[2])==1);
    free(walk_before);free(walk_after);
    assert(vloodx_session_destroy(ctx));
    assert(!vloodx_seeded_inspect(a,16,0,0,cell,3));
    blood_thread_leave();
    puts("PASS external C seeded world: durable travel, stable IDs, exact surfaces and camera ownership, atomic short output and managed ownership.");
    return 0;
}
