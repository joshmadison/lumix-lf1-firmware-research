# 33 — Film-Simulation Reference Engine & Modular Patch Architecture

Research status and confidence labels are summarized in the [evidence baseline](00-CONSOLIDATED-BASELINE.md).

**Phase 6A · 2026-11-29 · working, tested software**

Confidence: [C]=confirmed/working here · prototype = host-side, not yet LF1-native.

## A. Film-simulation reference engine (Goal 1) — `tools/filmsim/`
A deterministic NumPy pipeline for authoring and previewing candidate looks on a host computer.

- **Engine** (`engine.py`): ops `white_balance`, `exposure` (linear-light), `channel_mixer` (3×3, linear-light), `tone_curve` (luma or per-channel, monotone), `saturation`, `contrast`, `lut3d` (trilinear). sRGB EOTF applied around linear-light ops.
- **Config format**: JSON `{name, working_space, pipeline:[{op,...}]}`. The schema describes the host prototype.
- **Validator** (`validate.py`): schema + semantic checks (monotone curve x, LUT length = size³·3, known ops).
- **Example sims**: `sims/classic_warm.json`, `sims/bw_red_filter.json`.
- **Tests**: `tests/test_filmsim.py` — **11 pass** (identity no-op, output bounds, WB gains, tone-curve monotonicity + rejection of non-monotone x, LUT identity, determinism, B&W neutrality, validator catches bad LUT length / unknown op).
- **Host-side demonstration:** a color gradient was rendered with the warm preset (R>G>B) and a monochrome preset (neutral gray).

**Path to native [H]:** the engine can compare candidate renderings. LF1 pipeline stages, table formats and supported operations remain open.

## B. File patching on reference inputs — `tools/fwpatch/`
A manifest-driven patcher that writes separate analysis copies of supported UPD images.

- **Operations**: `byte_patch` (with `expect_hex` precondition), `module_replace` (size-checked), `u16_string_replace` (length-checked UTF-16LE). Manifest carries `base_sha256` precondition + `target_model/version`.
- **Integrity**: recomputes **content** integrity only — 2009 `MD5(plaintext[0x200:])`, 2013 per-clear-module `SHA-256` + container `CRC32`.
- **Hard safety boundaries (enforced in code):**
  - Does **not** decrypt, does **not** re-encrypt, and **does not recompute or forge the 64-byte signature block @0x220**. The tool prints **`NOT_FLASHABLE`**. The binary itself carries no such marker. The output image and reverse manifest may contain vendor bytes and should stay private. No update-auth bypass, no flashing.
  - Refuses to write over its input; refuses the known LF1 original as a writable target.
  - Every patch is **reversible**: a reverse manifest restores the original byte-for-byte.
- **Tests**: `tests/test_fwpatch.py` — **6 pass** (expect-assert, round-trip exact, integrity recompute, u16 length guard, base-sha precondition, overwrite refusal).

### End-to-end demonstration on real firmware [C]
Applied `examples/tz6_ui_demo.json` (`MENU`→`MEN1`) to the **decrypted TZ6**:
- Integrity recomputed and consistent (MD5@0x40 matches).
- Structure intact (10 modules, generation detected).
- String changed in `osddata`; **round-trip via the reverse manifest restored the original byte-for-byte**.
- **Minimal diff: 17 bytes** (16 = MD5 field + 1 = the changed glyph byte).

The experiment verifies an offline file-edit and reversal on TZ6. On-camera behavior and LF1 applicability remain untested.

## C. Regression harness (Priority 7) — `tests/run_all.sh`
The historical reference run reported eight resource-explorer checks (one skip), 11 film-simulation tests and six patch tests. See the [repository test command](../../README.md#run-the-tools-locally) for current discovery.

## Integrity
All work on copies / reference images. The LF1 original is never a patch target (guarded) and was re-verified unchanged (`f0adea71…`). No decryption, no re-encryption, no signature forgery, no flashing.
