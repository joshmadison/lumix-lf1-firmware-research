# Research notes

Curated notes from the reverse-engineering work, newest understanding first. Each note states its
evidence and a confidence label: **[C]** confirmed on the LF1 · **[S]** strongly supported ·
**[H]** hypothesis · **[EXT]** external / other-model claim.

> These are working research notes, not a finished manual. Where a note and the
> [consolidated baseline](research-notes/00-CONSOLIDATED-BASELINE.md) disagree, the baseline wins.

## Start here
- **[00 — Consolidated baseline](research-notes/00-CONSOLIDATED-BASELINE.md)** — one-page ground truth for anyone resuming the project.

## The firmware container & format
- [02 — Container structure](research-notes/02-container-structure.md) — the "UPD" format: header, module table, per-module digests.
- [04 — Authentication fields](research-notes/04-authentication-fields.md) — the per-module `param` field and the candidate signature block.

## Encryption & decryption
- [03 — Encryption analysis](research-notes/03-encryption-analysis.md) — entropy/statistics; why it's a CBC block cipher (AES-family), not ECB or a simple stream.
- [20 — Decryption investigation](research-notes/20-decryption-investigation.md) — the (unmet) success criterion, positive controls, and why the key isn't offline-recoverable.

## Architecture, reference models & toolchain
- [06 — Architecture comparison](research-notes/06-architecture-comparison.md) — LF1 vs. related Lumix generations.
- [29 — Advanced RE environment](research-notes/29-advanced-re-environment.md) — CPU determination (MN10300 main core + ARM subsystem) and tooling reality.
- [30 — Reference-firmware RE](research-notes/30-reference-firmware-re.md) — the decrypted TZ6 sibling as a window into locked resource formats.
- [31 — MN10300 toolchain & disassembly](research-notes/31-mn10300-toolchain-disassembly.md) — building `objdump` for MN10300 and reading real code.

## Resources & extension points
- [07 — Extension mechanisms](research-notes/07-extension-mechanisms.md) — where (if anywhere) custom behavior could attach.
- [14 — DYC0 analysis](research-notes/14-dyc0-analysis.md) — a resource region decoded (a grayscale bitmap, not the curves it was mistaken for).
- [32 — Resource explorer](research-notes/32-resource-explorer.md) — menu-text (UTF-16LE) and OSD graphics-directory formats.

## Hardware & service surface
- [24 — Service modes, diagnostics & ROM backup](research-notes/24-lf1-service-modes.md) — page-cited from the service manual; why no documented key-read path exists.

## Prototypes (decryption-independent)
- [33 — Film-sim engine & patch architecture](research-notes/33-filmsim-and-patch-architecture.md) — the color-math oracle and a reversible, non-flashable patch model.

## Feasibility & what's open
- [26 — Feasibility without decryption](research-notes/26-feasibility-without-decryption.md) — the honest three-way split: no documented native path vs. not-yet-demonstrated vs. impossible.
- [08 — Open questions](research-notes/08-open-questions.md) — what we still don't know.
