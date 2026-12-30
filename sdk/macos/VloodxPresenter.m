#import "VloodxPresenter.h"
#import <QuartzCore/QuartzCore.h>

static BOOL reject(NSMutableDictionary *report, NSString *stage) {
    report[@"error_stage"]=stage;
    report[@"backend"]=@"failed";
    report[@"presented"]=@NO;
    report[@"fallback"]=@NO;
    return NO;
}

@interface VXFlight : NSObject
@property(strong) id<MTLBuffer> staging;
@property(strong) id<MTLBuffer> check;
@property(strong) NSData *packed;
@property(copy) void (^done)(NSDictionary *, NSData *);
@property(strong) NSMutableDictionary *info;
@property BOOL completed, shown;
@property uint64_t serial;
@end
@implementation VXFlight
@end

@implementation VloodxPresenter {
    VXFlight *slots[2];
    BOOL asyncStream;
    double lastStamp;
    NSView *target;
    CAMetalLayer *layer;
    id<MTLCommandQueue> queue;
    id<MTLBuffer> upload, readback;
    id<MTLTexture> offscreen;
    unsigned w,h;
    size_t pitch,bytes;
    uint64_t last;
    BOOL busy, requested, fallbackAllowed, failed;
}

- (instancetype)initWithView:(NSView *)view device:(id<MTLDevice>)device
                        width:(unsigned)width height:(unsigned)height
                      options:(VloodxPresentationOptions)options {
    if (options!=VloodxMetalStrict && options!=VloodxCPUOnly && options!=VloodxAllowCPUFallback) return nil;
    if (![NSThread isMainThread] || width<96 || height<96 || width>1920 ||
        height>1280 || width*height>2073600) return nil;
    if (!(self=[super init])) return nil;
    target=view;
    w=width;
    h=height;
    pitch=(w*4+255)&~(size_t)255;
    bytes=pitch*h;
    requested=options!=VloodxCPUOnly;
    fallbackAllowed=options==VloodxAllowCPUFallback;
    if (!requested) device=nil;
    if (target) target.wantsLayer=YES;
    queue=[device newCommandQueue];
    upload=[device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    if (!queue || !upload) return self;
    if (target) {
        [CATransaction begin];
        [CATransaction setDisableActions:YES];
        layer=[CAMetalLayer layer];
        layer.device=device;
        layer.pixelFormat=MTLPixelFormatBGRA8Unorm;
        layer.framebufferOnly=NO;
        layer.frame=target.bounds;
        layer.contentsScale=target.window.backingScaleFactor;
        layer.drawableSize=CGSizeMake(w,h);
        [target.layer addSublayer:layer];
        [CATransaction commit];
        [CATransaction flush];

    } else {
        MTLTextureDescriptor *desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:
            MTLPixelFormatBGRA8Unorm width:w height:h mipmapped:NO];
        desc.storageMode=MTLStorageModePrivate;
        offscreen=[device newTextureWithDescriptor:desc];
    }
    return self;
}

- (void)dealloc { [layer removeFromSuperlayer]; }

- (BOOL)copyPixels:(const uint64_t *)pixels count:(size_t)count
            verify:(BOOL)verify report:(NSMutableDictionary *)info {
    if (!queue) return reject(info,@"device_or_queue");
    if (!upload) return reject(info,@"upload_buffer");
    if (verify && !readback)
        readback=[queue.device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    if (verify && !readback) return reject(info,@"readback_buffer");
    double start=CACurrentMediaTime();
    for (unsigned y=0;y<h;y++) {
        uint32_t *row=(uint32_t *)((uint8_t *)upload.contents+y*pitch);
        for (unsigned x=0;x<w;x++) row[x]=0xff000000u|(pixels[y*w+x]&0xffffffu);
    }
    info[@"pack_ns"]=@((CACurrentMediaTime()-start)*1e9);
    id<CAMetalDrawable> drawable=[layer nextDrawable];
    id<MTLTexture> texture=target ? drawable.texture : offscreen;
    if (!texture || texture.width!=w || texture.height!=h) return reject(info,@"texture");
    id<MTLCommandBuffer> command = [queue commandBuffer];
    id<MTLBlitCommandEncoder> encoder = [command blitCommandEncoder];
    if (!encoder) return reject(info,@"blit_encoder");
    MTLSize size = MTLSizeMake(w,h,1);
    MTLOrigin origin = MTLOriginMake(0,0,0);
    [encoder copyFromBuffer:upload sourceOffset:0 sourceBytesPerRow:pitch sourceBytesPerImage:bytes
        sourceSize:size toTexture:texture destinationSlice:0 destinationLevel:0 destinationOrigin:origin];
    if (verify) [encoder copyFromTexture:texture sourceSlice:0 sourceLevel:0 sourceOrigin:origin sourceSize:size
        toBuffer:readback destinationOffset:0 destinationBytesPerRow:pitch destinationBytesPerImage:bytes];
    [encoder endEncoding];
    double transferStart=CACurrentMediaTime();
    [command commit];
    [command waitUntilCompleted];
    if (command.status!=MTLCommandBufferStatusCompleted) return reject(info,@"blit_completion");
    info[@"transfer_wall_ns"]=@((CACurrentMediaTime()-transferStart)*1e9);
    info[@"command_completed"]=@YES;
    info[@"row_pitch"]=@(pitch);
    info[@"upload_bytes"]=@(4*count);
    info[@"readback_bytes"]=@(verify ? 4*count : 0);
    if (verify) for (unsigned y=0; y<h; y++) {
        const uint8_t *row=(const uint8_t *)readback.contents+y*pitch;
        for (unsigned x=0; x<w; x++) {
            uint64_t p=pixels[y*w+x];
            if (row[4*x]!=(uint8_t)p || row[4*x+1]!=(uint8_t)(p>>8) ||
                row[4*x+2]!=(uint8_t)(p>>16) || row[4*x+3]!=255) return reject(info,@"pixel_parity");
        }
    }
    if (verify) info[@"verified_pixels"]=@(count);
    if (command.GPUEndTime>command.GPUStartTime && command.GPUStartTime>0)
        info[@"gpu_blit_ns"]=@((command.GPUEndTime-command.GPUStartTime)*1e9);
    if (drawable) {
        dispatch_semaphore_t signal=dispatch_semaphore_create(0);
        __block double timestamp=0;
        [drawable addPresentedHandler:^(id<MTLDrawable> item) {
            timestamp=item.presentedTime;
            dispatch_semaphore_signal(signal);
        }];
        id<MTLCommandBuffer> show=[queue commandBuffer];
        if (!show) return reject(info,@"present_command");
        [show presentDrawable:drawable];
        [show commit];
        [CATransaction flush];
        double end=CACurrentMediaTime()+1;
        while (dispatch_semaphore_wait(signal,dispatch_time(DISPATCH_TIME_NOW, NSEC_PER_MSEC))!=0) {
            if (CACurrentMediaTime()>=end) return reject(info,@"present_timeout");
            [NSRunLoop.currentRunLoop runMode:NSDefaultRunLoopMode beforeDate:NSDate.date];
        }
        info[@"presented_time_s"]=@(timestamp);

        BOOL visible=(target.window.occlusionState & NSWindowOcclusionStateVisible)!=0;
        info[@"visible"]=@(visible);
        if (show.status==MTLCommandBufferStatusError) return reject(info,@"present_completion");
        if (!(timestamp>0)) return reject(info,@"presented_time");
        if (!visible) return reject(info,@"occluded");
    }
    return YES;
}

- (BOOL)submit:(const uint64_t *)pixels count:(size_t)count serial:(uint64_t)serial
        verify:(BOOL)verify report:(NSMutableDictionary *)report {
    [report removeAllObjects];
    if (failed) return reject(report,@"retired");
    if (![NSThread isMainThread] || asyncStream || busy || !pixels || !report || count!=w*h || serial<=last)
        return reject(report,@"input_or_serial");
    if (target) {
        NSSize size=[target convertSizeToBacking:target.bounds.size];
        if (!target.window || size.width!=w || size.height!=h) return reject(report,@"view_size");
    }
    busy=YES;
    NSMutableDictionary *info=[@{@"serial":@(serial),@"command_completed":@NO} mutableCopy];
    BOOL gpu=requested && [self copyPixels:pixels count:count verify:verify report:info];
    if (requested && !gpu && !fallbackAllowed) {
        failed=YES;
        busy=NO;
        [report addEntriesFromDictionary:info];
        return NO;
    }
    if (!gpu && target) {
        // Retire the drawable and display the same immutable frame through Core Graphics.
        [layer removeFromSuperlayer];
        layer=nil;
        queue=nil;
        upload=nil;
        readback=nil;
        NSMutableData *data=[NSMutableData dataWithLength:count*4];
        uint32_t *dst=data.mutableBytes;
        for (size_t i=0;i<count;i++) dst[i]=0xff000000u|(pixels[i]&0xffffffu);
        CGColorSpaceRef space=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        CGDataProviderRef provider=CGDataProviderCreateWithCFData((__bridge CFDataRef)data);
        CGImageRef image=CGImageCreate(w,h,8,32,w*4,space,kCGBitmapByteOrder32Little |
            kCGImageAlphaPremultipliedFirst,provider,NULL,false,kCGRenderingIntentDefault);
        CGDataProviderRelease(provider);
        CGColorSpaceRelease(space);
        if (!image) { busy=NO; return reject(report,@"cpu_image"); }
        [CATransaction begin];
        [CATransaction setDisableActions:YES];
        target.layer.contents=(__bridge id)image;
        [CATransaction commit];
        [CATransaction flush];
        CGImageRelease(image);
    }
    info[@"backend"]=gpu ? (target ? @"metal-display" : @"metal-offscreen") : @"native-cpu";
    info[@"fallback"]=@(requested && !gpu);
    info[@"presented"]=@(gpu && target!=nil);
    [report removeAllObjects];
    [report addEntriesFromDictionary:info];
    last=serial;
    busy=NO;
    return YES;
}
// All state transitions run on main. GPU and display callbacks may arrive
// in either order. Retire only the oldest fully acknowledged serial.
- (void)drainFlights:(NSString *)failure {
    if (failure) failed=YES;
    for (;;) {
        VXFlight *f=slots[0].done ? slots[0] : slots[1];
        if (slots[1].done && slots[1].serial<f.serial) f=slots[1];
        if (!f.done || (!failed && !(f.completed && f.shown))) return;
        if (!failed && target) {
            BOOL visible=(target.window.occlusionState & NSWindowOcclusionStateVisible)!=0;
            f.info[@"visible"]=@(visible);
            if (!visible) { failure=@"occluded"; failed=YES; }
            double stamp=[f.info[@"presented_time_s"] doubleValue];
            if (!(stamp>lastStamp)) { failure=@"presentation_order"; failed=YES; }
            else lastStamp=stamp;
        }
        if (!failed && [f.info[@"verify"] boolValue]) {
            const uint64_t *src=f.packed.bytes;
            for (unsigned y=0;y<h && !failed;y++) {
                const uint32_t *row=(const uint32_t *)((const uint8_t *)f.check.contents+y*pitch);
                for (unsigned x=0;x<w;x++) if (row[x]!=(0xff000000u|(src[y*w+x]&0xffffffu))) {
                    failure=@"pixel_parity"; failed=YES; break;
                }
            }
            if (!failed) f.info[@"verified_pixels"]=@(w*h);
        }
        if (failed) reject(f.info,failure ?: @"retired");
        else f.info[@"presented"]=@(target!=nil);
        void (^callback)(NSDictionary *, NSData *)=f.done;
        NSData *packed=f.packed;
        NSDictionary *receipt=[f.info copy];
        f.done=nil;
        f.packed=nil;
        f.info=nil;
        callback(receipt,packed);
    }
}

- (BOOL)enqueue:(NSData *)packed serial:(uint64_t)serial
         verify:(BOOL)verify report:(NSMutableDictionary *)report
     completion:(void (^)(NSDictionary *, NSData *))completion {
    [report removeAllObjects];
    if (![NSThread isMainThread] || !report || !completion || !serial ||
        packed.length!=(size_t)w*h*sizeof(uint64_t) || serial<=last ||
        !requested || fallbackAllowed || busy || (last && !asyncStream))
        return reject(report,@"input_or_stream");
    if (failed) return reject(report,@"retired");
    if (!queue || !upload) { [self drainFlights:@"retired"]; return reject(report,@"device_or_queue"); }
    if (target) {
        NSSize size=[target convertSizeToBacking:target.bounds.size];
        if (!target.window || size.width!=w || size.height!=h) return reject(report,@"view_size");
    } else if (!verify) return reject(report,@"offscreen_requires_verification");
    unsigned index=slots[0].done ? 1 : 0;
    if (slots[index].done) return reject(report,@"busy");
    if (!slots[index]) slots[index]=[VXFlight new];
    VXFlight *f=slots[index];
    if (!f.staging) f.staging=index ? [queue.device newBufferWithLength:bytes
        options:MTLResourceStorageModeShared] : upload;
    if (verify && !f.check) f.check=[queue.device newBufferWithLength:bytes
        options:MTLResourceStorageModeShared];
    if (!f.staging || (verify && !f.check)) { [self drainFlights:@"retired"]; return reject(report,@"buffers"); }
    double start=CACurrentMediaTime();
    NSData *snapshot=[packed copy];
    const uint64_t *src=snapshot.bytes;
    for (unsigned y=0;y<h;y++) {
        uint32_t *row=(uint32_t *)((uint8_t *)f.staging.contents+y*pitch);
        for (unsigned x=0;x<w;x++) row[x]=0xff000000u|(src[y*w+x]&0xffffffu);
    }
    double copied=CACurrentMediaTime();
    id<CAMetalDrawable> drawable=[layer nextDrawable];
    double acquired=CACurrentMediaTime();
    id<MTLTexture> texture=target ? drawable.texture : offscreen;
    if (!texture || texture.width!=w || texture.height!=h) {
        [self drainFlights:@"retired"]; return reject(report,@"texture");
    }
    id<MTLCommandBuffer> cmd=[queue commandBuffer];
    id<MTLBlitCommandEncoder> blit=[cmd blitCommandEncoder];
    if (!blit) { [self drainFlights:@"retired"]; return reject(report,@"blit_encoder"); }
    MTLSize size=MTLSizeMake(w,h,1);
    MTLOrigin origin=MTLOriginMake(0,0,0);
    [blit copyFromBuffer:f.staging sourceOffset:0 sourceBytesPerRow:pitch sourceBytesPerImage:bytes
        sourceSize:size toTexture:texture destinationSlice:0 destinationLevel:0 destinationOrigin:origin];
    if (verify) [blit copyFromTexture:texture sourceSlice:0 sourceLevel:0 sourceOrigin:origin
        sourceSize:size toBuffer:f.check destinationOffset:0 destinationBytesPerRow:pitch destinationBytesPerImage:bytes];
    [blit endEncoding];
    f.packed=snapshot;
    f.serial=serial;
    f.done=completion;
    f.completed=NO;
    f.shown=!target;
    f.info=[@{@"serial":@(serial),@"verify":@(verify),@"fallback":@NO,
        @"backend":target ? @"metal-display" : @"metal-offscreen",
        @"device":queue.device.name,@"row_pitch":@(pitch),
        @"pack_ns":@((copied-start)*1e9),@"acquire_ns":@((acquired-copied)*1e9),
        @"upload_bytes":@(w*h*4),@"readback_bytes":@(verify ? w*h*4 : 0)} mutableCopy];
    asyncStream=YES;
    last=serial;
    [cmd addScheduledHandler:^(id<MTLCommandBuffer> scheduled) {
        (void)scheduled;
        double stamp=CACurrentMediaTime();
        dispatch_async(dispatch_get_main_queue(), ^{
            if (f.done && f.serial==serial) f.info[@"scheduled_callback_s"]=@(stamp);
        });
    }];
    [cmd addCompletedHandler:^(id<MTLCommandBuffer> result) {
        double callback=CACurrentMediaTime();
        BOOL ok=result.status==MTLCommandBufferStatusCompleted;
        double gpu=result.GPUEndTime-result.GPUStartTime;
        dispatch_async(dispatch_get_main_queue(), ^{
            if (!f.done || f.serial!=serial) return;
            f.info[@"completed_callback_s"]=@(callback);
            f.completed=ok;
            f.info[@"command_completed"]=@(ok);
            f.info[@"gpu_command_ns"]=@(gpu*1e9);
            [self drainFlights:ok ? nil : @"command_completion"];
        });
    }];
    if (drawable) {
        [drawable addPresentedHandler:^(id<MTLDrawable> item) {
            double stamp=item.presentedTime;
            double callback=CACurrentMediaTime();
            dispatch_async(dispatch_get_main_queue(), ^{
                if (!f.done || f.serial!=serial) return;
                f.info[@"presented_callback_s"]=@(callback);
                f.info[@"presented_time_s"]=@(stamp);
                f.shown=stamp>0;
                [self drainFlights:f.shown ? nil : @"presented_time"];
            });
        }];
        [cmd presentDrawable:drawable];
    }
    [cmd commit];
    f.info[@"submit_ns"]=@((CACurrentMediaTime()-start)*1e9);
    __weak VloodxPresenter *weakSelf=self;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC),dispatch_get_main_queue(), ^{
        if (f.done && f.serial==serial) [weakSelf drainFlights:@"completion_timeout"];
    });
    return YES;
}
@end
