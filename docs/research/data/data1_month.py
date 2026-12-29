#!/usr/bin/env python3
"""MR-DATA step 5: a further month, with the builder and the checks of June 2025 UNCHANGED. Box, read-only (merdian_ro). Writes one file on "build", none on "check".

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month.py build 2025-09 OUT.csv.gz )
  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month.py check 2025-09 FIRST.csv.gz SECOND.csv.gz )

The builder's own list of months is part of its hashed code: adding a month there would give every month another code sha256. So the list of further months is
here, and the builder is handed the month. This file calculates nothing. It stops unless the builder's code and the check script are byte for byte (LF) those
that built and checked June 2025. A month enters the list by a patch, on the engine's word, with the days of its Fyers week, on which check B runs, and the number
of runs B should judge there. "check" prints that number before it starts and holds the count against it: under 90 % in either group is INCONCLUSIVE.
"""
import functools
import hashlib
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_build as B  # noqa: E402
import data1_build_check as C  # noqa: E402

CODE = "c2254df5b4bac8c1560e24179f7c96af3f570a978eb7ddc3c731dccd687f74ed"
CHECKS = "354f8da88f454322aa0edfdaf65e66e9c32264fc80576599d550f8bb90241d29"
WEEK = lambda y, m, a, b: [date(y, m, d) for d in range(a, b + 1)]
# month: index, first day, last day, the days of its Fyers week, and the runs check B must be able to judge there (front, next), stated before the run.
# Rule behind the last pair: 71 marks a day; the week's first day is not judged, nor a contract's first pulled day. Under 90 % judged is INCONCLUSIVE.
MONTHS = {"2025-09": ("NIFTY", date(2025, 9, 1), date(2025, 9, 30), WEEK(2025, 9, 15, 19), (284, 284)),
          "2025-05": ("NIFTY", date(2025, 5, 1), date(2025, 5, 31), WEEK(2025, 5, 19, 23), (284, 213)),
          "2025-08": ("NIFTY", date(2025, 8, 1), date(2025, 8, 31), WEEK(2025, 8, 18, 22), (284, 213)),
          "2025-11": ("NIFTY", date(2025, 11, 1), date(2025, 11, 30), WEEK(2025, 11, 10, 14), (284, 284)),
          "2026-01": ("NIFTY", date(2026, 1, 1), date(2026, 1, 31), WEEK(2026, 1, 19, 23), (284, 213)),
          "2026-03": ("NIFTY", date(2026, 3, 1), date(2026, 3, 27), WEEK(2026, 3, 9, 13), (284, 213)),
          "2025-12": ("NIFTY", date(2025, 12, 1), date(2025, 12, 31), WEEK(2025, 12, 15, 19), (284, 284))}
WAITS = {"2025-12": "the contracts lost in the first Fyers pull are asked for again first (engine, 29 Dec 2026)"}


def take(month):
    """Hands the month to the unchanged code. Gives the days of check B."""
    with open(C.__file__, "rb") as f:
        checks = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
    if B.code_sha() != CODE or checks != CHECKS:
        raise SystemExit("STOPPED: the builder or the checks are not those of June 2025: %s, %s" % (B.code_sha(), checks))
    if month not in MONTHS:
        raise SystemExit("STOPPED: %s is not a month the engine has accepted here. Accepted: %s" % (month, ", ".join(MONTHS)))
    if month in WAITS:
        raise SystemExit("STOPPED: %s waits: %s" % (month, WAITS[month]))
    sym, first, last, week, _ = MONTHS[month]
    if not all(first <= d <= last for d in week) or len(week) < 2:
        raise SystemExit("STOPPED: the Fyers week does not lie in the month")
    B.MONTHS = {month: (sym, first, last)}
    return week


def build(read, month, path, out=print):
    take(month)
    got = B.write(B.build(read, month, out), path)
    out("code sha256 %s\n%s  bytes %d  sha256 %s\nBUILD COMPLETE" % (B.code_sha(), path, os.path.getsize(path), got))
    return got


def check(read, month, first, second, out=print):
    week, real = take(month), C.part_b
    C.part_b = functools.partial(real, days=week)
    want, said = MONTHS[month][4], []
    out("CHECK B SHOULD JUDGE: front %d, next %d" % want)
    try:
        ok = C.main(read, month, first, second, lambda t: (said.append(t), out(t)))
    finally:
        C.part_b = real
    got = tuple(int(x) for x in re.search(r"Runs judged: front (\d+), next (\d+)\.", "\n".join(said)).groups())
    enough = all(g >= 0.9 * w for g, w in zip(got, want))
    out("CHECK B JUDGED: front %d of %d, next %d of %d   %s" % (got[0], want[0], got[1], want[1], "enough" if enough else "INCONCLUSIVE: THE MONTH STOPS HERE"))
    return ok and enough


if __name__ == "__main__":
    a = sys.argv[1:]
    if not (len(a) == 3 and a[0] == "build" or len(a) == 4 and a[0] == "check"):
        sys.exit("give: build MONTH OUT.csv.gz, or: check MONTH FIRST.csv.gz SECOND.csv.gz")
    from replay_situations import psql_json
    import run_chain_store as CS
    gate, say = CS.Gate(psql_json), lambda t: print(t, flush=True)
    try:
        sys.exit(0 if (build if a[0] == "build" else check)(gate.read, *a[1:], out=say) else 1)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
