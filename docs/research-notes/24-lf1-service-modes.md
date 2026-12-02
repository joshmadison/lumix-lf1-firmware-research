# 24 — LF1 Service Modes, Diagnostics, ROM Backup & Read-Path Reality

> **Update (2026-12-02, see note 36):** Direct observation supersedes part of section E. Powering on with `UP`+`LVF` puts the LF1 on a **vendor/service USB interface** (`04DA:2370`, class FF/A0/B0) — the same interface class the modern bodies use for a decrypted-RAM read. The manual's "USB = removable media / no PC needed for adjustments" describes normal operation and the adjustment workflow, not this service interface. Whether the interface permits a memory read is untested. <!--service-usb-correction-->

Research status and confidence labels are summarized in the [evidence baseline](00-CONSOLIDATED-BASELINE.md).

**Source:** DMC-LF1 Service Manual DSC1306020CE. Page-cited. **[C]** confirmed from the LF1 manual. This resolves the earlier service-mode questions with **LF1-specific** documentation (no cross-model guessing).

## A. Documented service-mode entries (LF1-specific, CONFIRMED)
All require a **fully charged battery** (built-in memory; card only where noted). Mode dial to **P**.
| Function | Entry | Exit | Page |
|---|---|---|---|
| **Temporary cancellation of INITIAL SETTINGS** (base service state) | Hold **[UP]+[LVF]**, turn power ON | power off | p12, p18 |
| **Error-code / operation-history display** (read-only diagnostic) | From the above, press **[LEFT]+[MENU/SET]+[LVF]** together → cycles Normal → Error code → Operation history → Normal | power off | p18 |
| **Electrical-adjustment "SERVICE MODE"** | Insert card (≥32 MB); turn power ON holding **[MENU/SET]** → LCD shows "SERVICE MODE" | power off | p50 |
| **ROM BACKUP** menu (hidden) | Enter temporary cancellation (above) → **SETUP menu → "ROM BACKUP"** (not on customer menu) | power off | p48 |
| Full INITIAL-SETTINGS cancel (factory re-init; **writes**) | PLAYBACK mode, **[UP]+[MOTION PICTURE]**, power off ("!" shown) | — | p12 |

**Exit:** the documented temporary diagnostic state exits at power-off. Factory initialization and adjustment changes affect stored state. **[C]**

## B. Error-code memory (diagnostic, read-only)
- Stores **16 error codes** (newest-first, oldest overwritten); each is **8-bit**. Written to Flash-ROM at normal power-off; **not** stored if power is cut forcibly (battery pull). p18-19. **[C]**

## C. ROM BACKUP — the only documented memory export (p48, §10.2.2)
Hidden SETUP item. Submenu:
| Item | Direction | Effect | Scope |
|---|---|---|---|
| **DSC→SD** | **read camera → write SD** | Saves Flash-ROM data to the card as **`<Model>U.TXT`** (user setup) + **`<Model>F.TXT`** (electrical-adjustment data), ROOT dir | Documented export to the card |
| SDALL→DSC (ID CHECK / FORCE) | write SD → camera | Restores all data to Flash-ROM | **NO — writes to camera** |
| SDUSER→DSC (FORCE) | write SD → camera | Restores user setup | **NO — writes** |
| !→LUMIX | — | Shipping-set (re-init) | **NO — changes state** |
| ADJFLAG→ALL F | — | Sets all adjustment flags to "F" | **NO — changes adjustment flags** |

**What DSC→SD exports:** user-setup + **electrical-adjustment (calibration) data**. An exact mapping to the firmware `eep_*` regions remains unverified.

## D. The yellow-indicator / persistent-service risk — now pinpointed
- The "yellow" state = **adjustment flags** set to **"0" (not adjusted)** instead of **"F (green, adjusted)"**. In Electrical-Adjustment mode, pressing **[Q.MENU/Delete]** on a selected item **changes its flag F→0** (p50). Running/aborting adjustments or `ADJFLAG`/restore operations can leave flags inconsistent → the camera can show a persistent service/alert state that owners have found hard to clear.
- **Service-state risk:** **changing adjustment flags or running any write/restore/adjust operation is the hazard.** Never press **Q.MENU/Delete** in adjustment mode; never select any `→DSC`, `ADJFLAG`, or `!→LUMIX` item.

## E. Documented export scope

The manual documents standalone card-based adjustments (p50), lists the service fixture and tools (p23), and describes the setup and calibration export (p48). No native program or key readout was identified in those procedures. This finding is limited to the reviewed documentation and tested exports. See the [device observations](34-firmware-access-and-comparison.md).

## Sources
DMC-LF1 Service Manual DSC1306020CE: p12-13 (initial settings), p18-19 (service mode / error codes), p23 (tools), p48 (ROM BACKUP), p50 (electrical adjustment).
