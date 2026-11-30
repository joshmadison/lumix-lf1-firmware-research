# env/ — reproducible MN10300/AM33-2 emulation development environment

**Review 2026-11-30:** Results below are historical container builds, not rerun on this Windows host. LF1 ISA remains hypothetical. Build scripts also include build_binutils_mn10300.sh (findings 31) and setup_re_env.sh (29). See the [research baseline](../docs/research-notes/00-CONSOLIDATED-BASELINE.md).

Builds a CPU-emulation environment for comparative research. **Isolated; installs no system packages; never touches the camera or the original firmware.**

## What it is
The flickering-star research harness (`tools/mn103_simulator`) wraps **GNU's AM33-2 CPU simulator** (from GNU **gdb 16.3**, target `mn10300-elf`). The LF1's main core is hypothesised to belong to the **MN10300/AM33** family, and the simulator’s applicability to the LF1 remains unverified.

For model-level USB metadata, see the [Windows enumeration workflow](USB_WORKFLOW.md).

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

## Historical build results
- `gm5-mn103-sim` harness builds (ELF, ~9 MB).
- `emulator_selftest.py` → `all_passed: true` (NOP PC-advance; `mov imm,d0` datapath; signed sign-extension).
- Public suite → **108 passed, 42 skipped** (private firmware/fixtures), **3 errors** (2 need `GM5__V11.bin`; 1 needs `clang`+ASan).

See `versions.lock.json` for exact pinned versions/hashes.

The build fetches upstream sources. Consult the license and notices at the pinned revisions before redistributing any build artifact. See the [version manifest](versions.lock.json).
