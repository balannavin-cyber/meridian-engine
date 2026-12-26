#!/usr/bin/env python3
"""MR-DATA, DIAGNOSIS of gate G1b: which contracts make the gap between the older vendor and Fyers. It judges nothing and changes no verdict.
Same bars, marks and carried readings as data1_g1b.py: that script is run, and each cell's legs are looked at beside it.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_g1b_legs.py NIFTY )

1. Every cell with a leg gap over 0.05 %: the five legs with the largest gap. "Fyers never" = the pull holds no reading of that contract that day
   or earlier in the week; "older never" = the same for the older vendor. Then the cell's gap, and CE and PE medians, with the legs that only ONE
   vendor holds left out. Shown to find the cause. The gate counts them in full.
2. Every cell that misses the minute test: the half-hour marks and legs whose open interest differs at the same minute, largest first.
Box, read-only (merdian_ro). Nothing is written.
"""
import os
import sys
from collections import defaultdict
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_g1b as G  # noqa: E402


def legs_of(day, expiry, fy, old, cf, co):
    """{leg: [gap, Fyers total, older total]} over the marks, and the two side medians with one-vendor legs left out."""
    keys = sorted({k for s in (fy, old, cf, co) for k in s if k[0] == expiry})
    oi = lambda s, k, m, base: s[k][m][1] if k in s and m in s[k] else base.get(k, 0)
    out, side = {k: [0, 0, 0] for k in keys}, defaultdict(list)
    lone = {k: "Fyers never" if k not in fy and k not in cf else "older never" for k in keys if (k not in fy and k not in cf) or (k not in old and k not in co)}
    for m in G.MARKS:
        if expiry == day and m > 900:
            continue
        tot = {"CE": [0, 0], "PE": [0, 0]}
        for k in keys:
            a, b = oi(old, k, m, co), oi(fy, k, m, cf)
            for i, x in enumerate((abs(a - b), b, a)):
                out[k][i] += x
            if k not in lone:
                tot[k[2]][0] += a; tot[k[2]][1] += b
        for o, (a, b) in tot.items():
            side[o].append(100.0 * abs(a - b) / b if b else 0.0)
    return out, lone, {o: median(v) for o, v in side.items()}


def main(read, sym, weeks=G.WEEKS, out=print):
    text, real = [], G.cell

    def watch(day, expiry, rank, fy, old, cf, co, nxt, first):
        c = real(day, expiry, rank, fy, old, cf, co, nxt, first)
        if c["leg"] > 0.05:
            legs, lone, side = legs_of(day, expiry, fy, old, cf, co)
            gap, tot = sum(v[0] for v in legs.values()), sum(v[1] for v in legs.values())
            text.append("%s  %-5s %s  gap %.3f %%, CE %.3f, PE %.3f  |  without legs only one vendor holds (%d): gap %.3f %%, CE %.3f, PE %.3f" % (
                day, rank, expiry, c["leg"], c["ce"], c["pe"], len(lone), 100.0 * sum(v[0] for k, v in legs.items() if k not in lone) / tot if tot else 0.0, side["CE"], side["PE"]))
            for k, v in sorted(legs.items(), key=lambda x: -x[1][0])[:5]:
                if v[0]:
                    text.append("      %7.0f %s  %5.1f %% of the gap   mean open interest: older %10.0f  Fyers %10.0f   %s" % (k[1], k[2], 100.0 * v[0] / gap, v[2] / len(G.MARKS), v[1] / len(G.MARKS), lone.get(k, "")))
        if c["tested"] and not c["minute"]:
            rows = []
            for m in G.HALF:
                for k in sorted(old):
                    a, f = old[k].get(m), fy.get(k, {})
                    if k[0] == expiry and a and a[2] == m - 1 and m in f and f[m][2] == m - 1 and m - 1 in f and m + 1 in f and a[1] != f[m][1]:
                        rows.append((abs(a[1] - f[m][1]), "%02d:%02d %7.0f %s   older %10d   Fyers minute before %10d  same %10d  after %10d" % (m // 60, m % 60, k[1], k[2], a[1], f[m - 1][1], f[m][1], f[m + 1][1])))
            text.append("%s  %-5s %s  MISSES THE MINUTE TEST: %d of %d readings differ at the same minute; the largest:" % (day, rank, expiry, len(rows), c["used"]))
            text.extend("      " + r for _, r in sorted(rows, reverse=True)[:12])
        return c

    G.cell = watch
    try:
        res = G.main(read, sym, weeks, lambda s: None)
    finally:
        G.cell = real
    out("DIAGNOSIS of G1b, %s. It judges nothing. The gate itself said: %s" % (sym, ", ".join("%s %s" % x for x in sorted(res.items()))))
    for s in text or ["no cell with a gap over 0.05 % and none that misses the minute test"]:
        out(s)
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("NIFTY", "SENSEX"):
        sys.exit("give one index: NIFTY or SENSEX")
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        main(gate.read, sys.argv[1])
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
