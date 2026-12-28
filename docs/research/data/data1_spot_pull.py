#!/usr/bin/env python3
"""MR-DATA: the reference for the older year's spot check (plan section 15.1): Fyers' own 1-minute candles of the two indices. Files only.

Run on the Local PC FROM C:\\fyers_test, beside data1_pull.py and fyers_pull_chain_1m.py.   python -u data1_spot_pull.py
About 10 calls, through data1_pull.guarded_call: outside market hours, at most 300 a minute, stop at the first rate-limit answer.
1 Apr 2025 to 27 Mar 2026. 30 Mar 2026 begins the reserve and is not asked for.
Keeps the closes the check needs and no others: for each 5-minute mark 09:20 to 15:10 the bars that begin 2 minutes and 1 minute before it, and at it.
Writes data1_spot_out\\spot_fyers.csv.gz (underlying, day, start minute, close). The same answers give the same file, byte for byte.
"""
import gzip
import os
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.getcwd())
import data1_pull as p  # noqa: E402

FIRST, LAST = date(2025, 4, 1), date(2026, 3, 27)
SYMS = [("NIFTY", "NSE:NIFTY50-INDEX"), ("SENSEX", "BSE:SENSEX-INDEX")]
MARKS = range(560, 911, 5)
KEEP = sorted({m + k for m in MARKS for k in (-2, -1, 0)})
OUT, NAME = "data1_spot_out", "spot_fyers.csv.gz"


def ranges(step=90):
    a, out = FIRST, []
    while a <= LAST:
        b = min(a + timedelta(step - 1), LAST)
        out.append((a.isoformat(), b.isoformat()))
        a = b + timedelta(1)
    return out


def main():
    p.check_hours()
    p.m.call = p.guarded_call
    fy, lines, good, seen = p.m.login(), [], True, {}
    print("##### data1_spot_pull  %s" % p.now_ist().strftime("%Y-%m-%d %H:%M IST"), flush=True)
    for name, sym in SYMS:
        got = {}
        for r in ranges():
            cs, note = p.candles(fy, sym, "1", [r])
            print("%-6s %s to %s  bars %d %s" % (name, r[0], r[1], len(cs), note), flush=True)
            good &= bool(cs) and not note
            for c in cs:
                t = datetime.fromtimestamp(int(c[0]), p.IST)
                if not FIRST <= t.date() <= LAST:
                    raise SystemExit("STOPPED: Fyers sent a bar of %s, which was not asked for" % t.date())
                k, v = (t.date().isoformat(), t.hour * 60 + t.minute), repr(float(c[4]))
                if got.setdefault(k, v) != v:
                    raise SystemExit("STOPPED: two different closes for %s %s" % (name, k))
        seen[name] = sorted({d for d, _ in got})
        rows = [(d, m, v) for (d, m), v in sorted(got.items()) if m in KEEP]
        lines += ["%s,%s,%d,%s" % (name, d, m, v) for d, m, v in rows]
        print("%-6s days %d  %s..%s  closes kept %d" % (name, len(seen[name]), seen[name][0] if seen[name] else "-", seen[name][-1] if seen[name] else "-", len(rows)), flush=True)
    odd = sorted(set(seen["NIFTY"]) ^ set(seen["SENSEX"]))
    print("days only one index has: %s" % (", ".join(odd) or "none"))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, NAME)
    with open(path, "wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as g:
        g.write(("underlying,day,minute,close\n" + "\n".join(lines) + "\n").encode())
    print("%s  rows %d  bytes %d  sha256 %s" % (path, len(lines), os.path.getsize(path), p.sha(path)))
    print("puller sha256 %s\nSPOT PULL %s" % (p.sha(p.m.__file__), "COMPLETE" if good else "NOT COMPLETE: run the same command again"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
