#!/usr/bin/env python3
"""Bounded, reproducible LF1 hypothesis probe. No brute force or device access.

Tests public legacy keys and explicitly identified image-derived candidates on
small encrypted modules. Reports full SHA-256 decisions, not string heuristics.
Also inventories uncovered bytes and known-fill digest hypotheses.
"""
import argparse
import hashlib
import json
import struct
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lf1_decrypt_verify as verify
import panasonic_aes as aes

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL_SHA = 'f0adea71f51a4784d5eb40a75229b37120b1a215ac3273bec1fcb0c8ae9e21ff'


def candidates(data, regions):
    out = {}
    def add(label, key):
        if len(key) == 16:
            out.setdefault(key, []).append(label)
    # Optional historical dataset (present in the full research tree, not in the
    # public repo). Degrade gracefully when it is absent.
    hist_path = ROOT / 'findings' / 'data' / 'fc5_2_results.json'
    if hist_path.exists():
        historical = json.loads(hist_path.read_text())
        for i, value in enumerate(historical.get('keys_tested', [])):
            add('historical-public-key-%d' % i, bytes.fromhex(value.split()[0]))
    add('public-five-round-KAT-key', bytes.fromhex('350481b566d22d5b89dc46775e644622'))
    for r in regions:
        add(r['name']+':param', r['iv1'])
        add(r['name']+':digest-prefix', r['digest'][:16])
        add(r['name']+':digest-suffix', r['digest'][16:])
        if r['name'] == 'ninsho_fc1':
            add('ninsho_fc1:first-16-stored-bytes', r['blob'][:16])
    # Documented, finite metadata-derived hypotheses, not password guessing.
    add('header:first-16', data[:16])
    add('header:version-and-stamp', data[0x18:0x28])
    return out


def inspect(data, regs):
    occupied = sorted((0x200+r['fo'], 0x200+r['fo']+r['sz'])
                      for r in regs if r['sz'])
    gaps = []; end = verify.TBL + len(regs)*verify.ENTRY
    for a, b in occupied:
        if a < end:
            raise ValueError('overlapping module ranges')
        if a > end:
            gaps.append((end, a))
        end = b
    if end < len(data):
        gaps.append((end, len(data)))
    gap_info = []
    for a, b in gaps:
        blob = data[a:b]
        gap_info.append({'start':a, 'size':b-a, 'distinct_bytes':len(set(blob)),
                         'sha256':hashlib.sha256(blob).hexdigest(),
                         'uniform_byte':blob[0] if len(set(blob)) == 1 else None})
    fill = []
    for r in regs:
        if r['typ'] != 3:
            continue
        matches = [v for v in (0,255) if hashlib.sha256(bytes([v])*r['sz']).digest() == r['digest']]
        fill.append({'region':r['name'], 'size':r['sz'], 'uniform_plaintext_digest_matches':matches})
    return {'payload_gaps':gap_info, 'encrypted_uniform_fill_oracles':fill,
            'crc32_matches': __import__('zlib').crc32(data[0x200:]) == struct.unpack_from('<I',data,0x40)[0]}


def run(path, max_region_bytes=32768, codec=aes, checkpoint=None):
    if checkpoint is not None:
        checkpoint=verify.validate_output_path(checkpoint,path)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != ORIGINAL_SHA:
        raise ValueError('expected integrity-verified original LF1 V1.2')
    aes.selftest()
    regs = verify.regions(data)
    keys = candidates(data, regs)
    selected = [r for r in regs if r['typ']==3 and 0 < r['sz'] <= max_region_bytes]
    started = time.monotonic()
    result = {'schema':1, 'input_sha256':ORIGINAL_SHA, 'candidate_count':len(keys),
              'max_region_bytes':max_region_bytes,
              'tested_regions':[r['name'] for r in selected],
              'scope':'Explicit public/metadata-derived keys; AES-128 10r/5r CBC/ECB only. Negative results do not exclude other derivations, ciphers, keys or regions.',
              'structure':inspect(data, regs), 'trials':[], 'fc5_2_success':False,
              'completed':False, 'completed_regions':[],
              'backend':{'name':type(codec).__name__, 'binary_sha256':getattr(codec,'sha256',None)}}
    # IV values are distinct after verify.attempt deduplication. No full-keyspace search.
    for ri, r in enumerate(selected):
        for key, labels in keys.items():
            for method, match, digest, _ in verify.attempt(r, key, codec=codec):
                result['trials'].append({'region':r['name'], 'candidate_sources':labels,
                    'candidate_hex':key.hex(), 'method':method,
                    'plaintext_sha256':digest, 'expected_sha256':r['digest'].hex(), 'match':match})
                result['fc5_2_success'] |= match
        result['completed_regions'].append(r['name'])
        if checkpoint:
            checkpoint.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        print('Completed',r['name'],ri+1,'/',len(selected),flush=True)
    result['trial_count'] = len(result['trials'])
    result['elapsed_seconds'] = round(time.monotonic()-started,3)
    result['completed']=True
    if hashlib.sha256(path.read_bytes()).hexdigest() != ORIGINAL_SHA:
        raise RuntimeError('input changed during probe')
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--bin',type=Path,default=ROOT/'firmware/original/LF1__V12.bin')
    ap.add_argument('--json',type=Path,required=True)
    ap.add_argument('--max-region-bytes',type=int,default=2048)
    ap.add_argument('--native-library',type=Path,help='explicit project-built acceleration library')
    args=ap.parse_args()
    try:
        verify.validate_output_path(args.json,args.bin)
    except ValueError as exc:
        ap.error(str(exc))
    codec=aes
    if args.native_library:
        from panasonic_aes_native import NativeAES
        codec=NativeAES(args.native_library)
    result=run(args.bin,args.max_region_bytes,codec,args.json)
    args.json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('candidate_count','tested_regions','trial_count','elapsed_seconds','fc5_2_success')}))


if __name__=='__main__':
    main()
