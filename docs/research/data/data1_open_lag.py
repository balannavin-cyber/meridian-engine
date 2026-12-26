#!/usr/bin/env python3
"""MR-DATA gate G2c, condition (d) of the engine's ruling of 26 Dec 2026: how far do the Fyers bars lag after the open?

Run on the Local PC FROM C:\\fyers_test. Reads data1_pull_out\\A\\NIFTY only. No network, no database, writes nothing.
For each October day-side that failed the change since 09:20 (G2): the first minute at which the bars' total reaches OUR 09:20 total.
Our total is worked out from the gap of DATA1_G2_diagnosis_open.sql: bars at 09:20 / (1 + gap). A bar counts once it is finished.
A leg with no bar yet that day carries its last earlier reading, as in G1a and G2.
Limits: the total runs over every pulled leg, not only the strikes of our stored chain; the gap is known to 0.001 %.
"""
import csv
import gzip
import os
import sys
from datetime import date

sys.path.insert(0, os.getcwd())
from data1_cut import epoch  # noqa: E402

FAILING = [  # day, rank, expiry, side, gap at 09:20 in %
    ("2026-10-05", "front", "2026-10-06", "PE", -1.272), ("2026-10-06", "front", "2026-10-06", "CE", -0.697),
    ("2026-10-06", "front", "2026-10-06", "PE", -1.309), ("2026-10-07", "front", "2026-10-13", "PE", -0.046),
    ("2026-10-14", "front", "2026-10-19", "CE", -3.480), ("2026-10-14", "front", "2026-10-19", "PE", -1.537),
    ("2026-10-22", "front", "2026-10-27", "PE", -0.830), ("2026-10-23", "front", "2026-10-27", "CE", -0.813),
    ("2026-10-23", "front", "2026-10-27", "PE", -0.978), ("2026-10-29", "front", "2026-11-03", "CE", -1.276),
    ("2026-10-30", "front", "2026-11-03", "PE", -0.847), ("2026-10-05", "next", "2026-10-13", "PE", -2.276),
    ("2026-10-07", "next", "2026-10-19", "CE", -1.136), ("2026-10-07", "next", "2026-10-19", "PE", -3.830),
    ("2026-10-12", "next", "2026-10-19", "CE", -1.127), ("2026-10-23", "next", "2026-11-03", "CE", -0.780),
    ("2026-10-23", "next", "2026-11-03", "PE", -1.077), ("2026-10-28", "next", "2026-11-09", "CE", -0.879),
    ("2026-10-28", "next", "2026-11-09", "PE", -0.877), ("2026-10-30", "next", "2026-11-09", "PE", -1.062)]
AHEAD = (1, 2, 3, 5, 10)
OPEN, MARK, LAST = 9 * 60 + 16, 9 * 60 + 20, 15 * 60 + 10


def totals(rows, day):
    """rows: [(leg, start, oi)]. {minute of day: side total of bars finished by then}, OPEN to LAST."""
    base = (date.fromisoformat(day).toordinal() - 719163) * 86400 - 19800     # 00:00 IST of that day, UTC seconds
    now, steps = {}, {}
    for leg, t, oi in sorted(rows, key=lambda r: r[1]):
        if t < base:
            now[leg] = oi                                                     # the last earlier reading
        elif t < base + 86400:
            steps.setdefault((t - base) // 60 + 1, []).append((leg, oi))      # known one minute after its start
    out = {}
    for m in range(9 * 60, LAST + 1):
        for leg, oi in steps.get(m, ()):
            now[leg] = oi
        if m >= OPEN:
            out[m] = sum(now.values())
    return out


def reached(tot, gap):
    target = tot[MARK] / (1 + gap / 100)
    hit = next((m for m in range(MARK, LAST + 1) if tot[m] >= target), None)
    return target, hit


def main():
    files, hits = {}, []
    print("day         rank  side  gap 09:20  reached  minutes late   gap after +1, +2, +3, +5, +10 min (% of our 09:20 total)")
    for day, rank, exp, side, gap in FAILING:
        if exp not in files:
            path = os.path.join("data1_pull_out", "A", "NIFTY", exp + ".csv.gz")
            with gzip.open(path, "rt", newline="") as f:
                files = {exp: [((r["strike"], r["opt"]), epoch(r["ts_utc"]), int(float(r["oi"]))) for r in csv.DictReader(f)]}
        tot = totals([r for r in files[exp] if r[0][1] == side], day)
        target, hit = reached(tot, gap)
        hits.append(hit)
        print("%s  %-5s %s   %8.3f   %s   %8s      %s" % (
            day, rank, side, gap, "%02d:%02d" % divmod(hit, 60) if hit else "never", hit - MARK if hit else "-",
            "  ".join("%7.3f" % (100 * (tot[MARK + k] / target - 1)) for k in AHEAD)), flush=True)
    late = sorted(h - MARK for h in hits if h)
    print("LAG CHECK COMPLETE  day-sides %d  reached %d  median %s min  largest %s min" % (
        len(hits), len(late), late[len(late) // 2] if late else "-", late[-1] if late else "-"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
