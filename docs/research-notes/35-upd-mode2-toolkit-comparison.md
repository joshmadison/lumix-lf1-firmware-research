# 35 — `lumix-upd-toolkit` evaluation and LF1 applicability

**2026-11-30 · offline analysis · read-only on firmware**

Confidence: **[C]** directly verified here · **[S]** strongly supported · **[H]** hypothesis · **[EXT]** external claim.

The `lumix-upd-toolkit` project (`iampaulc/lumix-upd-toolkit`) is a single-file Node.js
decoder for Panasonic Lumix **"UPD Mode 2"** firmware. This note records an independent
evaluation and a direct test against the LF1, including the negative result.

## What the toolkit decodes
"UPD Mode 2" is the **2008–2012 Venus Engine IV / V / HD / HD II (MN103S) generation**. Its
protection, as implemented by the toolkit and confirmed here, is:
- Plaintext outer header `0x000..0x1FF`; encrypted payload `0x200..EOF`.
- A **whole-payload MT19937 stream cipher** with a plaintext-parity index skip, keyed by a
  **single hardcoded, publicly published 16-byte key** (identical across all supported models).
- Integrity = **MD5** of the whole plaintext, stored at `0x040..0x04F`.
- Container flags **encMode=1, hashMode=2** (Format `0x0101`).

The README lists ~19 verified models (TZ6, LX3, LX5, TZ7/8/10/20, FZ45/100, FT1/2/3, FX40/550,
FS7/15/25, ZX3 …). All are of this generation. **[EXT]**

## Positive control reproduced (TZ6) **[C]**
Running the toolkit on `TZ6__130.bin`:
- `info` reports encMode=1, hashMode=2, payload entropy 8.0.
- `decrypt` reports **MD5 integrity 100% verified**, and its output is **bit-for-bit identical**
  (SHA-256 `a9f2e39b…`) to an independently held decrypted TZ6 image.

The toolkit works exactly as claimed for its target generation.

## Direct LF1 test — the toolkit does **not** decode the LF1 **[C]**
Both LF1 images were tested (`LF1__V12.bin`, SHA-256 `f0adea71…`; `LF1__V11.bin`):

| Observation | TZ6 (Mode 2) | **LF1 V1.1 / V1.2** |
| :-- | :-- | :-- |
| `encMode` (`0x34`) | 1 | **3** |
| `hashMode` (`0x2c`) | 2 | **3** |
| Format word | `0x0101` | **`0x0200`** |
| `0x040` field | 16-byte **MD5** of payload | **4-byte CRC32** (`0x1ef0f0a5`, little-endian) + zero padding |
| Mode-2 MT19937 decrypt | integrity verified | **MD5 MISMATCH** (produces non-plaintext) |

The toolkit warns `encMode is 3 (expected 1)`, proceeds with the Mode-2 stream anyway, and the
result fails the integrity check. Supplying a custom key (`--key`) cannot help: the LF1's cipher is
not the Mode-2 MT19937 stream, so no key makes that decoder correct. This independently corroborates
the earlier exclusion of raw MT19937 for the LF1.

### Which toolkit assumptions hold for the LF1
- **Hold:** `UPD\0` magic; plaintext outer header `0x000..0x1FF`; payload at `0x200`; model and
  version BCD fields.
- **Do not hold:** encMode=1; hashMode=2; MD5 integrity at `0x040` (the LF1 stores a CRC32 there);
  whole-file MT19937 stream cipher; a single hardcoded public key.

## Panasonic's protection transition (old → LF1) **[S]**
The container self-identifies the generation change through the `encMode`/`hashMode` pair:

| | Old UPD Mode 2 (2008–2012) | **LF1 (2013)** |
| :-- | :-- | :-- |
| encMode / hashMode | 1 / 2 | **3 / 3** |
| Structure | flat payload | **per-module directory** (count `@0x2E8`, 92-byte entries `@0x2EC`) |
| Per-module integrity | none (one whole-file MD5) | **SHA-256 digest per module** + per-module flags (2 = clear / 3 = encrypted) |
| Outer integrity | MD5 `@0x040` | **CRC32 `@0x040`** |
| Cipher | whole-file MT19937 stream | per-module keyed scheme (cipher unidentified; MT19937/ECB excluded) |
| Key | single hardcoded public key | **device-resident, not in the file, not public** |
| Extra fields | — | 64-byte field `@0x220`; 16-byte `param` per module (candidate IV/nonce) |

The move is from a globally-keyed, offline-reversible stream cipher to a per-module encrypted
container with stronger integrity metadata and a key that is not shipped in the update file.

## Reusable techniques (independent of the LF1 cipher)
- A **reference MT19937 Mode-2 decoder** and the published key — lets any older Lumix sibling be
  decoded for comparison and reference-code study. **[C]**
- An **MN103S / AM33 reset-vector VMA auto-detector**: the pattern `FC DD <u32>` / `FC DC <u32>`
  (`MOV imm32, A0`) yields the SDRAM load base. Reusable for disassembling decrypted MN103S code and
  a lead for locating an LF1 load/entry point *if* LF1 code is ever recovered. **[S]**
- A `wrap-elf` step (raw code → ELF at the detected VMA) plus a Ghidra decompilation-export script,
  and a clear-module unpacker. Applicable to decrypted reference models and to LF1 clear modules.

## Conclusion
The toolkit is a solid, reproducible decoder for the **older** UPD Mode 2 generation and a good
source of reference material and techniques. It provides **no offline route into the LF1**: the LF1
is a distinct, newer protection class whose key is device-resident. This result advances the project
by sharpening the generational boundary and independently confirming that the public-key MT19937
approach does not apply to the LF1; it does not change the assessment that recovering readable LF1
program code requires evidence the update file does not contain.

## Reproduction
With Node.js 18+ and firmware you legally own:
```
node lumix_fw_tool.mjs info     TZ6__130.bin     # encMode=1 hashMode=2
node lumix_fw_tool.mjs decrypt  TZ6__130.bin out # MD5 verified, matches known-good
node lumix_fw_tool.mjs info     LF1__V12.bin     # encMode=3 hashMode=3
node lumix_fw_tool.mjs decrypt  LF1__V12.bin out # MD5 MISMATCH
```
No camera interaction was performed. Original LF1 firmware re-verified unchanged (`f0adea71…`).
