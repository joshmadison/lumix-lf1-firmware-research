#!/usr/bin/env python3
"""rombackup_analyze.py — offline, format-agnostic analyzer for Panasonic LF1
ROM BACKUP exports (<Model>U.TXT = user setup, <Model>F.TXT = electrical adjustment),
produced by the service menu ROM BACKUP -> DSC->SD (read-only on the camera).

This tool makes NO assumptions about the internal format (text key=value, hex, or
binary) — it identifies and describes whatever is actually present. It never
modifies the camera and never writes back.

Capabilities: identify | structure | stats | extract | compare | privacy-scan.
PRIVACY: `scan`/`redact` find and mask device-specific identifiers (serial numbers,
MAC addresses, SSIDs, long digit runs) BEFORE anything is shared or committed.

Usage:
  rombackup_analyze.py identify FILE
  rombackup_analyze.py structure FILE
  rombackup_analyze.py extract  FILE [--json OUT]
  rombackup_analyze.py redact   FILE --out REDACTED [--report OUT.json]
  rombackup_analyze.py compare  FILE_A FILE_B
"""
import sys, re, json, math, argparse, collections, hashlib

def read(path): return open(path,'rb').read()

def identify(data):
    n=len(data)
    printable=sum(1 for b in data if 9<=b<=13 or 32<=b<=126)
    ratio = printable/n if n else 0
    nul = data.count(0)
    is_text = ratio>0.85 and nul==0
    enc=None
    if is_text:
        for e in ('ascii','utf-8','latin-1'):
            try: data.decode(e); enc=e; break
            except Exception: pass
    # crlf?
    crlf = data.count(b'\r\n'); lf=data.count(b'\n')
    return {"bytes":n,"sha256":hashlib.sha256(data).hexdigest(),
            "printable_ratio":round(ratio,4),"nul_bytes":nul,
            "classification":"text" if is_text else "binary/mixed",
            "text_encoding":enc,"line_endings":("CRLF" if crlf else "LF" if lf else "none"),
            "line_count":(data.count(b'\n')+1) if is_text else None}

def shannon(data):
    if not data: return 0.0
    c=collections.Counter(data); nn=len(data)
    return round(-sum(v/nn*math.log2(v/nn) for v in c.values()),4)

def structure(data):
    info=identify(data); out={"identify":info,"entropy_bits_per_byte":shannon(data)}
    if info["classification"]=="text":
        txt=data.decode(info["text_encoding"] or "latin-1", "replace")
        lines=txt.splitlines()
        kv=sum(1 for l in lines if re.match(r'^\s*[\w.\-\[\]]+\s*[:=]\s*\S', l))
        hexlines=sum(1 for l in lines if re.fullmatch(r'[0-9A-Fa-f ]{8,}', l.strip() or 'x'))
        seps=collections.Counter()
        for l in lines:
            for s in (':','=',',',';','\t'):
                if s in l: seps[s]+=1
        out["text"]={"lines":len(lines),"kv_like_lines":kv,"hexdump_like_lines":hexlines,
                     "common_separators":dict(seps.most_common(3)),
                     "sample_head":lines[:8]}
    else:
        # binary: look for record stride via simple autocorrelation on first 64KB
        import struct as _s
        b=data[:65536]
        best=None
        if len(b)>512:
            import numpy as _np
            x=_np.frombuffer(b,dtype=_np.uint8).astype(float); x-=x.mean()
            ac=_np.correlate(x,x,'full')[len(x)-1:]
            if ac[0]!=0:
                ac=ac/ac[0]
                lags=range(4,min(2048,len(ac)))
                best=max(lags,key=lambda L: ac[L]); best={"stride":int(best),"ac":round(float(ac[best]),3)}
        out["binary"]={"likely_record_stride":best,"ascii_strings":_strings(data)[:10]}
    return out

def _strings(data,minlen=4):
    return [m.decode('latin-1') for m in re.findall(rb'[\x20-\x7e]{%d,}'%minlen, data)]

# ---- privacy ----
PRIV_PATTERNS = {
 "mac": re.compile(rb'(?i)(?:[0-9a-f]{2}[:\-]){5}[0-9a-f]{2}'),
 "long_digits": re.compile(rb'\b\d{8,}\b'),               # serials, counters
 "serial_kw": re.compile(rb'(?i)(serial|s/?n|ser_no)\s*[:=]\s*\S+'),
 "ssid_kw":  re.compile(rb'(?i)(ssid|essid)\s*[:=]\s*\S+'),
 "passwd_kw":re.compile(rb'(?i)(pass|pwd|key|psk|wpa)\s*[:=]\s*\S+'),
 "hostname": re.compile(rb'(?i)(hostname|devname|device.?name)\s*[:=]\s*\S+'),
}
def privacy_scan(data):
    hits={}
    for name,pat in PRIV_PATTERNS.items():
        found=pat.findall(data)
        if found: hits[name]=len(found)
    return hits
def redact(data):
    red=data; report=privacy_scan(data)
    for name,pat in PRIV_PATTERNS.items():
        red=pat.sub(lambda m: (m.group(0)[:0]+b'[REDACTED:'+name.encode()+b']'), red)
    return red, report

def compare(a,b):
    ia,ib=identify(a),identify(b)
    same=ia["sha256"]==ib["sha256"]
    res={"identical":same,"a":ia,"b":ib}
    if ia["classification"]==ib["classification"]=="text":
        la=a.decode('latin-1').splitlines(); lb=b.decode('latin-1').splitlines()
        import difflib
        diff=[d for d in difflib.unified_diff(la,lb,lineterm='') if d[:1] in '+-' and d[:2] not in ('++','--')]
        res["text_diff_lines"]=len(diff); res["sample_diff"]=diff[:20]
    return res

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest='cmd',required=True)
    for c in ('identify','structure'): sp=sub.add_parser(c); sp.add_argument('file')
    sp=sub.add_parser('extract'); sp.add_argument('file'); sp.add_argument('--json')
    sp=sub.add_parser('scan'); sp.add_argument('file')
    sp=sub.add_parser('redact'); sp.add_argument('file'); sp.add_argument('--out',required=True); sp.add_argument('--report')
    sp=sub.add_parser('compare'); sp.add_argument('file_a'); sp.add_argument('file_b')
    a=ap.parse_args()
    if a.cmd=='identify': print(json.dumps(identify(read(a.file)),indent=2))
    elif a.cmd=='structure': print(json.dumps(structure(read(a.file)),indent=2,default=str))
    elif a.cmd=='extract':
        o=structure(read(a.file))
        if a.json: open(a.json,'w').write(json.dumps(o,indent=2,default=str)); print('wrote',a.json)
        else: print(json.dumps(o,indent=2,default=str))
    elif a.cmd=='scan': print(json.dumps(privacy_scan(read(a.file)),indent=2))
    elif a.cmd=='redact':
        red,rep=redact(read(a.file)); open(a.out,'wb').write(red)
        print(json.dumps({"redacted_to":a.out,"findings":rep},indent=2))
        if a.report: open(a.report,'w').write(json.dumps(rep,indent=2))
    elif a.cmd=='compare': print(json.dumps(compare(read(a.file_a),read(a.file_b)),indent=2,default=str))

if __name__=='__main__': main()
