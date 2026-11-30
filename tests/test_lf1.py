"""Regression tests for LF1 read-only analysis. Run: python3 -I -m pytest -q  (or unittest).
Guards the confirmed Phase 1-3 findings so a future change/model-swap can't silently break them.
"""
import os, sys, hashlib, struct, unittest
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT,'tools'))
BIN=os.environ.get('LF1_BIN', os.path.join(ROOT,'firmware','original','LF1__V12.bin'))
import lf1_container, dyc0_parse

_HAVE_FW = os.path.exists(BIN)
_needs_fw = unittest.skipUnless(_HAVE_FW,
    'LF1 firmware not present; set LF1_BIN=/path/to/LF1__V12.bin to run these')

SHA256='f0adea71f51a4784d5eb40a75229b37120b1a215ac3273bec1fcb0c8ae9e21ff'

@_needs_fw
class TestIntegrity(unittest.TestCase):
    def setUp(self): self.d=open(BIN,'rb').read()
    def test_original_hash(self):
        self.assertEqual(hashlib.sha256(self.d).hexdigest(), SHA256, "ORIGINAL FIRMWARE CHANGED!")
    def test_magic_model(self):
        self.assertEqual(self.d[:4], b'UPD\0'); self.assertEqual(self.d[12:16], b'LF1\0')

@_needs_fw
class TestContainer(unittest.TestCase):
    def setUp(self): self.o=lf1_container.parse(BIN)
    def test_region_count(self): self.assertEqual(self.o['region_count'], 24)
    def test_encrypted_regions_aes_aligned(self):
        enc=[r for r in self.o['regions'] if r['classification'].startswith('enc')]
        self.assertEqual(len(enc), 16)
        self.assertTrue(all(r['size_mod16']==0 for r in enc))
        self.assertTrue(all(r['iv_nonzero'] for r in enc))
    def test_plaintext_regions_hash_verified(self):
        pt=[r for r in self.o['regions'] if r['classification']=='plaintext/verified']
        self.assertEqual(len(pt), 8)
        self.assertTrue(all(r['stored_sha_matches_digest'] for r in pt))
    def test_sig_block(self):
        self.assertEqual(self.o['sig_block']['tag'],'panasonic')
        self.assertEqual(self.o['sig_block']['sig64_nonzero'],64)

@_needs_fw
class TestDYC0(unittest.TestCase):
    def setUp(self):
        d=open(BIN,'rb').read(); self.blk=dyc0_parse.find_region(d,'ninsho_fc2')
        self.meta,self.img=dyc0_parse.parse_dyc0(self.blk)
    def test_is_bitmap_not_curves(self):
        # CONFIRMED: 240x320 8-bit grayscale raster, consistent layout, 0xFF padding
        self.assertEqual((self.meta['width'],self.meta['height']),(320,240))
        self.assertTrue(self.meta['layout_consistent'])
        self.assertEqual(self.meta['data_size'],76800)
        self.assertEqual(self.meta['pad_byte'],255)
        self.assertTrue(self.meta['pad_uniform'])
    def test_image_hash_stable(self):
        self.assertEqual(self.meta['image_sha256'],
            'b393559d57a19a79411eb384072d0554cd7e04e38e638691a9698a8f94eb7e5a')
    def test_full_tonal_range(self):
        self.assertEqual(len(self.img),76800)
        self.assertEqual(min(self.img),0); self.assertEqual(max(self.img),255)

if __name__=='__main__':
    unittest.main(verbosity=2)
