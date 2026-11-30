#!/usr/bin/env python3
"""
fwpatch/engine.py — modular firmware PATCH architecture (prototype, safe-by-design).

WHAT THIS IS
  A reversible, manifest-driven patcher for Panasonic UPD firmware *images*, meant
  for building analyzable/emulatable images from DECRYPTED reference firmware (e.g.
  TZ6) or clear modules. It recomputes the container's own CONTENT integrity so a
  loader/emulator sees a consistent image.

WHAT THIS IS NOT (hard safety boundaries — enforced):
  * It does NOT decrypt the LF1 or any encrypted module.
  * It does NOT re-encrypt, and does NOT recompute or forge the 64-byte signature
    block @0x220 (the "maybe-signature"). Output is therefore UNSIGNED + possibly
    UNENCRYPTED and is **NOT a flashable LF1 image** — by design. No update-auth
    bypass, no flashing. Output is marked NOT_FLASHABLE.
  * It refuses to write over its input, and refuses to treat the known LF1 original
    as a writable target.

MANIFEST (JSON)
  {
    "name": "...", "target_model": "TZ6", "target_version": "1.30",
    "base_sha256": "<optional precondition on the input image>",
    "operations": [
      {"op":"byte_patch","offset":1234,"expect_hex":"aa bb","new_hex":"cc dd"},
      {"op":"module_replace","module":"osddata","from_file":"new.bin"},
      {"op":"u16_string_replace","module":"osddata","find":"MENU","replace":"MENU2"}
    ]
  }

apply_patch() returns (patched_bytes, reverse_manifest). Reapplying the reverse
manifest to the patched image restores the original byte-for-byte (round-trip).
Read-only w.r.t. the original firmware. Run with `python3 -I`.
"""
import sys, json, struct, hashlib, zlib, copy

LF1_ORIGINAL_SHA256 = "f0adea71f51a4784d5eb40a75229b37120b1a215ac3273bec1fcb0c8ae9e21ff"

# ---- container introspection (subset of pana_resource_explorer) ----
def modules(d):
    cnt = struct.unpack_from('<I', d, 0x400)[0]
    if 0 < cnt < 64:
        out = []
        for i in range(cnt):
            e = d[0x404+i*0x18:0x404+(i+1)*0x18]
            nm = e[0:8].split(b'\x00')[0]
            if not nm or not all(32 <= x < 127 for x in nm): return "2009", []
            off = 0x200 + struct.unpack_from('<I', e, 12)[0]
            size = struct.unpack_from('<I', e, 16)[0]
            out.append({"name": nm.decode('latin1'), "offset": off, "size": size,
                        "entry": 0x404+i*0x18, "flags": None})
        return "2009", out
    mcnt = struct.unpack_from('<I', d, 0x2E8)[0]
    out = []
    for i in range(mcnt):
        e = d[0x2EC+i*92:0x2EC+(i+1)*92]
        if len(e) < 92: break
        nm = e[0:12].split(b'\x00')[0].decode('latin1', 'replace')
        off, size, load, flags = struct.unpack_from('<IIII', e, 12)
        off += 0x200
        if off + size > len(d):
            raise ValueError('module exceeds input bounds')
        out.append({"name": nm, "offset": off, "size": size, "entry": 0x2EC+i*92,
                    "flags": flags})
    return "2013", out

def _find_module(mods, name):
    for m in mods:
        if m["name"] == name:
            return m
    raise ValueError("module not found: %s" % name)

# ---- integrity recomputation (content only; NOT signatures/encryption) ----
def recompute_integrity(d):
    """Return a new bytearray with the container's content-integrity fields fixed:
       2009: MD5(plaintext[0x200:]) @0x40..0x50.
       2013: per-module SHA-256 for clear (flags=2) modules, then CRC32 @0x40.
       The 64-byte signature block @0x220 is intentionally left untouched."""
    b = bytearray(d)
    gen, mods = modules(b)
    if gen == "2013":
        for m in mods:
            if m["flags"] == 2:  # only clear modules have a verifiable plaintext digest
                seg = bytes(b[m["offset"]:m["offset"]+m["size"]])
                b[m["entry"]+28:m["entry"]+60] = hashlib.sha256(seg).digest()
        crc = zlib.crc32(bytes(b[0x200:])) & 0xffffffff
        struct.pack_into('<I', b, 0x40, crc)
    elif gen == "2009":
        md5 = hashlib.md5(bytes(b[0x200:])).digest()
        b[0x40:0x50] = md5
    return b

# ---- operations ----
def _apply_op(b, op, mods, record_reverse):
    kind = op["op"]
    if kind == "byte_patch":
        off = op["offset"]
        new = bytes.fromhex(op["new_hex"].replace(" ", ""))
        old = bytes(b[off:off+len(new)])
        if "expect_hex" in op:
            exp = bytes.fromhex(op["expect_hex"].replace(" ", ""))
            if old != exp:
                raise ValueError("byte_patch @%#x: expected %s, found %s" %
                                 (off, exp.hex(), old.hex()))
        b[off:off+len(new)] = new
        record_reverse.append({"op": "byte_patch", "offset": off,
                               "expect_hex": new.hex(), "new_hex": old.hex()})
    elif kind == "module_replace":
        m = _find_module(mods, op["module"])
        new = open(op["from_file"], "rb").read()
        if len(new) != m["size"]:
            raise ValueError("module_replace %s: size %d != module size %d (pad/trim required)"
                             % (op["module"], len(new), m["size"]))
        old = bytes(b[m["offset"]:m["offset"]+m["size"]])
        b[m["offset"]:m["offset"]+m["size"]] = new
        record_reverse.append({"op": "_module_replace_bytes", "module": op["module"],
                               "_hex": old.hex()})
    elif kind == "_module_replace_bytes":  # reverse form (inline bytes)
        m = _find_module(mods, op["module"])
        new = bytes.fromhex(op["_hex"])
        old = bytes(b[m["offset"]:m["offset"]+m["size"]])
        b[m["offset"]:m["offset"]+m["size"]] = new
        record_reverse.append({"op": "_module_replace_bytes", "module": op["module"],
                               "_hex": old.hex()})
    elif kind == "u16_string_replace":
        m = _find_module(mods, op["module"])
        find = op["find"].encode("utf-16le")
        repl = op["replace"].encode("utf-16le")
        if len(repl) != len(find):
            raise ValueError("u16_string_replace: replacement must match length "
                             "(%d vs %d UTF-16LE bytes)" % (len(repl), len(find)))
        seg = bytes(b[m["offset"]:m["offset"]+m["size"]])
        idx = seg.find(find)
        if idx < 0:
            raise ValueError("u16_string_replace: %r not found in %s" % (op["find"], op["module"]))
        abs_off = m["offset"] + idx
        b[abs_off:abs_off+len(repl)] = repl
        record_reverse.append({"op": "u16_string_replace", "module": op["module"],
                               "find": op["replace"], "replace": op["find"]})
    else:
        raise ValueError("unknown op: %r" % kind)

def apply_patch(d, manifest):
    if "base_sha256" in manifest:
        h = hashlib.sha256(d).hexdigest()
        if h != manifest["base_sha256"]:
            raise ValueError("base_sha256 precondition failed (got %s)" % h[:16])
    b = bytearray(d)
    gen, mods = modules(b)
    reverse_ops = []
    for op in manifest["operations"]:
        _apply_op(b, op, mods, reverse_ops)
    b = recompute_integrity(b)
    reverse = {"name": "reverse of %s" % manifest.get("name", "?"),
               "target_model": manifest.get("target_model"),
               "operations": list(reversed(reverse_ops)),
               "NOTE": "apply to the patched image to restore the original"}
    return bytes(b), reverse

def patch_file(in_path, manifest_path, out_path):
    d = open(in_path, "rb").read()
    if hashlib.sha256(d).hexdigest() == LF1_ORIGINAL_SHA256 and \
       __import__("os").path.abspath(in_path) == __import__("os").path.abspath(out_path):
        raise SystemExit("refusing to overwrite the LF1 original; choose a different output path")
    if __import__("os").path.abspath(in_path) == __import__("os").path.abspath(out_path):
        raise SystemExit("refusing to write over the input image")
    manifest = json.load(open(manifest_path))
    patched, reverse = apply_patch(d, manifest)
    open(out_path, "wb").write(patched)
    json.dump(reverse, open(out_path + ".reverse.json", "w"), indent=2)
    print("wrote %s (%d bytes)  [NOT_FLASHABLE: unsigned/clear; emulator/analysis only]"
          % (out_path, len(patched)))
    print("reverse manifest:", out_path + ".reverse.json")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("usage: python3 -I engine.py <in.bin> <manifest.json> <out.bin>"); sys.exit(2)
    patch_file(sys.argv[1], sys.argv[2], sys.argv[3])
