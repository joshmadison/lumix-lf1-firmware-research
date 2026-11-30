#!/usr/bin/env python3
"""Tests for tools/pana_resource_explorer.py — synthetic fixtures (no big binaries
required) plus optional checks against real reference images when present.
Run: PYTHONPATH=tools python3 -I -m unittest tests.test_resource_explorer
"""
import os, sys, struct, hashlib, unittest, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "pre", os.path.join(ROOT, "tools", "pana_resource_explorer.py"))
pre = importlib.util.module_from_spec(spec); spec.loader.exec_module(pre)


def build_2013_container(modules):
    """modules: list of (name, data, flags). Returns a minimal UPD-2013 image."""
    header = bytearray(0x2EC + len(modules) * 92 + 16)
    header[0:4] = b'UPD\x00'
    header[0x0C:0x0C+4] = b'SYN\x00'
    struct.pack_into('<I', header, 0x2E8, len(modules))
    blobs = bytearray()
    data_base = len(header)
    entries = bytearray()
    for name, data, flags in modules:
        off = data_base + len(blobs)
        e = bytearray(92)
        e[0:len(name)] = name.encode()
        struct.pack_into('<IIII', e, 12, off - 0x200, len(data), 0, flags)
        e[28:60] = hashlib.sha256(data).digest()
        entries += e
        blobs += data
    header[0x2EC:0x2EC+len(entries)] = entries
    return bytes(header) + bytes(blobs)


class TestContainer(unittest.TestCase):
    def setUp(self):
        self.clear = b'\x00' * 0x1000
        self.enc = bytes((i * 131 + 7) & 0xff for i in range(0x1000))  # pseudo-random
        self.img = build_2013_container([
            ("history", self.clear, 2),
            ("program", self.enc, 3),
        ])
        self.info = pre.container_info(self.img)

    def test_generation_and_modules(self):
        self.assertEqual(self.info["generation"], "2013-per-module")
        names = [m["name"] for m in self.info["modules"]]
        self.assertEqual(names, ["history", "program"])

    def test_module_extract_roundtrip(self):
        m, seg = pre.get_module(self.img, self.info, "history")
        self.assertEqual(seg, self.clear)

    def test_digest_zerofill_classification(self):
        res = pre.verify_digests(self.img, self.info)
        hist = [r for r in res if r["name"] == "history"][0]
        # 'history' holds real zeros AND its digest is of zeros -> stored-bytes wins
        self.assertIn(hist["digest_describes"], ("stored-bytes", "zero-fill"))
        self.assertTrue(hist["match"])

    def test_provisioned_detection(self):
        # a clear module whose stored bytes differ from its canonical digest
        prov = os.urandom(0x400)
        img = build_2013_container([("ninsho_fc1", prov, 2)])
        info = pre.container_info(img)
        # overwrite stored bytes region so seg != digest-of(prov) is false; instead
        # craft: digest says 'prov' but file stores zeros
        img2 = bytearray(img)
        off = info["modules"][0]["offset"]
        img2[off:off+0x400] = b'\x00' * 0x400
        res = pre.verify_digests(bytes(img2), pre.container_info(bytes(img2)))
        self.assertEqual(res[0]["digest_describes"], "unexplained-mismatch")


class TestResourceParsers(unittest.TestCase):
    def test_osdover_parse(self):
        base = 0x780a0000
        n = 5
        blob = bytearray()
        blob += struct.pack('<I', 0x12345678)
        # root pointers into the blob (after the table)
        table_end = 4 + n * 4
        for i in range(n):
            blob += struct.pack('<I', base + table_end + i * 8)
        blob += b'\x00' * (n * 8 + 16)
        res = pre.parse_osdover(bytes(blob))
        self.assertTrue(res["ok"])
        self.assertEqual(res["base"], "0x780a0000")
        self.assertGreaterEqual(res["root_entries"], n)

    def test_osdover_rejects_nonmagic(self):
        res = pre.parse_osdover(os.urandom(0x400))
        self.assertFalse(res["ok"])

    def test_strings_utf16le(self):
        s = "MENU".encode('utf-16le') + b'\x00\x00' + "FORMAT".encode('utf-16le')
        res = pre.parse_strings(s)
        self.assertIn("MENU", res["utf16le"])
        self.assertIn("FORMAT", res["utf16le"])


TZ6_BIN = os.environ.get('TZ6_BIN', os.path.join(ROOT,'ext5',
                         'lumix-tz6-firmware-tools','TZ6__130_DECRYPTED.bin'))

@unittest.skipUnless(
    os.path.exists(TZ6_BIN),
    "real TZ6 image not present (optional)")
class TestRealTZ6(unittest.TestCase):
    def test_tz6_osdover_magic(self):
        p = TZ6_BIN
        d = pre.load(p); info = pre.container_info(d)
        m, seg = pre.get_module(d, info, "osdover")
        self.assertTrue(pre.parse_osdover(seg)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
