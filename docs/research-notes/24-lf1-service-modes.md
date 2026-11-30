# 24 — LF1 Service Modes, Diagnostics, ROM Backup & Read-Path Reality

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

**Source:** DMC-LF1 Service Manual DSC1306020CE. Page-cited. **[C]** confirmed from the LF1 manual. This resolves the Phase-5B service-mode unknowns with **LF1-specific** documentation (no cross-model guessing).

## A. Documented service-mode entries (LF1-specific, CONFIRMED)
All require a **fully charged battery** (built-in memory; card only where noted). Mode dial to **P**.
| Function | Entry | Exit | Page |
|---|---|---|---|
| **Temporary cancellation of INITIAL SETTINGS** (base service state) | Hold **[UP]+[LVF]**, turn power ON | power off | p12, p18 |
| **Error-code / operation-history display** (read-only diagnostic) | From the above, press **[LEFT]+[MENU/SET]+[LVF]** together → cycles Normal → Error code → Operation history → Normal | power off | p18 |
| **Electrical-adjustment "SERVICE MODE"** | Insert card (≥32 MB); turn power ON holding **[MENU/SET]** → LCD shows "SERVICE MODE" | power off | p50 |
| **ROM BACKUP** menu (hidden) | Enter temporary cancellation (above) → **SETUP menu → "ROM BACKUP"** (not on customer menu) | power off | p48 |
| Full INITIAL-SETTINGS cancel (factory re-init; **writes**) | PLAYBACK mode, **[UP]+[MOTION PICTURE]**, power off ("!" shown) | — | p12 |

**Exit:** every service state is left by **powering the camera off** (temporary). **[C]**

## B. Error-code memory (diagnostic, read-only)
- Stores **16 error codes** (newest-first, oldest overwritten); each is **8-bit**. Written to Flash-ROM at normal power-off; **not** stored if power is cut forcibly (battery pull). p18-19. **[C]**

## C. ROM BACKUP — the only documented memory export (p48, §10.2.2)
Hidden SETUP item. Submenu:
| Item | Direction | Effect | Safe to run? |
|---|---|---|---|
| **DSC→SD** | **read camera → write SD** | Saves Flash-ROM data to the card as **`<Model>U.TXT`** (user setup) + **`<Model>F.TXT`** (electrical-adjustment data), ROOT dir | **YES — non-destructive to the camera** (only reads flash, writes files to card) |
| SDALL→DSC (ID CHECK / FORCE) | write SD → camera | Restores all data to Flash-ROM | **NO — writes to camera** |
| SDUSER→DSC (FORCE) | write SD → camera | Restores user setup | **NO — writes** |
| !→LUMIX | — | Shipping-set (re-init) | **NO — changes state** |
| ADJFLAG→ALL F | — | Sets all adjustment flags to "F" | **NO — changes adjustment flags** |

**What DSC→SD exports:** user-setup + **electrical-adjustment (calibration) data** — i.e. the data behind the firmware's `eep_*` regions. **It does NOT export the main firmware program (`program`/`armcode`) or any AES key.** **[C]**

## D. The yellow-indicator / persistent-service risk — now pinpointed
- The "yellow" state = **adjustment flags** set to **"0" (not adjusted)** instead of **"F (green, adjusted)"**. In Electrical-Adjustment mode, pressing **[Q.MENU/Delete]** on a selected item **changes its flag F→0** (p50). Running/aborting adjustments or `ADJFLAG`/restore operations can leave flags inconsistent → the camera can show a persistent service/alert state that owners have found hard to clear.
- **Therefore:** *viewing* service screens and powering off is safe; **changing adjustment flags or running any write/restore/adjust operation is the hazard.** Never press **Q.MENU/Delete** in adjustment mode; never select any `→DSC`, `ADJFLAG`, or `!→LUMIX` item.

## E. Is there a documented read path to the firmware/key? — NO (decisive)
- **No PC/USB service software:** "It is **not necessary to connect the camera to a PC** to perform adjustments" (p50). Adjustments are standalone/card-based. **[C]**
- **No memory-read jig:** the Service Fixture & Tools list (p23) is entirely **optical/mechanical** (discharge resistor, collimator, light box, ND filter, optical-axis chart + T3 Torx, grease, torque driver). **No USB cable, no programmer, no memory reader.** **[C]**
- The only documented read is **ROM BACKUP DSC→SD = adjustment/setup data**, not the program or key (§C).

**Conclusion (CONFIRMED, LF1-specific):** within **documented, non-destructive** procedures, the LF1 exposes **no way to read the decrypted main firmware or the AES key.** The GM1-style USB memory readback that recovered *its* key was an **undocumented research exploit** over a vendor-specific service interface — it is **not** part of the LF1's documented service surface, the LF1 tools/procedures show no such interface, and whether the LF1 even exposes one is **[U]**. Pursuing it would be undocumented device interaction, which is **out of scope** for this project.

## F. Implication for FC-5.2 (honest update)
The documented, owner-safe device evidence (USB descriptors + ROM BACKUP adjustment data) will **not** yield the AES key. So, on current evidence, **FC-5.2 is not reachable by any documented, non-destructive means.** The remaining theoretical routes are: (1) a third party publishing a compatible key; (2) an *undocumented* memory readback (out of scope, feasibility unverified). This is a factual limit of the documented service surface, recorded so future sessions don't re-litigate it without new evidence. The ROM BACKUP data is still worth collecting (it's safe, confirms service access, and the `<Model>F.TXT` calibration data can be compared to the firmware `eep_*` regions) — but it is **not** a decryption path.

## Sources
DMC-LF1 Service Manual DSC1306020CE: p12-13 (initial settings), p18-19 (service mode / error codes), p23 (tools), p48 (ROM BACKUP), p50 (electrical adjustment).
