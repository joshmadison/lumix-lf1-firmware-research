#!/usr/bin/env python3
"""Compare archived LF1 payloads without executing the self-extracting EXE.

Uses Python zipfile for ZIP and an existing bsdtar for the RAR overlay. Firmware
bytes are read into memory, hashed, then discarded; no archive is executed.
"""
import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lf1_decrypt_verify import validate_output_path

ROOT=Path(__file__).resolve().parents[1]
EXPECTED={
    'LF1__V12.bin':'f0adea71f51a4784d5eb40a75229b37120b1a215ac3273bec1fcb0c8ae9e21ff',
    'LF1__V12.zip':'e668bb493906f9107378597562fd048ab46dfdf346a1c102170c0479b7321645',
    'LF1__V12.exe':'b38a06436cee57f0106b9c8bd27abb270cdf2e7430aec131cbe14a93c6bdc89c'}


def run():
    originals=ROOT/'firmware/original'
    report={'schema':1,'executed_vendor_exe':False,'files':[]}
    for name,want in EXPECTED.items():
        p=originals/name;data=p.read_bytes();actual=hashlib.sha256(data).hexdigest()
        if actual!=want:
            raise ValueError('distribution integrity mismatch: '+name)
        entry={'file':name,'size':len(data),'sha256':actual}
        if name.endswith('.zip'):
            with zipfile.ZipFile(p) as archive:
                entry['members']=[{'name':item.filename,'size':item.file_size,
                    'sha256':hashlib.sha256(archive.read(item)).hexdigest()}
                    for item in archive.infolist() if not item.is_dir()]
        elif name.endswith('.exe'):
            pe=struct.unpack_from('<I',data,0x3c)[0]
            count=struct.unpack_from('<H',data,pe+6)[0]
            table=pe+24+struct.unpack_from('<H',data,pe+20)[0]
            end=max(sum(struct.unpack_from('<II',data,table+i*40+16)) for i in range(count))
            entry['pe_overlay_offset']=end
            entry['rar4_magic']=data[end:end+7]==b'Rar!\x1a\x07\x00'
            tar=shutil.which('tar')
            if tar:
                names=subprocess.run([tar,'-tf',str(p)],capture_output=True,check=True,timeout=60)
                entry['archive_members']=names.stdout.decode('utf-8').splitlines()
                payload=subprocess.run([tar,'-xOf',str(p),'LF1__V12.bin'],capture_output=True,check=True,timeout=60)
                entry['payload_size']=len(payload.stdout)
                entry['payload_sha256']=hashlib.sha256(payload.stdout).hexdigest()
                entry['payload_equals_original']=entry['payload_sha256']==EXPECTED['LF1__V12.bin']
            else:
                entry['rar_extract_status']='not attempted: bsdtar unavailable'
        report['files'].append(entry)
    return report


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--json',type=Path,required=True)
    args=ap.parse_args()
    validate_output_path(args.json,ROOT/'firmware/original/LF1__V12.bin')
    result=run()
    args.json.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
