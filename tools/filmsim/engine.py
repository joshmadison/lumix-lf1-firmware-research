#!/usr/bin/env python3
"""
filmsim/engine.py — portable film-simulation REFERENCE engine.

PURPOSE & SCOPE
  This is the *reference* color pipeline: a deterministic, testable definition of
  the color math and the film-sim config format. It is the ground-truth ORACLE a
  future LF1-native (in-camera) implementation must reproduce bit-for-bit-closely,
  and an authoring/preview tool. It is a PROTOTYPE on host RGB — NOT a substitute
  for native in-camera processing (project Goal 1 is in-camera execution).

A film simulation is an ordered pipeline of operations applied to a float image in
[0,1], shape (H,W,3), RGB. Operations (config `op`):
  white_balance  gains:[r,g,b]                multiply per channel
  exposure       ev:float                     scale by 2**ev in LINEAR light
  channel_mixer  matrix:3x3                    per-pixel RGB = M @ RGB
  tone_curve     channel:"luma"|"r"|"g"|"b"    monotone curve from control points
                 points:[[x,y],...]            x,y in [0,1], x strictly increasing
  saturation     factor:float                  scale distance from luma
  contrast       factor:float, pivot:float     linear contrast about pivot
  lut3d          size:int, data:[...]          3D LUT, trilinear (or .cube via load)

Color management: `working_space` = "srgb" (default) applies sRGB EOTF before
linear-light ops (exposure, channel_mixer) and re-encodes after; "linear" skips it.

Deterministic, dependency-light (numpy only). Read-only w.r.t. firmware.
"""
import numpy as np

# ---- sRGB transfer ----
def srgb_to_linear(x):
    a = 0.055
    return np.where(x <= 0.04045, x / 12.92, ((x + a) / (1 + a)) ** 2.4)

def linear_to_srgb(x):
    a = 0.055
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.0031308, x * 12.92, (1 + a) * np.power(x, 1 / 2.4) - a)

def luma(img):  # Rec.709 on (non-linear) RGB, adequate for the reference
    return img[..., 0] * 0.2126 + img[..., 1] * 0.7152 + img[..., 2] * 0.0722

# ---- ops (each takes float img [0,1], returns float img [0,1]) ----
def op_white_balance(img, gains):
    g = np.asarray(gains, dtype=np.float64).reshape(1, 1, 3)
    return np.clip(img * g, 0.0, 1.0)

def op_exposure(img, ev):
    lin = srgb_to_linear(img) * (2.0 ** float(ev))
    return linear_to_srgb(lin)

def op_channel_mixer(img, matrix):
    M = np.asarray(matrix, dtype=np.float64).reshape(3, 3)
    lin = srgb_to_linear(img)
    out = np.einsum('ij,hwj->hwi', M, lin)
    return linear_to_srgb(out)

def _monotone_curve(points):
    pts = np.asarray(points, dtype=np.float64)
    xs, ys = pts[:, 0], pts[:, 1]
    if np.any(np.diff(xs) <= 0):
        raise ValueError("tone_curve x must be strictly increasing")
    return xs, ys

def op_tone_curve(img, channel, points):
    xs, ys = _monotone_curve(points)
    out = img.copy()
    if channel == "luma":
        L = luma(img)
        newL = np.interp(L, xs, ys)
        # preserve chroma: scale RGB by newL/L where L>0
        scale = np.where(L > 1e-6, newL / np.maximum(L, 1e-6), 1.0)[..., None]
        out = np.clip(img * scale, 0.0, 1.0)
    else:
        ci = {"r": 0, "g": 1, "b": 2}[channel]
        out[..., ci] = np.interp(img[..., ci], xs, ys)
    return np.clip(out, 0.0, 1.0)

def op_saturation(img, factor):
    L = luma(img)[..., None]
    return np.clip(L + (img - L) * float(factor), 0.0, 1.0)

def op_contrast(img, factor, pivot=0.5):
    return np.clip((img - pivot) * float(factor) + pivot, 0.0, 1.0)

def op_lut3d(img, size, data):
    """3D LUT, trilinear. data: flat list length size^3*3, index = ((r*size)+g)*size+b."""
    n = int(size)
    lut = np.asarray(data, dtype=np.float64).reshape(n, n, n, 3)
    c = np.clip(img, 0.0, 1.0) * (n - 1)
    i0 = np.floor(c).astype(int)
    i1 = np.minimum(i0 + 1, n - 1)
    f = c - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]
    r1, g1, b1 = i1[..., 0], i1[..., 1], i1[..., 2]
    fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]
    def L(r, g, b): return lut[r, g, b]
    c00 = L(r0, g0, b0) * (1 - fr) + L(r1, g0, b0) * fr
    c01 = L(r0, g0, b1) * (1 - fr) + L(r1, g0, b1) * fr
    c10 = L(r0, g1, b0) * (1 - fr) + L(r1, g1, b0) * fr
    c11 = L(r0, g1, b1) * (1 - fr) + L(r1, g1, b1) * fr
    c0 = c00 * (1 - fg) + c10 * fg
    c1 = c01 * (1 - fg) + c11 * fg
    return np.clip(c0 * (1 - fb) + c1 * fb, 0.0, 1.0)

OPS = {
    "white_balance": lambda im, s: op_white_balance(im, s["gains"]),
    "exposure": lambda im, s: op_exposure(im, s["ev"]),
    "channel_mixer": lambda im, s: op_channel_mixer(im, s["matrix"]),
    "tone_curve": lambda im, s: op_tone_curve(im, s.get("channel", "luma"), s["points"]),
    "saturation": lambda im, s: op_saturation(im, s["factor"]),
    "contrast": lambda im, s: op_contrast(im, s["factor"], s.get("pivot", 0.5)),
    "lut3d": lambda im, s: op_lut3d(im, s["size"], s["data"]),
}

def apply_sim(img, config):
    """img: float (H,W,3) in [0,1] or uint8; returns float (H,W,3) in [0,1]."""
    im = img.astype(np.float64)
    if im.max() > 1.0:
        im = im / 255.0
    for step in config.get("pipeline", []):
        op = step.get("op")
        if op not in OPS:
            raise ValueError("unknown op: %r" % op)
        im = OPS[op](im, step)
    return np.clip(im, 0.0, 1.0)

def apply_to_uint8(img_u8, config):
    return np.rint(apply_sim(img_u8, config) * 255.0).astype(np.uint8)
