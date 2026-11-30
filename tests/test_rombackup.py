"""Regression tests for rombackup_analyze.py using SYNTHETIC fixtures (NOT real LF1 data)."""
import os, sys, unittest
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE,'..','tools'))  # when installed under project tools/
sys.path.insert(0, '/mnt/user-data/outputs')          # dev location
import importlib.util
def load():
    for p in (os.path.join(HERE,'..','tools','rombackup_analyze.py'),
              '/mnt/user-data/outputs/rombackup_analyze.py',
              os.path.join(HERE,'..','rombackup_analyze.py')):
        if os.path.exists(p):
            spec=importlib.util.spec_from_file_location('rb',p); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
    raise SystemExit('rombackup_analyze.py not found')
RB=load()
U=os.path.join(HERE,'fixtures_synthetic','SYNTHETIC_userU.txt')
class T(unittest.TestCase):
    def test_identify_text(self):
        d=RB.read(U); i=RB.identify(d)
        self.assertEqual(i['classification'],'text'); self.assertEqual(i['text_encoding'],'ascii')
    def test_privacy_catches_identifiers(self):
        d=RB.read(U); hits=RB.privacy_scan(d)
        for k in ('mac','serial_kw','ssid_kw','passwd_kw'): self.assertIn(k,hits)
    def test_redaction_removes_values(self):
        red,_=RB.redact(RB.read(U))
        self.assertNotIn(b'DE:AD:BE:EF',red); self.assertNotIn(b'notarealpassword',red)
        self.assertIn(b'[REDACTED',red)
    def test_fixtures_are_labeled_synthetic(self):
        self.assertIn(b'SYNTHETIC', RB.read(U))  # guard: fixtures must self-identify as fake
if __name__=='__main__': unittest.main(verbosity=2)
