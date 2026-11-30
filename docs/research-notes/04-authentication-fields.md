# 04 — The 48-byte Auth Field and the 64-byte Signature Block

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

> **Phase-5E correction (see `findings/27`):** The 16-byte field is **`param`** (candidate IV/nonce/salt/wrapped-key), **not a confirmed AES IV** (FT5 twin's ~16k brute force negative). Entry: digest(32)+param(16)+zeros(16). LF1 `eep_net` is CLEAR (flags 2); the TZ40/FT5 twin's is ENCRYPTED known-plaintext.


## A. The per-region 48-byte field = SHA-256(plaintext) ‖ 16-byte IV

### A1. First 32 bytes = SHA-256 of the plaintext region content
**Confidence: CONFIRMED for plaintext regions; INFERRED (by analogy) for encrypted regions.**

Test: compute SHA-256 over each region's stored bytes and compare to `field[0:32]`.

| region | type | content | SHA-256(stored) == field[0:32] |
|---|:--:|---|:--:|
| ninsho_fc1 | 2 | **real plaintext** (sparse, non-trivial) | **MATCH** |
| ninsho_fc2 | 2 | **real plaintext** (starts `DYC0…`) | **MATCH** |
| storage/history/avchd_info | 2 | zero-filled | MATCH |
| post_spare/eep_net_a/eep_net_b | 2 | 0xFF-filled | MATCH |
| boot, program, armcode, osddata, … | 3 | (ciphertext) | **no match** |

The two `ninsho_*` matches are the important ones: they are **non-trivial real data**, so the match is not a coincidence of hashing a constant. This **confirms** `field[0:32]` is SHA-256 of the region's *plaintext* content. For type-3 regions the stored bytes are not the plaintext (they are encrypted), so their stored-byte hash does not match — exactly as expected if the digest is over the pre-encryption plaintext. That last step is **INFERRED** (it will only be confirmed when a type-3 region is decrypted and its plaintext hashed).

### A2. Bytes 32–47 = a per-entry IV
**Confidence: STRONGLY SUPPORTED.**

| region class | field[32:48] |
|---|---|
| all 16 type-3 (suspected encrypted) | **distinct, non-zero, high-entropy** 16-byte values, all 16 unique |
| all 8 type-2 (plaintext/trivial) | **all-zero** |

A 16-byte value that is (a) exactly the AES block size, (b) present and unique only on the encrypted regions, and (c) absent (zero) on the plaintext regions, is the signature of a **per-entry CBC IV**. This matches the flickering-star GM1 finding of "AES-128-CBC with a separate IV per entry." It is not proven for the LF1 without decryption, hence STRONGLY SUPPORTED rather than CONFIRMED.

## B. The image-level 64-byte signature block at 0x200
**Confidence: STRONGLY SUPPORTED (structure) / INFERRED (that it is ECDSA P-256).**

- At `0x200`: ASCII `panasonic`, then padding, then **exactly 64 non-zero bytes**, then zero padding to 0xA0.
- 64 bytes = the size of an **ECDSA P-256 signature** (r‖s, 32+32).
- The flickering-star repo **confirms the GM1 uses an ECDSA P-256 signature over the update directory** (with a little-endian field quirk). The LF1's 64-byte block in a `panasonic`-tagged header is **structurally consistent** with the same construction.
- **Not established for the LF1:** that these 64 bytes verify as a valid P-256 signature, what they sign (whole image vs directory/table), or against which public key. UNKNOWN without the curve/key and the exact signed byte-range.

## C. What this means for modification
If `field[0:32]` is a plaintext SHA-256 and the 0x200 block is a public-key signature over the directory, then changing any region requires: re-encrypting (needs the key), recomputing that region's SHA-256 (easy), **and re-signing the directory (needs Panasonic's private key — not obtainable).** This is the core cryptographic barrier, and it is the same two-lock structure the external research describes. Whether the *camera* actually enforces the signature on the LF1 is a separate, unobserved question — see `07` and `08`.

## Sources
- This study (`authcheck.py`, `iv.py`).
- flickering-star/lumix-firmware-research `docs/gm1-reproduction.md`: "AES-128-CBC … separate IV per entry", "SHA-256 digest for each plaintext component", "ECDSA P-256 signature over the directory".
