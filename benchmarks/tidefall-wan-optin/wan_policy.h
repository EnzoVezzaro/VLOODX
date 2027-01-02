#ifndef TF_WAN_POLICY_H
#define TF_WAN_POLICY_H
#include <stdint.h>
#include <stddef.h>
struct tf_candidate {uint32_t ip;unsigned port,priority;char foundation[33],type[16];};
int tf_ipv4_public(const char *s, uint32_t *out);
int tf_candidate_parse(const char *line,struct tf_candidate *out,int selected);
/* Bounded diagnostic reasons, never candidate/address content. */
enum tf_sdp_reason {TF_SDP_OK=0,TF_SDP_INPUT=201,TF_SDP_CREDENTIAL=202,
 TF_SDP_CANDIDATE=203,TF_SDP_COUNT=204,TF_SDP_DUPLICATE=205,
 TF_SDP_REFLEXIVE_MISMATCH=206,TF_SDP_ATTRIBUTE=207,TF_SDP_MISSING_CREDENTIAL=208,
 TF_SDP_NO_PUBLIC=209,TF_SDP_NO_SRFLX=210,TF_SDP_CAPACITY=211};
int tf_sdp_public_local_diag(const char *src,char *out,size_t cap,uint32_t *srflx,int *reason);
int tf_sdp_public_local(const char *src,char *out,size_t cap,uint32_t *srflx);
int tf_sdp_public_remote(const char *src,uint32_t *srflx);
#endif
