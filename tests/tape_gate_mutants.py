#!/usr/bin/env python3
"""Daily-report gate mutant harness (operator ruling (c), 2026-12-10). For every cell of the gate guard in
tests/test_tape_gate.py there is a mutant of services/tape_runner/gate.py that must turn THAT cell red: one exact-string
patch on a temp copy (must match exactly once, else "MUTANT NOT APPLIED" = FAIL), the guard must FAIL and every named
cell must print "[XX] <cell id>". The control (unpatched copy) must PASS.

  python3 tests/tape_gate_mutants.py [--repeat N] [--only NAME]

Local, inside Mon-Fri 08:30-16:00 IST: set TAPE_RULE23_OVERRIDE_R1=1 on the command line (operator ruling R-1).
Last line: "TAPE GATE MUTANTS PASS (N/N caught xR, C/C controls)" or FAIL.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPY = ["services", "tests/test_tape_gate.py"]
G = "services/tape_runner/gate.py"
# (name, file, old, new, [cell ids that must print [XX]])
M = [
    ("GM1-NEED-FLOOR", G, "return (MIN_PCT * minutes_expected + 100 - 1) // 100",
     "return (MIN_PCT * minutes_expected) // 100", ["C1 ", "C2a ", "C2c "]),
    ("GM2-NEED-PLUS-ONE", G, "return (MIN_PCT * minutes_expected + 100 - 1) // 100",
     "return (MIN_PCT * minutes_expected + 100 - 1) // 100 + 1", ["C2b ", "C2d "]),
    ("GM3-GAP-BY-END", G, 'if _clock(g["from"]) < STRICT_UNTIL + ":00":', 'if _clock(g["to"]) < STRICT_UNTIL + ":00":',
     ["C3 "]),
    ("GM4-WARN-FAIL-SWAPPED", G, "                strict.append(g)\n            else:\n                warn.append(g)\n",
     "                warn.append(g)\n            else:\n                strict.append(g)\n", ["C6 "]),
    ("GM5-BOUNDARY-INCLUSIVE", G, 'if _clock(g["from"]) < STRICT_UNTIL + ":00":',
     'if _clock(g["from"]) <= STRICT_UNTIL + ":00":', ["C4 "]),
    ("GM6-GAP-THRESHOLD-DOUBLED", G, 'if g["seconds"] <= GAP_S:', 'if g["seconds"] <= 2 * GAP_S:', ["C5 "]),
    ("GM7-TRAILING-GAP-IGNORED", G, 'if g["seconds"] <= GAP_S:', 'if g["seconds"] <= GAP_S or g.get("open_at_end"):',
     ["C7 "]),
    ("GM8-PASS-EXIT-NONZERO", G, 'EXIT = {"PASS": 0,', 'EXIT = {"PASS": 10,', ["C8 "]),
    ("GM9-FAIL-NOT-DOMINANT", G, 'RANK = {"PASS": 0, "WARN": 1, "FAIL": 2}', 'RANK = {"PASS": 0, "WARN": 2, "FAIL": 1}',
     ["C9 "]),
    ("GM10-MISSING-FIELD-PASSES", G,
     '            lines.append("GATE FAIL sym=%s missing=%s" % (sym, ",".join(miss + (["gap.from/to/seconds"] if bad else []))))\n'
     '            per[sym] = "FAIL"\n            worst = _worse(worst, "FAIL")\n',
     '            lines.append("GATE FAIL sym=%s missing=%s" % (sym, ",".join(miss + (["gap.from/to/seconds"] if bad else []))))\n'
     '            per[sym] = "FAIL"\n', ["C10 "]),
    ("GM11-NOT-A-REPORT-PASSES", G, 'return {"verdict": "FAIL", "lines": lines, "symbols": per}',
     'return {"verdict": "PASS", "lines": lines, "symbols": per}', ["C11 "]),
    ("GM12-NEED-FIXED-390", G, "n = need(me)", "n = need(390)", ["C12 "]),
    ("GM13-RESTARTS-ZERO", G, "r_txt = str(len(restarts)) if", 'r_txt = "0" if', ["C13 "]),
    ("GM14-STRICT-UNTIL-1545", G, 'STRICT_UNTIL = "15:30"', 'STRICT_UNTIL = "15:45"', ["C14 "]),
    ("GM15-MINUTES-TYPE-UNCHECKED", G, "        if badn:\n", "        if False:\n", ["C15 "]),
]


def make_copy():
    d = tempfile.mkdtemp(prefix="tape_mutgate_")
    for rel in COPY:
        src, dst = os.path.join(REPO, rel), os.path.join(d, rel)
        if os.path.isdir(src):
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    return d


def run_guard(root):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, os.path.join(root, "tests", "test_tape_gate.py"), "--root", root, "--only", "gate"],
                       capture_output=True, text=True, env=env, timeout=600)
    return p.returncode, p.stdout.strip().splitlines() or [""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    muts = [m for m in M if a.only in (None, m[0])]
    ok_all, caught_n = True, 0
    for name, rel, old, new, cells in muts:
        caught, why = 0, ""
        for _ in range(a.repeat):
            d = make_copy()
            try:
                path = os.path.join(d, rel)
                text = open(path, encoding="utf-8").read()
                n = text.count(old)
                if n != 1:
                    why = "MUTANT NOT APPLIED (%d matches in %s)" % (n, rel)
                    print("%s %s" % (why, name))
                    break
                open(path, "w", encoding="utf-8", newline="").write(text.replace(old, new))
                rc, lines = run_guard(d)
                miss = [c for c in cells if not any(x.lstrip().startswith("[XX] " + c) for x in lines)]
                if rc != 0 and "FAIL" in lines[-1] and not miss:
                    caught += 1
                else:
                    why = "rc=%s last=%r cells not red: %s" % (rc, lines[-1][:80], miss)
            finally:
                shutil.rmtree(d, ignore_errors=True)
        row = caught == a.repeat
        caught_n += row
        ok_all &= row
        print("%s %s cells=%s %d/%d%s" % ("CAUGHT" if row else "MISSED", name, [c.strip() for c in cells], caught, a.repeat,
                                         "" if row else " -- " + why))
    good = True
    for _ in range(a.repeat):
        d = make_copy()
        try:
            rc, lines = run_guard(d)
            good &= rc == 0 and "PASS" in lines[-1]
        finally:
            shutil.rmtree(d, ignore_errors=True)
    ok_all &= good
    print("%s control guard=gate" % ("PASS" if good else "FAIL"))
    print("TAPE GATE MUTANTS %s (%d/%d caught x%d, %d/1 controls)" % ("PASS" if ok_all else "FAIL", caught_n, len(muts),
                                                                      a.repeat, int(good)))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
