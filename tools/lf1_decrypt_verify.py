#!/usr/bin/env python3
"""lf1_decrypt_verify.py — attempt FC-5.2: decrypt an LF1 region and verify its
plaintext SHA-256 against the stored directory digest. Honest pass/fail: SUCCESS
is reported ONLY on a cryptographic SHA-256 match (never on resemblance/strings).

Given a candidate key, tries AES-CBC (IV = entry IV field, zero IV, or fixed IV)
and ECB, at 10 rounds (legacy AES-128) and 5 rounds (Panasonic variant).
READ-ONLY on the firmware.
"""
import sys, os, struct, hashlib, json, argparse
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panasonic_aes as A

HDR=0x200; ENTRY=0x5c; TBL=0x2ec
ORIGINAL_DIR = Path(__file__).resolve().parents[1] / 'firmware' / 'original'

def validate_output_path(output, input_path):
    """Protect original archives as well as the input, including existing aliases."""
    dest = Path(output).resolve()
    source = Path(input_path).resolve()
    protected = ORIGINAL_DIR.resolve()
    if dest == source or dest == protected or protected in dest.parents:
        raise ValueError('report must not overwrite input or original firmware')
    if dest.exists():
        originals = [p for p in protected.rglob('*') if p.is_file()]
        for p in [source] + originals:
            if p.exists() and dest.samefile(p):
                raise ValueError('report aliases an input or original firmware file')
    return dest

def regions(d):
    if len(d) < TBL or d[:4] != b'UPD\0':
        raise ValueError('missing or truncated UPD header')
    count = struct.unpack_from('<I', d, 0x2e8)[0]
    if not 0 < count <= 1024 or TBL + count * ENTRY > len(d):
        raise ValueError('invalid or truncated region table')
    off=TBL; out=[]; names=set()
    for _ in range(count):
        nm=bytes(d[off:off+12]).split(b'\0')[0]
        if not nm or not all(32<c<127 for c in nm) or nm in names:
            raise ValueError('invalid or duplicate region name')
        names.add(nm)
        fo,sz,addr,typ=struct.unpack('<4I', d[off+12:off+28])
        if HDR+fo < TBL+count*ENTRY or HDR+fo+sz > len(d):
            raise ValueError('region outside payload bounds')
        digest=d[off+28:off+60]; iv1=d[off+60:off+76]; iv2=d[off+76:off+92]
        out.append(dict(name=nm.decode(),fo=fo,sz=sz,addr=addr,typ=typ,
                        digest=digest,iv1=iv1,iv2=iv2,
                        blob=d[HDR+fo:HDR+fo+sz])); off+=ENTRY
    return out

def attempt(region, key, fixed_iv=None, codec=A):
    """Return (label, matched, plaintext_sha256, head_hex) for distinct trials.

    iv1/iv2 are legacy field names; their cryptographic meaning is unconfirmed.
    """
    blob=region['blob']; want=region['digest'].hex()
    if not blob or len(blob)%16: return []
    trials=[]
    ivs={'ivfield':region['iv1'],'iv2field':region['iv2'],'zero':b'\0'*16}
    if fixed_iv: ivs['fixed']=fixed_iv
    # The reserved field and zero IV are identical on LF1. Do not count aliases
    # as independent experiments.
    ivs = dict((name, iv) for i, (name, iv) in enumerate(ivs.items())
               if iv not in list(ivs.values())[:i])
    for rounds in (10,5):
        for ivname,iv in ivs.items():
            pt=codec.cbc_decrypt(blob,key,iv,rounds)
            h=hashlib.sha256(pt).hexdigest()
            trials.append((f"CBC/{rounds}r/{ivname}", h==want, h, pt[:16].hex()))
        pt=codec.ecb_decrypt(blob,key,rounds)
        h=hashlib.sha256(pt).hexdigest()
        trials.append((f"ECB/{rounds}r", h==want, h, pt[:16].hex()))
    return trials

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('bin'); ap.add_argument('--key',action='append',required=True,help='16-byte key hex (repeatable)')
    ap.add_argument('--region',action='append',help='region name(s); default: boot')
    ap.add_argument('--fixed-iv',help='extra fixed IV hex to try')
    ap.add_argument('--json')
    a=ap.parse_args()
    if a.json:
        try:
            validate_output_path(a.json, a.bin)
        except ValueError as exc:
            ap.error(str(exc))
    d=Path(a.bin).read_bytes()
    if hashlib.sha256(d).hexdigest()!='f0adea71f51a4784d5eb40a75229b37120b1a215ac3273bec1fcb0c8ae9e21ff':
        ap.error('LF1 original integrity mismatch')
    regs={r['name']:r for r in regions(d)}
    names=a.region or ['boot']
    fixed=bytes.fromhex(a.fixed_iv) if a.fixed_iv else None
    if fixed is not None and len(fixed) != 16:
        ap.error('fixed IV must contain 16 bytes')
    report={'fc5_2_success':False,'results':[]}
    for kn in a.key:
        key=bytes.fromhex(kn)
        if len(key) != 16:
            ap.error('candidate key must contain 16 bytes')
        for name in names:
            r=regs[name]
            if r['typ'] != 3:
                ap.error('FC-5.2 requires an encrypted/type-3 region')
            for label,matched,h,head in attempt(r,key,fixed):
                rec=dict(key=kn,region=name,method=label,plaintext_sha256=h,
                         stored_digest=r['digest'].hex(),match=matched,plaintext_head=head)
                report['results'].append(rec)
                if matched: report['fc5_2_success']=True
                tag='*** FC-5.2 MATCH ***' if matched else 'no'
                print(f"[{tag}] key={kn[:8]}.. region={name} {label}: sha={h[:16]}.. (want {r['digest'].hex()[:16]}..)")
    print("\nFC-5.2:", "ACHIEVED" if report['fc5_2_success'] else "not achieved with tested keys")
    if a.json: open(a.json,'w').write(json.dumps(report,indent=2))
if __name__=='__main__': main()
