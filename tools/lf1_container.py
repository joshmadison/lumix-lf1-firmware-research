#!/usr/bin/env python3
# lf1_container.py — read-only Panasonic LF1 UPD container inspector/validator.
# Parses the container, validates integrity fields, emits JSON/CSV.
# READ-ONLY: never writes to the input. No decryption, no key handling.
import sys, struct, hashlib, json, math, collections, argparse, zlib
HDR_LEN = 0x200
TABLE_START = 0x2ec
ENTRY = 0x5c  # 92 bytes
def shannon(b):
    if not b: return 0.0
    c=collections.Counter(b); n=len(b)
    return -sum(v/n*math.log2(v/n) for v in c.values())
def parse(path):
    d=open(path,'rb').read()
    out={'file':path,'size':len(d),
         'sha256':hashlib.sha256(d).hexdigest(),
         'md5':hashlib.md5(d).hexdigest(),
         'crc32':'%08x'%(zlib.crc32(d)&0xffffffff)}
    out['magic']=d[0:4].decode('latin1').rstrip('\0')
    out['model']=d[12:16].decode('latin1').rstrip('\0')
    out['header0_u32']=[ '0x%08x'%x for x in struct.unpack('<24I', d[:0x60]) ]
    # image-level signature block at 0x200
    sig=d[0x200:0x2a0]
    out['sig_block']={'tag':sig[:16].split(b'\0')[0].decode('latin1'),
                      'sig64_hex':sig[0x20:0x60].hex(),
                      'sig64_nonzero':len(sig[0x20:0x60].rstrip(b'\0'))}
    regions=[]; off=TABLE_START
    while True:
        name=d[off:off+12].split(b'\0')[0]
        if not name or not all(32<c<127 for c in name): break
        fo,sz,addr,typ=struct.unpack('<4I', d[off+12:off+28])
        auth=d[off+28:off+28+48]
        blk=d[HDR_LEN+fo:HDR_LEN+fo+sz]
        sha=hashlib.sha256(blk).digest()
        plaintext_hash_ok = (auth[:32]==sha)
        iv=auth[32:48]
        regions.append({
            'name':name.decode(),'file_offset':fo,'size':sz,
            'load_addr':'0x%08x'%addr,'type':typ,
            'entropy':round(shannon(blk),4),
            'sha256_of_stored':sha.hex(),
            'authfield_digest':auth[:32].hex(),
            'stored_sha_matches_digest':plaintext_hash_ok,
            'iv_hex':iv.hex(),'iv_nonzero':any(iv),
            'size_mod16':sz%16,'size_mod512':sz%512,
            'classification':('plaintext/verified' if plaintext_hash_ok
                              else 'encrypted/ciphertext' if typ==3 else 'unknown')
        })
        off+=ENTRY
    out['table_end']='0x%x'%off
    out['region_count']=len(regions)
    out['regions']=regions
    return out
if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Read-only LF1 UPD container inspector')
    ap.add_argument('bin'); ap.add_argument('--json'); ap.add_argument('--csv')
    a=ap.parse_args()
    o=parse(a.bin)
    if a.json:
        open(a.json,'w').write(json.dumps(o,indent=2)); print('wrote',a.json)
    if a.csv:
        import csv
        with open(a.csv,'w',newline='') as f:
            w=csv.writer(f); w.writerow(['name','type','file_offset','size','load_addr','entropy','classification','iv_nonzero','size_mod16','stored_sha_matches_digest'])
            for r in o['regions']:
                w.writerow([r['name'],r['type'],r['file_offset'],r['size'],r['load_addr'],r['entropy'],r['classification'],r['iv_nonzero'],r['size_mod16'],r['stored_sha_matches_digest']])
        print('wrote',a.csv)
    if not a.json and not a.csv:
        print(json.dumps(o,indent=2))
