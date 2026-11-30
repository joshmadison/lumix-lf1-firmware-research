# 31 — MN10300 Disassembly Toolchain & Reference-Firmware Disassembly

**Current correction 2026-11-30:** Community Ghidra MN10300/AM33 support exists; blanket claims that GNU is the only possible analysis path are superseded. Project-local Ghidra/Java/module artifacts have now been acquired for validation. LF1 ISA and plaintext are not established. See findings34-35 and the forthcoming native-tool validation record.

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

**Phase 6A · 2026-11-29 · working software**

Confidence: [C]=confirmed here · [S]=strongly supported · [H]=hypothesis.

## 1. Reproducible MN10300 toolchain [C]
Built **binutils 2.42 with `--target=mn10300-elf`** in the project container:
`mn10300-elf-objdump` reports `supported architectures: mn10300 am33 am33-2`, BFD target `elf32-mn10300`. Build is scripted and reproducible: **`env/build_binutils_mn10300.sh`** (fetches GNU source, configures, builds with docs stubbed, installs objdump/nm/readelf). This fills the gap identified in findings/28–29: no stock decompiler covers MN10300; the GNU toolchain is the only path.

Self-test: four `0xCB` bytes → `nop nop nop nop` (correct).

## 2. Reference disassembly — TZ6 `boot` (MN103S bootloader) [C]
Disassembling the decrypted TZ6 `boot` partition as raw `mn10300` yields coherent bootloader code:
- Stack setup: `mov …,a0` → `mov a0,sp`.
- A run of MMIO register writes (`movhu d0,(0x9c01501c)`, `(0x9c00c062)`, …) into the **`0x9c00_xxxx` on-chip peripheral space** of the MN103 — i.e. clock/pin/controller initialisation.

This is the first **confirmed MN10300 instruction-level read** of real Panasonic camera firmware in this project, and independently corroborates the MN103S identification (findings/29–30).

## 3. Function identification — TZ6 `program` partition [S, estimates]
Tool: **`tools/mn10300_funcid.py`** (code/data segmentation by windowed decode-validity, then prologue/epilogue counting). Dataset: `findings/data/tz6_program_funcid.json`.

Results on `program` (4.5 MiB, disassembled at VMA 0x10000):
- **Decode validity 90.8%** of instructions valid MN10300 → the partition is overwhelmingly code (as expected for the µITRON firmware body).
- Largest contiguous code region **0x297384 – 0x41084e** (~1.51 M instructions) = the main firmware body.
- **~12,740** function entries by epilogue-follows heuristic; **2,666** explicit prologue markers (`movm`/`add -imm,sp`).

**Caveats (honest):** these are linear-sweep ESTIMATES. Linear disassembly misaligns inside embedded data, inflating `ret`-follow counts; the prologue count is a firmer lower bound on real functions. A recursive-descent CFG (precise function boundaries) needs a fixed entry point and load map — future work once the program's true runtime base/entry is pinned (the boot code's copy/relocation sequence is the lead).

## 4. Relevance to the LF1 [H]
TZ6 is the decrypted **reference**. The LF1's own `program`/`boot` are encrypted, so this disassembly characterises the *family's* conventions (MN103S init style, µITRON, peripheral map at `0x9c00_xxxx`), not yet the LF1 binary itself. When/if LF1 regions are decrypted, the same toolchain + `funcid` apply directly.

## Integrity
Read-only. No LF1 decryption. Original firmware `f0adea71…` unchanged this session.


### Windows Ghidra smoke test, 2026-11-30

Ghidra 12.1.4 with the project-local JDK 21 and MN10300 extension imported a
synthetic four-byte raw binary as `mn10300:LE:32:am33:default` and exited 0.
Analysis was disabled. This validates registration and import only.
The standard batch launcher could not create its AppData settings directory.
Direct Java startup with the Ghidra class loader and project-local application
settings/cache/temp paths worked. Ghidra also rejected the braces in the
sandbox TEMP project path, so the disposable project used a workspace path.
