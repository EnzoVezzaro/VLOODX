#import "VloodxPresenter.h"
#import "VloodxFrameClock.h"
#include <assert.h>

static void clocks(void) {
    VXFrameClock c={.modelHz=30,.cameraHz=120};
    for (unsigned i=0;i<120;i++) {
        uint64_t ns=(i*1000000000ull+119)/120;
        c.tick+=vx_steps(c,ns);
        assert(c.tick==i/4);
        assert(vx_sample(&c,ns,i>=8)==(i>=8));
        assert(!vx_sample(&c,ns,true));
    }
    assert(c.missed==8 && c.tick==29);
    assert(vx_steps(c,2000000000)==4);
    while (vx_steps(c,2000000000)) c.tick+=vx_steps(c,2000000000);
    assert(c.tick==60 && vx_sample(&c,2000000000,true));
    assert(c.missed==128 && c.nextCamera==241);
    assert(vx_due(3600ull*1000000000,120)==432000);
}

int main(int argc,char **argv) { @autoreleasepool {
    clocks();
    BOOL metal=argc==2 && !strcmp(argv[1],"metal");
    id<MTLDevice> device=metal ? MTLCreateSystemDefaultDevice() : nil;
    VloodxPresenter *host=[[VloodxPresenter alloc] initWithView:nil device:device
        width:97 height:96 options:VloodxMetalStrict];
    NSMutableData *data=[NSMutableData dataWithLength:97*96*8];
    NSMutableDictionary *error=[NSMutableDictionary dictionary];
    __block unsigned completed=0;
    void (^finish)(NSDictionary *, NSData *)=^(NSDictionary *row, NSData *frame) {
        assert(NSThread.isMainThread && !row[@"error_stage"] && ![row[@"presented"] boolValue]);
        assert([row[@"command_completed"] boolValue] && [row[@"verified_pixels"] intValue]==97*96);
        ++completed;
        assert([row[@"serial"] unsignedIntValue]==completed);
        assert(((const uint64_t *)frame.bytes)[0]==completed);
    };
    assert(![host enqueue:NSData.data serial:1 verify:YES report:error completion:finish]);
    if (!metal) {
        assert(![host enqueue:data serial:1 verify:YES report:error completion:finish]);
        assert([error[@"error_stage"] isEqual:@"device_or_queue"]);
        assert(![host enqueue:data serial:2 verify:YES report:error completion:finish]);
        assert([error[@"error_stage"] isEqual:@"retired"] && !completed);
        return 0;
    }
    for (unsigned i=1;i<=2;i++) {
        ((uint64_t *)data.mutableBytes)[0]=i;
        assert([host enqueue:data serial:i verify:YES report:error completion:finish]);
    }
    assert(![host enqueue:data serial:3 verify:YES report:error completion:finish]);
    assert([error[@"error_stage"] isEqual:@"busy"]);
    assert(![host submit:data.bytes count:97*96 serial:3 verify:YES report:error]);
    double end=NSProcessInfo.processInfo.systemUptime+3;
    while (completed<2 && NSProcessInfo.processInfo.systemUptime<end)
        CFRunLoopRunInMode(kCFRunLoopDefaultMode,0.005,true);
    assert(completed==2);
    assert(![host enqueue:data serial:2 verify:YES report:error completion:finish]);
    return 0;
}}
