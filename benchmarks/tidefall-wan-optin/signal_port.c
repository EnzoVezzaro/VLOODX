/* Private qualification: vetted libsodium primitives, OpenSSL X509 digest.
 * Opaque secret handle; no persisted or exported X25519 secret. */
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include <dlfcn.h>
#include <openssl/pem.h>
#include <openssl/x509.h>
#include <openssl/evp.h>
#define SIGNAL_MAX 12288
#define SEAL_OVERHEAD 48
struct signal_box {
 void *lib;unsigned char pk[32],sk[32];
 int (*init)(void);int (*keypair)(unsigned char*,unsigned char*);int (*seal)(unsigned char*,const unsigned char*,unsigned long long,const unsigned char*);int (*unseal)(unsigned char*,const unsigned char*,unsigned long long,const unsigned char*,const unsigned char*);
 int (*signpair)(unsigned char*,unsigned char*,const unsigned char*);int (*sign)(unsigned char*,unsigned long long*,const unsigned char*,unsigned long long,const unsigned char*);int (*verify)(const unsigned char*,const unsigned char*,unsigned long long,const unsigned char*);void (*zero)(void*,size_t);
};
void tf_signal_free(struct signal_box*p){if(!p)return;if(p->zero)p->zero(p->sk,32);if(p->lib)dlclose(p->lib);free(p);}
#define LOAD(field,sym) do{*(void**)(&p->field)=dlsym(p->lib,sym);if(!p->field)goto fail;}while(0)
struct signal_box *tf_signal_new(void){struct signal_box*p=calloc(1,sizeof(*p));if(!p)return NULL;p->lib=dlopen("libsodium.so.23",RTLD_NOW|RTLD_LOCAL);if(!p->lib)goto fail;
 LOAD(init,"sodium_init");LOAD(keypair,"crypto_box_keypair");LOAD(seal,"crypto_box_seal");LOAD(unseal,"crypto_box_seal_open");LOAD(signpair,"crypto_sign_seed_keypair");LOAD(sign,"crypto_sign_detached");LOAD(verify,"crypto_sign_verify_detached");LOAD(zero,"sodium_memzero");if(p->init()<0||p->keypair(p->pk,p->sk)!=0)goto fail;return p;
fail:tf_signal_free(p);return NULL;}
int tf_signal_public(struct signal_box*p,uint8_t*out,size_t n){if(!p||!out||n!=32)return -1;memcpy(out,p->pk,32);return 0;}
int tf_signal_sign(struct signal_box*p,const uint8_t*seed,size_t sn,const uint8_t*m,size_t mn,uint8_t*out,size_t on){if(!p||!seed||sn!=32||!m||!mn||mn>SIGNAL_MAX||!out||on!=64)return -1;uint8_t pk[32],sk[64];unsigned long long len=0;int r=p->signpair(pk,sk,seed);if(!r)r=p->sign(out,&len,m,mn,sk);p->zero(sk,64);return r==0&&len==64?0:-1;}
int tf_signal_verify(struct signal_box*p,const uint8_t*pk,size_t pn,const uint8_t*m,size_t mn,const uint8_t*sig,size_t sn){if(!p||!pk||pn!=32||!m||!mn||mn>SIGNAL_MAX||!sig||sn!=64)return -1;return p->verify(sig,m,mn,pk);}
int tf_signal_seal(struct signal_box*p,const uint8_t*pk,size_t pn,const uint8_t*m,size_t mn,uint8_t*out,size_t on){if(!p||!pk||pn!=32||!m||!mn||mn>SIGNAL_MAX||!out||on!=mn+SEAL_OVERHEAD)return -1;return p->seal(out,m,mn,pk);}
int tf_signal_open(struct signal_box*p,const uint8_t*c,size_t cn,uint8_t*out,size_t on){if(!p||!c||cn<=SEAL_OVERHEAD||cn>SIGNAL_MAX+SEAL_OVERHEAD||!out||on!=cn-SEAL_OVERHEAD)return -1;return p->unseal(out,c,cn,p->pk,p->sk);}
int tf_signal_cert_digest(const uint8_t*pem,size_t n,uint8_t*out,size_t cap){if(!pem||!n||n>65536||!out||cap!=32)return -1;BIO*b=BIO_new_mem_buf(pem,(int)n);if(!b)return -1;X509*x=PEM_read_bio_X509(b,NULL,NULL,NULL);BIO_free(b);if(!x)return -1;unsigned int size=0;int ok=X509_digest(x,EVP_sha256(),out,&size);X509_free(x);return ok==1&&size==32?0:-1;}
