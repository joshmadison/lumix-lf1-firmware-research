# 02 — UPD Container Structure

Research status and confidence labels are summarized in the [evidence baseline](00-CONSOLIDATED-BASELINE.md).

> **Phase-5E correction (see `findings/27`):** `word8`/`0x20`=4 is a **generation-wide constant** (FT5/TS5/TZ40), not an LF1 selector; `0x024` is a **BCD build stamp** (LF1 V1.2 = 03-28 14:19); the 64-byte block @0x220 is a **build-varying field of unknown function**. Validated vs public TZ40_V13.bin.


**Confidence: CONFIRMED** (direct parse of the LF1 image, this study)

## Container layout at a glance

```mermaid
flowchart TB
    H0["0x000 - Header (0x200 bytes)<br/>magic 'UPD' - model 'LF1' - version - date - payload size"]
    P["0x200 - 'panasonic' block (160 bytes)<br/>Includes 64-byte candidate field at 0x220"]
    H1["0x2A0 - Header copy + region table<br/>92-byte entries, ends at 0xB8C"]
    R["0x200+ - 24 region payloads<br/>flag 3 = protected; flag 2 = stored-byte digest verified"]
    H0 --> P --> H1 --> R
    R --> MAP["Load-address memory map<br/>boot 0x0 - program 0x80000 - armcode 0xB20000<br/>GUI osdover/osddata/packfile at 0xFE0000+<br/>auth + Wi-Fi EEPROM at 0x2120000+"]
```

## Container
- Magic `UPD\0` (`0x55 0x50 0x44 0x00`) at offset `0x000`; model tag `LF1\0`.
- The 0x200-byte header carries a version field, a date field (decodes to the 2014 release window), and a total-payload-size field = `0x1CB9200` (= file size − `0x200`).
- At `0x200`: a 160-byte block beginning with ASCII **`panasonic`** and containing the 64-byte field at `0x220` (see `04-authentication-fields.md`).
- At `0x2A0`: a second copy of the header, immediately followed by the **region table**.

## Region table entry layout (92 bytes each)
`name[12]` · `file_offset` u32 · `size` u32 · `load_address` u32 · `type` u32 · `digest[32]` · `param[16]` · `reserved[16]`
All integers little-endian. `file_offset` is relative to `0x200`. Table ends at `0xB8C`.

## The 24 regions (CONFIRMED values)
| # | name | size (B) | load addr | type |
|--:|---|--:|---|:--:|
| 1 | boot | 32,768 | 0x00000000 | 3 |
| 2 | program | 6,785,024 | 0x00080000 | 3 |
| 3 | storage | 0 | 0x00820000 | 2 |
| 4 | postboot1 | 1,175,552 | 0x00820000 | 3 |
| 5 | postboot2 | 641,024 | 0x0093F000 | 3 |
| 6 | postboot3 | 2,048 | 0x009DB800 | 3 |
| 7 | postboot4 | 358,400 | 0x009DC000 | 3 |
| 8 | postboot5 | 540,672 | 0x00A33800 | 3 |
| 9 | post_spare | 428,032 | 0x00AB7800 | 2 |
| 10 | armcode | 4,194,304 | 0x00B20000 | 3 |
| 11 | eep_ow_a | 8,192 | 0x00F20000 | 3 |
| 12 | eep_ow_b | 8,192 | 0x00F40000 | 3 |
| 13 | eep_adj | 12,288 | 0x00F60000 | 3 |
| 14 | eep_fix | 20,480 | 0x00F63000 | 3 |
| 15 | history | 131,072 | 0x00F80000 | 2 |
| 16 | opedata | 163,840 | 0x00FA0000 | 3 |
| 17 | osdover | 5,505,024 | 0x00FE0000 | 3 |
| 18 | osddata | 4,161,536 | 0x01520000 | 3 |
| 19 | packfile | 5,767,168 | 0x01A00000 | 3 |
| 20 | ninsho_fc1 | 16,384 | 0x02120000 | 2 |
| 21 | ninsho_fc2 | 114,688 | 0x02140000 | 2 |
| 22 | avchd_info | 16,384 | 0x02160000 | 2 |
| 23 | eep_net_a | 16,384 | 0x02180000 | 2 |
| 24 | eep_net_b | 16,384 | 0x021A0000 | 2 |

## Interpretation
- **`type` field meaning (STRONGLY SUPPORTED):** flag 3 denotes protected payloads with evidence consistent with encryption (see `03`). Flag 2 denotes spans verified as stored (verified plaintext for `ninsho_*`; zero/0xFF-filled for the rest). This correlation is exact across all 24 directory entries.
- **Load addresses describe the device memory map (CONFIRMED values; INFERRED meaning):** `boot`→0x0, main `program`→0x80000, a separate 4 MB `armcode`→0xB20000, GUI resources (`osdover`,`osddata`,`packfile`) in a ~15 MB block at 0xFE0000–0x1F80000, and auth/cert + Wi-Fi EEPROM regions at the top (0x2120000+).
- **`ninsho` = 認証 (certification/authentication)** — `ninsho_fc2` begins with ASCII `DYC0` and is plaintext (see `03`/`04`).
- **Relevance to goals:** Module names suggest candidate UI resources. Their internal layouts and links to the rendering pipeline remain unverified.

## Reproduction
Use the current [container parser](../../tools/lf1_container.py) and [distribution audit](../../tools/lf1_distribution_audit.py). The original experiments used separate table, statistics, digest and parameter scripts. Run against a copy of `LF1__V12.bin`; the original is never written.
