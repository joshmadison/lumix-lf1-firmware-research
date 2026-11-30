# 06 — Architecture Comparison: LF1 vs GM1 vs GM5

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

Mixing CONFIRMED LF1 data (this study) with EXTERNAL data (flickering-star repo; vendor/press). Labels per row.

| Aspect | DMC-LF1 | DMC-GM1 | DMC-GM5 |
|---|---|---|---|
| Class / announced | Enthusiast compact, 1/1.7" 12 MP, Apr 2013 *(press)* | MFT mirrorless, Nov 2013 *(press)* | MFT mirrorless, Sep 2014 *(press)* |
| Firmware analysed | **V1.2 (this study)** | 1.1 JP *(repo)* | 1.1 JP *(repo)* |
| Update container | **UPD, 24 regions, dual header, `panasonic` sig block (CONFIRMED)** | "six update components"; per-component digests *(EXTERNAL)* | multi-component NOR image *(EXTERNAL)* |
| On-flash size | ~30 MB update image *(CONFIRMED)* | 9 MiB main + 3.375 MiB secondary mapped *(EXTERNAL)* | 32 MiB NOR mapping *(EXTERNAL)* |
| CPU/SoC | **Venus Engine; MN103/ARM lineage (INFERRED** from separate `armcode` region + Venus history) | not named; repo ships an **MN103 simulator** → MN103 core *(EXTERNAL/strong)* | same family *(EXTERNAL)* |
| Payload encryption | **statistically consistent with encryption + per-entry IV (STRONGLY SUPPORTED)**; cipher unknown | **AES-128-CBC, per-entry IV (EXTERNAL, confirmed by repo)** | same family *(EXTERNAL)* |
| Per-component integrity | **SHA-256 of plaintext (CONFIRMED on plaintext regions)** | **SHA-256 per component + outer CRC32 (EXTERNAL)** | *(EXTERNAL, assumed same)* |
| Directory/image signature | **64-byte block present; ECDSA-P-256-shaped (INFERRED)** | **ECDSA P-256 over directory, independently verified (EXTERNAL, strong)** | present; **bypassed via policy in repo's report (EXTERNAL, owner-reported)** |
| Unsigned install demonstrated? | **No — unobserved/untested (and out of scope)** | **No** *(repo: not done on GM1)* | **Reported yes**, via persistent-policy=0 *(EXTERNAL, owner-reported, model-specific)* |
| Covered by public tooling? | **No** | Partially (repo) | Partially (repo) |

## What transfers to the LF1 and what doesn't
- **Likely shared (family-level):** the UPD container shape, per-component SHA-256, per-entry IV, and an ECDSA directory signature. The LF1's own measured structure matches this family — this is the basis for `03`/`04`.
- **Does NOT automatically transfer:** keys, byte offsets, exact cipher parameters, and above all the **GM5 unsigned-install result.** The LF1 is an older *compact* (2013) on a different board and firmware line than the 2013–2014 *MFT* GM bodies; the repo itself forbids assuming addresses/algorithms across models. The GM5 policy bypass is a GM5 finding, not an LF1 capability.
- **Unknown for the LF1 specifically:** exact SoC part, NOR layout, service-mode command set, whether a "persistent policy" analog even exists, and whether the updater enforces the signature.

## Sources
- This study (LF1 rows).
- flickering-star/lumix-firmware-research: `README.md`, `docs/gm1-reproduction.md`, `docs/gm5-reproduction.md`.
- Press: Cameralabs LF1/GM1/GM5 reviews; Wikipedia Venus Engine (MN103 lineage).
