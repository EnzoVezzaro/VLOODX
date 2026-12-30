// Optional macOS SDK consumer. One synchronous frame in flight, no shaders.
#import <AppKit/AppKit.h>
#import <QuartzCore/CAMetalLayer.h>
#import <QuartzCore/CATransaction.h>
#import <Metal/Metal.h>
#import <CommonCrypto/CommonDigest.h>
#include "vloodx-sdk.h"

static NSString *digest(const void *bytes, size_t length) {
    unsigned char hash[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256(bytes, (CC_LONG)length, hash);
    NSMutableString *s = [NSMutableString string];
    for (unsigned i=0; i<sizeof hash; i++) [s appendFormat:@"%02x", hash[i]];
    return s;
}

static NSData *checkpoint(uint64_t world) {
    uint64_t n=vloodx_world_save_checkpoint(world,NULL,0);
    if (!n || n>4*1024*1024) return nil;
    NSMutableData *data=[NSMutableData dataWithLength:n];
    return vloodx_world_save_checkpoint(world,data.mutableBytes,n)==n ? data : nil;
}

static void report(NSDictionary *record) {
    NSData *data = [NSJSONSerialization dataWithJSONObject:record options:NSJSONWritingSortedKeys error:nil];
    fwrite(data.bytes,1,data.length,stdout);
    puts("");
}

// The caller retains the complete immutable SDK frame for picking and fallback.
// A failed copy never reaches present. No asynchronous reuse of a busy texture.
static BOOL transfer(id<MTLDevice> device, const uint64_t *pixels, size_t count,
                     unsigned w, unsigned h, BOOL display, NSMutableDictionary *info) {
    if (!device || !pixels || w<96 || h<96 || w>1920 || h>1280 ||
        count!=(size_t)w*h || count>2073600) return NO;
    id<MTLCommandQueue> queue = [device newCommandQueue];
    size_t pitch = (4*w+255)&~(size_t)255;
    size_t bytes = pitch*h;
    id<MTLBuffer> upload = [device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    id<MTLBuffer> readback = [device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    if (!queue || !upload || !readback) return NO;
    for (unsigned y=0; y<h; y++) {
        uint32_t *row = (uint32_t *)((unsigned char *)upload.contents+y*pitch);
        for (unsigned x=0; x<w; x++) row[x]=0xff000000u|(pixels[y*w+x]&0xffffffu);
    }
    id<MTLTexture> texture;
    id<CAMetalDrawable> drawable = nil;
    NSWindow * __attribute__((objc_precise_lifetime)) window = nil;
    if (display) {
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
        [NSApp finishLaunching];
        NSScreen *screen = NSScreen.mainScreen;
        if (!screen) return NO;
        CGFloat scale = screen.backingScaleFactor;
        window = [[NSWindow alloc] initWithContentRect:NSMakeRect(40,40,w/scale,h/scale)
            styleMask:NSWindowStyleMaskTitled backing:NSBackingStoreBuffered defer:NO screen:screen];
        window.title=@"Vloodx SDK • Metal";
        CAMetalLayer *layer = [CAMetalLayer layer];
        layer.device = device;
        layer.pixelFormat = MTLPixelFormatBGRA8Unorm;
        layer.framebufferOnly = NO;
        layer.contentsScale = scale;
        layer.frame = window.contentView.bounds;
        window.contentView.wantsLayer = YES;
        [window.contentView.layer addSublayer:layer];
        layer.drawableSize = CGSizeMake(w,h);
        window.collectionBehavior=NSWindowCollectionBehaviorMoveToActiveSpace |
            NSWindowCollectionBehaviorFullScreenAuxiliary;
        [window center];
        [window orderFrontRegardless];
        [window displayIfNeeded];
        [CATransaction flush];
        NSDate *deadline=[NSDate dateWithTimeIntervalSinceNow:0.15];
        while (deadline.timeIntervalSinceNow>0) {
            NSEvent *event=[NSApp nextEventMatchingMask:NSEventMaskAny untilDate:deadline
                inMode:NSDefaultRunLoopMode dequeue:YES];
            if (event) [NSApp sendEvent:event];
            [NSApp updateWindows];
        }
        info[@"visible"]=@((window.occlusionState & NSWindowOcclusionStateVisible)!=0);
        drawable = [layer nextDrawable];
        texture = drawable.texture;
    } else {
        MTLTextureDescriptor *desc = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:
            MTLPixelFormatBGRA8Unorm width:w height:h mipmapped:NO];
        desc.storageMode = MTLStorageModePrivate;
        texture = [device newTextureWithDescriptor:desc];
    }
    if (!texture || texture.width!=w || texture.height!=h) return NO;
    id<MTLCommandBuffer> command = [queue commandBuffer];
    id<MTLBlitCommandEncoder> encoder = [command blitCommandEncoder];
    if (!encoder) return NO;
    MTLSize size = MTLSizeMake(w,h,1);
    MTLOrigin origin = MTLOriginMake(0,0,0);
    [encoder copyFromBuffer:upload sourceOffset:0 sourceBytesPerRow:pitch sourceBytesPerImage:bytes
        sourceSize:size toTexture:texture destinationSlice:0 destinationLevel:0 destinationOrigin:origin];
    [encoder copyFromTexture:texture sourceSlice:0 sourceLevel:0 sourceOrigin:origin sourceSize:size
        toBuffer:readback destinationOffset:0 destinationBytesPerRow:pitch destinationBytesPerImage:bytes];
    [encoder endEncoding];
    [command commit];
    [command waitUntilCompleted];
    if (command.status!=MTLCommandBufferStatusCompleted) return NO;
    info[@"command_completed"]=@YES;
    info[@"row_pitch"]=@(pitch);
    info[@"payload_bytes_each_way"]=@(4*count);
    for (unsigned y=0; y<h; y++) {
        const uint8_t *row=(const uint8_t *)readback.contents+y*pitch;
        for (unsigned x=0; x<w; x++) {
            uint64_t p=pixels[y*w+x];
            if (row[4*x]!=(uint8_t)p || row[4*x+1]!=(uint8_t)(p>>8) ||
                row[4*x+2]!=(uint8_t)(p>>16) || row[4*x+3]!=255) return NO;
        }
    }
    info[@"verified_pixels"]=@(count);
    if (display) {
        dispatch_semaphore_t signal=dispatch_semaphore_create(0);
        __block double timestamp=0;
        [drawable addPresentedHandler:^(id<MTLDrawable> item) {
            timestamp=item.presentedTime;
            dispatch_semaphore_signal(signal);
        }];
        [drawable present];
        [CATransaction flush];
        double end=CACurrentMediaTime()+1;
        while (dispatch_semaphore_wait(signal,DISPATCH_TIME_NOW)!=0) {
            if (CACurrentMediaTime()>=end) return NO;
            [NSRunLoop.currentRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:0.01]];
        }
        info[@"presented_time_s"]=@(timestamp);
        [window orderOut:nil];
        if (!(timestamp>0) || ![info[@"visible"] boolValue]) return NO;
    }
    return YES;
}

int main(int argc,char **argv) {
    @autoreleasepool {
        NSString *mode=argc==1 ? @"--cpu" : [NSString stringWithUTF8String:argv[1]];
        if (argc>2 || ![@[@"--cpu",@"--probe",@"--verify",@"--present",@"--test-loss"] containsObject:mode]) return 2;
        BOOL cpu=[mode isEqual:@"--cpu"], display=[mode isEqual:@"--present"];
        id<MTLDevice> device=cpu ? nil : MTLCreateSystemDefaultDevice();
        NSMutableDictionary *info=[@{@"mode":mode,@"backend":@"native-cpu",
            @"device_queried":@(!cpu),@"device":device.name ?: [NSNull null],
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
                BOOL copied=!cpu && transfer(loss ? nil : device,frame,N,W,H,display,info);
                if (copied) {
                    info[@"backend"]=display ? @"metal-display" : @"metal-offscreen";
                    info[@"presented"]=@(display);
                }
                BOOL intact=visible && tick==1 && [hash isEqual:digest(frame,N*sizeof *frame)] &&
                    vloodx_world_render_pixels(world,W,H,0,1,1000,0,0,1,again,N)==N &&
                    !memcmp(frame,again,N*sizeof *frame) && tick==vloodx_world_tick(world) &&
                    [before isEqual:checkpoint(world)];
                info[@"native_frame_intact"]=@(intact);
                info[@"fallback"]=@(!cpu && !copied);
                BOOL bounds=!transfer(device,frame,N-1,W,H,NO,info);
                result=(!intact || !bounds) ? 1 : (cpu || copied ? 0 : 3);
                report(info);
            }
        }
        if (world) vloodx_world_destroy(world);
        free(frame);
        free(again);
        blood_thread_leave();
        return result;
    }
}
