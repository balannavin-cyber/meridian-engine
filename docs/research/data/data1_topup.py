#!/usr/bin/env python3
"""MR-DATA: the top-up pull for 24 and 25 August 2026, NIFTY (engine, 26 Dec 2026, item 4 on G2c). Files only; loads nothing.

Run on the Local PC FROM C:\\fyers_test, beside data1_g2c.py.   python -u data1_topup.py plan | pull
Why: fyers_chain_bars_1m lacks the bars from 15:30 to 15:39, and contracts traded to 15:40 on those days. The change since the previous
close needs that reading. Whole days are pulled, because a contract costs one call either way. Same puller, same limits, as data1_g2c.py.
3 to 21 August is NOT pulled: it waits for the engine's separate word.
"""
import csv
import glob
import gzip
import os
import sys

sys.path.insert(0, os.getcwd())
import data1_g2c as g  # noqa: E402

g.START, g.END, g.ROOT, g.EXPIRIES = "2026-08-24", "2026-08-25", "data1_topup_out", []
DAYS = ["2026-08-24", "2026-08-25"]


def check():
    """Each day must have a front and a next expiry with a bar in the last minutes."""
    late, seen = {x: {} for x in DAYS}, set()
    for path in sorted(glob.glob(os.path.join(g.ROOT, "NIFTY", "*.csv.gz"))):
        e = os.path.basename(path)[:10]
        with gzip.open(path, "rt", newline="") as f:
            for r in csv.DictReader(f):
                t = g.d.epoch(r["ts_utc"]) + 19800
                day = g.d.datetime.fromtimestamp(t, g.d.timezone.utc).date().isoformat()
                seen.add(day)
                if day in late:
                    late[day][e] = max(late[day].get(e, 0), t % 86400 // 60)
    for day in DAYS:
        print(day, {e: "%02d:%02d" % divmod(m, 60) for e, m in sorted(late[day].items())})
    good = seen == set(DAYS) and all(len([m for m in late[x].values() if m >= 15 * 60 + 35]) >= 2 for x in DAYS)
    print("TOP-UP", "COMPLETE" if good else "NOT COMPLETE: days %s" % sorted(seen))
    return good


def main(argv):
    if argv not in (["plan"], ["pull"]):
        raise SystemExit("say one of: plan, pull")
    rc = g.pull(argv == ["plan"])
    return rc if argv == ["plan"] or rc else (0 if check() else 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
