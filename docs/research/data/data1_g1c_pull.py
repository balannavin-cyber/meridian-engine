#!/usr/bin/env python3
"""MR-DATA: the pull for gate G1c, NIFTY, four weeks not compared before (plan section 14.2; accepted by the engine 27 Dec 2026). Files only.

Run on the Local PC FROM C:\\fyers_test, beside data1_pull.py (the fixed one) and fyers_pull_chain_1m.py (used unchanged).
  python -u data1_g1c_pull.py
Outside market hours, at most 300 calls a minute, stop at the first rate-limit answer: all in data1_pull.guarded_call. An "error" answer is
asked again, three times in all; a lasting one counts as failed and its expiry is not marked finished. A stopped or incomplete run is
resumed by running the same command again. About 5,700 calls.
"""
import glob
import json
import os
import shutil
import sys
from datetime import date, timedelta

sys.path.insert(0, os.getcwd())
import data1_pull as p  # noqa: E402

ROOT = "data1_g1c_out"
WEEKS = [("W1", "2025-05-19", "2025-05-23"), ("W2", "2025-08-18", "2025-08-22"), ("W3", "2025-11-10", "2025-11-14"), ("W4", "2026-01-19", "2026-01-23")]


def check():
    """Every weekday of each week needs a front and a next expiry whose file covers it. Prints the manifest."""
    good, n, con, rows = True, 0, 0, 0
    print("\n##### MANIFEST")
    for tag, a, b in WEEKS:
        have = []
        for path in sorted(glob.glob(os.path.join(ROOT, tag, "NIFTY", "*.csv.gz"))):
            side = path[:-len(".csv.gz")] + ".json"
            if not os.path.exists(side):
                continue
            with open(side) as f:
                s = json.load(f)
            e = os.path.basename(path)[:10]
            have.append((e, s["d0"], s["d1"]))
            n, con, rows = n + 1, con + s["contracts"], rows + s["rows"]
            print("%s  %s  days %s..%s  contracts %d  bars %d  sha256 %s" % (tag, e, s["d0"], s["d1"], s["contracts"], s["rows"], p.sha(path)))
        left = glob.glob(os.path.join(ROOT, tag, "NIFTY", "*.err"))
        d, thin = date.fromisoformat(a), []
        while d <= date.fromisoformat(b):
            x = d.isoformat()
            if sum(e >= x and d0 <= x <= d1 for e, d0, d1 in have) < 2:
                thin.append(x)
            d += timedelta(days=1)
        if thin or not have:
            good = False
            print("%s  NOT COMPLETE: no front and next for %s%s" % (tag, ", ".join(thin), "; unfinished files: %d" % len(left) if left else ""))
    print("files %d  contracts %d  bars %d" % (n, con, rows))
    return good


def main():
    p.check_hours()
    if "last = r" not in open(p.__file__, encoding="utf-8").read():
        raise SystemExit("STOPPED: data1_pull.py here is the old one. Copy the fixed file first")
    if shutil.disk_usage(".").free < p.MIN_FREE:
        raise SystemExit("STOPPED: less than 1 GB free on this disk")
    p.m.call = p.guarded_call
    fy, bad, stopped = p.m.login(), 0, None
    print("##### data1_g1c_pull  %s" % p.now_ist().strftime("%Y-%m-%d %H:%M IST"), flush=True)
    try:
        for tag, a, b in WEEKS:
            p.m.START, p.m.END, p.m.OUT = a, b, os.path.join(ROOT, tag)
            os.makedirs(p.m.OUT, exist_ok=True)
            bad += p.m.run(fy, only="NIFTY") or 0
    except SystemExit as e:
        stopped = e
        p.m.flush_summary()
        print("\n%s" % e)
    good = check() and not bad and stopped is None
    print("G1c PULL", "COMPLETE" if good else "NOT COMPLETE: run the same command again")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
