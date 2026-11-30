# 29 — Advanced RE Environment & Architecture Determination

**Current correction 2026-11-30:** Community Ghidra MN10300/AM33 support exists; blanket claims that GNU is the only possible analysis path are superseded. Project-local Ghidra/Java/module artifacts have now been acquired for validation. LF1 ISA and plaintext are not established. See findings34-35 and the forthcoming native-tool validation record.

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

**Phase 6A · 2026-11-29**

Confidence: [C]=confirmed here · [S]=strongly supported · [H]=hypothesis · [EXT]=external.

## Architecture determination (corrects earlier uncertainty)
Earlier phases flagged the LF1 ISA as "unconfirmed; MN10300 emulator may or may not apply." Phase-6A evidence sharpens this into a concrete, evidence-based model:

1. **The Venus Engine lineage is MN103/MN103S-based.** Public reference states the Venus Engine "is based on the Panasonic MN103/MN103S" and derives from UniPhier products. [EXT]
2. **The 2009 reference (TZ6) is confirmed MN103S + µITRON** — from *decrypted* code: the `boot` partition is the "Bootloader MN103S", the `program` partition runs µITRON, and the program carries a `µITRON "Copyright (c) 2000-2008"` banner (reproduced independently — findings/30). [C on TZ6]
3. **The 2013 generation (TZ40, the LF1 container twin) is heterogeneous.** Its module table contains BOTH a main `program` module AND a dedicated **`armcode`** module (4 MiB, encrypted) — independently parsed (findings/30). So the 2013 Venus SoC pairs an **MN10300-family main/media core** with a **separate ARM subsystem** (plausibly Wi-Fi/networking/secondary SoC, consistent with `eep_net_*`). [C on TZ40 / S for the LF1]
4. **Net for the LF1:** the main image-processing firmware is **most likely MN10300-family** (MN103S lineage), with an **ARM subsystem** alongside. Neither is yet confirmed *on the LF1 binary itself* (its `program`/`armcode` equivalents are encrypted). **[H for LF1 — leading hypothesis, not proof]**

**Consequence:** the Phase-4 **MN10300/AM33 emulator remains the correct substrate** for the main core — it is *not* superseded by ARM. ARM tooling is additive, for the subsystem and for ARM reference firmware.

## Toolchain reality (measured, not assumed)
Measured in the container this session:

| Capability | Tool | MN10300/AM33 | ARM | Status |
| :-- | :-- | :-- | :-- | :-- |
| Disassembly (decompiler) | **Ghidra** (stock) | ✗ no module | ✓ | available (Java present) |
| Disassembly (lib) | **Capstone 5.0.7** | ✗ not in build | ✓ ARM/ARM64/MIPS/PPC/M68K | installed |
| Disassembly (binutils) | system `objdump` 2.42 | ✗ x86-only build | ✗ | present but x86 targets only |
| Disassembly (binutils) | **`mn10300-elf` objdump** | ✓ (needs build) | — | **gap-filler — must build** |
| Emulation | GNU gdb-sim (MN10300) | ✓ | — | rebuild via `env/build_emulator.sh` |
| Carving/triage | **binwalk**, `tools/ref_fw_analyze.py` | ✓ (format) | ✓ (format) | installed/written |

Key gap: **no stock tool disassembles MN10300**. The GNU toolchain is the only path (binutils `m10300-dis.c` / gdb-sim). This is why the project's GNU-sim investment matters and why Ghidra/REA do not replace it.

## Environment plan (`env/`)
Reproducible, project-local, no system-wide changes to the owner's machine:
- `env/setup_re_env.sh` — pins Capstone, numpy, pillow, binwalk in the container; documents the Ghidra-headless invocation for ARM blobs.
- `env/build_binutils_mn10300.sh` — builds `binutils --target=mn10300-elf` (objdump/ld) for MN10300 disassembly (planned next increment; mirrors the Phase-4 approach that already compiled the gdb-sim). Produces `objdump` capable of `-b binary -m mn10300`.
- Existing `env/build_emulator.sh` — MN10300/AM33 gdb-sim (unchanged).
- Ghidra: run **headless** against extracted ARM modules only; no GUI, no agent-config coupling.

## Guardrails preserved
Public/legitimate firmware only. No decryption of the LF1 implied by any of this. No device interaction. Original firmware byte-for-byte intact.

## Evidence corrections (owner, 2026-11-29)
1. **`armcode` ⇒ ARM subsystem [S], NOT proof of the full LF1 processor architecture.** The TZ40 `armcode` module is strong evidence an ARM subsystem exists in the 2013 generation; it does **not** independently establish the complete heterogeneous LF1 CPU topology (core count, which core runs the image pipeline, memory map). That remains [H] pending LF1-specific evidence.
2. **TZ6 resource formats are verified *reference* formats, not confirmed LF1 formats.** `osddata` UTF-16LE text and the `osdover` 0x12345678 bundle are confirmed for TZ6 (2009). Whether the LF1 uses the *same* layouts is [H] until shown on LF1 data.
3. **‘Plaintext in the decrypted TZ6 image’ ≠ ‘shipped in clear’.** The original distributed `TZ6__130.bin` is **whole-file stream-encrypted (MT19937) from 0x200 to EOF**; its resource partitions are readable **only because that cipher is broken**, i.e. plaintext *after decryption*. The 2013 TZ40/LF1 instead use **per-module encryption (flags 2=clear / 3=encrypted)**: `osdover`/`osddata` are flags=3 (**encrypted in the distributed file**), while some other modules (e.g. `storage`,`history`,`ninsho_fc1`,`avchd_info`) ship flags=2 (clear). So TZ6 exposes the resource *formats* via a broken cipher; it does **not** mean those resources were ever distributed unencrypted.
