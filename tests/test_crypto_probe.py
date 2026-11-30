"""Tests of hypothesis enumeration and optional project-built native backend."""
import hashlib
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lf1_crypto_probe as probe
import lf1_decrypt_verify as verifier
import panasonic_aes as reference
from test_decrypt_verify import image, KEY, IV, CIPHER, PLAIN


class ProbeControls(unittest.TestCase):
    def test_inventory_does_not_mistake_nonuniform_digest_for_fill(self):
        d=bytes(image());regs=verifier.regions(d)
        info=probe.inspect(d,regs)
        self.assertEqual(info['encrypted_uniform_fill_oracles'][0]['uniform_plaintext_digest_matches'],[])
        self.assertEqual(info['payload_gaps'][0]['distinct_bytes'],1)

    def test_known_fill_oracle_identified_by_full_digest(self):
        d=bytes(image());regs=verifier.regions(d)
        regs[0]['digest']=hashlib.sha256(bytes([255])*len(CIPHER)).digest()
        info=probe.inspect(d,regs)
        self.assertEqual(info['encrypted_uniform_fill_oracles'][0]['uniform_plaintext_digest_matches'],[255])

    def test_wrong_image_rejected_before_candidate_search(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'fake.bin';p.write_bytes(image())
            with self.assertRaises(ValueError):
                probe.run(p)

    def test_overlapping_payloads_rejected(self):
        d=bytes(image());reg=verifier.regions(d)[0]
        with self.assertRaises(ValueError):
            probe.inspect(d,[reg,dict(reg)])

    def test_candidates_are_deduplicated_and_provenance_retained(self):
        d=bytes(image());regs=verifier.regions(d)
        keys=probe.candidates(d,regs)
        self.assertIn(IV,keys)
        self.assertTrue(all(len(k)==16 for k in keys))
        self.assertTrue(all(v for v in keys.values()))


class NativeControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path=ROOT/'env/lf1_aes_native.dll'
        if not path.exists():
            raise unittest.SkipTest('optional project-built native library not present')
        from panasonic_aes_native import NativeAES
        cls.codec=NativeAES(path)

    def test_native_matches_nist_and_five_round_known_answer(self):
        self.assertEqual(self.codec.cbc_decrypt(CIPHER,KEY,IV,10),PLAIN)
        # public GM1 (different model) key, published upstream; used only as a
        # 5-round-AES known-answer positive control. NOT the LF1 key.
        k=bytes.fromhex('350481b566d22d5b89dc46775e644622')
        ct=bytes.fromhex('147069b0d8d7a35b439688d2b8e59278')
        self.assertEqual(self.codec.ecb_decrypt(ct,k,5).hex(),
                         'cd6a60a6c34c6893a76ad12db4d8bdf2')

    def test_native_full_verifier_matches_python_results(self):
        reg=verifier.regions(bytes(image()))[0]
        self.assertEqual(verifier.attempt(reg,KEY),
                         verifier.attempt(reg,KEY,codec=self.codec))

    def test_native_matches_independent_standard_backend(self):
        try:
            from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
        except ImportError:
            self.skipTest('cryptography backend unavailable')
        for n in (16,256,4096):
            pt=bytes((i*11+1)%256 for i in range(n))
            enc=Cipher(algorithms.AES(KEY),modes.CBC(IV)).encryptor()
            ct=enc.update(pt)+enc.finalize()
            self.assertEqual(self.codec.cbc_decrypt(ct,KEY,IV,10),pt)


if __name__=='__main__':
    unittest.main()
