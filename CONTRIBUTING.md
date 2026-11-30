# Contributing

Thanks for your interest! This repo is a **shared starting point** for understanding the Lumix LF1
firmware. Research notes, better tooling, documentation fixes, and new leads are all welcome.

## 🚨 The one hard rule: publication hygiene

**Never commit any of the following.** They are legally or privacy-sensitive, and PRs containing them
will be rejected:

- Firmware binaries — Panasonic's or any other manufacturer's (`*.bin`, update files).
- Decryption keys or any secret extracted from a device.
- Device-specific data: serial numbers, calibration / ROM-backup exports (`<Model>F.TXT`,
  `<Model>U.TXT`), raw USB captures, MAC addresses.
- Large third-party reference firmware or copied code from all-rights-reserved projects.

The [`.gitignore`](.gitignore) blocks the common cases, but **you are responsible** for checking your
diff. When in doubt, describe the data instead of committing it, or share only structural metadata
(offsets, sizes, entropy) that your code can regenerate from a local file.

## Scope

- ✅ Read-only analysis tools, format parsers, documentation, reproducible experiments.
- ✅ Honest findings with clear confidence labels (confirmed vs. hypothesis vs. external claim).
- ❌ No exploit development against live cameras, no signature-bypass, no "run this to flash" tooling.

## Running the tests

```bash
pip install -r requirements.txt
bash tests/run_all.sh
```

Tests use **synthetic fixtures** and do not require any real firmware. Some optional tests skip
themselves automatically when a (user-supplied, git-ignored) reference file is absent.

## Style

- Python: run tools with `python3 -I`; keep them dependency-light (standard library + `numpy`/`pillow`
  where needed). Prefer small, single-purpose, well-documented modules.
- Docs: Markdown, with a one-line summary up top. State evidence and its confidence; don't overclaim.
- Keep claims **honest**. "No documented path", "not demonstrated", and "impossible" are different
  statements — use the one the evidence supports.

## Good first issues

- Improve a tool's `--help` / docstrings, or add usage examples.
- Decode more of the `osdover` graphics format (bit depth / per-entry dimensions) from a decrypted
  reference image you own.
- Port a research note into a clearer explainer with a diagram.
- Add CI that runs `tests/run_all.sh`.
