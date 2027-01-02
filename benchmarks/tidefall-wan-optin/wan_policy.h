#ifndef TF_WAN_POLICY_H
#define TF_WAN_POLICY_H
#include <stdint.h>
#include <stddef.h>
struct tf_candidate {uint32_t ip;unsigned port,priority;char foundation[33],type[16];};
int tf_ipv4_public(const char *s, uint32_t *out);
int tf_candidate_parse(const char *line,struct tf_candidate *out,int selected);
int tf_sdp_public_local(const char *src,char *out,size_t cap,uint32_t *srflx);
int tf_sdp_public_remote(const char *src,uint32_t *srflx);
#endif
