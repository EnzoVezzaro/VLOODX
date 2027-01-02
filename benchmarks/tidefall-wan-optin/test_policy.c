#include "wan_policy.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
/* Pure parsing: synthetic literals only. No network called or bound. */
int main(void){uint32_t x=0;const char*bad[]={"127.0.0.1","10.0.0.1","172.16.0.1","192.168.1.2","100.64.1.2","169.254.1.2","0.0.0.0","224.0.0.1","255.255.255.255","192.0.2.1","198.51.100.2","203.0.113.3","198.18.0.1","192.0.0.9","::ffff:127.0.0.1","localhost","1.2.3","1.2.3.4%eth0"};for(unsigned i=0;i<sizeof(bad)/sizeof(*bad);i++)assert(!tf_ipv4_public(bad[i],&x));assert(tf_ipv4_public("11.22.33.44",&x));
const char*raw="m=application 4000 ICE/SDP\nc=IN IP4 10.0.0.2\na=ice-ufrag:abcD\na=ice-pwd:abcdefghijklmnopqrstuv\na=candidate:1 1 UDP 200 10.0.0.2 4000 typ host\na=candidate:2 1 UDP 100 11.22.33.44 4001 typ srflx raddr 10.0.0.2 rport 4000\n";char out[8193];assert(tf_sdp_public_local(raw,out,sizeof(out),&x)>0);assert(!strstr(out,"10.0.0.2"));assert(strstr(out,"raddr 0.0.0.0 rport 9"));assert(tf_sdp_public_remote(out,&x));assert(!tf_sdp_public_remote(raw,&x));
char badsdp[8193];strcpy(badsdp,out);char*pos=strstr(badsdp,"11.22.33.44");assert(pos);memcpy(pos,"127.0.0.001",11);assert(!tf_sdp_public_remote(badsdp,&x));
assert(!tf_sdp_public_remote("m=application 9 ICE/SDP\nc=IN IP4 0.0.0.0\na=ice-ufrag:abcD\na=ice-pwd:abcdefghijklmnopqrstuv\na=candidate:2 1 UDP 100 11.22.33.44 4001 typ relay raddr 0.0.0.0 rport 9\n",&x));
assert(tf_sdp_public_local("m=application 9 ICE/SDP\nc=IN IP4 0.0.0.0\na=ice-ufrag:abcD\na=ice-pwd:abcdefghijklmnopqrstuv\na=candidate:1 1 UDP 200 11.22.33.44 4000 typ host\n",out,sizeof(out),&x)<0);
puts("PASS public IPv4 policy: 18 malformed/private/special negatives; local SDP redaction; strict sanitized srflx only; unsafe remote/relay/no observation rejected; zero network");}
