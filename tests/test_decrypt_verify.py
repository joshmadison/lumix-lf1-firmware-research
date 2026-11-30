"""Positive and negative controls for decryption claims; synthetic inputs only."""
import hashlib
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import panasonic_aes as aes
import lf1_decrypt_verify as verifier

KEY = bytes.fromhex('2b7e151628aed2a6abf7158809cf4f3c')
IV = bytes.fromhex('000102030405060708090a0b0c0d0e0f')
# NIST SP 800-38A F.2.1, two blocks (independent expected plaintext).
PLAIN = bytes.fromhex('6bc1bee22e409f96e93d7e117393172a'
                      'ae2d8a571e03ac9c9eb76fac45af8e51')
CIPHER = bytes.fromhex('7649abac8119b246cee98e9b12e9197d'
                       '5086cb9b507219ee95db113a917678b2')


def image(blob=CIPHER):
    start = 0x400
    d = bytearray(start + len(blob))
    d[:4] = b'UPD\0'
    struct.pack_into('<I', d, 0x2e8, 1)
    d[0x2ec:0x2f0] = b'boot'
    struct.pack_into('<4I', d, 0x2ec+12, start-0x200, len(blob), 0, 3)
    d[0x2ec+28:0x2ec+60] = hashlib.sha256(PLAIN).digest()
    d[0x2ec+60:0x2ec+76] = IV
    d[start:] = blob
    return d


class DecryptControls(unittest.TestCase):
    def test_aes_known_answers(self):
        self.assertTrue(aes.selftest())
        self.assertEqual(aes.cbc_decrypt(CIPHER, KEY, IV), PLAIN)

    def test_full_digest_positive_and_wrong_key_negative(self):
        region = verifier.regions(image())[0]
        matches = [x[0] for x in verifier.attempt(region, KEY) if x[1]]
        self.assertEqual(matches, ['CBC/10r/ivfield'])
        self.assertFalse(any(x[1] for x in verifier.attempt(region, bytes(16))))

    def test_five_round_positive_control(self):
        ct = bytes.fromhex('147069b0d8d7a35b439688d2b8e59278')
        pt = bytes.fromhex('cd6a60a6c34c6893a76ad12db4d8bdf2')
        k = bytes.fromhex('350481b566d22d5b89dc46775e644622')
        region = verifier.regions(image(ct))[0]
        region['digest'] = hashlib.sha256(pt).digest()
        region['iv1'] = bytes(16)
        matches = [x[0] for x in verifier.attempt(region, k) if x[1]]
        self.assertEqual(set(matches), {'CBC/5r/ivfield', 'ECB/5r'})

    def test_bad_digest_never_reports_success(self):
        region = verifier.regions(image())[0]
        region['digest'] = bytes(32)
        self.assertFalse(any(x[1] for x in verifier.attempt(region, KEY)))

    def test_count_not_terminator_controls_parser(self):
        self.assertEqual(len(verifier.regions(image())), 1)
        d = image()
        struct.pack_into('<I', d, 0x2e8, 2)
        with self.assertRaises(ValueError):
            verifier.regions(d)

    def test_out_of_bounds_and_truncation_rejected(self):
        d = image()
        struct.pack_into('<I', d, 0x2ec+16, 0x100000)
        with self.assertRaises(ValueError):
            verifier.regions(d)
        for blob in (b'', b'UPD\0', bytes(0x300)):
            with self.assertRaises(ValueError):
                verifier.regions(blob)

    def test_invalid_crypto_inputs_rejected(self):
        for fn in (lambda: aes.cbc_decrypt(b'x', KEY, IV),
                   lambda: aes.ecb_decrypt(b'x', KEY),
                   lambda: aes.expand_key(b'x', 10),
                   lambda: aes.expand_key(KEY, 11)):
            with self.assertRaises(ValueError):
                fn()

    def test_iv_aliases_not_counted_twice(self):
        region = verifier.regions(image())[0]
        self.assertEqual(len(verifier.attempt(region, KEY, bytes(16))), 6)

    def test_standard_aes_agrees_with_independent_backend(self):
        try:
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        except ImportError:
            self.skipTest('optional cryptography backend absent')
        for size in (16, 32, 112):
            pt = bytes((i*37+11) % 256 for i in range(size))
            for mode in (modes.CBC(IV), modes.ECB()):
                enc = Cipher(algorithms.AES(KEY), mode).encryptor()
                ct = enc.update(pt) + enc.finalize()
                dec = (aes.cbc_decrypt(ct, KEY, IV) if isinstance(mode, modes.CBC)
                       else aes.ecb_decrypt(ct, KEY))
                self.assertEqual(dec, pt)

    def test_report_guard_protects_entire_original_directory(self):
        for name in ('other.bin','LF1__V12.exe','nested/report.json'):
            with self.assertRaises(ValueError):
                verifier.validate_output_path(verifier.ORIGINAL_DIR/name,Path(__file__))

    def test_selftest_remains_active_under_optimized_python(self):
        import subprocess
        code = ('import sys;sys.path.insert(0,'+repr(str(Path(aes.__file__).parent))+');'
                'import panasonic_aes as a;a.decrypt_block=lambda *args:bytes(16)\n'
                'try:a.selftest()\n'
                'except RuntimeError:sys.exit(0)\n'
                'sys.exit(1)\n')
        p=subprocess.run([sys.executable,'-I','-O','-c',code],capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr.decode(errors='replace'))

    def test_report_guard_rejects_input_hardlink(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            src=Path(temp)/'input.bin';src.write_bytes(b'SYNTHETIC')
            alias=Path(temp)/'report.json'
            try:
                os.link(src,alias)
            except OSError as exc:
                self.skipTest(str(exc))
            with self.assertRaises(ValueError):
                verifier.validate_output_path(alias,src)


if __name__ == '__main__':
    unittest.main()
