#!/usr/bin/env python3
"""emulator_selftest.py — validate the MN10300/AM33-2 execution substrate WITHOUT firmware.

Drives the flickering-star harness (gm5-mn103-sim) with tiny, self-authored MN10300
programs and asserts correct fetch/execute/PC-advance and datapath (signed sign-extension).
Instruction encodings are taken from the GNU opcode table (opcodes/m10300-opc.c):
  NOP            = 0xCB            (FMT_S0, 1 byte)
  MOV simm8,d0   = 0x80 ib        (FMT_S1, 2 bytes; immediate sign-extended)
READ-ONLY w.r.t. any firmware. Exit 0 = all checks pass.
"""
import json, subprocess, sys, tempfile, os, argparse

def run(binary, lines):
    with tempfile.TemporaryDirectory() as d:
        proto=os.path.join(d,'s.protocol')
        open(proto,'w').write("\n".join(lines)+"\n")
        out=subprocess.run([binary, proto], capture_output=True, text=True, timeout=60)
        last=[l for l in out.stdout.splitlines() if l.strip().startswith('{')]
        if not last: raise SystemExit(f"no result json; stderr={out.stderr[:200]}")
        return json.loads(last[-1])

def check(binary):
    results={}
    # 1) six NOPs: PC 0x1000 -> 0x1006, steps 6
    r=run(binary,["MAP 0x1000 0x1000","BYTES 0x1000 cbcbcbcbcbcb","REG 9 0x1000","BUDGET 6","MODE step","RUN"])
    assert r["steps"]==6, r; assert int(r["pc"],16)==0x1006, r
    results["nop6"]={"steps":r["steps"],"final_pc":r["pc"],"stop":r["stop"]}
    # 2) mov 0x2a,d0 -> d0==0x2a
    r=run(binary,["MAP 0x1000 0x1000","BYTES 0x1000 802acb","REG 9 0x1000","BUDGET 1","MODE step","RUN"])
    d0=int(r["registers"][0],16); assert d0==0x2a, r
    results["mov_pos"]={"d0":hex(d0)}
    # 3) mov 0x8a,d0 -> sign-extended 0xffffff8a
    r=run(binary,["MAP 0x1000 0x1000","BYTES 0x1000 808acb","REG 9 0x1000","BUDGET 1","MODE step","RUN"])
    d0=int(r["registers"][0],16); assert d0==0xffffff8a, r
    results["mov_signext"]={"d0":hex(d0)}
    return results

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("binary"); ap.add_argument("--json")
    a=ap.parse_args()
    res=check(a.binary)
    out={"substrate":"GNU AM33-2 / MN10300 sim + flickering-star harness","checks":res,"all_passed":True}
    print(json.dumps(out,indent=2))
    if a.json: open(a.json,"w").write(json.dumps(out,indent=2))
