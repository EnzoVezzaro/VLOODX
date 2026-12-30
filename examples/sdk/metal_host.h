#pragma once
// Optional macOS SDK consumer. One synchronous frame in flight, no shaders.
#import <AppKit/AppKit.h>
#import <QuartzCore/CAMetalLayer.h>
#import <QuartzCore/CATransaction.h>
#import <Metal/Metal.h>
#import <CommonCrypto/CommonDigest.h>
#include "vloodx-sdk.h"
#import "VloodxPresenter.h"

static inline NSString *digest(const void *bytes, size_t length) {
    unsigned char hash[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256(bytes, (CC_LONG)length, hash);
    NSMutableString *s = [NSMutableString string];
    for (unsigned i=0; i<sizeof hash; i++) [s appendFormat:@"%02x", hash[i]];
    return s;
}

static inline NSData *checkpoint(uint64_t world) {
    uint64_t n=vloodx_world_save_checkpoint(world,NULL,0);
    if (!n || n>4*1024*1024) return nil;
    NSMutableData *data=[NSMutableData dataWithLength:n];
    return vloodx_world_save_checkpoint(world,data.mutableBytes,n)==n ? data : nil;
}

static inline void report(NSDictionary *record) {
    NSData *data = [NSJSONSerialization dataWithJSONObject:record options:NSJSONWritingSortedKeys error:nil];
    fwrite(data.bytes,1,data.length,stdout);
    puts("");
}

static inline NSWindow *openWindow(unsigned w, unsigned h) {
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
        [NSApp finishLaunching];
        NSScreen *screen = NSScreen.mainScreen;
        if (!screen) return nil;
        CGFloat scale = screen.backingScaleFactor;
        NSWindow *window = [[NSPanel alloc] initWithContentRect:NSMakeRect(40,40,w/scale,h/scale)
            styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskNonactivatingPanel backing:NSBackingStoreBuffered defer:NO screen:screen];
        window.title=@"Vloodx SDK • Metal";
        window.animationBehavior=NSWindowAnimationBehaviorNone;
        window.collectionBehavior=NSWindowCollectionBehaviorCanJoinAllSpaces |
            NSWindowCollectionBehaviorFullScreenAuxiliary;
        [window center];
        window.level=NSFloatingWindowLevel;
        window.hidesOnDeactivate=NO;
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
        return window;
}
