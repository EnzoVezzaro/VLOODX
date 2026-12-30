#import <AppKit/AppKit.h>
#import <Metal/Metal.h>

// Version 1. Main thread, ARC, fixed dimensions, dedicated caller-owned view.
// nil view selects offscreen verification. Missing Metal devices fail unless explicitly allowed.
// Send a strictly increasing serial per stream. Recreate on resize or restart.
// The input is borrowed only during submit. The caller retains all pick data.
typedef NS_OPTIONS(NSUInteger, VloodxPresentationOptions) {
    VloodxMetalStrict = 0,
    VloodxCPUOnly = 1,
    VloodxAllowCPUFallback = 2
};

@interface VloodxPresenter : NSObject
- (instancetype)init NS_UNAVAILABLE;
- (instancetype)initWithView:(NSView *)view device:(id<MTLDevice>)device
                        width:(unsigned)width height:(unsigned)height
                      options:(VloodxPresentationOptions)options;
// YES accepts a frame, including CPU fallback. Inspect backend and presented.
// NO rejects invalid requests. No submission may advance the world clock.
- (BOOL)submit:(const uint64_t *)pixels count:(size_t)count serial:(uint64_t)serial
        verify:(BOOL)verify report:(NSMutableDictionary *)report;
// Strict asynchronous stream. Use a dedicated presenter on the main thread.
// A full queue returns NO with error_stage=busy. Keep packed data immutable
// through completion. No callback for rejected submissions. The callback
// receives the same packed frame for exact picking. Pump the main run loop.
- (BOOL)enqueue:(NSData *)packed serial:(uint64_t)serial
         verify:(BOOL)verify report:(NSMutableDictionary *)report
     completion:(void (^)(NSDictionary *receipt, NSData *frame))completion;
@end
