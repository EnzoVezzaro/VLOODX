// Standalone SDK client. The registered thread alone owns the Blood world.
// Main consumes immutable packed snapshots. No window or device for cpu.
#import "metal_host.h"
#import "VloodxFrameClock.h"
#include <stdatomic.h>
#include <time.h>
#include <unistd.h>

static atomic_bool stopped;
static atomic_uint pending;
static BOOL finished; // main only
static uint64_t retired;
static NSData *displayed;
static uint64_t now(void) { return clock_gettime_nsec_np(CLOCK_MONOTONIC_RAW); }

static void fail(NSString *stage) {
    atomic_store(&stopped,true);
    dispatch_async(dispatch_get_main_queue(), ^{
        report(@{@"error_stage":stage ?: @"unknown",@"accepted":@NO});
    });
}

static void consume(VloodxPresenter *sink, NSData *packed, NSMutableDictionary *row,
                    BOOL verify, BOOL display, dispatch_group_t group) {
    uint64_t serial=[row[@"serial"] unsignedLongLongValue];
    row[@"main_time_s"]=@(CACurrentMediaTime());
    row[@"queue_ns"]=@(now()-[row[@"ready_ns"] unsignedLongLongValue]);
    void (^finish)(NSDictionary *,NSData *)=^(NSDictionary *receipt,NSData *frame) {
        [row addEntriesFromDictionary:receipt];
        row[@"receipt_ns"]=@(now());
        if ([receipt[@"presented"] boolValue])
            row[@"sample_to_present_ns"]=@(([receipt[@"presented_time_s"] doubleValue]-
                [row[@"sample_time_s"] doubleValue])*1e9);
        BOOL ok=!receipt[@"error_stage"] && serial==retired+1 && frame==packed &&
            (!display || [receipt[@"presented"] boolValue]) &&
            (!verify || [receipt[@"verified_pixels"] unsignedLongLongValue]==frame.length/8);
        if (ok) {
            retired=serial;
            if (display) displayed=frame;
        } else atomic_store(&stopped,true);
        row[@"accepted"]=@(ok);
        report(row);
        atomic_fetch_sub(&pending,1);
        dispatch_group_leave(group);
    };
    if (atomic_load(&stopped)) { finish(@{@"error_stage":@"cancelled"},packed); return; }
    if (!sink) { finish(@{@"backend":@"cpu",@"presented":@NO},packed); return; }
    NSMutableDictionary *error=[NSMutableDictionary dictionary];
    if (![sink enqueue:packed serial:serial verify:verify report:error completion:finish])
        finish(error,packed);
}

static uint64_t createWorld(NSString *fixture) {
    if ([fixture isEqual:@"pond"]) {
        uint64_t world=vloodx_world_create(24,24,3);
        if (!world) return 0;
        for (int x=0;x<24;x++) for (int y=0;y<24;y++)
            if (!vloodx_world_put(world,x,y,0,1) || !vloodx_world_put(world,x,y,1,3)) {
                vloodx_world_destroy(world);
                return 0;
            }
        return world;
    }
    if ([fixture isEqual:@"grid"]) {
        uint64_t world=vloodx_world_create(8,8,8);
        if (!world) return 0;
        for (int x=0;x<8;x++) for (int y=0;y<8;y++)
            if (!vloodx_world_put(world,x,y,0,1)) goto invalid;
        if (vloodx_world_put(world,4,4,5,2)) return world;
invalid:
        vloodx_world_destroy(world);
        return 0;
    }
    BOOL wet=[fixture isEqual:@"wet"];
    uint64_t world=vloodx_world_create_scenario(wet ? 18 : 13);
    if (!world) return 0;
    if (wet ? vloodx_world_resize_blocks(world,1000) : vloodx_world_weather_start(world,3))
        return world;
    vloodx_world_destroy(world);
    return 0;
}

static void produce(VloodxPresenter *sink, dispatch_group_t group, NSString *fixture,
                    unsigned w,unsigned h,unsigned frames,BOOL parallel,BOOL requirePool,
                    BOOL parity,BOOL verify,BOOL display) {
    if (blood_thread_enter()!=0) { fail(@"thread"); return; }
    uint64_t world=createWorld(fixture);
    uint64_t reference=parity ? createWorld(fixture) : 0;
    uint64_t hz=world ? vloodx_world_model_hz(world) : 0;
    if ((parity && !reference) || !hz || hz>1000000) { fail(@"world_or_clock"); goto cleanup; }
    VXFrameClock clock={.modelHz=(uint32_t)hz,.cameraHz=120};
    uint64_t start=now(), serial=0, modelCost=0;
    size_t n=(size_t)w*h;
    BOOL rain=[fixture isEqual:@"rain"];
    BOOL grid=[fixture isEqual:@"grid"] || [fixture isEqual:@"pond"];
    while (serial<frames && !atomic_load(&stopped)) @autoreleasepool {
        uint64_t elapsed=now()-start;
        uint32_t steps=vx_steps(clock,elapsed);
        if (steps) {
            uint64_t before=now();
            if (!vloodx_world_step(world,steps) || (parity && !vloodx_world_step(reference,steps))) { fail(@"step"); break; }
            modelCost+=now()-before;
            clock.tick+=steps;
            if (vloodx_world_tick(world)!=clock.tick) { fail(@"tick"); break; }
        }
        elapsed=now()-start;
        if (elapsed>120ull*NSEC_PER_SEC) { fail(@"producer_timeout"); break; }
        if (vx_steps(clock,elapsed)) {
            if (vx_due(elapsed,clock.modelHz)-clock.tick>hz) { fail(@"model_overrun"); break; }
            continue;
        }
        if (!vx_sample(&clock,elapsed,atomic_load(&pending)<2)) {
            usleep(300);
            continue;
        }
        uint64_t sample=now();
        double sampleTime=CACurrentMediaTime();
        int pan=(int)(clock.nextCamera-1)%64;
        if (pan>32) pan=64-pan;

        uint64_t *pixels=malloc(n*sizeof(*pixels));
        if (!pixels) { fail(@"allocation"); break; }
        NSData *packed=[NSData dataWithBytesNoCopy:pixels length:n*8 freeWhenDone:YES];
        uint64_t meta[4]={1,0,clock.tick,0};
        unsigned detail=rain ? 8 : 1, zoom=rain ? 1250 : 1000;
        uint64_t begin=now();
        uint64_t count=parallel ?
            vloodx_world_render_pixels_parallel(world,w,h,0,detail,zoom,pan,0,1,pixels,n,meta,4) :
            vloodx_world_render_pixels(world,w,h,0,detail,zoom,pan,0,1,pixels,n);
        uint64_t end=now();
        if (count!=n || !meta[0] || meta[2]!=clock.tick || vloodx_world_tick(world)!=clock.tick) {
            fail(@"raster_or_tick"); break;
        }
        if (requirePool && meta[0]<2) { fail(@"single_worker"); break; }
        NSMutableDictionary *row=[@{@"serial":@(++serial),@"model_hz":@(hz),@"tick":@(clock.tick),
            @"camera_index":@(clock.nextCamera-1),@"missed_camera":@(clock.missed),@"pan":@(pan),
            @"sample_ns":@(sample),@"sample_time_s":@(sampleTime),@"elapsed_ns":@(elapsed),@"model_ns":@(modelCost),
            @"raster_ns":@(end-begin),@"workers":@(meta[0]),@"parallel_api":@(parallel),
            @"internal_ns":@(meta[1]),@"faces":@(meta[3]),
            @"tick_debt_after_render":@(vx_due(end-start,clock.modelHz)-clock.tick)} mutableCopy];
        modelCost=0;
        if (parity) {
            NSMutableData *ref=[NSMutableData dataWithLength:n*8];
            NSData *state=grid ? checkpoint(world) : nil;
            if (vloodx_world_render_pixels(reference,w,h,0,detail,zoom,pan,0,1,ref.mutableBytes,n)!=n ||
                ![packed isEqual:ref] || (grid && ![state isEqual:checkpoint(reference)])) {
                fail(@"packed_or_checkpoint"); break;
            }
            if (grid) {
                uint64_t floor=vloodx_world_id(world,0,0,0);
                if (!floor || floor!=vloodx_world_id(reference,0,0,0)) { fail(@"owner"); break; }
                row[@"floor_id"]=@(floor);
                row[@"checkpoint_sha256"]=digest(state.bytes,state.length);
            }
            row[@"packed_sha256"]=digest(pixels,n*8);
        }
        row[@"ready_ns"]=@(now());
        dispatch_group_enter(group);
        row[@"outstanding"]=@(atomic_fetch_add(&pending,1)+1);
        dispatch_async(dispatch_get_main_queue(), ^{
            consume(sink,packed,row,verify,display,group);
        });
    }
cleanup:
    if (reference && !vloodx_world_destroy(reference)) fail(@"reference_destroy");
    if (world && !vloodx_world_destroy(world)) fail(@"destroy");
    blood_thread_leave();
}

int main(int argc,char **argv) { @autoreleasepool {
    if (argc!=6) return 2;
    NSString *mode=@(argv[1]), *fixture=@(argv[2]), *path=@(argv[3]);
    BOOL cpu=[mode isEqual:@"cpu"], verify=[mode isEqual:@"verify"] || [mode isEqual:@"checked"];
    BOOL display=[mode isEqual:@"display"] || [mode isEqual:@"checked"];
    BOOL grid=[fixture isEqual:@"grid"], requirePool=[path isEqual:@"required"];
    BOOL parallel=requirePool || [path isEqual:@"parallel"];
    BOOL parity=!strcmp(argv[5],"parity");
    int frames=atoi(argv[4]);
    BOOL pond=[fixture isEqual:@"pond"];
    if ((!cpu && !verify && !display) || (!parallel && ![path isEqual:@"scalar"]) ||
        (!grid && !pond && ![fixture isEqual:@"wet"] && ![fixture isEqual:@"rain"]) ||
        frames<1 || frames>3600 || (!parity && strcmp(argv[5],"live"))) return 2;
    unsigned w=grid ? 322 : pond ? 512 : 1920,h=grid ? 240 : pond ? 512 : 1080;
    NSWindow *window=display ? openWindow(w,h) : nil;
    if (display && !window) return 1;
    VloodxPresenter *sink=cpu ? nil : [[VloodxPresenter alloc] initWithView:window.contentView
        device:MTLCreateSystemDefaultDevice() width:w height:h options:VloodxMetalStrict];
    if (!cpu && !sink) return 1;
    dispatch_group_t group=dispatch_group_create();
    dispatch_group_enter(group);
    [NSThread detachNewThreadWithBlock:^{ @autoreleasepool {
        produce(sink,group,fixture,w,h,frames,parallel,requirePool,parity,verify,display);
        dispatch_group_leave(group);
    }}];
    dispatch_group_notify(group,dispatch_get_main_queue(),^{ finished=YES; });
    while (!finished) @autoreleasepool {
        if (display) {
            NSEvent *e=[NSApp nextEventMatchingMask:NSEventMaskAny
                untilDate:[NSDate dateWithTimeIntervalSinceNow:0.002] inMode:NSDefaultRunLoopMode dequeue:YES];
            if (e) [NSApp sendEvent:e];
            [NSApp updateWindows];
        } else CFRunLoopRunInMode(kCFRunLoopDefaultMode,0.005,true);
    }
    [window orderOut:nil];
    return atomic_load(&stopped) || retired!=(unsigned)frames || atomic_load(&pending) ? 1 : 0;
}}
