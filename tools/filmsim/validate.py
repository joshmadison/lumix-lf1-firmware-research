#!/usr/bin/env python3
"""filmsim/validate.py — schema validation for film-sim configs (no external deps).
Usage: python3 -I validate.py sim.json"""
import sys, json

OP_SCHEMA = {
    "white_balance": {"gains": ("list3", True)},
    "exposure":      {"ev": ("number", True)},
    "channel_mixer": {"matrix": ("mat3", True)},
    "tone_curve":    {"channel": ("chan", False), "points": ("points", True)},
    "saturation":    {"factor": ("number", True)},
    "contrast":      {"factor": ("number", True), "pivot": ("unit", False)},
    "lut3d":         {"size": ("int", True), "data": ("list", True)},
}

def _num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)

def check(cfg):
    errs = []
    if not isinstance(cfg, dict):
        return ["config must be an object"]
    if "name" not in cfg:
        errs.append("missing 'name'")
    ws = cfg.get("working_space", "srgb")
    if ws not in ("srgb", "linear"):
        errs.append("working_space must be 'srgb' or 'linear'")
    pipe = cfg.get("pipeline")
    if not isinstance(pipe, list) or not pipe:
        errs.append("'pipeline' must be a non-empty list")
        return errs
    for i, step in enumerate(pipe):
        op = step.get("op")
        if op not in OP_SCHEMA:
            errs.append("step %d: unknown op %r" % (i, op)); continue
        for key, (kind, required) in OP_SCHEMA[op].items():
            if key not in step:
                if required: errs.append("step %d (%s): missing %r" % (i, op, key))
                continue
            v = step[key]
            ok = True
            if kind == "number": ok = _num(v)
            elif kind == "int": ok = isinstance(v, int) and not isinstance(v, bool)
            elif kind == "unit": ok = _num(v) and 0 <= v <= 1
            elif kind == "list": ok = isinstance(v, list) and len(v) > 0
            elif kind == "list3": ok = isinstance(v, list) and len(v) == 3 and all(_num(x) for x in v)
            elif kind == "mat3": ok = (isinstance(v, list) and len(v) == 3 and
                                       all(isinstance(r, list) and len(r) == 3 and all(_num(x) for x in r) for r in v))
            elif kind == "chan": ok = v in ("luma", "r", "g", "b")
            elif kind == "points":
                ok = isinstance(v, list) and len(v) >= 2 and all(
                    isinstance(p, list) and len(p) == 2 and all(_num(x) for x in p) for p in v)
                if ok:
                    xs = [p[0] for p in v]
                    if any(b <= a for a, b in zip(xs, xs[1:])):
                        ok = False; errs.append("step %d (tone_curve): points x not strictly increasing" % i)
            if not ok:
                errs.append("step %d (%s): bad %r=%r" % (i, op, key, v))
    if op == "lut3d":
        pass
    for i, step in enumerate(pipe):
        if step.get("op") == "lut3d":
            n = step.get("size"); data = step.get("data")
            if isinstance(n, int) and isinstance(data, list) and len(data) != n*n*n*3:
                errs.append("step %d (lut3d): data length %d != size^3*3 (%d)" % (i, len(data), n*n*n*3))
    return errs

def main():
    cfg = json.load(open(sys.argv[1]))
    errs = check(cfg)
    if errs:
        print("INVALID:"); [print("  -", e) for e in errs]; sys.exit(1)
    print("OK:", cfg.get("name"), "- %d steps" % len(cfg["pipeline"]))

if __name__ == "__main__":
    main()
