#import "metal_host.h"
int main(int argc,char **argv) {
    @autoreleasepool {
        NSString *mode=argc==1 ? @"--cpu" : [NSString stringWithUTF8String:argv[1]];
        BOOL allow=argc==3 && !strcmp(argv[2],"--allow-cpu-fallback");
        if ((argc>2 && !allow) || ![@[@"--cpu",@"--probe",@"--verify",@"--present",@"--test-loss"] containsObject:mode]) return 2;
        BOOL cpu=[mode isEqual:@"--cpu"], display=[mode isEqual:@"--present"];
        BOOL query=!cpu && ![mode isEqual:@"--test-loss"];
        id<MTLDevice> device=!query ? nil : MTLCreateSystemDefaultDevice();
        NSMutableDictionary *info=[@{@"mode":mode,@"backend":@"native-cpu",
            @"device_queried":@(query),@"device":device.name ?: [NSNull null],
            @"command_completed":@NO,@"presented":@NO,@"qualified":@NO} mutableCopy];
        if (device) {
            info[@"mac2"]=@([device supportsFamily:MTLGPUFamilyMac2]);
            info[@"unified_memory"]=@(device.hasUnifiedMemory);
            info[@"max_buffer_bytes"]=@(device.maxBufferLength);
            info[@"registry_id"]=@(device.registryID);
        }
        if ([mode isEqual:@"--probe"]) { report(info); return device ? 0 : 3; }
        if (blood_thread_enter()!=0) return 1;
        uint64_t world=vloodx_world_create(8,8,8);
        enum { W=322,H=240,N=W*H };
        uint64_t *frame=calloc(N,sizeof *frame), *again=calloc(N,sizeof *again);
        int result=1;
        if (world && frame && again) {
            BOOL ok=YES;
            for(int x=0;x<8;x++) for(int y=0;y<8;y++) ok &= vloodx_world_put(world,x,y,0,1)==1;
            if (ok && vloodx_world_put(world,4,4,5,2) && vloodx_world_step(world,1) &&
                vloodx_world_render_pixels(world,W,H,0,1,1000,0,0,1,frame,N)==N) {
                uint64_t tick=vloodx_world_tick(world);
                NSString *hash=digest(frame,N*sizeof *frame);
                NSData *before=checkpoint(world);
                if (before) info[@"checkpoint_sha256"]=digest(before.bytes,before.length);
                unsigned visible=0;
                for (unsigned i=0;i<N;i++) if (frame[i]>>24) visible++;
                info[@"tick"]=@(tick);
                info[@"owned_pixels"]=@(visible);
                info[@"packed_sha256"]=hash;
                BOOL loss=[mode isEqual:@"--test-loss"];
                NSWindow *window=display ? openWindow(W,H) : nil;
                if (display && !window) {
                    info[@"backend"]=@"failed";
                    info[@"error_stage"]=@"window";
                    report(info);
                    result=3;
                    goto cleanup;
                }
                VloodxPresenter *host=[[VloodxPresenter alloc] initWithView:window.contentView
                    device:loss ? nil : device width:W height:H options:cpu ? VloodxCPUOnly : (allow ? VloodxAllowCPUFallback : VloodxMetalStrict)];
                NSMutableDictionary *receipt=[NSMutableDictionary dictionary];
                BOOL accepted=[host submit:frame count:N serial:1 verify:YES report:receipt];
                [info addEntriesFromDictionary:receipt];
                BOOL copied=accepted && [info[@"backend"] hasPrefix:@"metal-"];
                if (copied) {
                    info[@"backend"]=display ? @"metal-display" : @"metal-offscreen";
                    info[@"presented"]=@(display);
                }
                BOOL intact=visible && tick==1 && [hash isEqual:digest(frame,N*sizeof *frame)] &&
                    vloodx_world_render_pixels(world,W,H,0,1,1000,0,0,1,again,N)==N &&
                    !memcmp(frame,again,N*sizeof *frame) && tick==vloodx_world_tick(world) &&
                    [before isEqual:checkpoint(world)];
                info[@"native_frame_intact"]=@(intact);
                info[@"fallback_enabled"]=@(allow);
                NSMutableDictionary *invalid=[NSMutableDictionary dictionary];
                BOOL bounds=!accepted || ( ![host submit:frame count:N-1 serial:2 verify:NO report:invalid]
                    && ![host submit:frame count:N serial:1 verify:NO report:invalid]);
                [window orderOut:nil];
                result=(!intact || !bounds) ? 1 : (accepted && (cpu || copied || allow) ? 0 : 3);
                report(info);
            }
        }
cleanup:
        if (world) vloodx_world_destroy(world);
        free(frame);
        free(again);
        blood_thread_leave();
        return result;
    }
}
