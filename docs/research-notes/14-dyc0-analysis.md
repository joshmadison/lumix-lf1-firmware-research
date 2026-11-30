# 14 — DYC0 Region: Full Analysis (RESOLVED)

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

**Region:** `ninsho_fc2` · **Confidence: CONFIRMED** (reproducible; `tools/dyc0_parse.py`, `tests/test_lf1.py`).

## Headline result
`DYC0` is a **raster grayscale bitmap image**, **not** a color/gamma/LUT table. Specifically a **240×320, 8-bit, single-plane (luma) photographic image** — a studio head-and-shoulders portrait of a person — followed by `0xFF` padding. **This overturns the Phase-2 hypothesis** that the region held "candidate tone/gamma curves": those apparent "monotonic ramps" were ordinary image scanlines (smooth skin/background gradients). It is a clean example of *mathematical resemblance ≠ semantics*.

## Binary structure (byte-exact, CONFIRMED)
| Offset | Field | Value | Meaning |
|---|---|---|---|
| 0x00 | magic | `DYC0` (`44 59 43 30`) | format tag |
| 0x04 | u32 | `0x00000100` (256) | unknown (type/version?) — **INFERRED** |
| 0x08 | u32 | `0x00000003` (3) | unknown (component/format id?) — **INFERRED** |
| 0x0C | u32 | `0x00F00140` | **packed dims: width=0x0140=320, height=0x00F0=240** |
| 0x10 | u32 | `0x00000200` (512) | **pixel-data offset** |
| 0x14 | u32 | `0x00012C00` (76800) | **pixel-data size = 320×240** |
| 0x18 | u32 | `0x00000200` (512) | repeat of data offset (or 2nd-plane slot, unused) |
| 0x1C | u32 | `0x00000140` (320) | **row stride = width** |
| 0x20–0x1FF | zero padding | | header area padded to 0x200 |
| 0x200 | pixel data | 76,800 B | 240 rows × 320 cols, 8-bit grayscale |
| 0x12E00 | padding | 37,376 B of `0xFF` | fills region to 114,688 B |

- Record stride **independently confirmed by autocorrelation** (dominant lag = 320, ac=0.976; harmonics at 640/960) *before* reading the header — the two agree.
- `layout_consistent = true`: `data_size == width×height == stride×height`. Padding is uniform `0xFF`.

## Image properties (CONFIRMED)
- Dimensions 320×240 (QVGA), 8-bit grayscale, single plane.
- Full tonal range: all 256 levels present; min 0, max 255, mean ≈ 152.8; broad histogram peaking ~208–212 (bright background) — **consistent with a natural photograph**, not a synthetic pattern or a function table.
- Image SHA-256: `b393559d57a19a79411eb384072d0554cd7e04e38e638691a9698a8f94eb7e5a`.
- As stored, the subject is rotated 90°; a −90° rotation shows an upright portrait. Renders: `findings/plots/dyc0_*.png`.

## What it is (INFERRED, not identity-resolved)
A **stored sample/demo/reference photograph** embedded in firmware. The containing region is named `ninsho` (認証 = certification/authentication), so plausible roles are a **factory/QA reference image, an in-store demo-playback image, or a certification sample**. The specific person is **not identified and will not be** (privacy); no reverse image search was performed. This does not affect the technical conclusion.

## Why this matters for the project
- **Negative result for the color goal:** the single substantial *plaintext* region in the whole firmware contains **no image-processing data**. Every color/gamma/Photo-Style/LUT table lives in the **encrypted** `program`/`armcode`/resource regions. ⇒ **No part of the rendering pipeline is accessible without decryption.** (See `findings/16`.)
- **Methodology win:** the Phase-2 "curve" reading came from a heuristic that split rows on non-printable bytes; proper structural analysis (autocorrelation + 2D render) corrected it. Logged in `AI_QUIRKS.md`.

## Distinguishing confirmed vs resemblance (as requested)
| Claim | Status |
|---|---|
| 320×240, 8-bit, single-plane raster; 0xFF padding; header dims/offsets | **CONFIRMED** (byte-exact + autocorrelation + render + tests) |
| It is a natural photographic portrait | **CONFIRMED** (visual + full-range histogram) |
| Its role is demo/QA/certification sample | **INFERRED** (region name + content; not proven) |
| Header words at 0x04 (256) and 0x08 (3) meanings | **UNKNOWN** (candidates only) |
| Any connection to the JPEG/film-sim pipeline | **DISPROVEN** (it is picture data, not processing data) |

## Reproduce
```
python3 -I tools/dyc0_parse.py firmware/original/LF1__V12.bin \
  --out-json findings/data/dyc0_metadata.json \
  --out-raw  findings/data/dyc0_plane_240x320_gray8.raw
python3 -I -m unittest discover -s tests
```
Datasets: `findings/data/dyc0_metadata.json`, `dyc0_plane_240x320_gray8.raw`; plots in `findings/plots/`.
