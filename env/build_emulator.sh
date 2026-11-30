#!/usr/bin/env bash
# build_emulator.sh — reproducibly build + validate the MN10300/AM33-2 emulation
# substrate used for LF1 firmware research. Isolated; installs NO system packages.
# Requires: git, gcc, make, bison (flex/texinfo NOT required — gdb-16.3 ships generated files).
# Network: needs github.com + ftp.gnu.org. Run from an empty working dir.
set -euo pipefail
WORK="${1:-$PWD/emu-build}"; REPO_COMMIT="645156c1f31f6c17fb6cf54653f9c95a77eae7cd"
mkdir -p "$WORK"; cd "$WORK"
if [ ! -d lumix-firmware-research ]; then
  git clone https://github.com/flickering-star/lumix-firmware-research
fi
cd lumix-firmware-research && git checkout -q "$REPO_COMMIT" || true
# 1) Build pinned GNU AM33-2 sim + harness (downloads gdb-16.3, sha256-pinned).
#    NOTE: on glibc the final harness link needs _GNU_SOURCE (getline under -std=c11).
python3 tools/mn103_simulator/build.py --work work/toolchain --jobs "$(nproc)" --cc gcc || true
B=work/toolchain/gdb-mn10300-build
if [ ! -x "$B/gm5-mn103-sim" ]; then
  echo "[build] completing harness link with -D_GNU_SOURCE portability fix"
  A="$PWD/tools/mn103_simulator"
  (cd "$B" && gcc -std=c11 -D_GNU_SOURCE -Wall -Wextra -Werror -DPACKAGE='"gm5-emulator"' -DPACKAGE_VERSION='"0.1"' \
     -I ./bfd -I ../gdb-16.3/include "$A/runner.c" \
     gm5-engine.o gm5-hooks.o gm5-devices.o gm5-nor-model.o gm5-control-model.o \
     sim/mn10300/libsim.a opcodes/.libs/libopcodes.a bfd/.libs/libbfd.a \
     gnulib/import/libgnu.a libiberty/libiberty.a -lz -lm -o gm5-mn103-sim)
fi
echo "[build] harness: $B/gm5-mn103-sim"
# 2) Validate substrate (no firmware needed).
python3 tools/emulator_selftest.py "$B/gm5-mn103-sim" --json "$WORK/selftest_result.json" 2>/dev/null \
  || python3 "$(dirname "$0")/../tools/emulator_selftest.py" "$B/gm5-mn103-sim" --json "$WORK/selftest_result.json"
# 3) Reproduce the public test suite (108 pass / 42 skip / 3 err expected).
PYTHONPATH="$PWD" python3 -m unittest discover -s tests -p 'test_*.py' || true
echo "[done] see $WORK/selftest_result.json"
