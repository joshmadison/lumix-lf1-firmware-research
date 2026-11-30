# 03 — Are the Code/Resource Regions Really Encrypted?

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

> **Phase-5E correction (see `findings/27`):** TZ40-twin probe (known-0xFF): **ECB excluded** (unique blocks), **raw MT19937 excluded** (untwister 0/200). Favors a **CBC-mode block cipher (AES-family), per-entry IV**; AES still **not proven** for the LF1; cipher formally unknown (block-cipher-leaning).


**Confidence: STRONGLY SUPPORTED — but NOT PROVEN.** Only successful decryption would prove it.

This document exists because the first study classified regions as "encrypted" primarily from **high entropy**, which is **not a sufficient test** — strong compression also produces ~8.0 bit/byte entropy. Below is the discriminating evidence.

## Why entropy alone is insufficient
Both encrypted data and well-compressed data approach 8.000 bits/byte. Entropy ≈ 8.0 tells you the data is **not plaintext**; it does **not** separate "encrypted" from "compressed". So entropy was demoted to a screening test, and stronger discriminators were run.

## Measurements on the LF1 image (this study)
For each type-3 region (`ent` = Shannon bits/byte; `chi2` = chi-square vs uniform over 256 bins, ideal ≈ 255, acceptance band ≈ 255 ± ~45; `|r|` = lag-1 serial correlation):

| region | size | ent | chi2 | serial r | compression magic |
|---|--:|--:|--:|--:|:--:|
| boot | 32,768 | 7.994 | 253 | +0.0010 | none |
| program | 6,785,024 | 8.000 | 217 | −0.00001 | none |
| postboot1 | 1,175,552 | 8.000 | 275 | −0.0003 | none |
| postboot2 | 641,024 | 8.000 | 282 | +0.0017 | none |
| postboot4 | 358,400 | 7.999 | 277 | −0.0003 | none |
| postboot5 | 540,672 | 8.000 | 261 | +0.0005 | none |
| armcode | 4,194,304 | 8.000 | 220 | +0.0005 | none |
| opedata | 163,840 | 7.999 | 243 | −0.0041 | none |
| osdover | 5,505,024 | 8.000 | 233 | +0.00000 | none |
| osddata | 4,161,536 | 8.000 | 253 | −0.0003 | none |
| packfile | 5,767,168 | 8.000 | 223 | −0.0006 | none |

(Small `eep_*` regions: ent 7.98–7.99, chi2 224–266 — same character, smaller sample.)

### What this shows
1. **Chi-square sits at the ideal ~255 for every region.** This is the key result. Ordinary/again-compressible compressed streams typically show chi-square in the **thousands or higher** (detectably non-uniform); these do not. The byte distribution is statistically indistinguishable from uniform random.
2. **Lag-1 serial correlation ≈ 0** (|r| < 0.005 on the large regions). Compressed streams usually retain small but detectable serial correlation; these show none.
3. **No compression container magic** at any region start (checked gzip/zlib/bzip2/xz/lzma/lz4/zip/7z). No readable strings, no code prologues.
4. **A per-region non-zero 16-byte field is present** (the suspected IV; see `04`). Plain compression needs no per-region IV; a CBC-mode cipher does.
5. **The stored bytes' own SHA-256 does not match the region's auth digest** — but the plaintext regions' SHA-256 *does* match theirs (see `04`). Consistent with "digest is over the plaintext, stored bytes are ciphertext."

### Collective verdict
Points 1–5 together are **consistent with encryption and inconsistent with ordinary compression**, which is why the confidence is **STRONGLY SUPPORTED**. 

### Why it is still not *proof*
A high-quality entropy coder (arithmetic/range coding) can also yield near-uniform, low-correlation output. The statistical tests cannot, by themselves, exclude "encrypted" vs "strongly entropy-coded" with certainty. **Definitive proof requires recovering plaintext** (e.g. matching a decrypted region to a known plaintext hash, as the flickering-star repo reports doing for the GM1). That has **not** been done here and is out of scope for a read-only study.

## Cross-model consistency (EXTERNAL, supportive)
The flickering-star repo reports the GM1 payload scheme as **AES-128-CBC with a separate IV per entry, plus a SHA-256 digest per plaintext component** — exactly the shape observed on the LF1 (per-region IV-like field + per-region SHA-256). This raises confidence that the LF1 type-3 regions are encrypted, but the repo's own README **explicitly warns that algorithms/addresses must not be assumed across models**, so the *specific* cipher for the LF1 remains INFERRED, not confirmed.

## Not established
- The exact cipher, key size, mode parameters, or key for the LF1. (UNKNOWN.)
- Whether any region is compressed *under* the encryption. (UNKNOWN.)

## Sources
- This study's measurements (`characterize.py`, `iv.py`).
- flickering-star/lumix-firmware-research, `docs/gm1-reproduction.md` (GM1 AES-128-CBC + per-component SHA-256). See `05`.
