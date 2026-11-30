# 30 — Reverse Engineering Accessible Reference Firmware (TZ6 & TZ40)

Research status and confidence labels are summarized in the [evidence baseline](00-CONSOLIDATED-BASELINE.md).

**Phase 6A · 2026-11-29 · independent analysis of publicly/legitimately accessible firmware**

Confidence: [C]=confirmed here · [S]=strongly supported · [H]=hypothesis · [EXT]=external.
Tooling: `tools/ref_fw_analyze.py` (generation-aware). Datasets: `findings/data/tz6_reference_map.json`, `tz40_reference_map.json`.

Two reference images were analysed independently (own parser, not the third-party repo's code):
- **TZ6 (2009, decrypted)** — `TZ6__130_DECRYPTED.bin`, 9,831,936 B. This is the readable TZ6 reference image. MN103S + µITRON generation.
- **TZ40 (2013, encrypted)** — `TZ40_V13.bin`, 104,830,464 B, public Panasonic download. Confirmed field-for-field **LF1 container twin** (Phase 5E).

## 1. Container integrity differs BY GENERATION (reproduced)
| | Integrity @0x40 | Verified |
| :-- | :-- | :-- |
| TZ6 (2009) | **MD5**(plaintext[0x200:]) = `d1ba6dcd…566919` | ✓ reproduced independently [C] |
| TZ40 / LF1 (2013) | **zlib CRC32**(file[0x200:]) @0x40 + per-module **SHA-256** digests | ✓ CRC recomputed [C]: TZ40 `1b376257`, LF1 V1.2 `1ef0f0a5` |

→ **Do not transfer integrity assumptions across generations.** The MD5-vs-SHA256/CRC split is a real break between 2009 and 2013.

## 2. Partition/module table format differs BY GENERATION (confirmed)
- **2009 (TZ6):** `u32 count (=10) @0x400`, then 24-byte records `[name8][u32][data_off(+0x200)][size][flash_addr]`. Reproduced the published offset/size/flash table field-for-field. [C]
- **2013 (TZ40/LF1):** 92-byte module table @0x2EC, count @0x2E8; entry `name(12)+off+size+load+flags(2/3)+SHA256(32)+param(16)+zeros(16)`. [C — matches the LF1 measurements]

## 3. Cross-model module map (independently parsed)
| Role | TZ6 (2009, **plaintext**) | TZ40 (2013, mostly **encrypted**) | LF1 (2013) |
| :-- | :-- | :-- | :-- |
| Bootloader | `boot` (16K) | `boot` (protected) | `boot` (protected) |
| Main firmware/RTOS | `program` (4.5M, µITRON/MN103S) | `program` (protected) | `program` (protected) |
| Module named `armcode` | — | `armcode` (4 MiB, protected) | `armcode` (4 MiB, protected) |
| Post-boot entries | — | `postboot1` through `postboot5`, `post_spare` | Same directory names |
| EEPROM overlays/calib | `eep_ow_a/b`,`eep_adj`,`eep_fix` | same + `eep_net_a/b` | same family |
| Error log | `history` | `history` (clear) | `history` |
| **OSD graphics** | **`osdover` (2.25M, plaintext)** | `osdover` (5.25M, protected) | `osdover` (protected) |
| **OSD/menu text** | **`osddata` (2.5M, plaintext)** | `osddata` (3.5M, protected) | `osddata` (protected) |
| Other entries | — | Includes `opedata`, `packfile`, `map`, `map_prog` and `gps_assist` | Includes `opedata`, `packfile`, `avchd_info` and `ninsho_fc1/2` |

**Findings:**
- **Architecture lead [H].** TZ40 has a module named `armcode`. The name supports an ARM component hypothesis. The system topology remains unverified.
- **Resource partitions got encrypted between 2009 and 2013.** `osdover`/`osddata` are **plaintext on TZ6** but **flags=3 (encrypted) on TZ40/LF1**. The decrypted TZ6 is therefore our **readable reference for resource formats the LF1 locks.** [C]

## 4. Resource formats recovered from the TZ6 clear partitions
### 4a. `osddata` — multilingual UI/menu text store [C on TZ6]
- Encoding: **UTF-16LE**. The initial scan reported 382 strings of at least five characters and 280 unique strings. The later extractor used in [note 32](32-resource-explorer.md) reported 655 occurrences and 410 unique strings. These totals reflect extraction methods.
- Contents confirmed: language names (`ENGLISH DEUTSCH ESPAÑOL FRANÇAIS ITALIAN`), `MENU`, and setting labels (`10M EZ`, `10fps 16:9`, `16:9 2.5M EZ`, `(PTP)`, `EEP`). This is the **menu/UI text resource** — directly relevant to the UI-modernization goal.
- Interpretation for the LF1: the LF1 has a protected module with the same name. TZ6 reference format is characterized; LF1 layout/content require verification. [S]

### 4b. `osdover` — OSD graphics bundle [S on TZ6]
- Header begins with magic **`0x12345678`** (LE) followed by an **offset/pointer table** into a `0x780a_xxxx`-based address space. Entropy ≈5.75 (structured, not code, not ciphertext). This is the **OSD/icon graphics container**. [S]
- Reusable concept: a magic + offset-table resource bundle; the exact pixel format needs one more extraction pass (next increment).

### 4c. `program` — main firmware / RTOS [C on TZ6]
- Model banner at `program+0xFF00`: `Panasonic … DMC-TZ6 … _PANA … PANA`.
- µITRON RTOS banner near `program+0x21BC4A`: `… 2.4 Copyright (c) 2000-2008 by …`.
- Load address `0x0010000` (flash), consistent with the partition table's flash column.
- This is the disassembly target for firmware-loading / HAL study — **initial disassembly completed in findings/31; runtime entry/base still unresolved** (findings/29), since no stock decompiler covers MN10300.

## 5. What is reusable vs model-specific
- **Reusable across the family [S]:** UPD container concept; module-table + per-module load addresses; the `boot`/`program`/`eep_*`/`osdover`/`osddata`/`history` role set. UTF-16LE text, the offset-table resource bundle and µITRON are TZ6 reference results.
- **Measured differences [C].** The directory and integrity formats differ between samples. The TZ6 resources were examined after decryption. The corresponding names in TZ40 and LF1 refer to protected entries. The later directories include post-boot entries and an `armcode` module.
- The TZ40 directory includes navigation-related entries absent from the LF1 directory.

## 6. Why this matters for the goals
- **Goal 3 (UI):** the menu-text and OSD-graphics **resource formats are now characterised** from the decrypted TZ6 reference. A resource-editing architecture can be designed against them now (findings to follow in the custom-fw architecture work).
- **Goals 1–2 (film-sim/JPEG color):** their code and data locations remain open. The TZ6 `program` is the decrypted analogue to study the pipeline's *structure* — initial disassembly is available (31); native pipeline identification remains open.
- **Preservation (Goal 4):** untouched. Original LF1 firmware `f0adea71…` verified unchanged this session.

## Integrity
All parsing read-only. No decryption of the LF1 performed or implied. The vendor TZ40 update and the community-decoded TZ6 reference were examined locally. The TZ6 file and extracted assets are excluded from this repository.

## Evidence review, 2026-11-29
1. **`armcode` ⇒ ARM subsystem [S], NOT proof of the full LF1 processor architecture.** The TZ40 `armcode` module is strong evidence an ARM subsystem exists in the 2013 generation; it does **not** independently establish the complete heterogeneous LF1 CPU topology (core count, which core runs the image pipeline, memory map). That remains [H] pending LF1-specific evidence.
2. **TZ6 resource formats are verified *reference* formats, not confirmed LF1 formats.** `osddata` UTF-16LE text and the `osdover` 0x12345678 bundle are confirmed for TZ6 (2009). Whether the LF1 uses the *same* layouts is [H] until shown on LF1 data.
3. **‘Plaintext in the decrypted TZ6 image’ ≠ ‘shipped in clear’.** The original distributed `TZ6__130.bin` is **whole-file stream-encrypted (MT19937) from 0x200 to EOF**; its resource partitions are readable **only because that cipher is broken**, i.e. plaintext *after decryption*. The 2013 TZ40/LF1 instead use **per-module encryption (flags 2=clear / 3=encrypted)**: `osdover`/`osddata` are flags=3 (**encrypted in the distributed file**), while some other modules (e.g. `storage`,`history`,`ninsho_fc1`,`avchd_info`) ship flags=2 (clear). So TZ6 exposes the resource *formats* via a broken cipher; it does **not** mean those resources were ever distributed unencrypted.
