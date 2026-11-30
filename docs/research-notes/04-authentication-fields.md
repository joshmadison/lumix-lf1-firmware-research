# 04 — Region metadata and candidate authentication field

Research status and confidence labels are summarized in the [evidence baseline](00-CONSOLIDATED-BASELINE.md).

> **Phase-5E correction (see `findings/27`):** The 16-byte field is **`param`** (candidate IV/nonce/salt/wrapped-key), **not a confirmed AES IV** (FT5 twin's ~16k brute force negative). Entry: digest(32)+param(16)+zeros(16). LF1 `eep_net` is CLEAR (flags 2); the TZ40/FT5 comparison involved protected entries and a hypothesized all-0xFF decoded input.


## A. Region digest and parameter fields

### A1. First 32 bytes
**Confidence: CONFIRMED for plaintext regions; INFERRED (by analogy) for encrypted regions.**

Test: compute SHA-256 over each region's stored bytes and compare to `field[0:32]`.

| region | type | content | SHA-256(stored) == field[0:32] |
|---|:--:|---|:--:|
| ninsho_fc1 | 2 | **real plaintext** (sparse, non-trivial) | **MATCH** |
| ninsho_fc2 | 2 | **real plaintext** (starts `DYC0…`) | **MATCH** |
| storage/history/avchd_info | 2 | zero-filled | MATCH |
| post_spare/eep_net_a/eep_net_b | 2 | 0xFF-filled | MATCH |
| boot, program, armcode, osddata, … | 3 | protected stored data | **no match** |

The two nontrivial ninsho regions and six other flag-2 spans match SHA-256 as stored. The flag-3 mismatches support investigating a decoded or intermediate digest input. The exact input remains unknown.

### A2. Bytes 32–47
**Interpretation: unknown.**

| region class | field[32:48] |
|---|---|
| all 16 type-3 (suspected encrypted) | **distinct, non-zero, high-entropy** 16-byte values, all 16 unique |
| all 8 type-2 (plaintext/trivial) | **all-zero** |

The correlation with region flags is measured. An IV is one hypothesis. The GM1 report documents a per-entry CBC IV on that model.

## B. The image-level 64-byte field at 0x220
**Confidence: STRONGLY SUPPORTED (structure) / INFERRED (that it is ECDSA P-256).**

- The enclosing block begins with ASCII `panasonic` at `0x200`. The 64-byte candidate field starts at `0x220`.
- 64 bytes = the size of an **ECDSA P-256 signature** (r‖s, 32+32).
- The flickering-star repo **confirms the GM1 uses an ECDSA P-256 signature over the update directory** (with a little-endian field quirk). The LF1's 64-byte block in a `panasonic`-tagged header is **structurally consistent** with the same construction.
- **Not established for the LF1:** that these 64 bytes verify as a valid P-256 signature, what they sign (whole image vs directory/table), or against which public key. UNKNOWN without the curve/key and the exact signed byte-range.

## C. Implications for installation

The protected-region digest scope, the 64-byte field’s function, and updater enforcement remain open. Independent verification of decoded bytes would establish a firmware access result. Installation requires separate evidence.

## Sources
- This study (`authcheck.py`, `iv.py`).
- flickering-star/lumix-firmware-research `docs/gm1-reproduction.md`: "AES-128-CBC … separate IV per entry", "SHA-256 digest for each plaintext component", "ECDSA P-256 signature over the directory".
