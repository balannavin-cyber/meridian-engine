#!/usr/bin/env python3
"""MR-DATA gate SP1, the older year's spot source (plan section 15.1): hist_spot_bars_1m against Fyers' own index candles. Box, read-only.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_spot.py docs/research/data/spot_fyers.csv.gz )

Written before any comparison. NIFTY and SENSEX have separate verdicts. 1 Apr 2025 to 27 Mar 2026; the reserve begins on 30 Mar.
WHAT SPOT DOES in the rebuilt series: it sets the 5 % band and the Crore scale, picks the strikes of the forward (0.4 %) and centres the walls' window. It
is not the forward. An error of x % moves gross, net and DEX by about x % and a band edge by x %.
  mark      every five minutes 09:20 to 15:10, 71 a day
  stored    the reading the rebuild uses: the last bar whose minute is over by the mark, begun no more than 5 minutes before it. The table's label is IST
            written as UTC, so its minute of the day is the start minute
  Fyers     the close of the bar that begins exactly one minute before the mark (true UTC start, turned into IST by the pull)
  gap       |stored - Fyers| / Fyers, in %
SCALES. The index moves about 9 points in a minute (0.037 %) and about 1.2 in a second (0.005 %). Two copies of one index can close a minute on
values a second or two apart, no more
  day line  the day's median gap is at most 0.010 % (2.5 points at 25,000), on 98 % of judged days
  mark line the gap is at most 0.040 % (one minute's move) on 99 % of all judged marks
  clock     on every judged day the sum of gaps is smaller against Fyers' bar of the mark than against the one a minute earlier and a minute later
  coverage  the engine's line: a stored reading on 90 % of marks on 90 % of the days Fyers has. A mark without one stays blank in the rebuild
  control   the same marks against Fyers' next session must miss the day line and the mark line
  judged    a day with 30 marks or more that both sides hold. Muhurat (21 Oct 2025) is shown, not judged. Days only one side has are named
Verdict: NO VERDICT if the control does not miss; FAIL if a line or the clock is missed; INCONCLUSIVE if coverage is missed or over 5 % of Fyers' days
cannot be judged; else PASS. EVERY day over the day line, or missing the clock, is named, also on a PASS, and the rebuild leaves such a day out until the
engine has seen it.
Shown, not judged: share of marks with exactly the same value; the largest gap of each month; minutes for which the table holds more than one bar.
"""
import csv
import gzip
import os
import sys
from collections import defaultdict
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MARKS = range(560, 911, 5)
OLD, NEED, DAY_LINE, MARK_LINE = 5, 30, 0.010, 0.040
SHOWN = {"2025-10-21"}
SPOT = ("select string_agg((extract(epoch from bar_ts)::bigint % 86400 / 60)::text || '|' || close::text, ' ' order by bar_ts) as px from public.hist_spot_bars_1m "
        "where instrument_id = (select id from public.instruments where symbol = '{sym}') and bar_ts >= '{day} 09:10:00+00' and bar_ts < '{day} 15:11:00+00'")


def reference(path):
    """{index: {day: {start minute: close}}}"""
    out = {"NIFTY": defaultdict(dict), "SENSEX": defaultdict(dict)}
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            if not "2025-04-01" <= r["day"] <= "2026-03-27":
                raise SystemExit("STOPPED: %s is outside the older year" % r["day"])
            out[r["underlying"]][r["day"]][int(r["minute"])] = float(r["close"])
    return out


def stored_at(px, mark):
    got = [c for m, c in px if mark - OLD <= m <= mark - 1]
    return got[-1] if got else None


def one_day(px, fy, nxt):
    """The day's figures. px: [(start minute, close)] in order; fy, nxt: Fyers' closes by start minute, that day and the next session."""
    g = lambda a, b: 100.0 * abs(a - b) / b
    r = {"gaps": [], "ctl": [], "same": 0, "before": 0.0, "now": 0.0, "after": 0.0, "fyers": 0, "stored": 0}
    for m in MARKS:
        s, f = stored_at(px, m), fy.get(m - 1)
        r["fyers"] += f is not None
        r["stored"] += f is not None and s is not None
        if s is None or f is None:
            continue
        r["gaps"].append(g(s, f))
        r["same"] += abs(s - f) < 0.005
        if m - 2 in fy and m in fy:
            r["before"] += g(s, fy[m - 2]); r["now"] += g(s, f); r["after"] += g(s, fy[m])
        if nxt and m - 1 in nxt:
            r["ctl"].append(g(s, nxt[m - 1]))
    r["clock"] = r["now"] < r["before"] and r["now"] < r["after"]
    return r


def main(read, ref, out=print):
    res = {}
    for sym in ("NIFTY", "SENSEX"):
        days, got, twice = sorted(ref[sym]), {}, 0
        for i, d in enumerate(days):
            px = [(int(m), float(c)) for m, c in (x.split("|") for x in ((read(SPOT.format(sym=sym, day=d)) or [{}])[0].get("px") or "").split())]
            twice += len(px) - len({m for m, _ in px})
            got[d] = one_day(px, ref[sym][d], ref[sym][days[i + 1]] if i + 1 < len(days) else None)
        judged = [d for d in days if len(got[d]["gaps"]) >= NEED and d not in SHOWN]
        out("\nSP1 %s  days at Fyers %d, judged %d.  Minutes with more than one stored bar: %d" % (sym, len(days), len(judged), twice))
        for d in sorted(set(days) - set(judged)):
            x = got[d]["gaps"]
            out("   not judged: %s  marks both hold %d%s" % (d, len(x), "  median gap %.4f %%" % median(x) if x else "  NO STORED SPOT"))
        if not judged:
            res[sym] = "INCONCLUSIVE"
            out("SP1 %s  INCONCLUSIVE: no day to judge" % sym)
            continue
        out("month     days  marks  median %   largest %   same value")
        for mon in sorted({d[:7] for d in judged}):
            x = [d for d in judged if d[:7] == mon]
            y = [v for d in x for v in got[d]["gaps"]]
            out("%s   %4d  %5d   %7.4f   %9.4f   %6.2f %%" % (mon, len(x), len(y), median(y), max(y), 100.0 * sum(got[d]["same"] for d in x) / len(y)))
        wide = [d for d in judged if median(got[d]["gaps"]) > DAY_LINE]
        late = [d for d in judged if not got[d]["clock"]]
        for d in sorted(set(wide) | set(late)):
            r = got[d]
            out("   NAMED: %s  median %.4f %%  sums, minute before %.3f / same %.3f / after %.3f%s%s" % (d, median(r["gaps"]), r["before"], r["now"], r["after"], "  over the day line" if d in wide else "", "  misses the clock" if d in late else ""))
        gaps, ctl = [v for d in judged for v in got[d]["gaps"]], [v for d in judged for v in got[d]["ctl"]]
        ctl_days = [median(got[d]["ctl"]) for d in judged if got[d]["ctl"]]
        inside = lambda x: 100.0 * sum(v <= MARK_LINE for v in x) / len(x) if x else 0.0
        day_ok = 100.0 * (len(judged) - len(wide)) / len(judged)
        full = [d for d in days if d not in SHOWN]
        cover = 100.0 * sum(got[d]["stored"] >= 0.9 * len(MARKS) for d in full) / len(full)
        misses = bool(ctl_days) and 100.0 * sum(v <= DAY_LINE for v in ctl_days) / len(ctl_days) < 98.0 and inside(ctl) < 99.0
        bad = ["day line"] * (day_ok < 98.0) + ["mark line"] * (inside(gaps) < 99.0) + ["clock"] * bool(late)
        opened = ["coverage"] * (cover < 90.0) + ["days not judged"] * (len(full) - len(judged) > 0.05 * len(full))
        res[sym] = "NO VERDICT" if not misses else "FAIL" if bad else "INCONCLUSIVE" if opened else "PASS"
        out("SP1 %s  days within %.3f %%: %.2f %% (98)   marks within %.3f %%: %.2f %% (99) of %d   clock %d of %d days   coverage %.2f %% of days (90)   control: marks inside %.2f %%, %s   %s%s" % (
            sym, DAY_LINE, day_ok, MARK_LINE, inside(gaps), len(gaps), len(judged) - len(late), len(judged), cover, inside(ctl), "MISSES" if misses else "NO MISS", res[sym],
            "   missed or open: " + ", ".join(bad + opened) if bad + opened else ""))
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("give the path of spot_fyers.csv.gz")
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        main(gate.read, reference(sys.argv[1]))
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
