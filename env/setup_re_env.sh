#!/usr/bin/env bash
# setup_re_env.sh — Phase 6A reproducible RE environment (container-local).
# No system-wide changes to the owner's machine; no agent-config changes.
# Idempotent: safe to re-run.
set -euo pipefail

echo "[*] Python analysis libs (pinned)"
pip install --break-system-packages \
    capstone==5.0.7 \
    numpy \
    pillow >/dev/null
# binwalk is expected preinstalled; verify
command -v binwalk >/dev/null && echo "    binwalk: $(command -v binwalk)" || \
    echo "    binwalk: MISSING (install: pip install --break-system-packages binwalk)"

echo "[*] Disassembler coverage summary"
python3 - <<'PY'
import capstone
have = [a.replace('CS_ARCH_','') for a in dir(capstone) if a.startswith('CS_ARCH_') and a not in ('CS_ARCH_ALL','CS_ARCH_MAX')]
print("    Capstone archs:", ", ".join(sorted(have)))
print("    NOTE: MN10300/AM33 is NOT in Capstone, Ghidra(stock), IDA(stock) or Hopper.")
print("          MN10300 disassembly => build binutils --target=mn10300-elf (env/build_binutils_mn10300.sh).")
print("          ARM subsystem/reference => Capstone or Ghidra headless.")
PY

echo "[*] Ghidra headless (ARM blobs only) — invocation template"
cat <<'TXT'
    # Extract an ARM module to work/<name>.bin first, then:
    #   <ghidra>/support/analyzeHeadless work/ proj -import work/armcode.bin \
    #       -processor ARM:LE:32:v7 -scriptPath tools/ -postScript <script>.py
    # (Ghidra is used ONLY for ARM-family blobs; the MN10300 main core uses binutils/gdb-sim.)
TXT

echo "[*] Done. Project-local tools: tools/ref_fw_analyze.py (generation-aware UPD parser)."
