#!/usr/bin/env python3
"""MR-DATA step 5: a further month, with the builder and the checks of June 2025 UNCHANGED. Box, read-only (merdian_ro). Writes one file on "build", none on "check".

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month.py build 2025-09 OUT.csv.gz )
  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month.py check 2025-09 FIRST.csv.gz SECOND.csv.gz )
  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_month.py compare 2025-06 OUT.csv.gz )

The builder's own list of months is part of its hashed code: adding a month there would give every month another code sha256. So the list of further months is
here, and the builder is handed the month. This file calculates nothing. It stops unless the builder's code and the check script are byte for byte (LF) those
that built and checked June 2025. A month enters the list by a patch, on the engine's word, with the days of its Fyers week, on which check B runs, and the number
of runs B should judge there. "check" prints that number before it starts and holds the count against it: under 90 % in either group is INCONCLUSIVE.
October 2025, February 2026 and April 2025 are built by the second version, data1_build2.py (engine, 29 Dec 2026). "compare" builds June or September 2025 with
that version and holds it against the loaded file in git: equal in every column but code_sha256, or it fails. A month is built only when its Fyers week is in
data1_overlap_bars; December 2025 only when the contracts lost in the first pull are there too.
"""
import csv
import functools
import gzip
import hashlib
import io
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_build as B  # noqa: E402
import data1_build_check as C  # noqa: E402
import data1_build2 as B2  # noqa: E402

CODE = "c2254df5b4bac8c1560e24179f7c96af3f570a978eb7ddc3c731dccd687f74ed"
CODE2 = "48ca4ac1f755832228809aa1dc2395d20e02ada19aae88e725530cb96cb7f3b7"          # data1_build2.code_sha(): the first builder's code and the second version's file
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
          "2025-12": ("NIFTY", date(2025, 12, 1), date(2025, 12, 31), WEEK(2025, 12, 15, 19), (284, 284)),
          "2025-07": ("NIFTY", date(2025, 7, 1), date(2025, 7, 31), WEEK(2025, 7, 14, 18), (284, 284)),
          "2025-10": ("NIFTY", date(2025, 10, 1), date(2025, 10, 31), WEEK(2025, 10, 13, 17), (284, 284)),
          "2026-02": ("NIFTY", date(2026, 2, 1), date(2026, 2, 28), WEEK(2026, 2, 9, 13), (284, 284)),
          "2025-04": ("NIFTY", date(2025, 4, 1), date(2025, 4, 30), WEEK(2025, 4, 21, 25), (284, 213))}
SECOND = ("2025-10", "2026-02", "2025-04")
LOADED = {"2025-06": ("NIFTY", date(2025, 6, 1), date(2025, 6, 30), "3beeda846a790f83e2ace75956bccc8800347fa9cda57bd1942314c16f3a5545"),
          "2025-09": ("NIFTY", date(2025, 9, 1), date(2025, 9, 30), "d1470ebf3029d2e24c72a5d717bac02d73e649fb528949e0dc17993265b16e5c")}
LOST = {"2025-12": (("2025-12-16", 27400, "CE"), ("2025-12-16", 27400, "PE"), ("2025-12-16", 27450, "CE"), ("2025-12-30", 17000, "CE"))}      # those known by name (TD-DATA1-NEW-15)
HELD = ("select count(distinct (asof_ts at time zone 'Asia/Kolkata')::date) as days, count(distinct (expiry_date, strike, option_type)) filter (where (expiry_date::text, strike, option_type) in ({legs})) as legs "
        "from public.data1_overlap_bars where underlying = '{sym}' and asof_ts >= timestamptz '{a} 00:00+05:30' and asof_ts < timestamptz '{b} 23:59+05:30'")


def take(month):
    """Hands the month to the unchanged code. Gives the days of check B."""
    with open(C.__file__, "rb") as f:
        checks = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
    if B2.FIRST_SHA() != CODE or checks != CHECKS:
        raise SystemExit("STOPPED: the builder or the checks are not those of June 2025: %s, %s" % (B2.FIRST_SHA(), checks))
    if B2.code_sha() != CODE2:
        raise SystemExit("STOPPED: the second version is not the accepted one: %s" % B2.code_sha())
    if month not in MONTHS:
        raise SystemExit("STOPPED: %s is not a month the engine has accepted here. Accepted: %s" % (month, ", ".join(MONTHS)))
    sym, first, last, week, _ = MONTHS[month]
    if not all(first <= d <= last for d in week) or len(week) < 2:
        raise SystemExit("STOPPED: the Fyers week does not lie in the month")
    B.MONTHS = {month: (sym, first, last)}
    if month in SECOND:
        B2.use()
    return week


def held(read, month):
    """The Fyers week check B needs must be loaded, or the month waits."""
    sym, _, _, week, _ = MONTHS[month]
    legs = LOST.get(month, ())
    got = read(HELD.format(sym=sym, a=week[0], b=week[-1], legs=", ".join("('%s', %d, '%s')" % x for x in legs or (("-", 0, "-"),))))[0]
    if (int(got["days"]), int(got["legs"])) != (len(week), len(legs)):
        raise SystemExit("STOPPED: %s waits. Of its Fyers week %d of %d days are loaded, of the contracts lost in the first pull %d of %d" % (month, int(got["days"]), len(week), int(got["legs"]), len(legs)))


def compare(read, month, path, out=print, loaded=None):
    """The second version on a month already loaded: equal to the loaded file in every column but code_sha256."""
    take(SECOND[0])                                          # checks both codes, and puts the second version in place
    if month not in LOADED:
        raise SystemExit("STOPPED: %s is not loaded from a file in git" % month)
    sym, first, last, sha = LOADED[month]
    with open(loaded or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data1_series_%s.csv.gz" % month), "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise SystemExit("STOPPED: the file in git is not the one that was loaded")
    B.MONTHS = {month: (sym, first, last)}
    B.write(B.build(read, month, out), path)
    old = list(csv.DictReader(io.StringIO(gzip.decompress(raw).decode())))
    with gzip.open(path, "rt", newline="") as f:
        new = list(csv.DictReader(f))
    codes = {r["code_sha256"] for r in new}, {r["code_sha256"] for r in old}
    cols = [c for c in B.COLS if c != "code_sha256"]
    bad = {c: sum(x[c] != y[c] for x, y in zip(old, new)) for c in cols}
    good = len(old) == len(new) and not any(bad.values()) and codes == ({CODE2}, {CODE}) and list(old[0]) == list(new[0]) == B.COLS
    out("COMPARE %s  rows loaded %d, rebuilt %d; columns compared %d, with a difference: %s; code %s against %s   %s" % (
        month, len(old), len(new), len(cols), ", ".join("%s %d" % x for x in bad.items() if x[1]) or "none", CODE2[:8], CODE[:8], "EQUAL" if good else "DIFFERENT"))
    return good


def build(read, month, path, out=print):
    take(month)
    held(read, month)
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
    if not (len(a) == 3 and a[0] in ("build", "compare") or len(a) == 4 and a[0] == "check"):
        sys.exit("give: build MONTH OUT.csv.gz, or: check MONTH FIRST.csv.gz SECOND.csv.gz, or: compare MONTH OUT.csv.gz")
    from replay_situations import psql_json
    import run_chain_store as CS
    gate, say = CS.Gate(psql_json), lambda t: print(t, flush=True)
    try:
        sys.exit(0 if {"build": build, "check": check, "compare": compare}[a[0]](gate.read, *a[1:], out=say) else 1)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
