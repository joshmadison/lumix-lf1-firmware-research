#!/usr/bin/env python3
"""
mn10300_funcid.py — code/data segmentation + function identification for
MN10300/AM33 firmware, from an objdump linear disassembly.

Approach (honest, evidence-based):
  1. Parse `mn10300-elf-objdump -D -b binary -m mn10300` output.
  2. Classify each decoded instruction as VALID or INVALID (unknown/udf*).
  3. Slide a window over the stream; mark CODE where valid-ratio >= threshold,
     DATA otherwise. Merge adjacent runs; drop tiny code islands.
  4. Within CODE regions only, count function entries via epilogue-follows
     (instruction after a ret/rets/retf/rti starts a new function) and via
     prologue patterns (movm saving registers / `add -imm,sp`).

Linear sweep can misalign inside data; counts are reported as ESTIMATES with the
valid-ratio so the confidence is explicit. Not a substitute for a recursive-
descent CFG, which needs a known entry point (future work once load/entry fixed).

Usage: python3 -I mn10300_funcid.py program.asm [--json out.json]
"""
import sys, re, json

LINE = re.compile(r'^\s+([0-9a-f]+):\t((?:[0-9a-f]{2} )+)\s*\t?\s*([a-z][a-z0-9_.]*)?')
INVALID = re.compile(r'^(unknown|udf)')
RET = {"ret", "rets", "retf", "rti"}
PROLOGUE = {"movm"}  # register-save; add -imm,sp handled separately

def parse(path):
    insns = []  # (addr, nbytes, mnem, raw)
    for ln in open(path, errors='replace'):
        m = LINE.match(ln)
        if not m:
            continue
        addr = int(m.group(1), 16)
        nby = len(m.group(2).split())
        mn = m.group(3) or "unknown"
        insns.append((addr, nby, mn, ln.rstrip()))
    return insns

def segment(insns, win=64, thresh=0.75, min_code=32):
    # validity per instruction
    valid = [0 if (mn == "unknown" or INVALID.match(mn)) else 1 for _, _, mn, _ in insns]
    n = len(valid)
    code_flag = [False]*n
    # sliding validity ratio
    acc = sum(valid[:win])
    for i in range(n):
        lo, hi = i, min(i+win, n)
        r = sum(valid[lo:hi]) / max(1, hi-lo)
        code_flag[i] = r >= thresh
    # merge into runs
    runs = []
    i = 0
    while i < n:
        j = i
        while j < n and code_flag[j] == code_flag[i]:
            j += 1
        runs.append([code_flag[i], i, j])  # is_code, start_idx, end_idx
        i = j
    # drop tiny code islands -> data
    for r in runs:
        if r[0] and (r[2]-r[1]) < min_code:
            r[0] = False
    return runs, valid

def analyze(insns, runs):
    code_idx = set()
    code_bytes = 0
    for is_code, a, b in runs:
        if is_code:
            for k in range(a, b):
                code_idx.add(k)
                code_bytes += insns[k][1]
    # function entries: instruction after a ret-family within code
    entries_epi = 0
    prologues = 0
    for k in range(len(insns)):
        if k not in code_idx:
            continue
        mn = insns[k][2]
        if mn in RET and (k+1) in code_idx:
            entries_epi += 1
        if mn in PROLOGUE:
            prologues += 1
        if mn == "add":
            # `add -N,sp` prologue (stack frame alloc)
            if re.search(r'add\s+-?0x[0-9a-f]+,sp|add\s+-\d+,sp', insns[k][3]):
                prologues += 1
    return {
        "insns_total": len(insns),
        "code_insns": len(code_idx),
        "code_bytes": code_bytes,
        "code_pct": round(len(code_idx)/max(1, len(insns))*100, 1),
        "func_entries_by_epilogue": entries_epi,
        "prologue_markers": prologues,
    }

def main():
    path = sys.argv[1]
    insns = parse(path)
    runs, valid = segment(insns)
    stats = analyze(insns, runs)
    # largest code regions (by instruction span) with addresses
    code_runs = sorted([r for r in runs if r[0]], key=lambda r: r[2]-r[1], reverse=True)[:12]
    regions = [{"start_addr": "%#x" % insns[a][0],
                "end_addr": "%#x" % insns[b-1][0],
                "insns": b-a} for _, a, b in code_runs]
    stats["largest_code_regions"] = regions
    print("MN10300 function-ID summary for", path)
    for k, v in stats.items():
        if k != "largest_code_regions":
            print("  %-26s %s" % (k, v))
    print("  largest code regions (addr span / #insns):")
    for r in regions[:8]:
        print("    %s .. %s  (%d insns)" % (r["start_addr"], r["end_addr"], r["insns"]))
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json")+1]
        json.dump(stats, open(out, "w"), indent=2)
        print("wrote", out)

if __name__ == "__main__":
    main()
