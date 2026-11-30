#!/usr/bin/env python3
"""panasonic_aes.py — pure-Python AES (arbitrary round count) + CBC, for offline
analysis of Panasonic Lumix firmware. Supports standard 10-round AES-128 (legacy
GH2/PTool scheme) and the 5-round Panasonic variant. No external deps.

Validated against two known-answer vectors (see selftest()):
  * NIST FIPS-197 AES-128 (rounds=10)
  * flickering-star panasonic_aes5.c physical-GM1 vector (rounds=5)
READ-ONLY: decrypts supplied bytes; never writes firmware.
"""
import hashlib, sys

def _gmul(a,b):
    p=0
    for _ in range(8):
        if b&1: p^=a
        hi=a&0x80; a=(a<<1)&0xff
        if hi: a^=0x1b
        b>>=1
    return p
# S-box
_box=[0]*256; _inv=[0]*256
def _rotl(v,n): return ((v<<n)|(v>>(8-n)))&0xff
for v in range(256):
    r=1 if v else 0
    for _ in range(254): r=_gmul(r,v)
    m=r^_rotl(r,1)^_rotl(r,2)^_rotl(r,3)^_rotl(r,4)^0x63
    _box[v]=m; _inv[m]=v

def expand_key(key, rounds):
    if len(key) != 16 or not isinstance(rounds, int) or not 1 <= rounds <= 10:
        raise ValueError('AES-128 requires a 16-byte key and 1..10 rounds')
    sch=bytearray(key); rcon=1
    for pos in range(16,16*(rounds+1),4):
        t=bytearray(sch[pos-4:pos])
        if pos%16==0:
            f=t[0]; t[0]=_box[t[1]]; t[1]=_box[t[2]]; t[2]=_box[t[3]]; t[3]=_box[f]
            t[0]^=rcon; rcon=_gmul(rcon,2)
        for i in range(4): sch.append(sch[pos-16+i]^t[i])
    return bytes(sch)

_mul = {n: tuple(_gmul(v, n) for v in range(256)) for n in (9, 11, 13, 14)}

def decrypt_block(ct, sch, rounds):
    if len(ct) != 16 or len(sch) != 16 * (rounds + 1):
        raise ValueError('invalid AES block or expanded-key length')
    st=[ct[i]^sch[16*rounds+i] for i in range(16)]
    for rnd in range(rounds-1,-1,-1):
        tmp=[_inv[st[(i+16-4*(i%4))%16]]^sch[16*rnd+i] for i in range(16)]
        if rnd==0: st=tmp
        else:
            st=[0]*16
            for c in range(0,16,4):
                for r in range(4):
                    st[c+r]=_mul[14][tmp[c+r]]^_mul[11][tmp[c+(r+1)%4]]^_mul[13][tmp[c+(r+2)%4]]^_mul[9][tmp[c+(r+3)%4]]
    return bytes(st)

def cbc_decrypt(data, key, iv, rounds=10):
    if len(data)%16 or len(key)!=16 or len(iv)!=16:
        raise ValueError('CBC requires aligned data, a 16-byte key and a 16-byte IV')
    sch=expand_key(key,rounds); out=bytearray(); prev=iv
    for off in range(0,len(data),16):
        blk=data[off:off+16]; dec=decrypt_block(blk,sch,rounds)
        out+=bytes(a^b for a,b in zip(dec,prev)); prev=blk
    return bytes(out)

def ecb_decrypt(data, key, rounds=10):
    if len(data)%16:
        raise ValueError('ECB requires block-aligned data')
    sch=expand_key(key,rounds); out=bytearray()
    for off in range(0,len(data),16): out+=decrypt_block(data[off:off+16],sch,rounds)
    return bytes(out)

def selftest():
    # NIST FIPS-197 AES-128 (10 rounds)
    k=bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    ct=bytes.fromhex("69c4e0d86a7b0430d8cdb78070b4c55a")
    pt=bytes.fromhex("00112233445566778899aabbccddeeff")
    if decrypt_block(ct, expand_key(k,10), 10)!=pt:
        raise RuntimeError('NIST vector failed')
    # flickering-star physical GM1 five-round vector
    k5=bytes.fromhex("350481b566d22d5b89dc46775e644622")
    ct5=bytes.fromhex("147069b0d8d7a35b439688d2b8e59278")
    pt5=bytes.fromhex("cd6a60a6c34c6893a76ad12db4d8bdf2")
    if decrypt_block(ct5, expand_key(k5,5), 5)!=pt5:
        raise RuntimeError('5-round vector failed')
    if not all(_inv[_box[i]]==i for i in range(256)):
        raise RuntimeError('S-box inverse check failed')
    return True

if __name__=="__main__":
    print("selftest:", "PASS" if selftest() else "FAIL")
