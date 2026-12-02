# Research notes

Curated notes from the reverse-engineering work, newest understanding first. Each note states its
evidence and a confidence label: **[C]** confirmed for the named camera or tool · **[S]** strongly supported ·
**[H]** hypothesis · **[EXT]** external / other-model claim.

> These are working research notes, not a finished manual. Where a note and the
> [consolidated baseline](research-notes/00-CONSOLIDATED-BASELINE.md) differ, use the dated interpretation in the baseline.

## Start here
- **[00 — Consolidated baseline](research-notes/00-CONSOLIDATED-BASELINE.md)** — summary of measured results, hypotheses and open questions.

- [34 — Firmware access and comparative evidence](research-notes/34-firmware-access-and-comparison.md) covers the LF1 revision comparison, corpus hashes, and scoped device observations.

## The firmware container & format
- [02 — Container structure](research-notes/02-container-structure.md) — the "UPD" format: header, module table, per-module digests.
- [04 — Authentication fields](research-notes/04-authentication-fields.md) — the per-module `param` field and the candidate signature block.

## Encryption & decryption
- [35 — `lumix-upd-toolkit` evaluation and LF1 applicability](research-notes/35-upd-mode2-toolkit-comparison.md) — reproduces the toolkit's UPD Mode 2 decode on a reference model and shows the LF1 is a newer generation it does not decode.
- [39 — External confirmation of encMode=3 and a ready decryptor](research-notes/39-encmode3-external-confirmation.md) — an independent toolkit reaches the same container classification, identifies the 0x220 signature as ECDSA P-256, and already decrypts this generation once the 16-byte device key is supplied.
- [03 — Encryption analysis](research-notes/03-encryption-analysis.md) — statistical evidence for protection and the limits of cipher identification.
- [20 — Decryption investigation](research-notes/20-decryption-investigation.md) — the unmet success criterion, positive controls, and bounded negative results.

## Architecture, reference models & toolchain
- [06 — Architecture comparison](research-notes/06-architecture-comparison.md) — LF1 vs. related Lumix generations.
- [29 — Advanced RE environment](research-notes/29-advanced-re-environment.md) — LF1 architecture hypotheses and reference tool support.
- [30 — Reference-firmware RE](research-notes/30-reference-firmware-re.md) — the decrypted TZ6 sibling as a window into locked resource formats.
- [31 — MN10300 toolchain & disassembly](research-notes/31-mn10300-toolchain-disassembly.md) — building `objdump` for MN10300 and reading real code.

## Resources & extension points
- [07 — Extension mechanisms](research-notes/07-extension-mechanisms.md) — where (if anywhere) custom behavior could attach.
- [14 — DYC0 analysis](research-notes/14-dyc0-analysis.md) — a resource region decoded (a grayscale bitmap, not the curves it was mistaken for).
- [32 — Resource explorer](research-notes/32-resource-explorer.md) — TZ6 menu text and graphics directories.

## Hardware & service surface
- [36 — A service-USB interface (PID 2370, class FF/A0/B0) is present on the LF1](research-notes/36-lf1-service-usb-interface.md) — `UP`+`LVF` puts the LF1 on a vendor/service USB interface matching the modern-body service interface; reproduced read-only observation, command protocol untested.
- [38 — GX8 service-USB key recovery (external) and the MN103 read-path implication](research-notes/38-gx8-service-reproduction.md) — an independent GX8 reproduction demonstrates the full RAM-read key-recovery path on the same `2370` interface and the same 5-round AES, and reports that the same `0x40000000` / opcode-`0x70` reads work on the tested MN103 GM1/GM5 bodies but freeze the ARM GX8/GX9 — suggesting, untested, a different read path for the MN103-family LF1.
- [24 — Service modes, diagnostics & ROM backup](research-notes/24-lf1-service-modes.md) — page-cited from the service manual; why no documented key-read path exists.

## Prototypes (decryption-independent)
- [33 — Film-sim engine & patch architecture](research-notes/33-filmsim-and-patch-architecture.md) — host-side rendering and a reversible reference file edit.

## Feasibility & what's open
- [37 — Strategy: a service-USB decrypted-RAM route for the LF1](research-notes/37-service-usb-ram-strategy.md) — what transfers from the modern-body RAM-read work, what is LF1-unknown, and a safe, donor-body-gated plan.
- [26 — Feasibility without decryption](research-notes/26-feasibility-without-decryption.md) — documented controls and unresolved implementation paths.
- [08 — Open questions](research-notes/08-open-questions.md) — open technical questions.

[Research figures](figures.md) include a measured module map, entropy values and the LF1 revision comparison.
