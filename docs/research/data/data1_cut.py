#!/usr/bin/env python3
"""MR-DATA DATA1: cuts the pulled 1-minute bars to the rows the R6 tables take (plan section 4).

Run on the Local PC FROM C:\\fyers_test after data1_pull.py says RESULT COMPLETE.
Reads data1_pull_out\\, writes data1_cut_out\\. Local files only; touches no database and no network.

One row = one leg at one moment: the last bar FINISHED by that moment, on the same day.
  asof_ts  the moment the row speaks for      bar_ts  the start (UTC) of the bar used; bar_ts + 1 minute <= asof_ts
Moments: every 5-minute mark 09:20 to 15:10 IST, and 15:30 (the session's last reading).
Parts A and B also take the minutes 3 before, 1 before and 1 after the twelve half-hour marks 09:30 to 15:00 (gate G1).
A leg with no bar yet that day has no row. Nothing is carried from one day to the next here.

Second cut, 26 Dec 2026 (question D). Fyers fills a minute without a trade with a copy of the bar before it, volume 0.
  trade_ts  the start of the last bar WITH VOLUME that day, finished by asof_ts; empty if there is none. This is the row's age.
Everything else is as in the first cut: if data1_cut_out\\ is there, every row is compared with it and must be the same.
At the end: the share of copied bars by index and expiry rank, and whether open interest or price ever changes on one.
"""
import bisect
import csv
import glob
import gzip
import hashlib
import itertools
import json
import os
import sys
from datetime import datetime, timedelta, timezone

SRC, OUT, FIRST = "data1_pull_out", "data1_cut2_out", "data1_cut_out"
IST = timezone(timedelta(hours=5, minutes=30))
COLS = ["underlying", "asof_ts", "expiry_date", "strike", "option_type", "bar_ts", "close", "oi", "source", "trade_ts"]
NEED = ["underlying", "expiry", "strike", "opt", "ts_utc", "close", "oi", "volume"]
TABLE = {"A": "data1_overlap_bars", "B1": "data1_overlap_bars", "B2": "data1_overlap_bars", "B3": "data1_overlap_bars",
         "B4": "data1_overlap_bars", "C": "data1_next_expiry_fill"}
MARKS = list(range(9 * 60 + 20, 15 * 60 + 11, 5)) + [15 * 60 + 30]
TESTS = [m + k for m in range(9 * 60 + 30, 15 * 60 + 1, 30) for k in (-3, -1, 1)]


def moments(part):
    return MARKS if part == "C" else sorted(set(MARKS) | set(TESTS))


def epoch(s, _seen={}):
    """Bar start as UTC seconds. The clock must be stated in the text, or be a plain epoch."""
    if s not in _seen:
        if s.isdigit():
            v = int(s)
        else:
            t = datetime.fromisoformat(s.replace("Z", "+00:00"))
            if t.tzinfo is None:            # the column is named ts_utc
                t = t.replace(tzinfo=timezone.utc)
            v = int(t.timestamp())
        if v % 60:
            raise SystemExit("STOPPED: a bar does not start on a whole minute: %s" % s)
        _seen[s] = v
    return _seen[s]


def cut_leg(bars, mins):
    """bars: {start: (close, oi, volume)} of one leg. Yields (asof, start, close, oi, start of the last bar with volume or None)."""
    days = {}
    for t in sorted(bars):
        days.setdefault((t + 19800) // 86400, []).append(t)
    for d, ts in days.items():
        base = d * 86400 - 19800            # 00:00 IST of that day, as UTC seconds
        traded = [t for t in ts if bars[t][2] > 0]
        for m in mins:
            asof = base + m * 60
            i = bisect.bisect_right(ts, asof - 60) - 1
            if i >= 0:
                k = bisect.bisect_right(traded, asof - 60) - 1
                yield (asof, ts[i]) + bars[ts[i]][:2] + (traded[k] if k >= 0 else None,)


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S+00")


def count_copies(bars, rank_of, tally):
    """tally[rank] = [bars, bars with no volume, of those after another bar that day, price changed, open interest changed]"""
    last = None
    for t in sorted(bars):
        c, oi, v = bars[t]
        day = (t + 19800) // 86400
        a = tally.setdefault(rank_of(day), [0, 0, 0, 0, 0])
        a[0] += 1
        if v <= 0:
            a[1] += 1
            if last and last[0] == day:
                a[2] += 1
                a[3] += last[1] != c
                a[4] += last[2] != oi
        last = (day, c, oi)


def ranks(files):
    """rank_of(expiry) -> function(day): front, next or month-end, from the days each expiry was pulled for."""
    span = {}
    for p in files:
        with open(p[:-len(".csv.gz")] + ".json") as f:
            s = json.load(f)
        num = lambda x: datetime.fromisoformat(x).toordinal() - 719163   # days since 1970-01-01
        e = os.path.basename(p)[:10]
        span[e] = (num(s["d0"]), num(s["d1"]), num(e))

    def for_expiry(e):
        def rank_of(day):
            live = sorted(x for x, (a, b, end) in span.items() if a <= day <= b and end >= day)
            i = live.index(e) if e in live else 9
            return "front" if i == 0 else "next" if i == 1 else "month-end"
        return rank_of
    return for_expiry


def cut_file(path, part, w, rank_of, tally):
    legs, same = {}, 0
    with gzip.open(path, "rt", newline="") as f:
        r = csv.DictReader(f)
        miss = [c for c in NEED if c not in (r.fieldnames or [])]
        if miss:
            raise SystemExit("STOPPED: %s has no column %s" % (path, miss))
        n = 0
        for x in r:
            n += 1
            if x["oi"] == "" or x["close"] == "":
                raise SystemExit("STOPPED: empty close or OI in %s" % path)
            leg = legs.setdefault((x["underlying"], x["expiry"], x["strike"], x["opt"]), {})
            t, v = epoch(x["ts_utc"]), (x["close"], int(float(x["oi"])), float(x["volume"] or 0))
            if t in leg:
                if leg[t] != v:
                    raise SystemExit("STOPPED: two different bars for one leg and minute in %s" % path)
                same += 1
            leg[t] = v
    out, days, mins = 0, set(), moments(part)
    for (u, e, k, o), bars in sorted(legs.items()):
        count_copies(bars, rank_of, tally)
        for asof, t, c, oi, tr in cut_leg(bars, mins):
            w.writerow([u, iso(asof), e, k, o, iso(t), c, oi, "fyers_expired", iso(tr) if tr is not None else ""])
            days.add((asof + 19800) // 86400)
            out += 1
    return n, len(legs), same, len(days), out


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def same_as_first(path):
    """True / False: the rows without trade_ts against the first cut; None if the first cut is not here."""
    old = os.path.join(FIRST, os.path.basename(path))
    if not os.path.exists(old):
        return None
    with gzip.open(path, "rt", newline="") as a, gzip.open(old, "rt", newline="") as b:
        for x, y in itertools.zip_longest(a, b):
            if x is None or y is None or x.rstrip("\n").rpartition(",")[0] != y.rstrip("\n"):
                return False
    return True


def main():
    if not os.path.exists(os.path.join(SRC, "MANIFEST.txt")):
        raise SystemExit("STOPPED: no %s/MANIFEST.txt; run data1_pull.py first" % SRC)
    os.makedirs(OUT, exist_ok=True)
    firsts = []
    total, made, nfiles, tallies = {}, [], 0, {}
    for part in TABLE:
        for name in ("NIFTY", "SENSEX"):
            files = sorted(glob.glob(os.path.join(SRC, part, name, "*.csv.gz")))
            if not files:
                raise SystemExit("STOPPED: nothing pulled for part %s %s" % (part, name))
            path = os.path.join(OUT, "%s_%s.csv.gz" % (part, name))
            bars = legs = same = rows = 0
            rank_for, tally = ranks(files), tallies.setdefault((part[0], name), {})
            with gzip.open(path, "wt", newline="") as g:
                w = csv.writer(g, lineterminator="\n")
                w.writerow(COLS)
                for p in files:
                    with open(p[:-len(".csv.gz")] + ".json") as f:
                        want = json.load(f)["rows"]
                    n, l, s, d, o = cut_file(p, part, w, rank_for(os.path.basename(p)[:10]), tally)
                    if n != want:
                        raise SystemExit("STOPPED: %s holds %d bars, the pull recorded %d" % (p, n, want))
                    bars, legs, same, rows, nfiles = bars + n, legs + l, same + s, rows + o, nfiles + 1
            total[TABLE[part]] = total.get(TABLE[part], 0) + rows
            made.append("%s  %s  rows %d" % (sha(path), os.path.basename(path), rows))
            print("%-3s %-6s files %d  bars %d  legs %d  repeated %d  rows %d" % (part, name, len(files), bars, legs, same, rows), flush=True)
            first = same_as_first(path)
            if first is False:
                raise SystemExit("STOPPED: %s differs from the first cut in more than the new column" % path)
            firsts.append(first)
    for t, n in total.items():
        print("%s  rows %d" % (t, n))
    print("first cut: %s" % ("every row the same, only trade_ts added" if all(firsts) else "not here, not compared"))
    print("\nCOPIED BARS (no volume). part, index, rank: bars, share with no volume, and on those: price changed, OI changed")
    for (p, name), tally in sorted(tallies.items()):
        for rank in ("front", "next", "month-end"):
            if rank in tally:
                n, z, zp, dc, do = tally[rank]
                print("%s %-6s %-9s %9d  %5.1f %%   price %d of %d   OI %d of %d" % (p, name, rank, n, 100 * z / n, dc, zp, do, zp))
    with open(os.path.join(OUT, "MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(made) + "\n")
    print("CUT COMPLETE  files read %d  manifest sha256 %s" % (nfiles, sha(os.path.join(OUT, "MANIFEST.txt"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
