#!/usr/bin/env python3
"""Tests for the firmware patch engine — synthetic 2013-style container.
Run: PYTHONPATH=tools python3 -I -m unittest discover -s tests -p test_fwpatch.py
"""
import os, struct, hashlib, unittest, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("fwp", os.path.join(ROOT, "tools", "fwpatch", "engine.py"))
fwp = importlib.util.module_from_spec(spec); spec.loader.exec_module(fwp)


def build(modules):
    header = bytearray(0x2EC + len(modules) * 92 + 16)
    header[0:4] = b'UPD\x00'; header[0x0C:0x0C+3] = b'SYN'
    struct.pack_into('<I', header, 0x2E8, len(modules))
    blobs = bytearray(); base = len(header); ents = bytearray()
    for name, data, flags in modules:
        off = base + len(blobs)
        e = bytearray(92); e[0:len(name)] = name.encode()
        struct.pack_into('<IIII', e, 12, off - 0x200, len(data), 0, flags)
        e[28:60] = hashlib.sha256(data).digest()
        ents += e; blobs += data
    header[0x2EC:0x2EC+len(ents)] = ents
    img = bytearray(header) + bytearray(blobs)
    # set a plausible CRC @0x40
    import zlib
    struct.pack_into('<I', img, 0x40, zlib.crc32(bytes(img[0x200:])) & 0xffffffff)
    return bytes(img)


class TestPatch(unittest.TestCase):
    def setUp(self):
        self.osddata = ("MENU".encode("utf-16le") + b"\x00"*8 + "ISO".encode("utf-16le")).ljust(0x200, b"\x00")
        self.img = build([("history", b"\x00"*0x100, 2),
                          ("osddata", bytes(self.osddata), 2)])

    def test_byte_patch_with_expect_and_roundtrip(self):
        m = {"name": "t", "operations": [
            {"op": "byte_patch", "offset": 0x0C, "expect_hex": "53 59 4e", "new_hex": "58 58 58"}]}
        patched, rev = fwp.apply_patch(self.img, m)
        self.assertEqual(patched[0x0C:0x0F], b"XXX")
        restored, _ = fwp.apply_patch(patched, rev)
        self.assertEqual(restored, self.img)  # round-trip exact

    def test_byte_patch_expect_mismatch_raises(self):
        m = {"name": "t", "operations": [
            {"op": "byte_patch", "offset": 0x0C, "expect_hex": "00 00 00", "new_hex": "58 58 58"}]}
        with self.assertRaises(ValueError):
            fwp.apply_patch(self.img, m)

    def test_u16_string_replace_and_integrity(self):
        m = {"name": "t", "operations": [
            {"op": "u16_string_replace", "module": "osddata", "find": "MENU", "replace": "MENX"}]}
        patched, rev = fwp.apply_patch(self.img, m)
        # the clear module's SHA-256 digest must be recomputed to stay consistent
        gen, mods = fwp.modules(patched)
        om = [x for x in mods if x["name"] == "osddata"][0]
        seg = patched[om["offset"]:om["offset"]+om["size"]]
        stored = patched[om["entry"]+28:om["entry"]+60]
        self.assertEqual(hashlib.sha256(seg).digest(), stored)
        self.assertIn("MENX".encode("utf-16le"), seg)
        # CRC must be consistent
        import zlib
        self.assertEqual(struct.unpack_from('<I', patched, 0x40)[0],
                         zlib.crc32(patched[0x200:]) & 0xffffffff)
        # round-trip
        restored, _ = fwp.apply_patch(patched, rev)
        self.assertEqual(restored, self.img)

    def test_u16_length_mismatch_raises(self):
        m = {"name": "t", "operations": [
            {"op": "u16_string_replace", "module": "osddata", "find": "MENU", "replace": "ME"}]}
        with self.assertRaises(ValueError):
            fwp.apply_patch(self.img, m)

    def test_base_sha_precondition(self):
        m = {"name": "t", "base_sha256": "deadbeef", "operations": [
            {"op": "byte_patch", "offset": 0, "new_hex": "55"}]}
        with self.assertRaises(ValueError):
            fwp.apply_patch(self.img, m)

    def test_refuses_overwrite_input(self):
        import tempfile, json
        d = tempfile.mkdtemp()
        p = os.path.join(d, "fw.bin"); open(p, "wb").write(self.img)
        mp = os.path.join(d, "m.json"); json.dump({"name": "t", "operations": [
            {"op": "byte_patch", "offset": 0, "new_hex": "55"}]}, open(mp, "w"))
        with self.assertRaises(SystemExit):
            fwp.patch_file(p, mp, p)


if __name__ == "__main__":
    unittest.main(verbosity=2)
