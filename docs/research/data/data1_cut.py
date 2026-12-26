#!/usr/bin/env python3
"""MR-DATA DATA1: cuts the pulled 1-minute bars to the rows the R6 tables take (plan section 4).

Run on the Local PC FROM C:\\fyers_test after data1_pull.py says RESULT COMPLETE.
Reads data1_pull_out\\, writes data1_cut_out\\. Local files only; touches no database and no network.

One row = one leg at one moment: the last bar FINISHED by that moment, on the same day.
  asof_ts  the moment the row speaks for      bar_ts  the start (UTC) of the bar used; bar_ts + 1 minute <= asof_ts
Moments: every 5-minute mark 09:20 to 15:10 IST, and 15:30 (the session's last reading).
Parts A and B also take the minutes 3 before, 1 before and 1 after the twelve half-hour marks 09:30 to 15:00 (gate G1).
A leg that has not traded yet that day has no row. Nothing is carried from one day to the next here.
"""
import bisect
import csv
import glob
import gzip
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone

SRC, OUT = "data1_pull_out", "data1_cut_out"
IST = timezone(timedelta(hours=5, minutes=30))
COLS = ["underlying", "asof_ts", "expiry_date", "strike", "option_type", "bar_ts", "close", "oi", "source"]
NEED = ["underlying", "expiry", "strike", "opt", "ts_utc", "close", "oi"]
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
    """bars: {start: (close, oi)} of one leg. Yields (asof, start, close, oi)."""
    days = {}
    for t in sorted(bars):
        days.setdefault((t + 19800) // 86400, []).append(t)
    for d, ts in days.items():
        base = d * 86400 - 19800            # 00:00 IST of that day, as UTC seconds
        for m in mins:
            asof = base + m * 60
            i = bisect.bisect_right(ts, asof - 60) - 1
            if i >= 0:
                yield (asof, ts[i]) + bars[ts[i]]


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S+00")


def cut_file(path, part, w):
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
            t, v = epoch(x["ts_utc"]), (x["close"], int(float(x["oi"])))
            if t in leg:
                if leg[t] != v:
                    raise SystemExit("STOPPED: two different bars for one leg and minute in %s" % path)
                same += 1
            leg[t] = v
    out, days, mins = 0, set(), moments(part)
    for (u, e, k, o), bars in sorted(legs.items()):
        for asof, t, c, oi in cut_leg(bars, mins):
            w.writerow([u, iso(asof), e, k, o, iso(t), c, oi, "fyers_expired"])
            days.add((asof + 19800) // 86400)
            out += 1
    return n, len(legs), same, len(days), out


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    if not os.path.exists(os.path.join(SRC, "MANIFEST.txt")):
        raise SystemExit("STOPPED: no %s/MANIFEST.txt; run data1_pull.py first" % SRC)
    os.makedirs(OUT, exist_ok=True)
    total, made, nfiles = {}, [], 0
    for part in TABLE:
        for name in ("NIFTY", "SENSEX"):
            files = sorted(glob.glob(os.path.join(SRC, part, name, "*.csv.gz")))
            if not files:
                raise SystemExit("STOPPED: nothing pulled for part %s %s" % (part, name))
            path = os.path.join(OUT, "%s_%s.csv.gz" % (part, name))
            bars = legs = same = rows = 0
            with gzip.open(path, "wt", newline="") as g:
                w = csv.writer(g, lineterminator="\n")
                w.writerow(COLS)
                for p in files:
                    with open(p[:-len(".csv.gz")] + ".json") as f:
                        want = json.load(f)["rows"]
                    n, l, s, d, o = cut_file(p, part, w)
                    if n != want:
                        raise SystemExit("STOPPED: %s holds %d bars, the pull recorded %d" % (p, n, want))
                    bars, legs, same, rows, nfiles = bars + n, legs + l, same + s, rows + o, nfiles + 1
            total[TABLE[part]] = total.get(TABLE[part], 0) + rows
            made.append("%s  %s  rows %d" % (sha(path), os.path.basename(path), rows))
            print("%-3s %-6s files %d  bars %d  legs %d  repeated %d  rows %d" % (part, name, len(files), bars, legs, same, rows), flush=True)
    for t, n in total.items():
        print("%s  rows %d" % (t, n))
    with open(os.path.join(OUT, "MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(made) + "\n")
    print("CUT COMPLETE  files read %d  manifest sha256 %s" % (nfiles, sha(os.path.join(OUT, "MANIFEST.txt"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
