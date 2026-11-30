# 08 — Open Technical Questions

**Reviewed: 2026-11-30 (Phase 6A, increment 3).** Current project state: LF1 decryption is unresolved (FC-5.2 unmet). Cipher, key location, `param` semantics, LF1 ISA and signature enforcement remain unconfirmed. Failed candidates exclude only tested combinations; TZ40 cipher probes do not prove the LF1 cipher. TZ6 formats and patch demonstrations are reference results, not LF1-native capabilities. See [current baseline](00-CONSOLIDATED-BASELINE.md) and [index](INDEX.md). Historical proposals below are superseded wherever they conflict with that baseline; no camera action is authorized by this document.

Ordered roughly by how much they gate the project. Each notes what would answer it (all read-only / non-destructive unless stated).

## Cryptography & format
1. **Are type-3 regions encrypted, definitively?** STRONGLY SUPPORTED, not proven. → Answered only by producing plaintext (emulate the on-device decrypt in `boot`/`program`, or recover the key) and matching a region's plaintext SHA-256 to its stored `field[0:32]`.
2. **What cipher/key/mode does the LF1 use?** UNKNOWN. GM1 is AES-128-CBC *(EXTERNAL)*; the repo forbids assuming it for other models. → Static/emulated analysis of the decrypt routine; locate key material (it must exist on-device to self-decrypt).
3. **Is `field[32:48]` actually the CBC IV?** STRONGLY SUPPORTED. → Confirmed if decryption with it as IV yields valid plaintext.
4. **What exactly does the 0x200 64-byte block sign, and with which key/curve?** INFERRED ECDSA-P-256. → Identify the signed byte-range and public key (likely embedded in `boot`/`program`); test-verify the signature.
5. **Is any region compressed beneath the encryption?** UNKNOWN. → Inspect decrypted output for compression magic/structure.

## Device behaviour (requires the camera; start read-only)
6. **Does the LF1 updater actually verify the signature, and how does it react to a mismatch?** UNOBSERVED — this is the single biggest unknown for feasibility. → Read-only disassembly of the decrypted updater; do **not** test by flashing.
7. **Does an LF1 analog of the GM5 "persistent policy" (unsigned-install allowance) exist and is it reachable?** UNKNOWN. → Search decrypted updater for a policy/allowance flag; confirm only via analysis, not live flashing.
8. **Is there an LF1 service mode, and what is its command set?** Service modes and adjustment exports documented in 24; firmware/key read capability remains unknown. → Use only the reviewed LF1 checklist; no trial-and-error chords. Optional normal-mode USB capture characterizes identity.
9. **Is there any SD-autorun / co-resident code path?** UNKNOWN (repo lists this "under investigation" even for GM bodies). → Look for an autorun/boot hook in decrypted `boot`.

## Hardware
10. **Exact SoC ISA and runtime map?** IC6001 Venus and NAND IC6005 (not NOR) are documented; LF1 ISA/topology unconfirmed. → Board inspection / decrypted memory map / service-mode reads.
11. **Is there a hardware recovery path (bootROM, UART/JTAG) if an update half-applies?** UNKNOWN. → Service manual / board inspection. **Must be answered before any flashing is ever contemplated.**

## Content formats (only matter if decryption succeeds)
12. **Internal format of `osddata`/`osdover`/`packfile` (GUI assets) and where color/film-sim LUTs live (`program` vs `armcode`)?** UNKNOWN. → Analyse decrypted regions; this is where the four project goals would actually be implemented.

## Project-level
13. **Is a non-reflash (RAM-only, SD-loaded) path viable, avoiding the signature entirely?** Depends on 6–9. This is the most attractive outcome (preserves stock firmware, lowest risk) and should be the preferred target if any code-exec foothold is found.
14. **Decision gate:** if Q1–Q2 (decryption) cannot be solved, goals 1–3 (film sims, JPEG color, GUI) remain **blocked and undemonstrated**; reference tooling/research can continue. State this honestly when reached.
