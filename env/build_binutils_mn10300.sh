#!/usr/bin/env bash
# build_binutils_mn10300.sh — reproducible MN10300/AM33 disassembler (objdump).
# Verified working 2026-11-29 in the project Linux container (binutils 2.42).
# Produces: mn10300-elf-objdump (also nm/readelf/ar) supporting mn10300 am33 am33-2.
#
# Why: no stock decompiler (Ghidra/IDA/Hopper/Capstone) has an MN10300 module;
# the GNU toolchain is the only disassembly path for the Venus/MN103S main core.
set -euo pipefail

VER="${1:-2.42}"
PREFIX="${PREFIX:-$PWD/mn10300-tools}"
WORK="${WORK:-$PWD/build_mn10300}"
JOBS="$(nproc)"

mkdir -p "$WORK"; cd "$WORK"
if [ ! -f "binutils-$VER.tar.xz" ]; then
    curl -fsSL -o "binutils-$VER.tar.xz" \
        "https://ftp.gnu.org/gnu/binutils/binutils-$VER.tar.xz"
fi
[ -d "binutils-$VER" ] || tar xf "binutils-$VER.tar.xz"

mkdir -p build && cd build
../"binutils-$VER"/configure \
    --target=mn10300-elf \
    --disable-gdb --disable-sim --disable-nls --disable-werror \
    --prefix="$PREFIX"

# MAKEINFO=true stubs the texinfo doc step (makeinfo not required for binaries).
make -j"$JOBS" MAKEINFO=true all-libiberty all-bfd all-opcodes
make -j"$JOBS" MAKEINFO=true all-binutils

mkdir -p "$PREFIX/bin"
cp binutils/objdump "$PREFIX/bin/mn10300-elf-objdump"
cp binutils/readelf "$PREFIX/bin/mn10300-elf-readelf" 2>/dev/null || true
cp binutils/nm-new  "$PREFIX/bin/mn10300-elf-nm"       2>/dev/null || true

echo "[ok] $("$PREFIX/bin/mn10300-elf-objdump" --version | head -1)"
"$PREFIX/bin/mn10300-elf-objdump" --help 2>/dev/null | sed -n '/supported architectures/p'
echo "[use] mn10300-elf-objdump -D -b binary -m mn10300 --adjust-vma=<load> module.bin"
