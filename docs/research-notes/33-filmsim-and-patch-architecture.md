# 33 — Film-Simulation Reference Engine & Modular Patch Architecture

**Review 2026-11-30:** Current-host detail: six patch tests pass; film-sim tests fail to load because numpy is missing. Resource tests: seven pass and one optional reference-image skip. Four ROM BACKUP fixture-path errors occur. Prior passing counts and demonstrations remain historical; no current-host all-green claim.

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

**Phase 6A · 2026-11-29 · working, tested software**

Confidence: [C]=confirmed/working here · prototype = host-side, not yet LF1-native.

## A. Film-simulation reference engine (Goal 1) — `tools/filmsim/`
A deterministic, dependency-light (numpy) color pipeline that **defines the film-sim
math and config format**. It is the **ground-truth oracle** a future LF1-native
(in-camera) implementation must reproduce, and an authoring/preview tool — **not** a
substitute for native processing (the project goal remains in-camera execution).

- **Engine** (`engine.py`): ops `white_balance`, `exposure` (linear-light), `channel_mixer` (3×3, linear-light), `tone_curve` (luma or per-channel, monotone), `saturation`, `contrast`, `lut3d` (trilinear). sRGB EOTF applied around linear-light ops.
- **Config format**: JSON `{name, working_space, pipeline:[{op,...}]}` — portable, versionable, the same schema a native port and a patch would carry.
- **Validator** (`validate.py`): schema + semantic checks (monotone curve x, LUT length = size³·3, known ops).
- **Example sims**: `sims/classic_warm.json`, `sims/bw_red_filter.json`.
- **Tests**: `tests/test_filmsim.py` — **11 pass** (identity no-op, output bounds, WB gains, tone-curve monotonicity + rejection of non-monotone x, LUT identity, determinism, B&W neutrality, validator catches bad LUT length / unknown op).
- **Visual proof**: rendered `filmsim_input.png` → `filmsim_classic_warm.png` (warm, R>G>B) and `filmsim_bw_red_filter.png` (neutral gray) — see `extracted/`.

**Path to native [H]:** the engine’s ops map to operations the Venus pipeline already performs (WB, tone curve, color matrix, 3D LUT). A native port would translate a validated config into the camera’s in-pipeline tables; the reference engine renders the *expected* result to validate that port. The exact native table formats depend on decrypting `program` (gated).

## B. Modular firmware patch architecture (Goal: in-camera, safely) — `tools/fwpatch/`
A reversible, manifest-driven patcher for UPD **images**, **safe by design**.

- **Operations**: `byte_patch` (with `expect_hex` precondition), `module_replace` (size-checked), `u16_string_replace` (length-checked UTF-16LE). Manifest carries `base_sha256` precondition + `target_model/version`.
- **Integrity**: recomputes **content** integrity only — 2009 `MD5(plaintext[0x200:])`, 2013 per-clear-module `SHA-256` + container `CRC32`. 
- **Hard safety boundaries (enforced in code):**
  - Does **not** decrypt, does **not** re-encrypt, and **does not recompute or forge the 64-byte signature block @0x220**. Output is **`NOT_FLASHABLE`** (unsigned / clear) — for **emulator/analysis only**. No update-auth bypass, no flashing.
  - Refuses to write over its input; refuses the known LF1 original as a writable target.
  - Every patch is **reversible**: a reverse manifest restores the original byte-for-byte.
- **Tests**: `tests/test_fwpatch.py` — **6 pass** (expect-assert, round-trip exact, integrity recompute, u16 length guard, base-sha precondition, overwrite refusal).

### End-to-end demonstration on real firmware [C]
Applied `examples/tz6_ui_demo.json` (`MENU`→`MEN1`) to the **decrypted TZ6**:
- Integrity recomputed and consistent (MD5@0x40 matches).
- Structure intact (10 modules, generation detected).
- String changed in `osddata`; **round-trip via the reverse manifest restored the original byte-for-byte**.
- **Minimal diff: 17 bytes** (16 = MD5 field + 1 = the changed glyph byte).

This is a complete patch→integrity→validate→reverse loop — the UI-modification capability (Goal 3) demonstrated safely on the reference, with the exact same tooling ready for LF1 plaintext once/if available.

## C. Regression harness (Priority 7) — `tests/run_all.sh`
Runs every project test module. Current status: **test_resource_explorer 8 (1 skip), test_filmsim 11, test_fwpatch 6 — all OK** (plus pre-existing test_lf1 / test_rombackup).

## Integrity
All work on copies / reference images. The LF1 original is never a patch target (guarded) and was re-verified unchanged (`f0adea71…`). No decryption, no re-encryption, no signature forgery, no flashing.
