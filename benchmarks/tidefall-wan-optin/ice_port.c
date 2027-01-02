/* Linux private-loopback-only qualification. Opaque libnice/GLib ABI, pinned public APIs;
 * installed libnice.so.10 (no headers installed). Not a production public endpoint. */
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <dlfcn.h>
#include <time.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#include "wan_policy.h"
#define QMAX 64
#define MTU 2048
#define ICE_READY 4
#define ICE_FAILED 5
struct ice_port;
typedef void (*recv_fn)(void*,unsigned,unsigned,unsigned,char*,void*);
struct ice_port {
 void *nice,*glib,*gobject,*gio,*ctx,*agent;
 unsigned sid;
 int fault, pinned_fd, wan, gather_done;
 uint32_t local_ip,remote_ip,local_observed,remote_observed;
 unsigned local,remote,head,count;
 uint64_t sent,received,pinned_checks;
 struct {size_t n; uint8_t data[MTU];} q[QMAX];
 void *(*ctx_new)(void);void (*ctx_unref)(void*);int (*iterate)(void*,int);void (*gfree)(void*);void (*unref)(void*);void (*gset)(void*,const char*,...);void (*gget)(void*,const char*,...);
 unsigned long (*signal_connect)(void*,const char*,void(*)(void*,unsigned,void*),void*,void*,unsigned);
 void *(*new_full)(void*,unsigned,unsigned);void *(*addr_new)(void);int (*addr_set)(void*,const char*);void (*addr_free)(void*);int (*add_address)(void*,void*);
 unsigned (*add_stream)(void*,unsigned);int (*stream_name)(void*,unsigned,const char*);int (*attach)(void*,unsigned,unsigned,void*,recv_fn,void*);int (*gather)(void*,unsigned);
 char *(*offer)(void*);int (*accept)(void*,const char*);unsigned (*state)(void*,unsigned,unsigned);void *(*selected)(void*,unsigned,unsigned);
 int (*pair)(void*,unsigned,unsigned,void**,void**);char *(*candidate)(void*,void*);int (*fd)(void*);int (*send)(void*,unsigned,unsigned,unsigned,const char*);
};
static void got(void *a,unsigned s,unsigned c,unsigned n,char *buf,void *opaque) {
 struct ice_port *p=opaque;
 if(!p||a!=p->agent||s!=p->sid||c!=1||!n||n>MTU||p->count==QMAX){if(p)p->fault=1;return;}
 unsigned i=(p->head+p->count)%QMAX;memcpy(p->q[i].data,buf,n);p->q[i].n=n;p->count++;p->received++;
}
void tf_ice_free(struct ice_port *p) {
 if(!p)return;
 if(p->agent&&p->unref)p->unref(p->agent);
 if(p->ctx&&p->ctx_unref)p->ctx_unref(p->ctx);
 if(p->nice)dlclose(p->nice);if(p->gio)dlclose(p->gio);if(p->gobject)dlclose(p->gobject);if(p->glib)dlclose(p->glib);free(p);
}
/* Diagnostics include only a fixed allowlisted phase code. No dlerror(),
 * interface, STUN address, candidate, credentials or certificate text. */
static void wan_diag(int code){fprintf(stderr,"TF_WAN_DIAG %d\n",code);fflush(stderr);}
#define LOAD(field,lib,sym) do{*(void**)(&p->field)=dlsym(p->lib,sym);if(!p->field)goto fail;}while(0)
static void gathered(void *agent,unsigned sid,void*opaque){struct ice_port*p=opaque;if(p&&p->agent==agent&&p->sid==sid)p->gather_done=1;}
static int local_route(const char*stun,char*out,size_t cap){
 uint32_t ip;if(!tf_ipv4_public(stun,&ip))return 0;int fd=socket(AF_INET,SOCK_DGRAM,0);if(fd<0)return 0;
 struct sockaddr_in remote={0},local={0};remote.sin_family=AF_INET;remote.sin_port=htons(3478);remote.sin_addr.s_addr=htonl(ip);socklen_t n=sizeof(local);
 int ok=connect(fd,(struct sockaddr*)&remote,sizeof(remote))==0&&getsockname(fd,(struct sockaddr*)&local,&n)==0&&local.sin_family==AF_INET&&inet_ntop(AF_INET,&local.sin_addr,out,cap)!=NULL;close(fd);return ok;
}
static struct ice_port *new_mode(unsigned controlling,const char*stun) {
 int stage=102;struct ice_port *p=calloc(1,sizeof(*p));if(!p){if(stun)wan_diag(stage);return NULL;}p->pinned_fd=-1;p->wan=stun!=NULL;
 if(p->wan)wan_diag(10);stage=103;
 p->nice=dlopen("libnice.so.10",RTLD_NOW|RTLD_LOCAL);p->glib=dlopen("libglib-2.0.so.0",RTLD_NOW|RTLD_LOCAL);p->gobject=dlopen("libgobject-2.0.so.0",RTLD_NOW|RTLD_LOCAL);p->gio=dlopen("libgio-2.0.so.0",RTLD_NOW|RTLD_LOCAL);
 if(!p->nice||!p->glib||!p->gobject||!p->gio)goto fail;
 stage=104;LOAD(ctx_new,glib,"g_main_context_new");LOAD(ctx_unref,glib,"g_main_context_unref");LOAD(iterate,glib,"g_main_context_iteration");LOAD(gfree,glib,"g_free");LOAD(unref,gobject,"g_object_unref");LOAD(gset,gobject,"g_object_set");LOAD(gget,gobject,"g_object_get");LOAD(signal_connect,gobject,"g_signal_connect_data");
 LOAD(new_full,nice,"nice_agent_new_full");LOAD(addr_new,nice,"nice_address_new");LOAD(addr_set,nice,"nice_address_set_from_string");LOAD(addr_free,nice,"nice_address_free");LOAD(add_address,nice,"nice_agent_add_local_address");LOAD(add_stream,nice,"nice_agent_add_stream");LOAD(stream_name,nice,"nice_agent_set_stream_name");LOAD(attach,nice,"nice_agent_attach_recv");LOAD(gather,nice,"nice_agent_gather_candidates");LOAD(offer,nice,"nice_agent_generate_local_sdp");LOAD(accept,nice,"nice_agent_parse_remote_sdp");LOAD(state,nice,"nice_agent_get_component_state");LOAD(selected,nice,"nice_agent_get_selected_socket");LOAD(pair,nice,"nice_agent_get_selected_pair");LOAD(candidate,nice,"nice_agent_generate_local_candidate_sdp");LOAD(fd,gio,"g_socket_get_fd");LOAD(send,nice,"nice_agent_send");
 stage=105;p->ctx=p->ctx_new();if(!p->ctx)goto fail;
 stage=106;p->agent=p->new_full(p->ctx,0,(1u<<0)|(1u<<5));if(!p->agent)goto fail;
 p->gset(p->agent,"controlling-mode",!!controlling,"ice-tcp",0,"ice-udp",1,"upnp",0,"max-connectivity-checks",8,NULL);
 stage=107;int consent=0,upnp=1;p->gget(p->agent,"consent-freshness",&consent,"upnp",&upnp,NULL);if(!consent||upnp)goto fail;
 char bind_addr[16]="127.0.0.1";
 stage=108;if(p->wan){if(!local_route(stun,bind_addr,sizeof(bind_addr)))goto fail;wan_diag(11);p->gset(p->agent,"stun-server",stun,"stun-server-port",3478u,NULL);}
 stage=109;void *ad=p->addr_new();if(!ad)goto fail;int ok=p->addr_set(ad,bind_addr)&&p->add_address(p->agent,ad);p->addr_free(ad);if(!ok)goto fail;
 stage=110;p->sid=p->add_stream(p->agent,1);if(!p->sid||!p->stream_name(p->agent,p->sid,"application")||!p->attach(p->agent,p->sid,1,p->ctx,got,p))goto fail;
 stage=111;if(!p->signal_connect(p->agent,"candidate-gathering-done",gathered,p,NULL,0)||!p->gather(p->agent,p->sid))goto fail;
 if(p->wan)wan_diag(12);return p;
fail:if(p->wan)wan_diag(stage);tf_ice_free(p);return NULL;
}
struct ice_port *tf_ice_new(unsigned controlling){return new_mode(controlling,NULL);}
// Numeric address must come from explicitly authorized launcher resolving only
// the approved STUN hostname. No peer may supply this address.
struct ice_port *tf_ice_new_wan(unsigned controlling,const uint8_t*addr,size_t n){if(!addr||!n||n>15||memchr(addr,0,n)){wan_diag(101);return NULL;}char ip[16];memcpy(ip,addr,n);ip[n]=0;uint32_t x;if(!tf_ipv4_public(ip,&x)){wan_diag(101);return NULL;}return new_mode(controlling,ip);}
static uint64_t monotonic_ms(void){struct timespec ts;if(clock_gettime(CLOCK_MONOTONIC,&ts))return 0;return (uint64_t)ts.tv_sec*1000+ts.tv_nsec/1000000;}

static int candidate_port(const char *s) {
 unsigned component,priority,port;char foundation[64],transport[16],address[64],type[32],extra[32];
 if(!s||sscanf(s,"a=candidate:%63s %u %15s %u %63s %u typ %31s %31s",foundation,&component,transport,&priority,address,&port,type,extra)!=7)return -1;
 return (component==1&&strcmp(transport,"UDP")==0&&strcmp(address,"127.0.0.1")==0&&strcmp(type,"host")==0&&port>0&&port<=65535)?(int)port:-1;
}
static int safe_sdp(const char *s) {
 /* Only one host candidate, exact loopback IP, no arbitrary address. */
 char line[1024];int count=0;const char *p=s;
 while(*p){const char *end=strchr(p,'\n');size_t n=end?(size_t)(end-p):strlen(p);if(n>=sizeof(line))return 0;memcpy(line,p,n);line[n]=0;if(n&&line[n-1]=='\r')line[--n]=0;
  if(strncmp(line,"a=candidate:",12)==0){if(candidate_port(line)<0)return 0;count++;}
  else if(strncmp(line,"c=IN IP4 ",9)==0 && strcmp(line,"c=IN IP4 127.0.0.1")!=0)return 0;
  p=end?end+1:p+n;if(!end)break;
 }
 return count==1;
}
int tf_ice_offer(struct ice_port *p,uint8_t *out,size_t cap) {
 if(!p||!out||cap<1||p->fault){if(p&&p->wan)wan_diag(112);return -1;}
 if(p->wan){wan_diag(13);uint64_t start=monotonic_ms();if(!start){wan_diag(113);return -1;}uint64_t end=start+8000;while(!p->gather_done&&monotonic_ms()>0&&monotonic_ms()<end){for(int i=0;i<32&&p->iterate(p->ctx,0);i++);struct timespec ts={0,2000000};nanosleep(&ts,NULL);}if(!p->gather_done){wan_diag(114);return -1;}wan_diag(14);}
 else for(int i=0;i<8&&p->iterate(p->ctx,0);i++);
 char*s=p->offer(p->agent);if(!s){if(p->wan)wan_diag(115);return -1;}size_t n=strlen(s);int ret=-1;
 if(p->wan){char tmp[8193];int reason=0;ret=tf_sdp_public_local_diag(s,tmp,sizeof(tmp),&p->local_observed,&reason);if(ret>0&&(size_t)ret<cap){memcpy(out,tmp,(size_t)ret);wan_diag(15);}else{wan_diag(reason?reason:116);ret=-1;}}
 else if(n<cap&&safe_sdp(s)){memcpy(out,s,n);ret=(int)n;}
 p->gfree(s);return ret;
}
int tf_ice_accept(struct ice_port *p,const uint8_t *buf,size_t n) {
 if(!p||!buf||!n||n>4096||memchr(buf,0,n)||p->fault)return -1;char s[4097];memcpy(s,buf,n);s[n]=0;
 if(p->wan){if(!p->local_observed||!tf_sdp_public_remote(s,&p->remote_observed)||p->local_observed==p->remote_observed)return -1;int count=p->accept(p->agent,s);return count>0&&count<=8?0:-1;}
 if(!safe_sdp(s))return -1;return p->accept(p->agent,s)==1?0:-1;
}
int tf_ice_pump(struct ice_port *p) {
 if(!p||p->fault)return -1;for(int i=0;i<32&&p->iterate(p->ctx,0);i++);if(p->fault)return -1;
 unsigned status=p->state(p->agent,p->sid,1);if(status==ICE_FAILED)return -1;
 if(status!=ICE_READY)return p->pinned_fd<0?0:-1;
 void *s=p->selected(p->agent,p->sid,1),*l=NULL,*r=NULL;if(!s)return -1;
 int fd=p->fd(s);p->unref(s);if(fd<0||!p->pair(p->agent,p->sid,1,&l,&r)||!l||!r)return -1;
 char*ls=p->candidate(p->agent,l);char*rs=p->candidate(p->agent,r);int lp=-1,rp=-1;uint32_t li=0x7f000001u,ri=0x7f000001u;
 if(p->wan){struct tf_candidate lc,rc;struct sockaddr_in local={0};socklen_t n=sizeof(local);
  if(tf_candidate_parse(ls,&lc,1)&&tf_candidate_parse(rs,&rc,1)&&getsockname(fd,(struct sockaddr*)&local,&n)==0&&local.sin_family==AF_INET){char remote_text[16];struct in_addr addr={htonl(rc.ip)};
   if(inet_ntop(AF_INET,&addr,remote_text,sizeof(remote_text))&&tf_ipv4_public(remote_text,&ri)&&rc.port>=1024&&p->local_observed&&p->remote_observed&&p->local_observed!=p->remote_observed&&ri==p->remote_observed){li=ntohl(local.sin_addr.s_addr);lp=ntohs(local.sin_port);rp=(int)rc.port;}
  }
 }else{lp=candidate_port(ls);rp=candidate_port(rs);}
 p->gfree(ls);p->gfree(rs);if(lp<1||rp<1||!li||!ri)return -1;
 if(p->pinned_fd<0){p->pinned_fd=fd;p->local=(unsigned)lp;p->remote=(unsigned)rp;p->local_ip=li;p->remote_ip=ri;}
 else if(p->pinned_fd!=fd||p->local!=(unsigned)lp||p->remote!=(unsigned)rp||p->local_ip!=li||p->remote_ip!=ri)return -1;
 p->pinned_checks++;return 1;
}
uint64_t tf_ice_pinned_checks(struct ice_port*p){return p?p->pinned_checks:0;}
uint32_t tf_ice_local_ip(struct ice_port*p){return p?p->local_ip:0;}
uint32_t tf_ice_remote_ip(struct ice_port*p){return p?p->remote_ip:0;}
unsigned tf_ice_distinct(struct ice_port*p){return p&&p->wan&&p->local_observed&&p->remote_observed&&p->local_observed!=p->remote_observed&&p->pinned_fd>=0;}
unsigned tf_ice_local(struct ice_port *p){return p?p->local:0;}
unsigned tf_ice_remote(struct ice_port *p){return p?p->remote:0;}
int tf_ice_send(struct ice_port *p,const uint8_t *buf,size_t n){if(!p||p->fault||p->pinned_fd<0||!buf||!n||n>MTU||p->state(p->agent,p->sid,1)!=ICE_READY)return -1;int ret=p->send(p->agent,p->sid,1,(unsigned)n,(const char*)buf);if(ret==(int)n)p->sent++;return ret;}
int tf_ice_recv(struct ice_port *p,uint8_t *out,size_t cap){if(!p||p->fault||p->pinned_fd<0||!out||p->state(p->agent,p->sid,1)!=ICE_READY)return -1;if(!p->count)return 0;unsigned i=p->head;size_t n=p->q[i].n;if(n>cap)return -1;memcpy(out,p->q[i].data,n);p->head=(i+1)%QMAX;p->count--;return (int)n;}
