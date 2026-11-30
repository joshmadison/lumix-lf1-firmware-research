#!/usr/bin/env python3
"""Tests for the film-sim reference engine + validator.
Run: PYTHONPATH=tools python3 -I -m unittest discover -s tests -p test_filmsim.py
"""
import os, json, unittest, importlib.util
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _load(mod, rel):
    spec = importlib.util.spec_from_file_location(mod, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
eng = _load("fs_engine", "tools/filmsim/engine.py")
val = _load("fs_validate", "tools/filmsim/validate.py")


def grad(h=16, w=16):
    x = np.linspace(0, 1, w)[None, :, None].repeat(h, 0)
    return np.concatenate([x, x * 0.5 + 0.25, 1 - x], axis=2)  # (h,w,3) float


class TestEngine(unittest.TestCase):
    def test_identity_pipeline_is_noop(self):
        img = grad()
        out = eng.apply_sim(img, {"name": "id", "pipeline": [
            {"op": "saturation", "factor": 1.0}]})
        self.assertTrue(np.allclose(out, img, atol=1e-9))

    def test_output_bounds(self):
        img = grad()
        out = eng.apply_sim(img, {"name": "x", "pipeline": [
            {"op": "exposure", "ev": 3.0}, {"op": "contrast", "factor": 5.0}]})
        self.assertGreaterEqual(out.min(), 0.0)
        self.assertLessEqual(out.max(), 1.0)

    def test_white_balance_gain(self):
        img = np.full((2, 2, 3), 0.5)
        out = eng.apply_sim(img, {"name": "wb", "pipeline": [
            {"op": "white_balance", "gains": [1.2, 1.0, 0.8]}]})
        self.assertAlmostEqual(out[0, 0, 0], 0.6, places=6)
        self.assertAlmostEqual(out[0, 0, 2], 0.4, places=6)

    def test_tone_curve_monotonic_and_endpoints(self):
        img = grad()
        pts = [[0, 0], [0.5, 0.3], [1, 1]]
        out = eng.apply_sim(img, {"name": "tc", "pipeline": [
            {"op": "tone_curve", "channel": "r", "points": pts}]})
        r = out[..., 0].ravel()
        src = np.sort(img[..., 0].ravel())
        mapped = np.interp(src, [0, 0.5, 1], [0, 0.3, 1])
        self.assertTrue(np.all(np.diff(mapped) >= -1e-9))  # monotone
        self.assertAlmostEqual(float(out[..., 0].max()), 1.0, places=5)

    def test_tone_curve_rejects_nonmonotone_x(self):
        with self.assertRaises(ValueError):
            eng.apply_sim(grad(), {"name": "bad", "pipeline": [
                {"op": "tone_curve", "channel": "luma", "points": [[0, 0], [0.5, 0.2], [0.5, 0.9]]}]})

    def test_lut3d_identity(self):
        n = 4
        data = []
        for r in range(n):
            for g in range(n):
                for b in range(n):
                    data += [r/(n-1), g/(n-1), b/(n-1)]
        img = grad()
        out = eng.apply_sim(img, {"name": "lut", "pipeline": [
            {"op": "lut3d", "size": n, "data": data}]})
        self.assertTrue(np.allclose(out, img, atol=0.05))  # trilinear approx of identity

    def test_determinism(self):
        img = grad()
        cfg = json.load(open(os.path.join(ROOT, "tools/filmsim/sims/classic_warm.json")))
        a = eng.apply_sim(img, cfg); b = eng.apply_sim(img, cfg)
        self.assertTrue(np.array_equal(a, b))

    def test_bw_is_gray(self):
        img = grad()
        cfg = json.load(open(os.path.join(ROOT, "tools/filmsim/sims/bw_red_filter.json")))
        out = eng.apply_sim(img, cfg)
        self.assertTrue(np.allclose(out[..., 0], out[..., 1], atol=1e-6))
        self.assertTrue(np.allclose(out[..., 1], out[..., 2], atol=1e-6))


class TestValidator(unittest.TestCase):
    def test_example_sims_valid(self):
        for f in ("classic_warm.json", "bw_red_filter.json"):
            cfg = json.load(open(os.path.join(ROOT, "tools/filmsim/sims", f)))
            self.assertEqual(val.check(cfg), [], f)

    def test_catches_bad_lut_length(self):
        errs = val.check({"name": "x", "pipeline": [
            {"op": "lut3d", "size": 4, "data": [0, 0, 0]}]})
        self.assertTrue(any("data length" in e for e in errs))

    def test_catches_unknown_op(self):
        errs = val.check({"name": "x", "pipeline": [{"op": "nope"}]})
        self.assertTrue(any("unknown op" in e for e in errs))


if __name__ == "__main__":
    unittest.main(verbosity=2)
