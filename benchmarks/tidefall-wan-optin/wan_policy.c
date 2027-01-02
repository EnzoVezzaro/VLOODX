/* Deliberately conservative IPv4-only qualification policy. Pure parser, no sockets.
 * RFC 8839 related address privacy: 0.0.0.0 and port 9. */
#define _POSIX_C_SOURCE 200809L
#include "wan_policy.h"
#include <arpa/inet.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdarg.h>
static int ipv4(const char*s,uint32_t*out){struct in_addr a;if(!s||inet_pton(AF_INET,s,&a)!=1)return 0;*out=ntohl(a.s_addr);return 1;}
static int pub(uint32_t x){unsigned a=x>>24,b=(x>>16)&255,c=(x>>8)&255;
 if(a==0||a==10||a==127||a>=224|| (a==100&&b>=64&&b<=127)|| (a==169&&b==254)|| (a==172&&b>=16&&b<=31)|| (a==192&&b==168))return 0;
 // Reject all special ranges conservatively, including globally reachable special-use anycast.
 if(a==192&&((b==0&&(c==0||c==2))||(b==88&&c==99)||(b==31&&c==196)||(b==52&&c==193)||(b==175&&c==48)))return 0;
 if(a==198&&(b==18||b==19||(b==51&&c==100)))return 0;
 if(a==203&&b==0&&c==113)return 0;
 return 1;
}
int tf_ipv4_public(const char*s,uint32_t*out){uint32_t x;if(!ipv4(s,&x)||!pub(x))return 0;if(out)*out=x;return 1;}
static int icechar(char c){return isalnum((unsigned char)c)||c=='+'||c=='/';}
static int cred(const char*s,unsigned min){size_t n=strlen(s);if(n<min||n>256)return 0;for(size_t i=0;i<n;i++)if(!icechar(s[i]))return 0;return 1;}
static int number(const char*s,unsigned long max,unsigned *out){if(!s||!*s)return 0;unsigned long n=0;for(;*s;s++){if(*s<'0'||*s>'9')return 0;unsigned v=*s-'0';if(n>(max-v)/10)return 0;n=n*10+v;}*out=(unsigned)n;return 1;}
int tf_candidate_parse(const char*line,struct tf_candidate*out,int selected){
 if(!line||strncmp(line,"a=candidate:",12)!=0||strlen(line)>512)return 0;
 char raw[513];strcpy(raw,line+12);char *rest=NULL,*tok[14];unsigned n=0;
 for(char*p=strtok_r(raw," ",&rest);p;p=strtok_r(NULL," ",&rest)){if(n>=14)return 0;tok[n++]=p;}
 if(n!=8&&n!=12)return 0;
 unsigned component,port,priority;if(!cred(tok[0],1)||strlen(tok[0])>32||!number(tok[1],256,&component)||component!=1||strcmp(tok[2],"UDP")||!number(tok[3],0xfffffffful,&priority)||priority==0||!number(tok[5],65535,&port)||port==0||strcmp(tok[6],"typ"))return 0;
 uint32_t ip;if(!ipv4(tok[4],&ip))return 0;
 int host=!strcmp(tok[7],"host"),srflx=!strcmp(tok[7],"srflx"),prflx=!strcmp(tok[7],"prflx");
 if(host){if(n!=8)return 0;}else if(srflx|| (selected&&prflx)) {uint32_t related;unsigned rp;if(n!=12||strcmp(tok[8],"raddr")||!ipv4(tok[9],&related)||strcmp(tok[10],"rport")||!number(tok[11],65535,&rp))return 0;}else return 0;
 memset(out,0,sizeof(*out));out->ip=ip;out->port=port;out->priority=priority;strcpy(out->foundation,tok[0]);strcpy(out->type,tok[7]);return 1;
}
static int append(char*out,size_t cap,size_t*used,const char*fmt,...){if(*used>=cap)return 0;va_list ap;va_start(ap,fmt);int n=vsnprintf(out+*used,cap-*used,fmt,ap);va_end(ap);if(n<0||(size_t)n>=cap-*used)return 0;*used+=(size_t)n;return 1;}
static int candidate_line(char*out,size_t cap,size_t*used,const struct tf_candidate*c){char ip[16];struct in_addr a={htonl(c->ip)};if(!inet_ntop(AF_INET,&a,ip,sizeof(ip)))return 0;
 if(!append(out,cap,used,"a=candidate:%s 1 UDP %u %s %u typ %s",c->foundation,c->priority,ip,c->port,c->type))return 0;
 if(strcmp(c->type,"host") && !append(out,cap,used," raddr 0.0.0.0 rport 9"))return 0;
 return append(out,cap,used,"\n");}
/* Exact same admission policy; successful normalization remains identical. */
#define REFUSE(code) do {if(reason)*reason=(code);return -1;}while(0)
int tf_sdp_public_local_diag(const char*src,char*out,size_t cap,uint32_t*srflx,int*reason){
 if(reason)*reason=TF_SDP_OK;
 if(!src||!out||strlen(src)>8192||cap<64)REFUSE(TF_SDP_INPUT);
 char raw[8193];strcpy(raw,src);char*save=NULL;char uf[257]="",pw[257]="";struct tf_candidate candidates[8];unsigned n=0;uint32_t observed=0;
 for(char*line=strtok_r(raw,"\n",&save);line;line=strtok_r(NULL,"\n",&save)){size_t z=strlen(line);if(z&&line[z-1]=='\r')line[--z]=0;
  if(!strncmp(line,"a=ice-ufrag:",12)){if(*uf||!cred(line+12,4))REFUSE(TF_SDP_CREDENTIAL);strcpy(uf,line+12);}
  else if(!strncmp(line,"a=ice-pwd:",10)){if(*pw||!cred(line+10,22))REFUSE(TF_SDP_CREDENTIAL);strcpy(pw,line+10);}
  else if(!strncmp(line,"a=candidate:",12)){struct tf_candidate c;if(!tf_candidate_parse(line,&c,0))REFUSE(TF_SDP_CANDIDATE);if(!pub(c.ip)||c.port<1024)continue;if(n>=8)REFUSE(TF_SDP_COUNT);for(unsigned j=0;j<n;j++)if(c.ip==candidates[j].ip&&c.port==candidates[j].port)REFUSE(TF_SDP_DUPLICATE);candidates[n++]=c;if(!strcmp(c.type,"srflx")){if(observed&&observed!=c.ip)REFUSE(TF_SDP_REFLEXIVE_MISMATCH);observed=c.ip;}}
  else if(!strncmp(line,"m=application ",14)||!strncmp(line,"c=IN IP4 ",9)||!strncmp(line,"v=",2)||!strncmp(line,"o=",2)||!strncmp(line,"s=",2)||!strncmp(line,"t=",2))continue;
  else REFUSE(TF_SDP_ATTRIBUTE);
 }
 if(!*uf||!*pw)REFUSE(TF_SDP_MISSING_CREDENTIAL);
 if(!n)REFUSE(TF_SDP_NO_PUBLIC);
 // A public host-only candidate (including redundant srflx pruning) still
 // lacks an independently observed reflexive address. Never qualify it.
 if(!observed)REFUSE(TF_SDP_NO_SRFLX);
 size_t used=0;
 if(!append(out,cap,&used,"m=application 9 ICE/SDP\nc=IN IP4 0.0.0.0\na=ice-ufrag:%s\na=ice-pwd:%s\n",uf,pw))REFUSE(TF_SDP_CAPACITY);
 for(unsigned i=0;i<n;i++)if(!candidate_line(out,cap,&used,&candidates[i]))REFUSE(TF_SDP_CAPACITY);
 if(srflx)*srflx=observed;
 return (int)used;
}
#undef REFUSE
int tf_sdp_public_local(const char*src,char*out,size_t cap,uint32_t*srflx){
 return tf_sdp_public_local_diag(src,out,cap,srflx,NULL);
}
int tf_sdp_public_remote(const char*src,uint32_t*srflx){char normalized[8193];uint32_t seen=0;int n=tf_sdp_public_local(src,normalized,sizeof(normalized),&seen);if(n<0||strcmp(src,normalized))return 0;if(srflx)*srflx=seen;return 1;}
