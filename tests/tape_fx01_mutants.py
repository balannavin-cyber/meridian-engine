#!/usr/bin/env python3
"""FX-01 mutant harness (fix lane, order-flow review of 28 Dec 2026, change 3). Same shape as
tests/tape_t0_2_mutants.py: copy the tree, apply ONE exact-string patch on the LF bytes (it must match exactly once --
"MUTANT NOT APPLIED" is a FAIL, never a skip), run tests/test_tape_fx01_calendar_gate.py against the copy (--root) and
require FAIL **and** every named cell printed red ("XX <cell> "): a mutant that turns the suite red through some other
cell is MISSED. The control (the unpatched copy) must PASS, every repeat.

  python3 tests/tape_fx01_mutants.py [--repeat N] [--only NAME]

Last line: "TAPE FX-01 MUTANTS PASS (5/5 caught xN, 1/1 controls xN)" or FAIL. Exit 0 / 1.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPY = ["merdian_compute", "services", "trading_calendar.py", "trading_calendar.json", "tests/test_tape_t0.py",
        "tests/tape_t1a", "tests/test_tape_fx01_calendar_gate.py"]
R = "services/tape_runner/recorder.py"
GATE = '            if verdict == "CLOSED":\n                return self._calendar_closed(now)\n'
# (name, file, old, new, [cells that must print XX])
M = [
    ("FAIL-CLOSED", R, GATE, GATE.replace('if verdict == "CLOSED":', 'if verdict in ("CLOSED", "ERROR"):'), ["C5"]),
    ("NO-SPECIAL", R, '    if win.get("special"):\n        return "OPEN", "special"\n',
     '    if False:\n        return "OPEN", "special"\n', ["C4", "C9"]),
    ("WEEKEND-AS-HOLIDAY", R, '            return "CLOSED", "weekend"\n', '            return "CLOSED", "holiday: unnamed"\n',
     ["C10"]),
    ("HB-NO-CAL", R, '            "calendar": dict(self.calendar),', '            "calendar": {},', ["C10", "C11"]),
    ("GATE-IGNORED", R, GATE, GATE.replace('if verdict == "CLOSED":', "if False:"), ["C1", "C2", "C8", "C10"]),
]


def make_copy():
    d = tempfile.mkdtemp(prefix="tape_fx01_mut_")
    for rel in COPY:
        src, dst = os.path.join(REPO, rel), os.path.join(d, rel)
        if os.path.isdir(src):
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            os.makedirs(os.path.dirname(dst) or d, exist_ok=True)
            shutil.copy2(src, dst)
    return d


def run_suite(root):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, os.path.join(root, "tests", "test_tape_fx01_calendar_gate.py"), "--root", root],
                       capture_output=True, text=True, env=env, timeout=900)
    return p.returncode, (p.stdout.strip().splitlines() or [""])


def red(lines, cell):
    return any(x.startswith("XX %s " % cell) for x in lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    muts = [m for m in M if a.only in (None, m[0])]
    caught_all = 0
    for name, rel, old, new, cells in muts:
        caught, why = 0, ""
        for _ in range(a.repeat):
            d = make_copy()
            try:
                path = os.path.join(d, rel)
                raw = open(path, "rb").read()
                text = raw.decode("utf-8")
                n = text.count(old)          # anchors are LF; a CRLF checkout matches 0 times and is reported
                if n != 1:
                    why = "MUTANT NOT APPLIED (%d matches in %s)" % (n, rel)
                    break
                open(path, "wb").write(text.replace(old, new).encode("utf-8"))
                rc, lines = run_suite(d)
                miss = [c for c in cells if not red(lines, c)]
                if rc == 1 and "FAIL" in lines[-1] and not miss:
                    caught += 1
                else:
                    why = "rc=%s last=%r cells not red: %s" % (rc, lines[-1][:80], miss)
            finally:
                shutil.rmtree(d, ignore_errors=True)
        row = caught == a.repeat
        caught_all += row
        print("%s %s cells=%s %d/%d%s" % ("CAUGHT" if row else "MISSED", name, cells, caught, a.repeat,
                                         "" if row else " -- " + why))
    ctl = 0
    for _ in range(a.repeat):
        d = make_copy()
        try:
            rc, lines = run_suite(d)
            ctl += rc == 0 and "PASS" in lines[-1]
        finally:
            shutil.rmtree(d, ignore_errors=True)
    ctl_ok = ctl == a.repeat
    print("%s control %d/%d" % ("PASS" if ctl_ok else "FAIL", ctl, a.repeat))
    ok = caught_all == len(muts) and ctl_ok
    print("TAPE FX-01 MUTANTS %s (%d/%d caught x%d, %d/1 controls x%d)"
          % ("PASS" if ok else "FAIL", caught_all, len(muts), a.repeat, int(ctl_ok), a.repeat))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
