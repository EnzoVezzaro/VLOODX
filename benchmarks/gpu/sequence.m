// Real SDK frames. Run each variant as a fresh process. No independent simulation.
#import "metal_host.h"

static int sequence(NSString *mode, NSString *length, NSString *fixture, NSString *file) {
    BOOL rain=[fixture isEqual:@"rain"];
    BOOL cpu=[mode isEqual:@"cpu"];
    BOOL direct=[mode isEqual:@"direct"];
    BOOL display=direct || [mode isEqual:@"display"];
    BOOL restore=[length isEqual:@"restore"];
    BOOL warm=[length isEqual:@"warm"];
    if ((!rain && ![fixture isEqual:@"grid"]) || (!cpu && !display && ![mode isEqual:@"verify"]) ||
        (!warm && !restore && ![length isEqual:@"cold"] && ![length isEqual:@"short"]) ||
        (rain && restore)) return 2;
    unsigned w=rain ? 1920 : 322, h=rain ? 1080 : 240;
    size_t n=(size_t)w*h;
    NSMutableData *buffer=[NSMutableData dataWithLength:n*sizeof(uint64_t)];
    uint64_t *pixels=buffer.mutableBytes;
    uint64_t world=0;
    if (restore) {
        NSData *data=[NSData dataWithContentsOfFile:file options:NSDataReadingMappedIfSafe error:nil];
        if (!data.length || data.length>4*1024*1024) return 2;
        world=vloodx_world_load_checkpoint(data.bytes,data.length);
    } else if (rain) {
        world=vloodx_world_create_scenario(13);
        if (world && !vloodx_world_weather_start(world,3)) { vloodx_world_destroy(world); return 1; }
    } else {
        world=vloodx_world_create(8,8,8);
        if (world) {
            for (int x=0;x<8;x++) for (int y=0;y<8;y++)
                if (!vloodx_world_put(world,x,y,0,1)) { vloodx_world_destroy(world); return 1; }
            if (!vloodx_world_put(world,4,4,5,2)) { vloodx_world_destroy(world); return 1; }
        }
    }
    if (!world) return 1;
    NSWindow *window=display ? openWindow(w,h) : nil;
    id<MTLDevice> device=cpu ? nil : MTLCreateSystemDefaultDevice();
    VloodxPresenter *host=nil;
    BOOL ok=!display || window;
    if (!ok) report(@{@"accepted":@NO, @"error_stage":@"window_or_host"});
    unsigned frames=warm ? 300 : [length isEqual:@"short"] ? 6 : 1;
    double previous=0;
    for (unsigned i=0;ok && i<frames;i++) @autoreleasepool {
        uint64_t tick=vloodx_world_tick(world);
        double t0=CACurrentMediaTime();
        if (!vloodx_world_step(world,1)) { ok=NO; break; }
        double t1=CACurrentMediaTime();
        if (vloodx_world_render_pixels(world,w,h,0,rain?8:1,rain?1250:1000,0,0,1,pixels,n)!=n) {
            ok=NO; break;
        }
        double t2=CACurrentMediaTime();
        NSMutableDictionary *r=[NSMutableDictionary dictionary];
        if (!host) host=[[VloodxPresenter alloc] initWithView:window.contentView device:device
            width:w height:h options:cpu ? VloodxCPUOnly : VloodxMetalStrict];
        ok=[host submit:pixels count:n serial:i+1 verify:!cpu && !direct report:r];
        double t3=CACurrentMediaTime();
        r[@"tick"]=@(vloodx_world_tick(world));
        r[@"model_ns"]=@((t1-t0)*1e9);
        r[@"native_raster_ns"]=@((t2-t1)*1e9);
        r[@"sink_wall_ns"]=@((t3-t2)*1e9);
        r[@"host_elapsed_ns"]=@((t3-t0)*1e9);
        r[@"warmup"]=@(warm && i<60);
        r[@"packed_sha256"]=digest(pixels,n*sizeof *pixels);
        r[@"device"]=device.name ?: [NSNull null];
        ok=ok && vloodx_world_tick(world)==tick+1 && ![r[@"fallback"] boolValue] &&
           (cpu || (direct ? [r[@"command_completed"] boolValue] && [r[@"readback_bytes"] unsignedLongLongValue]==0 : [r[@"verified_pixels"] unsignedLongLongValue]==n));
        if (display) {
            double stamp=[r[@"presented_time_s"] doubleValue];
            ok=ok && stamp>previous && [r[@"presented"] boolValue];
            if (previous>0) r[@"present_interval_ns"]=@((stamp-previous)*1e9);
            previous=stamp;
        }
        if (!rain) {
            NSData *state=checkpoint(world);
            uint64_t idValue=vloodx_world_id(world,0,0,0);
            ok=ok && state && idValue;
            if (state) r[@"checkpoint_sha256"]=digest(state.bytes,state.length);
            r[@"floor_id"]=@(idValue);
            if (ok && i==0 && !restore && !warm) ok=[state writeToFile:file atomically:YES];
        }
        r[@"accepted"]=@(ok);
        report(r);
        fflush(stdout);
    }
    [window orderOut:nil];
    vloodx_world_destroy(world);
    return ok ? 0 : 1;
}

int main(int argc,char **argv) {
    @autoreleasepool {
        if (argc!=5 || blood_thread_enter()!=0) return 2;
        int result=sequence(@(argv[1]),@(argv[2]),@(argv[3]),@(argv[4]));
        blood_thread_leave();
        return result;
    }
}
