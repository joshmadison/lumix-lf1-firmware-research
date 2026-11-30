# env/ — reproducible MN10300/AM33-2 emulation development environment

**Review 2026-11-30:** Results below are historical container builds, not rerun on this Windows host. LF1 ISA remains hypothetical. Build scripts also include build_binutils_mn10300.sh (findings 31) and setup_re_env.sh (29). Current validation errors are in ../STATUS.md.

Builds and validates the CPU-emulation substrate the LF1 project depends on. **Isolated; installs no system packages; never touches the camera or the original firmware.**

## What it is
The flickering-star research harness (`tools/mn103_simulator`) wraps **GNU's AM33-2 CPU simulator** (from GNU **gdb 16.3**, target `mn10300-elf`). The LF1's main core is hypothesised to belong to the **MN10300/AM33** family, so this substrate is the vehicle for eventually tracing LF1 firmware — *once decrypted* (see `findings/18`).

## Requirements
- `git`, `gcc`, `make`, `bison`. (flex/texinfo NOT needed — the gdb tarball ships generated lexers; build uses `MAKEINFO=true`.)
- Network to `github.com` and `ftp.gnu.org`.
- ~2 GB disk for the build tree, ~5–12 min on 2 cores.

## Run
```sh
./build_emulator.sh /path/to/workdir
```
This clones the repo at the pinned commit, builds the sim + harness, applies the one documented portability fix, runs `emulator_selftest.py`, and reproduces the public test suite.

## The one host fix
`runner.c` calls `getline()` under `-std=c11`; on glibc that needs a feature-test macro. The script adds `-D_GNU_SOURCE` **as a compiler flag only** — the repo source is never modified. (The repo README anticipates a "GNU build portability fix".)

## Expected results
- `gm5-mn103-sim` harness builds (ELF, ~9 MB).
- `emulator_selftest.py` → `all_passed: true` (NOP PC-advance; `mov imm,d0` datapath; signed sign-extension).
- Public suite → **108 passed, 42 skipped** (private firmware/fixtures), **3 errors** (2 need `GM5__V11.bin`; 1 needs `clang`+ASan).

See `versions.lock.json` for exact pinned versions/hashes.
