#!/usr/bin/env python3
"""
pana_resource_explorer.py — Panasonic UPD firmware Resource Explorer (read-only)

A reusable CLI/library to inspect Panasonic Lumix "UPD" firmware containers across
generations (2009 TZ6-style whole-file-encrypted, and 2013 TZ40/LF1-style
per-module-encrypted), list and extract modules, and parse the known resource
formats recovered from the decrypted TZ6 reference (findings/30, 31):
  - osddata : UTF-16LE multilingual UI/menu text store
  - osdover : hierarchical offset-table graphics/glyph directory (magic 0x12345678)

IMPORTANT CONFIDENCE NOTES
  * Resource layouts are CONFIRMED for TZ6 (2009) and are REFERENCE formats; they
    are a HYPOTHESIS for the LF1 until shown on LF1 data.
  * "Readable in a decrypted image" != "distributed in clear". TZ6's whole file is
    stream-encrypted; its resources are readable only post-decryption. 2013 images
    mark resource modules flags=3 (encrypted in the distributed file).

Read-only: never writes to, decrypts, or reflashes the LF1. Run with `python3 -I`.

Commands:
  info     <fw.bin>                       container + module table (generation-aware)
  extract  <fw.bin> <module> <out.bin>    write one module's bytes to a file
  strings  <fw.bin> <module> [--json f]   UTF-16LE + ASCII catalog from a module
  osdover  <fw.bin> <module> [--json f]   parse the 0x12345678 offset-table directory
  verify   <fw.bin>                       per-module SHA-256 digest check (2013 gen)
"""
import sys, struct, hashlib, math, collections, re, json

# ---------- container parsing ----------
def shannon(b):
    if not b: return 0.0
    c = collections.Counter(b); n = len(b)
    return -sum(v/n*math.log2(v/n) for v in c.values())

def load(path):
    return open(path, 'rb').read()

def container_info(d):
    info = {"size": len(d), "magic": d[0:4].decode('latin1','replace'),
            "model": d[0x0C:0x0C+12].split(b'\x00')[0].decode('latin1','replace'),
            "sha256": hashlib.sha256(d).hexdigest()}
    mods = []
    gen = None
    count = struct.unpack_from('<I', d, 0x400)[0]
    if 0 < count < 64:  # 2009 table @0x400
        ok, tmp = True, []
        for i in range(count):
            e = d[0x404+i*0x18:0x404+(i+1)*0x18]
            if len(e) < 0x18: ok=False; break
            nm = e[0:8].split(b'\x00')[0]
            if not nm or not all(32<=x<127 for x in nm): ok=False; break
            off = 0x200 + struct.unpack_from('<I', e, 12)[0]
            size = struct.unpack_from('<I', e, 16)[0]
            flash = struct.unpack_from('<I', e, 20)[0]
            tmp.append({"name": nm.decode('latin1'), "offset": off, "size": size,
                        "load": flash, "flags": None, "digest": None})
        if ok and tmp: mods, gen = tmp, "2009-whole-file"
    if not mods:
        mcount = struct.unpack_from('<I', d, 0x2E8)[0]
        if 0 < mcount < 128:  # 2013 module table @0x2EC
            for i in range(mcount):
                e = d[0x2EC+i*92:0x2EC+(i+1)*92]
                if len(e) < 92: break
                nm = e[0:12].split(b'\x00')[0].decode('latin1','replace')
                off, size, load, flags = struct.unpack_from('<IIII', e, 12)
                off += 0x200  # Both UPD generations store body-relative offsets.
                if off + size > len(d):
                    raise ValueError('module exceeds input bounds')
                mods.append({"name": nm, "offset": off, "size": size, "load": load,
                             "flags": flags, "digest": e[28:60].hex(),
                             "param": e[60:76].hex()})
            gen = "2013-per-module"
    for m in mods:
        seg = d[m["offset"]:m["offset"]+m["size"]] if m["size"] else b''
        m["entropy"] = round(shannon(seg[:1<<16]), 3)
        m["encrypted_hint"] = (m["flags"] == 3) or (m["entropy"] > 7.5)
    info["generation"] = gen
    info["modules"] = mods
    return info

def get_module(d, info, name):
    for m in info["modules"]:
        if m["name"] == name:
            return m, d[m["offset"]:m["offset"]+m["size"]]
    raise SystemExit("module not found: %s (have: %s)" %
                     (name, ", ".join(m["name"] for m in info["modules"])))

# ---------- resource parsers ----------
def parse_strings(seg):
    u16 = [s.decode('utf-16le','replace') for s in
           re.findall(rb'(?:[ -~]\x00){3,}', seg)]
    asc = [s.decode('latin1') for s in re.findall(rb'[ -~]{4,}', seg)]
    return {"utf16le_count": len(u16), "ascii_count": len(asc),
            "utf16le": sorted(set(u16)), "ascii": sorted(set(asc))}

def parse_osdover(seg):
    if len(seg) < 8 or struct.unpack_from('<I', seg, 0)[0] != 0x12345678:
        return {"ok": False, "reason": "no 0x12345678 magic (encrypted or different format)",
                "entropy": round(shannon(seg[:1<<16]), 3)}
    # detect base: try progressively coarser masks on the first pointer
    p1 = struct.unpack_from('<I', seg, 4)[0]
    best = None
    for mask in (0xFFFF0000, 0xFFF00000, 0xFF000000):
        base = p1 & mask
        offs, i = [], 1
        while True:
            v = struct.unpack_from('<I', seg, i*4)[0]
            o = v - base
            if 0 <= o < len(seg):
                offs.append(o); i += 1
                if i > 100000: break
            else:
                break
        if best is None or len(offs) > len(best[1]):
            best = (base, offs)
    base, offs = best
    return {"ok": True, "magic": "0x12345678", "base": "%#x" % base,
            "root_entries": len(offs),
            "first_offsets": ["%#x" % o for o in offs[:16]],
            "note": "hierarchical offset-table directory; root entries point to "
                    "sub-tables / leaf glyph-icon blobs (nested 0x780a-based pointers)"}

def verify_digests(d, info):
    """For 2013 'clear' (flags=2) modules, classify what the stored SHA-256 digest
    describes: stored bytes or a trivial fill. An unexplained mismatch does not
    establish provisioning, secrets or device-specific canonical content."""
    out = []
    for m in info["modules"]:
        if m.get("digest") and m["flags"] == 2:
            size = m["size"]
            seg = d[m["offset"]:m["offset"]+size]
            dg = m["digest"]
            h_seg = hashlib.sha256(seg).hexdigest()
            h_ff = hashlib.sha256(b'\xff'*size).hexdigest()
            h_00 = hashlib.sha256(b'\x00'*size).hexdigest()
            kind = ("stored-bytes" if h_seg == dg else
                    "erased-0xFF" if h_ff == dg else
                    "zero-fill" if h_00 == dg else
                    "unexplained-mismatch")
            out.append({"name": m["name"], "size": size, "stored": dg,
                        "digest_describes": kind, "match": h_seg == dg})
    return out

# ---------- CLI ----------
def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(2)
    cmd, fw = sys.argv[1], sys.argv[2]
    d = load(fw)
    info = container_info(d)
    def maybe_json(obj):
        if "--json" in sys.argv:
            out = sys.argv[sys.argv.index("--json")+1]
            json.dump(obj, open(out, "w"), indent=2); print("wrote", out)

    if cmd == "info":
        print("model=%s magic=%s size=%d generation=%s" %
              (info["model"], info["magic"], info["size"], info["generation"]))
        for i, m in enumerate(info["modules"]):
            fl = {2:"clear",3:"enc"}.get(m["flags"], "-")
            print("  %02d %-11s off=%#09x size=%#09x load=%#09x flags=%s H=%.2f%s" %
                  (i, m["name"], m["offset"], m["size"], m["load"], fl, m["entropy"],
                   "  [enc?]" if m["encrypted_hint"] else ""))
        maybe_json(info)
    elif cmd == "extract":
        name, outp = sys.argv[3], sys.argv[4]
        m, seg = get_module(d, info, name)
        open(outp, "wb").write(seg)
        print("wrote %s (%d bytes) load=%#x flags=%s" % (outp, len(seg), m["load"], m["flags"]))
    elif cmd == "strings":
        name = sys.argv[3]
        m, seg = get_module(d, info, name)
        if m["encrypted_hint"]:
            print("WARNING: %s looks encrypted (flags=%s H=%.2f); strings may be empty." %
                  (name, m["flags"], m["entropy"]))
        res = parse_strings(seg)
        print("%s: utf16le=%d ascii=%d (unique u16=%d)" %
              (name, res["utf16le_count"], res["ascii_count"], len(res["utf16le"])))
        for s in res["utf16le"][:20]:
            if any(c.isalpha() for c in s): print("   u16:", repr(s[:48]))
        maybe_json(res)
    elif cmd == "osdover":
        name = sys.argv[3]
        m, seg = get_module(d, info, name)
        res = parse_osdover(seg)
        print(json.dumps(res, indent=2))
        maybe_json(res)
    elif cmd == "verify":
        res = verify_digests(d, info)
        if not res:
            print("no clear (flags=2) digested modules to verify in this generation")
        for r in res:
            print("  %-11s digest describes: %s" % (r["name"], r["digest_describes"]))
        maybe_json(res)
    else:
        print("unknown command", cmd); sys.exit(2)

if __name__ == "__main__":
    main()
