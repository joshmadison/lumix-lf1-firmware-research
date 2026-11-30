# 30 — Reverse Engineering Accessible Reference Firmware (TZ6 & TZ40)

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

**Phase 6A · 2026-11-29 · independent analysis of publicly/legitimately accessible firmware**

Confidence: [C]=confirmed here · [S]=strongly supported · [H]=hypothesis · [EXT]=external.
Tooling: `tools/ref_fw_analyze.py` (generation-aware). Datasets: `findings/data/tz6_reference_map.json`, `tz40_reference_map.json`.

Two reference images were analysed independently (own parser, not the third-party repo's code):
- **TZ6 (2009, decrypted)** — `TZ6__130_DECRYPTED.bin`, 9,831,936 B. The *only* fully-decrypted Panasonic-compact image we hold. MN103S + µITRON generation.
- **TZ40 (2013, encrypted)** — `TZ40_V13.bin`, 104,830,464 B, public Panasonic download. Confirmed field-for-field **LF1 container twin** (Phase 5E).

## 1. Container integrity differs BY GENERATION (reproduced)
| | Integrity @0x40 | Verified |
| :-- | :-- | :-- |
| TZ6 (2009) | **MD5**(plaintext[0x200:]) = `d1ba6dcd…566919` | ✓ reproduced independently [C] |
| TZ40 / LF1 (2013) | **zlib CRC32**(file[0x200:]) @0x40 + per-module **SHA-256** digests | ✓ CRC recomputed `1b376257` [C] |

→ **Do not transfer integrity assumptions across generations.** The MD5-vs-SHA256/CRC split is a real break between 2009 and 2013.

## 2. Partition/module table format differs BY GENERATION (confirmed)
- **2009 (TZ6):** `u32 count (=10) @0x400`, then 24-byte records `[name8][u32][data_off(+0x200)][size][flash_addr]`. Reproduced the published offset/size/flash table field-for-field. [C]
- **2013 (TZ40/LF1):** 92-byte module table @0x2EC, count @0x2E8; entry `name(12)+off+size+load+flags(2/3)+SHA256(32)+param(16)+zeros(16)`. [C — matches our LF1 work]

## 3. Cross-model module map (independently parsed)
| Role | TZ6 (2009, **plaintext**) | TZ40 (2013, mostly **encrypted**) | LF1 (2013) |
| :-- | :-- | :-- | :-- |
| Bootloader | `boot` (16K) | `boot` (enc) | `boot` (enc) |
| Main firmware/RTOS | `program` (4.5M, µITRON/MN103S) | `program` (enc) | `program` (enc) |
| **ARM subsystem** | — (none) | **`armcode` (4M, enc)** | *(expected analogue)* [H] |
| Post-boot stages | — | `postboot1-5`, `post_spare` | — |
| EEPROM overlays/calib | `eep_ow_a/b`,`eep_adj`,`eep_fix` | same + `eep_net_a/b` | same family |
| Error log | `history` | `history` (clear) | `history` |
| **OSD graphics** | **`osdover` (2.25M, plaintext)** | `osdover` (5.25M, **enc**) | `osdover` (enc) |
| **OSD/menu text** | **`osddata` (2.5M, plaintext)** | `osddata` (3.5M, **enc**) | `osddata` (enc) |
| Model-specific | — | `opedata`,`packfile`,`map`,`map_prog`,`gps_assist`,`avchd_info`,`ninsho_fc1/2` | (LF1 has its own set) |

**Findings:**
- **Heterogeneous SoC in 2013** — the `armcode` module (TZ40) is hard evidence of an ARM subsystem beside the MN10300-family `program`. [C for TZ40 → findings/29]
- **Resource partitions got encrypted between 2009 and 2013.** `osdover`/`osddata` are **plaintext on TZ6** but **flags=3 (encrypted) on TZ40/LF1**. The decrypted TZ6 is therefore our **readable reference for resource formats the LF1 locks.** [C]

## 4. Resource formats recovered from the TZ6 clear partitions
### 4a. `osddata` — multilingual UI/menu text store [C on TZ6]
- Encoding: **UTF-16LE**. 382 UTF-16LE strings (≥5 chars) in the partition; 280 unique.
- Contents confirmed: language names (`ENGLISH DEUTSCH ESPAÑOL FRANÇAIS ITALIAN`), `MENU`, and setting labels (`10M EZ`, `10fps 16:9`, `16:9 2.5M EZ`, `(PTP)`, `EEP`). This is the **menu/UI text resource** — directly relevant to the UI-modernization goal.
- Interpretation for the LF1: the LF1's `osddata` is the same conceptual store, **encrypted**. TZ6 reference format is characterized; LF1 layout/content require verification. [S]

### 4b. `osdover` — OSD graphics bundle [S on TZ6]
- Header begins with magic **`0x12345678`** (LE) followed by an **offset/pointer table** into a `0x780a_xxxx`-based address space. Entropy ≈5.75 (structured, not code, not ciphertext). This is the **OSD/icon graphics container**. [S]
- Reusable concept: a magic + offset-table resource bundle; the exact pixel format needs one more extraction pass (next increment).

### 4c. `program` — main firmware / RTOS [C on TZ6]
- Model banner at `program+0xFF00`: `Panasonic … DMC-TZ6 … _PANA … PANA`.
- µITRON RTOS banner near `program+0x21BC4A`: `… 2.4 Copyright (c) 2000-2008 by …`.
- Load address `0x0010000` (flash), consistent with the partition table's flash column.
- This is the disassembly target for firmware-loading / HAL study — **initial disassembly completed in findings/31; runtime entry/base still unresolved** (findings/29), since no stock decompiler covers MN10300.

## 5. What is reusable vs model-specific
- **Reusable across the family [S]:** UPD container concept; module-table + per-module load addresses; the `boot`/`program`/`eep_*`/`osdover`/`osddata`/`history` role set; UTF-16LE menu-text format; magic+offset-table resource bundles; µITRON on the main core.
- **Generation-specific [C]:** integrity (MD5→CRC/SHA-256); table format (0x400/24B → 0x2EC/92B); **encryption of resource partitions** (plaintext→encrypted); presence of an ARM subsystem (`armcode`) and post-boot staging in 2013.
- **Model-specific [C]:** `map`/`gps_assist`/`map_prog` (TZ40 travel-zoom GPS), `packfile`, `avchd_info`. The LF1 will have its own analogues (e.g. Wi-Fi/NFC-related), not these.

## 6. Why this matters for the goals (no decryption required to get here)
- **Goal 3 (UI):** the menu-text and OSD-graphics **resource formats are now characterised** from the decrypted twin. A resource-editing architecture can be designed against them now (findings to follow in the custom-fw architecture work).
- **Goals 1–2 (film-sim/JPEG color):** these live inside the encrypted `program` (and possibly dedicated image-pipeline tables). The TZ6 `program` is the decrypted analogue to study the pipeline's *structure* — initial disassembly is available (31); native pipeline identification remains open.
- **Preservation (Goal 4):** untouched. Original LF1 firmware `f0adea71…` verified unchanged this session.

## Integrity
All parsing read-only. No decryption of the LF1 performed or implied. Reference images are public (TZ40) / legitimately redistributed-for-analysis (TZ6 repo is all-rights-reserved → examined, **not** re-hosted; see `data/external_repos_catalogue.json`).

## Evidence corrections (owner, 2026-11-29)
1. **`armcode` ⇒ ARM subsystem [S], NOT proof of the full LF1 processor architecture.** The TZ40 `armcode` module is strong evidence an ARM subsystem exists in the 2013 generation; it does **not** independently establish the complete heterogeneous LF1 CPU topology (core count, which core runs the image pipeline, memory map). That remains [H] pending LF1-specific evidence.
2. **TZ6 resource formats are verified *reference* formats, not confirmed LF1 formats.** `osddata` UTF-16LE text and the `osdover` 0x12345678 bundle are confirmed for TZ6 (2009). Whether the LF1 uses the *same* layouts is [H] until shown on LF1 data.
3. **‘Plaintext in the decrypted TZ6 image’ ≠ ‘shipped in clear’.** The original distributed `TZ6__130.bin` is **whole-file stream-encrypted (MT19937) from 0x200 to EOF**; its resource partitions are readable **only because that cipher is broken**, i.e. plaintext *after decryption*. The 2013 TZ40/LF1 instead use **per-module encryption (flags 2=clear / 3=encrypted)**: `osdover`/`osddata` are flags=3 (**encrypted in the distributed file**), while some other modules (e.g. `storage`,`history`,`ninsho_fc1`,`avchd_info`) ship flags=2 (clear). So TZ6 exposes the resource *formats* via a broken cipher; it does **not** mean those resources were ever distributed unencrypted.
