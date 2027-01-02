#!/usr/bin/env python3
"""Tape daily-report gate guard (docs/tape/T0_2_recorder_1545_plan.md; operator ruling (c), 2026-12-10).

services/tape_runner/gate.py reads one daily_report.json and decides, per symbol:
  minutes  need = ceil(99 * minutes_expected / 100) in integers; minutes_live < need           -> FAIL
  gaps     a gap > 60 s whose START is before 15:30 (strict: it may end after 15:30)           -> FAIL
           a gap > 60 s whose start is at or after 15:30 (trailing gap to the symbol end too)  -> WARN
  a field the gate needs is missing                                                            -> FAIL (never PASS)
CLI: python -m services.tape_runner.gate <daily_report.json>; exit 0 PASS, 10 WARN, 1 FAIL.

  python3 tests/test_tape_gate.py [--root DIR] [--only GUARD]

Every expected value below is computed here from the ruling (the belief), never read from the code under test.
Rule 23: same refusal as tests/test_tape_t0_2.py (Mon-Fri 08:30-16:00 IST unless TAPE_RULE23_OVERRIDE_R1=1, Local only).
Last line: "TAPE GATE PASS (G/G guards)" or "TAPE GATE FAIL ...". Exit 0 / 1.
"""
import argparse
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from datetime import datetime, timedelta, timezone

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap.add_argument("--only", default=None)
ARGS = ap.parse_args()
ROOT = os.path.abspath(ARGS.root)
sys.path.insert(0, ROOT)
IST = timezone(timedelta(hours=5, minutes=30))
TMP = []


def rule23():
    try:
        import resource
        if resource.getrlimit(resource.RLIMIT_AS)[0] == resource.RLIM_INFINITY:
            print("REFUSED: rule 23 - run under ( ulimit -v 2000000; ... )")
            return 2
    except ImportError:
        pass
    now = datetime.now(IST)
    if now.weekday() < 5 and 830 <= now.hour * 100 + now.minute < 1600:
        if os.environ.get("TAPE_RULE23_OVERRIDE_R1") == "1":
            print("RULE23 WINDOW LIFTED by operator ruling R-1 (2026-11-03): Local machine, not the retail box")
            return 0
        print("REFUSED: rule 23 - fixture tests blocked 08:30-16:00 IST on weekdays (Local: set TAPE_RULE23_OVERRIDE_R1=1 under ruling R-1)")
        return 2
    return 0


if rule23():
    sys.exit(2)

DAY = "2026-12-10"


def ceil99(m):
    """The ruled need, computed independently of gate.py: the smallest integer k with 100 * k >= 99 * m."""
    k = 0
    while 100 * k < 99 * m:
        k += 1
    return k


# Fixture shapes are those of the real daily reports (operator, from 26 Nov, 2 Dec, 3 Dec, 9 Dec): `restarts` is a
# top-level list whose entries carry process_start_ist, pid, prev_pid, prev_state, prev_process_start_ist;
# close_at_stop = 1 + len(restarts) on the observed days; feed_gaps_gt10s / feed_gaps_gt60s are per-symbol lists of
# {from, to, seconds}, and only gaps over 10 s are listed. A gap still open at the stop also carries open_at_end
# (written by services/tape_runner/stats.py _gap(final=True)). minutes_live / minutes_expected / expected_end are the
# fields this build adds (docs/tape/T0_2_recorder_1545_plan.md section 1.3).
def gap(a, b, open_at_end=False):
    sa = datetime.fromisoformat("%sT%s+05:30" % (DAY, a))
    sb = datetime.fromisoformat("%sT%s+05:30" % (DAY, b))
    g = {"from": sa.isoformat(), "to": sb.isoformat(), "seconds": round((sb - sa).total_seconds(), 3)}
    if open_at_end:
        g["open_at_end"] = True
    return g


def restart(i):
    return {"process_start_ist": "%sT11:%02d:00+05:30" % (DAY, i), "pid": 4000 + i, "prev_pid": 3000 + i,
            "prev_state": "STOPPED", "prev_process_start_ist": "%sT08:50:00+05:30" % DAY}


def report(n=(390, 390), s=(390, 390), n_gaps=(), s_gaps=(), restarts=0):
    """n / s = (minutes_live, minutes_expected) for NIFTY / SENSEX; gaps are the > 60 s list (they are > 10 s too)."""
    def sym(live_exp, gaps):
        return {"minutes_live": live_exp[0], "minutes_expected": live_exp[1],
                "expected_end": "15:45" if live_exp[1] == 390 else "15:30",
                "feed_gaps_gt60s": list(gaps), "feed_gaps_gt10s": list(gaps), "packets": 1000}
    return {"day": DAY, "session": {"kind": "regular", "open": "09:15", "close": "15:45", "expiring_end": "15:30"},
            "restarts": [restart(i) for i in range(restarts)], "close_at_stop": 1 + restarts,
            "symbols": {"NIFTY": sym(n, n_gaps), "SENSEX": sym(s, s_gaps)}}


def cli(rep):
    d = tempfile.mkdtemp(prefix="tape_gate_")
    TMP.append(d)
    p = os.path.join(d, "daily_report_%s.json" % DAY)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(rep, fh)
    r = subprocess.run([sys.executable, "-m", "services.tape_runner.gate", p], cwd=ROOT, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONPATH=ROOT, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout.splitlines()


def g_gate():
    """Fails if the minutes threshold is not the integer ceiling of 99 %, a gap is classified by its end instead of its
    start, WARN and FAIL are swapped, FAIL does not dominate WARN, a missing field passes, or the CLI exit codes /
    lines differ from the ruling."""
    from services.tape_runner import gate
    cells = []
    # Every cell is labelled Cn; tests/tape_gate_mutants.py names, for each mutant, the cell that must turn red.
    # C1 the threshold: gate.need() against the independent ceiling (which is itself checked against the ruled 387 / 372)
    assert ceil99(390) == 387 and ceil99(375) == 372, "the test's own ceiling disagrees with the ruling"
    cells.append((gate.need(390) == ceil99(390) and gate.need(375) == ceil99(375) and gate.need(1) == 1 and gate.need(100) == 99,
                  "C1 need: 390 -> %s, 375 -> %s, 1 -> %s, 100 -> %s (want 387, 372, 1, 99)"
                  % (gate.need(390), gate.need(375), gate.need(1), gate.need(100))))

    def v(rep):
        return gate.evaluate(rep)["verdict"]
    # C2a-d boundary pairs, one cell each: a 390-minute symbol and a 375-minute symbol (12-29 style expiring NIFTY)
    for tag, live, exp, want in (("C2a", 386, 390, "FAIL"), ("C2b", 387, 390, "PASS"),
                                 ("C2c", 371, 375, "FAIL"), ("C2d", 372, 375, "PASS")):
        got = v(report(n=(live, exp)))
        cells.append((got == want, "%s minutes %d/%d -> %s (want %s)" % (tag, live, exp, got, want)))
    # C3 a gap that starts before 15:30 and ends after it is FAIL (classified by its START)
    got = v(report(s_gaps=[gap("15:29:30", "15:31:00")]))
    cells.append((got == "FAIL", "C3 gap 15:29:30 -> 15:31:00 (90 s) straddling 15:30 -> %s (want FAIL)" % got))
    # C4 a gap starting exactly at 15:30:00 is WARN (at or after the boundary)
    got = v(report(s_gaps=[gap("15:30:00", "15:31:30")]))
    cells.append((got == "WARN", "C4 gap starting exactly 15:30:00 (90 s) -> %s (want WARN)" % got))
    # C5 a gap wholly inside the strict part of the day is FAIL
    got = v(report(s_gaps=[gap("11:00:00", "11:01:05")]))
    cells.append((got == "FAIL", "C5 gap 11:00:00 -> 11:01:05 (65 s) mid-session -> %s (want FAIL)" % got))
    # C6 WARN-only day, through the CLI: exit 10, the ruled line, the verdict line
    rc, out = cli(report(s_gaps=[gap("15:35:00", "15:40:00")]))
    line = "GATE WARN sym=SENSEX gap_start=15:35:00 gap_end=15:40:00 secs=300"
    cells.append((rc == 10 and line in out and out[-1:] == ["GATE VERDICT WARN day=%s" % DAY],
                  "C6 WARN-only day: exit %s (want 10), WARN line present %s, last line %r" % (rc, line in out, out[-1:])))
    # C7 the trailing gap to the symbol end (open_at_end) is WARN too
    got = v(report(s_gaps=[gap("15:31:00", "15:45:00", open_at_end=True)]))
    cells.append((got == "WARN", "C7 trailing gap 15:31 -> 15:45 open_at_end -> %s (want WARN)" % got))
    # C8 a clean day: exit 0
    rc, out = cli(report())
    cells.append((rc == 0 and out[-1:] == ["GATE VERDICT PASS day=%s" % DAY], "C8 clean day: exit %s (want 0), last line %r" % (rc, out[-1:])))
    # C9 FAIL dominates WARN, exit 1, and the WARN line is still printed
    rc, out = cli(report(n=(386, 390), s_gaps=[gap("15:35:00", "15:40:00")]))
    cells.append((rc == 1 and out[-1:] == ["GATE VERDICT FAIL day=%s" % DAY] and line in out,
                  "C9 FAIL + WARN: exit %s (want 1), last line %r, WARN line still printed %s" % (rc, out[-1:], line in out)))
    # C10 missing fields FAIL loudly (exit 1) and name the field
    base = report()
    miss = {}
    for label, mutate, needle in (
            ("minutes_live", lambda r: r["symbols"]["SENSEX"].pop("minutes_live"), "missing=minutes_live"),
            ("minutes_expected", lambda r: r["symbols"]["NIFTY"].pop("minutes_expected"), "missing=minutes_expected"),
            ("feed_gaps_gt60s", lambda r: r["symbols"]["SENSEX"].pop("feed_gaps_gt60s"), "missing=feed_gaps_gt60s"),
            ("symbol SENSEX", lambda r: r["symbols"].pop("SENSEX"), "missing=symbol"),
            ("symbols", lambda r: r.pop("symbols"), "missing=symbols")):
        r = copy.deepcopy(base)
        mutate(r)
        rc, out = cli(r)
        miss[label] = (rc, any(needle in x and x.startswith("GATE FAIL") for x in out), out[-1:])
    cells.append((all(x[0] == 1 and x[1] and x[2] == ["GATE VERDICT FAIL day=%s" % DAY] for x in miss.values()),
                  "C10 missing fields -> exit 1, a GATE FAIL line naming it: %s" % {k: (x[0], x[1]) for k, x in miss.items()}))
    rc, out = cli({"not": "a report"})
    cells.append((rc == 1, "C11 a JSON object that is not a report: exit %s (want 1)" % rc))
    # C12 12-29 style: an all-expiring symbol at 375 minutes beside a 390-minute one
    rc, out = cli(report(n=(375, 375), s=(390, 390)))
    cells.append((rc == 0 and any(x.startswith("GATE PASS sym=NIFTY") and "minutes=375/375" in x and "need=372" in x for x in out),
                  "C12 12-29 style NIFTY 375/375 beside SENSEX 390/390: exit %s, %s" % (rc, [x for x in out if "sym=NIFTY" in x])))
    # C13 the restart count (len of the top-level restarts list) is printed on each symbol line
    rc, out = cli(report(restarts=2))
    sl = [x for x in out if x.startswith("GATE ") and " sym=" in x and "gap_start" not in x]
    cells.append((len(sl) == 2 and all("restarts=2" in x for x in sl), "C13 restart count on the symbol lines: %s" % sl))
    # C15 minutes_expected that is not a positive int FAILs loudly (0 would make need() 0 and pass anything)
    c15 = {}
    for label, val in (("0", 0), ("-5", -5), ("'390'", "390"), ("390.0", 390.0), ("True", True)):
        r = report()
        r["symbols"]["SENSEX"]["minutes_expected"] = val
        rc, out = cli(r)
        c15[label] = (rc, any(x.startswith("GATE FAIL sym=SENSEX bad=minutes_expected") for x in out))
    cells.append((all(v == (1, True) for v in c15.values()),
                  "C15 minutes_expected not a positive int -> exit 1 and 'bad=minutes_expected': %s" % c15))
    # C14 the WARN / FAIL boundary and the thresholds are named constants with the ruled values
    cells.append((getattr(gate, "STRICT_UNTIL", None) == "15:30" and getattr(gate, "MIN_PCT", None) == 99
                  and getattr(gate, "GAP_S", None) == 60, "C14 constants STRICT_UNTIL=%s MIN_PCT=%s GAP_S=%s"
                  % (getattr(gate, "STRICT_UNTIL", None), getattr(gate, "MIN_PCT", None), getattr(gate, "GAP_S", None))))
    return cells


GUARDS = [("gate", g_gate)]


def main():
    results = []
    for name, fn in [(n, f) for n, f in GUARDS if ARGS.only in (None, n)]:
        try:
            cells = fn()
            ok = bool(cells) and all(c[0] for c in cells)
        except Exception:
            cells = [(False, "EXCEPTION " + traceback.format_exc().strip().splitlines()[-1])]
            ok = False
        results.append((name, ok))
        print("%s %s" % ("PASS" if ok else "FAIL", name))
        for c in cells:
            print("    [%s] %s" % ("ok" if c[0] else "XX", c[1]))
    for d in TMP:
        shutil.rmtree(d, ignore_errors=True)
    g_ok = sum(1 for _, ok in results if ok)
    passed = bool(results) and g_ok == len(results)
    print("TAPE GATE %s (%d/%d guards)" % ("PASS" if passed else "FAIL", g_ok, len(results)))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
