#!/usr/bin/env python3
"""MR-DATA step 5: a further month, with the builder and the checks of June 2025 UNCHANGED. Box, read-only (merdian_ro). Writes one file on "build", none on "check".

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month.py build 2025-09 OUT.csv.gz )
  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month.py check 2025-09 FIRST.csv.gz SECOND.csv.gz )

The builder's own list of months is part of its hashed code: adding a month there would give every month another code sha256. So the list of further months is
here, and the builder is handed the month. This file calculates nothing. It stops unless the builder's code and the check script are byte for byte (LF) those
that built and checked June 2025. A month enters the list by a patch, on the engine's word, with the days of its Fyers week, on which check B runs.
"""
import functools
import hashlib
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_build as B  # noqa: E402
import data1_build_check as C  # noqa: E402

CODE = "c2254df5b4bac8c1560e24179f7c96af3f570a978eb7ddc3c731dccd687f74ed"
CHECKS = "354f8da88f454322aa0edfdaf65e66e9c32264fc80576599d550f8bb90241d29"
MONTHS = {"2025-09": ("NIFTY", date(2025, 9, 1), date(2025, 9, 30), [date(2025, 9, d) for d in (15, 16, 17, 18, 19)])}


def take(month):
    """Hands the month to the unchanged code. Gives the days of check B."""
    with open(C.__file__, "rb") as f:
        checks = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
    if B.code_sha() != CODE or checks != CHECKS:
        raise SystemExit("STOPPED: the builder or the checks are not those of June 2025: %s, %s" % (B.code_sha(), checks))
    if month not in MONTHS:
        raise SystemExit("STOPPED: %s is not a month the engine has accepted here. Accepted: %s" % (month, ", ".join(MONTHS)))
    sym, first, last, week = MONTHS[month]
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
    try:
        return C.main(read, month, first, second, out)
    finally:
        C.part_b = real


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
