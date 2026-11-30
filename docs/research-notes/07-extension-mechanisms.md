# 07 — Publicly Documented Firmware-Extension Mechanisms (comparable cameras)

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

Survey of *how* people have run custom behaviour on cameras in this class, and whether each route plausibly applies to the LF1. None of these has been attempted on the LF1 in this study.

## 1. Signed/encrypted update replacement (the "reflash" route)
- The normal path: a `.bin` on an SD card, applied by the camera's updater (CONFIRMED mechanism for LF1 from Panasonic's own instructions).
- To put *custom* code through it you must defeat encryption **and** the signature. The flickering-star repo shows this is **hard but not always absolute**: GM1's ECDSA verified correctly (no forgery), while **GM5/GX9 were reportedly installed unsigned by flipping a "persistent policy"** rather than by breaking the signature. *(EXTERNAL, owner-reported, model-specific.)*
- **LF1 applicability: UNKNOWN.** No evidence a policy flag exists or is reachable on the LF1.

## 2. Service / maintenance mode
- Panasonic compacts and Lumix bodies expose **service modes** via button combos at power-on (documented for many models: error-code memory, factory reset, PTP toggle, movie-limit removal). GM5 service mode even offers **`ROM BACKUP > DSC-SD`** (dump ROM to SD) *(EXTERNAL, forum-documented)*.
- The flickering-star work reached GM1 memory over a **service USB interface** (`04da:2370`, vendor class `ff/a0/b0`) *(EXTERNAL)*.
- **LF1 applicability: PLAUSIBLE but unverified.** An LF1 service mode very likely exists; its command set and whether it allows reads/writes is unknown and would need careful, read-first investigation.

## 3. SD-card autorun / co-resident loader (the CHDK/SIGMA model)
- CHDK loads from the SD card and **never modifies factory firmware** (lowest brick risk) — but needs a code-exec foothold, which is Canon-specific.
- SIGMA fp: a developer reports the firmware contains a **factory shell and an `AutoRun.txt` the camera runs from the SD card at boot** — everything loads into RAM, nothing written to flash *(EXTERNAL, single-developer, fp-specific; the author's own caveat: "treat all of this as reference, not truth")*.
- **LF1 applicability: UNKNOWN.** The repo lists "SD autorun, external shell delivery" as **"under investigation" (unconfirmed)** even for the GM bodies. No evidence of an LF1 autorun hook.

## 4. Vendor activation / extended-function codes
- Modern Lumix "extended functions" are unlocked by **signed activation codes** (`ACTIVE.LIST`) tied to an exported serial — a *sanctioned* but cryptographically gated mechanism, not an opening for custom code *(EXTERNAL)*. Not present on an LF1-era compact in any case.

## 5. PTool-style parameter patching
- Editing documented parameter tables inside an already-modifiable image (GH1/GH2). Requires the image to be openable/re-acceptable, which for the LF1 runs into the same encryption+signature barrier. **Not available for the LF1.**

## Summary ranking for the LF1 (by risk/plausibility, all speculative)
1. **Read-only service-mode / USB investigation** — lowest risk, best first step; may enable a RAM/ROM dump to compare against the update image.
2. **Decryption via emulation of `boot`/`program`** — the scientific core; no camera risk.
3. **SD-autorun / co-resident foothold** — attractive (non-destructive) *if* a foothold is ever found; currently no evidence one exists.
4. **Unsigned reflash via a policy flag** — only if an LF1 analog of the GM5 policy is ever found and a verified recovery path exists; highest brick risk; **not** to be attempted on the basis of GM5 results.

## Sources
- Panasonic SD-update instructions: https://help.na.panasonic.com/?p=412710
- GM5 service-mode ROM backup (forum): https://www.dpreview.com/forums/post/66493752
- Panasonic service-mode (FZ30 service manual excerpt): https://homenol.blogspot.com/2018/03/panasonic-lumix-digital-camera.html
- SIGMA fp AutoRun.txt / factory shell writeup: https://www.cined.com/?p=446605
- Panasonic extended-function activation (S5M2): https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/ff/enhance/s5m2/index.html
- flickering-star repo (service USB; "SD autorun … under investigation").
