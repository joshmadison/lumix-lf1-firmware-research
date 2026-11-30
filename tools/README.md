# Tools

Read-only analysis utilities and prototypes. The tools have no verified LF1 decoder or camera write function. Tests include published reference-model known-answer vectors. Run Python tools with `python3 -I` (isolated mode). They operate on firmware files
*you* supply; this repo ships none.

## Container & resources
| Tool | What it does |
| :-- | :-- |
| `lf1_container.py` | Parse & validate a Panasonic "UPD" firmware container (header, module table, digests). |
| `pana_resource_explorer.py` | Generation-aware explorer: `info`, `extract`, `strings`, `osdover`, `verify`. See `--help`. |
| `ref_fw_analyze.py` | Structural analyzer (entropy, module map) across firmware generations. |
| `dyc0_parse.py` | Decode the `DYC0` resource region (grayscale bitmap). |

```bash
python3 -I tools/pana_resource_explorer.py info     your_firmware.bin
python3 -I tools/pana_resource_explorer.py osdover  your_decrypted_reference.bin osdover
```

The container parser retains the legacy `iv_hex` and `encrypted/ciphertext` output labels for compatibility. They identify a parameter field and a protection heuristic. The LF1 cipher and parameter semantics remain unverified.

## Disassembly & emulation
| Tool | What it does |
| :-- | :-- |
| `mn10300_funcid.py` | Code/data segmentation + function-entry estimation from an `objdump` listing. |
| `emulator_selftest.py` | Sanity-checks the MN10300/AM33 emulation substrate. |

See [`../env/build_binutils_mn10300.sh`](../env/build_binutils_mn10300.sh) to build an MN10300 `objdump`.

## Offline crypto and format analysis
| Tool | What it does |
| :-- | :-- |
| `panasonic_aes.py` / `panasonic_aes_native.py` / `.c` | AES-variant implementation + validation against published KATs. |
| `lf1_decrypt_verify.py` | Harness that verifies a candidate plaintext against a module's stored SHA-256. |
| `lf1_crypto_probe.py` | Candidate and statistical probes with model-specific results. |
| `lf1_distribution_audit.py` | Audit module flags and compare stored bytes with directory digests. |
| `rombackup_analyze.py` | Analyze a ROM-BACKUP export **with pattern-based redaction**. Review output before sharing. |

## Prototypes (decryption-independent)
| Tool | What it does |
| :-- | :-- |
| [`filmsim/`](filmsim/) | Film-simulation **reference engine** (tone curves, 3D LUT, channel mixer, …) + schema validator + example sims. A host-side reference for evaluating candidate rendering behavior. |
| [`fwpatch/`](fwpatch/) | Modular, reversible firmware **patch architecture**. Recomputes content integrity only — **never** signs or re-encrypts. The tool prints `NOT_FLASHABLE` for analysis copies. The binary itself carries no such marker. Keep both modified images and reverse manifests private, since either can contain vendor bytes. |

```bash
# apply a reversible demo patch to a decrypted reference image you own
python3 -I tools/fwpatch/engine.py  in.bin  tools/fwpatch/examples/tz6_ui_demo.json  out.bin
```
