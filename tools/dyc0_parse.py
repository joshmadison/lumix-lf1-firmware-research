#!/usr/bin/env python3
"""dyc0_parse.py — read-only parser for the LF1 'DYC0' resource (region ninsho_fc2).

FINDING (Phase 3, CONFIRMED): DYC0 is a raster GRAYSCALE BITMAP (240x320, 8-bit),
NOT a color/gamma curve table. It is followed by 0xFF padding to the region size.
This tool parses the header, validates the layout, and extracts the image plane.
READ-ONLY: never writes to the firmware image.
"""
import sys, struct, hashlib, json, argparse
HDR=0x200; ENTRY=0x5c; TBL=0x2ec
def find_region(d, name):
    off=TBL
    while True:
        nm=d[off:off+12].split(b'\0')[0]
        if not nm or not all(32<c<127 for c in nm): break
        fo,sz,addr,typ=struct.unpack('<4I', d[off+12:off+28])
        if nm.decode()==name: return d[HDR+fo:HDR+fo+sz]
        off+=ENTRY
    return None
def parse_dyc0(blk):
    assert blk[:4]==b'DYC0', "bad magic %r"%blk[:4]
    u=struct.unpack('<8I', blk[4:36])
    packed=u[2]; width=packed & 0xFFFF; height=(packed>>16)&0xFFFF
    data_off=u[3]; data_size=u[4]; stride=u[6]
    meta={'magic':'DYC0','region_size':len(blk),
          'hdr_word1':u[0],'hdr_word2_componentish':u[1],
          'width':width,'height':height,'data_offset':data_off,
          'data_size':data_size,'row_stride':stride,
          'expected_data_size':width*height,
          'layout_consistent': (data_size==width*height==stride*height),
          'pad_byte':None,'pad_bytes':0}
    img=blk[data_off:data_off+data_size]
    tail=blk[data_off+data_size:]
    if tail:
        meta['pad_byte']=tail[0]; meta['pad_bytes']=len(tail)
        meta['pad_uniform']=(tail==bytes([tail[0]])*len(tail))
    meta['image_sha256']=hashlib.sha256(img).hexdigest()
    return meta, img
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('bin'); ap.add_argument('--out-raw'); ap.add_argument('--out-json'); ap.add_argument('--out-png')
    a=ap.parse_args()
    d=open(a.bin,'rb').read()
    blk=find_region(d,'ninsho_fc2')
    if blk is None: sys.exit("ninsho_fc2 not found")
    meta,img=parse_dyc0(blk)
    print(json.dumps(meta,indent=2))
    if a.out_raw: open(a.out_raw,'wb').write(img); print('wrote',a.out_raw)
    if a.out_json: open(a.out_json,'w').write(json.dumps(meta,indent=2)); print('wrote',a.out_json)
    if a.out_png:
        try:
            import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
            arr=np.frombuffer(img,np.uint8).reshape(meta['height'],meta['width'])
            plt.imsave(a.out_png, arr, cmap='gray'); print('wrote',a.out_png)
        except Exception as e: print('png skipped:',e)
