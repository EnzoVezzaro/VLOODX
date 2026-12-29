/* External presentation test: the native Blood world runs on its own clock.
 * The sink samples latest native RGB at 60 Hz; unchanged samples are counted.
 * No scene, physics, interpolation, or rendering is implemented in this host.
 */
#define _POSIX_C_SOURCE 200809L
#include "vloodx-sdk.h"
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static pthread_mutex_t lock=PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t started=PTHREAD_COND_INITIALIZER;
static atomic_int done=0;
static unsigned char *latest;
static uint64_t latest_tick,native_draws,model_hz;
static unsigned width=1920,height=1080;
static int ready=0;
static atomic_int failed=0;
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec/1e9;}
static void wait_until(double target){double left=target-now();if(left>0){struct timespec t={(time_t)left,(long)((left-(time_t)left)*1e9)};nanosleep(&t,NULL);}}

static void *world_worker(void *unused){
    (void)unused;
    uint64_t handle=0;uint64_t *pixels=NULL;unsigned char *rgb=NULL;
    const size_t n=(size_t)width*height;
    if(blood_thread_enter()!=0)goto err;
    handle=vloodx_world_create_scenario(13);
    pixels=malloc(n*sizeof(*pixels));rgb=malloc(n*3);
    if(!handle||!pixels||!rgb||!vloodx_world_weather_start(handle,3))goto err;
    const uint64_t hz=vloodx_world_model_hz(handle);
    if(!hz)goto err;
    model_hz=hz;
    fprintf(stderr,"Native simulation clock: %llu ticks/s; source %ux%u\n",(unsigned long long)hz,width,height);
    double next=now();
    while(!atomic_load(&done)){
        if(vloodx_world_render_pixels(handle,width,height,0,8,1000,0,0,1,pixels,n)!=n)goto err;
        for(size_t i=0;i<n;i++){uint64_t p=pixels[i];rgb[i*3]=(unsigned char)(p>>16);rgb[i*3+1]=(unsigned char)(p>>8);rgb[i*3+2]=(unsigned char)p;}
        pthread_mutex_lock(&lock);
        memcpy(latest,rgb,n*3);latest_tick=vloodx_world_tick(handle);native_draws++;ready=1;
        pthread_cond_signal(&started);pthread_mutex_unlock(&lock);
        next+=1.0/hz;wait_until(next);
        if(!vloodx_world_step(handle,1))goto err;
    }
    vloodx_world_destroy(handle);free(pixels);free(rgb);blood_thread_leave();return NULL;
err:
    pthread_mutex_lock(&lock);failed=1;pthread_cond_signal(&started);pthread_mutex_unlock(&lock);
    if(handle)vloodx_world_destroy(handle);
    free(pixels);free(rgb);blood_thread_leave();return NULL;
}

int main(int argc,char **argv){
    if(argc==3){width=(unsigned)atoi(argv[1]);height=(unsigned)atoi(argv[2]);}
    if(width<96||height<96||width>1920||height>1280||(uint64_t)width*height>2073600)return 2;
    const size_t bytes=(size_t)width*height*3;
    latest=malloc(bytes);unsigned char *frame=malloc(bytes),*previous_rgb=malloc(bytes);
    if(!latest||!frame||!previous_rgb){free(latest);free(frame);free(previous_rgb);return 2;}
    pthread_t worker;if(pthread_create(&worker,NULL,world_worker,NULL)){free(previous_rgb);free(frame);free(latest);return 2;}
    pthread_mutex_lock(&lock);while(!ready&&!failed)pthread_cond_wait(&started,&lock);pthread_mutex_unlock(&lock);
    /* Warm the external input/filter/encoder before timing steady-state. */
    unsigned warm=0;const double pre_start=now();
    if(!failed)for(;warm<60;warm++){
      wait_until(pre_start+warm/60.0);
      pthread_mutex_lock(&lock);memcpy(frame,latest,bytes);int error=failed;pthread_mutex_unlock(&lock);
      if(error||fwrite(frame,1,bytes,stdout)!=bytes||fflush(stdout))break;
    }
    const double start=now();uint64_t previous=UINT64_MAX,unique=0,distinct_rgb=0,number=0,late=0,first=0,last=0;double worst=0;
    if(!failed)for(unsigned i=0;i<360;i++){
      const double due=start+i/60.0;wait_until(due);
      const double delay=now()-due;if(delay>0.016667)late++;if(delay>worst)worst=delay;
      pthread_mutex_lock(&lock);memcpy(frame,latest,bytes);uint64_t tick=latest_tick;int error=failed;pthread_mutex_unlock(&lock);
      if(error)break;
      if(!i)first=tick;
      if(tick!=previous)unique++;
      previous=tick;last=tick;
      if(!i||memcmp(frame,previous_rgb,bytes)){distinct_rgb++;memcpy(previous_rgb,frame,bytes);}
      if(fwrite(frame,1,bytes,stdout)!=bytes||fflush(stdout))break;
      number++;
    }
    const double elapsed=now()-start;atomic_store(&done,1);pthread_join(worker,NULL);
    fprintf(stderr,"External warmup=%u measured_samples=%llu unique_native_ticks=%llu repeat_samples=%llu distinct_source_rgb=%llu native_draws=%llu first_tick=%llu last_tick=%llu wall_seconds=%.6f late_deadlines=%llu worst_lateness_ms=%.3f\n",
      warm,(unsigned long long)number,(unsigned long long)unique,(unsigned long long)(number-unique),(unsigned long long)distinct_rgb,(unsigned long long)native_draws,(unsigned long long)first,(unsigned long long)last,elapsed,(unsigned long long)late,worst*1000);
    /* A 60 Hz external capture need not advance a 30 Hz native world twice
       per tick. Require actual evolving state at the declared native rate,
       and independently check that its source images are not stale. */
    uint64_t minimum_ticks=(model_hz*6*95)/100;
    if(minimum_ticks>342)minimum_ticks=342;
    free(previous_rgb);free(frame);free(latest);
    return !failed&&warm==60&&number==360&&elapsed<6.2&&late==0&&unique>=minimum_ticks&&distinct_rgb>=unique/2&&distinct_rgb>1?0:1;
}
