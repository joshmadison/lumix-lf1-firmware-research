"""Real vendor image oracle: synthetic fixtures once encoded the same offset bug.

The stored 2013 field is relative to 0x200; every tool must select identical bytes.
"""
import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lf1_decrypt_verify as verifier
import pana_resource_explorer as explorer
import ref_fw_analyze as reference
spec=importlib.util.spec_from_file_location('patch_real',ROOT/'tools/fwpatch/engine.py')
patch=importlib.util.module_from_spec(spec);spec.loader.exec_module(patch)


_FW = ROOT/'firmware/original/LF1__V12.bin'
@unittest.skipUnless(_FW.exists(),
    'LF1 firmware not present; place it at firmware/original/LF1__V12.bin to run')
class RealOffsets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=(ROOT/'firmware/original/LF1__V12.bin').read_bytes()

    def test_lf1_all_parsers_select_exact_same_bytes(self):
        expected={r['name']:r for r in verifier.regions(self.data)}
        info=explorer.container_info(self.data)
        refs=reference.parse_container(self.data)['partitions']
        _,patched=patch.modules(self.data)
        self.assertEqual(len(info['modules']),24)
        for group,field in ((info['modules'],'offset'),(refs,'file_offset'),(patched,'offset')):
            self.assertEqual(len(group),24)
            for m in group:
                e=expected[m['name']]
                self.assertEqual(m[field],0x200+e['fo'])
                self.assertEqual(self.data[m[field]:m[field]+m['size']],e['blob'])

    def test_lf1_all_clear_digests_match_real_stored_data(self):
        checks=explorer.verify_digests(self.data,explorer.container_info(self.data))
        self.assertEqual(len(checks),8)
        self.assertTrue(all(c['match'] for c in checks))
        self.assertTrue(all(c['digest_describes']=='stored-bytes' for c in checks))

    def test_noop_content_integrity_recompute_preserves_real_lf1(self):
        # Memory-only; no writable firmware target.
        self.assertEqual(bytes(patch.recompute_integrity(self.data)),self.data)

    @unittest.skipUnless((ROOT/'reference/TZ30_V12.bin').exists(),'optional TZ30 reference absent')
    def test_tz30_all_clear_digests_match_and_raw_offsets_agree(self):
        data=(ROOT/'reference/TZ30_V12.bin').read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         'fbc51b27e38008b9aef0146b55d1683035c86c076d1890ed44af232c70309cb2')
        expected={r['name']:r for r in verifier.regions(data)}
        info=explorer.container_info(data)
        self.assertEqual(len(info['modules']),23)
        for m in info['modules']:
            self.assertEqual(m['offset'],0x200+expected[m['name']]['fo'])
        checks=explorer.verify_digests(data,info)
        self.assertEqual(len(checks),8)
        self.assertTrue(all(c['match'] for c in checks))
