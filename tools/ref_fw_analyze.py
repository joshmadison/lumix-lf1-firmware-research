#!/usr/bin/env python3
"""
ref_fw_analyze.py — read-only structural analyzer for Panasonic UPD firmware
containers, usable on DECRYPTED reference-model images (e.g. TZ6) and on the
LF1 container (clear regions only).

Phase 6A (2026-11-29). Read-only. Does NOT decrypt, modify, or flash anything.
Run with:  python3 -I ref_fw_analyze.py <firmware.bin> [--json out.json]

Design notes / confidence:
- The 24-byte partition/module table entry layout and the "data offset = 0x200 +
  field" rule were CONFIRMED on the decrypted TZ6 image by reproducing the
  published offset/size table field-for-field (see findings/30).
- Integrity field semantics differ BY GENERATION: TZ6 (2009) stores
  MD5(plaintext[0x200:]) @0x040; the LF1 (2013) stores a zlib CRC32 @0x040 plus
  per-module SHA-256 digests. Do NOT assume one from the other.
"""
import sys, struct, hashlib, math, collections, json, re

def shannon(b):
    if not b:
        return 0.0
    c = collections.Counter(b); n = len(b)
    return -sum(v / n * math.log2(v / n) for v in c.values())

def ascii_runs(b, minlen=4, limit=None):
    out = []
    for m in re.finditer(rb'[ -~]{%d,}' % minlen, b):
        out.append((m.start(), m.group()))
        if limit and len(out) >= limit:
            break
    return out

def utf16le_strings(b, minlen=4, limit=None):
    out = [m.group() for m in re.finditer(rb'(?:[ -~]\x00){%d,}' % minlen, b)]
    return out[:limit] if limit else out

def parse_container(d):
    info = {
        "size": len(d),
        "magic": d[0:4].decode('latin1', 'replace'),
        "model": d[0x0C:0x0C+12].split(b'\x00')[0].decode('latin1', 'replace'),
        "sha256": hashlib.sha256(d).hexdigest(),
    }
    # integrity probes (both generations) -- report, never assume
    field = d[0x40:0x50].hex()
    info["integrity_field_0x40_16B"] = field
    info["md5_plaintext_0x200"] = hashlib.md5(d[0x200:]).hexdigest()
    try:
        import zlib
        info["crc32_0x40_stored"] = "%08x" % struct.unpack_from('<I', d, 0x40)[0]
        info["crc32_plaintext_0x200_calc"] = "%08x" % (zlib.crc32(d[0x200:]) & 0xffffffff)
    except Exception:
        pass
    info["integrity_md5_match"] = (field == info["md5_plaintext_0x200"])
    def describe(name, off, size, flash):
        seg = d[off:off+size] if 0 < off < len(d) and 0 < size <= len(d) else b''
        return {
            "name": name, "file_offset": off, "size": size, "flash_addr": flash,
            "entropy_64k": round(shannon(seg[:1 << 16]), 3),
            "ascii_pct_8k": round(sum(1 for x in seg[:8192] if 32 <= x < 127) /
                                  max(1, min(len(seg), 8192)) * 100, 1),
            "utf16le_hint": len(utf16le_strings(seg[:0x8000], limit=50)),
            "head16": seg[:16].hex(),
        }

    # --- 2009-generation table (TZ6-era): u32 count @0x400, then 24-byte records
    #     [char8 name][u32 field1][u32 data_off(+0x200)][u32 size][u32 flash] ---
    parts = []
    gen = None
    count = struct.unpack_from('<I', d, 0x400)[0]
    if 0 < count < 64:
        ok = True
        tmp = []
        for i in range(count):
            e = d[0x404 + i*0x18: 0x404 + (i+1)*0x18]
            if len(e) < 0x18:
                ok = False; break
            name = e[0:8].split(b'\x00')[0]
            if not name or not all(32 <= x < 127 for x in name):
                ok = False; break
            off = 0x200 + struct.unpack_from('<I', e, 12)[0]
            size = struct.unpack_from('<I', e, 16)[0]
            flash = struct.unpack_from('<I', e, 20)[0]
            tmp.append(describe(name.decode('latin1'), off, size, flash))
        if ok and tmp:
            parts = tmp; gen = "2009-table@0x400"

    # --- 2013-generation module table (LF1/TZ40-era): count @0x2E8,
    #     92-byte entries @0x2EC: name(12)+off+size+load+flags+digest(32)+param(16)+zeros(16) ---
    if not parts:
        mcount = struct.unpack_from('<I', d, 0x2E8)[0]
        if 0 < mcount < 128:
            for i in range(mcount):
                e = d[0x2EC + i*92: 0x2EC + (i+1)*92]
                if len(e) < 92:
                    break
                name = e[0:12].split(b'\x00')[0].decode('latin1', 'replace')
                off, size, load, flags = struct.unpack_from('<IIII', e, 12)
                rec = describe(name, 0x200 + off, size, load)
                rec["flags"] = flags  # 2=clear, 3=encrypted
                rec["digest_sha256"] = e[28:60].hex()
                rec["param16"] = e[60:76].hex()
                parts.append(rec)
            gen = "2013-module-table@0x2EC"

    info["generation"] = gen
    info["partitions"] = parts
    return info

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    path = sys.argv[1]
    d = open(path, 'rb').read()
    info = parse_container(d)
    print("file:", path, "size:", info["size"], "magic:", info["magic"],
          "model:", info["model"])
    print("integrity@0x40:", info["integrity_field_0x40_16B"])
    print("  MD5(plaintext) match:", info["integrity_md5_match"],
          "| CRC32 stored/calc:",
          info.get("crc32_0x40_stored"), info.get("crc32_plaintext_0x200_calc"))
    print("generation:", info["generation"], "| partitions/modules:", len(info["partitions"]))
    for i, p in enumerate(info["partitions"]):
        extra = (" flags=%d" % p["flags"]) if "flags" in p else ""
        print("  %02d %-10s off=%#09x size=%#09x load=%#09x H=%.2f ascii%%=%4.0f u16=%d%s"
              % (i, p["name"], p["file_offset"], p["size"], p["flash_addr"],
                 p["entropy_64k"], p["ascii_pct_8k"], p["utf16le_hint"], extra))
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        json.dump(info, open(out, 'w'), indent=2)
        print("wrote", out)

if __name__ == "__main__":
    main()
