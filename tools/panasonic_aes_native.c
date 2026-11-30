/* Project-local acceleration of panasonic_aes.py, not a camera-side binary.
 * Arbitrary reduced-round AES-128 decryption; no I/O and no device access.
 * Build: gcc -O3 -shared -o env/lf1_aes_native.dll tools/panasonic_aes_native.c
 * Byte-oriented reference algorithm; no hardware AES dependency.
 */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif

static uint8_t mul(uint8_t a, uint8_t b) {
    uint8_t p=0;
    for (int i=0;i<8;i++) {
        if (b&1) p^=a;
        uint8_t hi=a&128; a<<=1; if(hi) a^=0x1b; b>>=1;
    }
    return p;
}
static uint8_t rot(uint8_t a,int n) { return (uint8_t)((a<<n)|(a>>(8-n))); }

API int lf1_aes_decrypt(const uint8_t *input, size_t size,
                       const uint8_t *key, const uint8_t *iv,
                       int rounds, int cbc, uint8_t *output) {
    if (!input || !key || !iv || !output || size%16 || rounds<1 || rounds>10)
        return -1;
    /* Per-call tables avoid shared mutable initialization/thread races. */
    uint8_t box[256],inv[256],m9[256],m11[256],m13[256],m14[256];
    for (int v=0;v<256;v++) {
        uint8_t x=v?1:0;
        for(int i=0;i<254;i++) x=mul(x,(uint8_t)v);
        uint8_t s=x^rot(x,1)^rot(x,2)^rot(x,3)^rot(x,4)^0x63;
        box[v]=s;inv[s]=(uint8_t)v;
        m9[v]=mul((uint8_t)v,9); m11[v]=mul((uint8_t)v,11);
        m13[v]=mul((uint8_t)v,13); m14[v]=mul((uint8_t)v,14);
    }
    uint8_t sch[176];memcpy(sch,key,16);uint8_t rc=1;
    for(int pos=16;pos<16*(rounds+1);pos+=4) {
        uint8_t t[4];memcpy(t,sch+pos-4,4);
        if(pos%16==0) {
            uint8_t first=t[0];t[0]=box[t[1]]^rc;t[1]=box[t[2]];
            t[2]=box[t[3]];t[3]=box[first];rc=mul(rc,2);
        }
        for(int i=0;i<4;i++) sch[pos+i]=sch[pos-16+i]^t[i];
    }
    uint8_t prev[16];memcpy(prev,iv,16);
    for(size_t off=0;off<size;off+=16) {
        uint8_t st[16],tmp[16],ct[16];memcpy(ct,input+off,16);
        for(int i=0;i<16;i++) st[i]=ct[i]^sch[16*rounds+i];
        for(int rnd=rounds-1;rnd>=0;rnd--) {
            for(int i=0;i<16;i++)
                tmp[i]=inv[st[(i+16-4*(i%4))%16]]^sch[16*rnd+i];
            if(rnd==0) memcpy(st,tmp,16);
            else for(int c=0;c<16;c+=4) for(int row=0;row<4;row++)
                st[c+row]=m14[tmp[c+row]]^m11[tmp[c+(row+1)%4]]^
                          m13[tmp[c+(row+2)%4]]^m9[tmp[c+(row+3)%4]];
        }
        for(int i=0;i<16;i++) output[off+i]=st[i]^(cbc?prev[i]:0);
        memcpy(prev,ct,16);
    }
    return 0;
}
