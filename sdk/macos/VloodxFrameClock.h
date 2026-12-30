#pragma once
#include <stdint.h>
#include <stdbool.h>

// One owner. Elapsed monotonic ns relative to session start. Never round
// 1/120 s to integer nanoseconds or throw away fractional physical time.
typedef struct {
    uint64_t tick, nextCamera, missed;
    uint32_t modelHz, cameraHz;
} VXFrameClock;

static inline uint64_t vx_due(uint64_t ns, uint32_t hz) {
    return (ns / 1000000000) * hz + (ns % 1000000000) * hz / 1000000000;
}

// Commit tick only after a successful SDK step. A bounded batch defers debt.
static inline uint32_t vx_steps(VXFrameClock c, uint64_t ns) {
    uint64_t due=vx_due(ns,c.modelHz);
    if (due<=c.tick) return 0;
    return due-c.tick>4 ? 4 : (uint32_t)(due-c.tick);
}

// A late camera samples the current state once. Never queue stale requests.
static inline bool vx_sample(VXFrameClock *c, uint64_t ns, bool available) {
    uint64_t index=vx_due(ns,c->cameraHz);
    if (index<c->nextCamera) return false;
    c->missed+=index-c->nextCamera+!available;
    c->nextCamera=index+1;
    return available;
}
