#!/usr/bin/env python3
"""MR-DATA gate G1b (plan sections 5 and 9): the older vendor (hist_option_bars_1m) against the pulled Fyers bars, the four weeks of part B:
16 to 20 Jun, 15 to 19 Sep, 15 to 19 Dec 2025, 9 to 13 Mar 2026. Both indices, front and next. Box, read-only (merdian_ro). Nothing is written.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_g1b.py NIFTY )      and the same with SENSEX

Written before any comparison was run. CORRECTED 26 Dec 2026, night: the first runs (sha256 9c287939...) read the older vendor only up to that
day's next expiry, so an expiry that became "next" during the week had no carried readings on that side. That was against the definition of
`reading` below, which has not changed. Definitions:
  cell       one index, day and expiry. Front and next = the two nearest expiries the pull holds that day
  marks      every five minutes 09:20 to 15:10 (to 15:00 for the expiring contract); half-hour marks 09:30 to 15:00, twelve
  clock      the older vendor's label is IST written as UTC, second 59: label 10:04:59 is the minute that starts 10:04. A bar is used at a mark
             only if its minute is over by then. This vendor has no bar for a minute without a trade, so its bar time is its trade time
  reading    as G1a, for both vendors alike: last finished bar that day; else the last reading of an earlier session of the same week; else 0.
             All legs either vendor holds, so a leg one of them lacks counts in full
  leg_pct    sum of |older - Fyers| open interest over legs and marks / sum of Fyers open interest. Line 1.0 % front, 1.5 % next
  ce, pe     median over the marks of |difference of the side's total| / Fyers total. Line 0.3 % each
  at < m3    leg_pct at the half-hour marks below the same with the Fyers bars of three minutes earlier
  judged     these three are not judged on an expiry's first pulled day (nothing to carry): shown with n/j
  minute     at each half-hour mark, legs with a trade in that very minute at both vendors (and a Fyers reading one minute earlier). Sum of
             |older - Fyers| over them, for price and for open interest: at the same minute it must be below both the Fyers reading one minute
             earlier and the one a minute later. Tested with 100 leg readings or more over 8 marks or more; needs no carry, so every day counts.
             A smaller cell is NOT TESTED: neither pass nor fail
  control    the same marks against Fyers' NEXT session: leg_pct must miss its line. Blank on the last day of a week and on the expiry day
  shown      leg_pct before 10:00 and from 10:00; share of the minute test's readings with exactly equal price, and with equal open interest;
             share of Fyers open interest on legs the older vendor never shows (absent)
Verdict for each index and rank: FAIL if any judged cell misses a line, any tested cell misses the minute test, or a control does not miss;
NOT PROVEN if fewer than half of the cells are tested; else PASS.
"""
import os
import sys
from collections import defaultdict
from datetime import date, timedelta
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data1_g3_own import day_bars  # noqa: E402

WEEKS = (date(2025, 6, 16), date(2025, 9, 15), date(2025, 12, 15), date(2026, 3, 9))
MARKS, HALF = range(560, 911, 5), range(570, 901, 30)
MIN_READINGS, MIN_MARKS, LEG_LINE, SIDE_LINE = 100, 8, {"front": 1.0, "next": 1.5}, 0.3
OLD = ("select expiry_date::text as expiry_date, strike::text as strike, option_type, string_agg((extract(epoch from bar_ts)::bigint % 86400 / 60)::text || '|' || close::text || '|' || oi::text, ' ') "
       "as readings from public.hist_option_bars_1m where instrument_id = (select id from public.instruments where symbol = '{sym}') and trade_date = date '{day}' "
       "and bar_ts >= '{day} 09:15:00+00' and bar_ts < '{day} 15:30:00+00' and expiry_date between date '{day}' and date '{last}' group by 1, 2, 3")


def old_bars(read, sym, day, last):
    """{(expiry, strike, type): [(start minute, close, open interest), in order]}"""
    out = {}
    for r in read(OLD.format(sym=sym, day=day, last=last)):
        out[(r["expiry_date"], float(r["strike"]), r["option_type"])] = sorted((int(m), float(c), int(float(q))) for m, c, q in (x.split("|") for x in r["readings"].split(" ")))
    return out


def at_marks(bars, marks):
    """{mark: (close, open interest, start minute)} of the last bar whose minute is over by the mark."""
    out, i, n = {}, 0, len(bars)
    for m in marks:
        while i < n and bars[i][0] + 1 <= m:
            i += 1
        if i:
            out[m] = (bars[i - 1][1], bars[i - 1][2], bars[i - 1][0])
    return out


def cell(day, expiry, rank, fy, old, carry_f, carry_o, nxt, first):
    """One day and expiry. fy, nxt: Fyers readings that day and the next session; old: the older vendor's at the marks."""
    legs = sorted({k for src in (fy, old, carry_f, carry_o) for k in src if k[0] == expiry})
    marks = [m for m in MARKS if expiry != day or m <= 900]
    oi = lambda src, k, m, base: src[k][m][1] if k in src and m in src[k] else base.get(k, 0)
    err, tot, side = defaultdict(float), defaultdict(float), defaultdict(list)
    absent = ctl = ctl_tot = 0.0
    for m in marks:
        sums = {"CE": [0, 0], "PE": [0, 0]}
        for k in legs:
            a, b = oi(old, k, m, carry_o), oi(fy, k, m, carry_f)
            d, part = abs(a - b), "before" if m < 600 else "from"
            err["all"] += d; tot["all"] += b; err[part] += d; tot[part] += b
            sums[k[2]][0] += a; sums[k[2]][1] += b
            if k not in old and k not in carry_o:
                absent += b
            if m in HALF:
                err["at"] += d
                err["m3"] += abs(a - oi(fy, k, m - 3, carry_f)); tot["half"] += b
            if nxt is not None:
                ctl += abs(a - oi(nxt, k, m, carry_f)); ctl_tot += b
        for o, (a, b) in sums.items():
            side[o].append(abs(a - b) / b if b else float(a > 0))
    pct = lambda a, b: 100.0 * a / b if b else (100.0 if a else 0.0)
    c = {"day": day, "rank": rank, "expiry": expiry, "legs": len(legs), "leg": pct(err["all"], tot["all"]), "ce": 100 * median(side["CE"]), "pe": 100 * median(side["PE"]),
         "at": pct(err["at"], tot["half"]), "m3": pct(err["m3"], tot["half"]), "ctl": pct(ctl, ctl_tot) if nxt is not None else None, "before": pct(err["before"], tot["before"]),
         "from": pct(err["from"], tot["from"]), "absent": pct(absent, tot["all"]), "judged": not first}
    c["ok"] = c["leg"] <= LEG_LINE[rank] and c["ce"] <= SIDE_LINE and c["pe"] <= SIDE_LINE and c["at"] < c["m3"]
    used, seen, e, same = 0, set(), defaultdict(float), [0, 0]
    for m in HALF:
        if expiry == day and m > 900:
            continue
        for k in legs:
            a, f = old.get(k, {}).get(m), fy.get(k, {})
            if a is None or a[2] != m - 1 or m not in f or f[m][2] != m - 1 or m - 1 not in f or m + 1 not in f:
                continue
            used += 1; seen.add(m); same[0] += a[0] == f[m][0]; same[1] += a[1] == f[m][1]
            for name, x in (("now", m), ("before", m - 1), ("after", m + 1)):
                e["p " + name] += abs(a[0] - f[x][0]); e["q " + name] += abs(a[1] - f[x][1])
    c.update(used=used, marks=len(seen), tested=used >= MIN_READINGS and len(seen) >= MIN_MARKS, same_p=pct(same[0], used), same_q=pct(same[1], used), e=e)
    c["minute"] = all(e[x + " now"] < e[x + y] for x in "pq" for y in (" before", " after"))
    return c


def main(read, sym, weeks=WEEKS, out=print):
    cells = []
    for monday in weeks:
        days = [(monday + timedelta(n)).isoformat() for n in range(5)]
        fy = {d: day_bars(read, d, sym, tests=True) for d in days}
        days = [d for d in days if fy[d]]
        carry_f, carry_o, shown = {}, {}, set()
        for i, d in enumerate(days):
            pair = sorted({k[0] for k in fy[d] if k[0] >= d})[:2]
            held = {k[0] for k in fy[d]}                       # every expiry the pull holds, so that a later "next" is carried for this vendor too
            raw = old_bars(read, sym, d, max(k[0] for k in fy[d]))
            extra = sorted({k[0] for k in raw if k[0] <= pair[-1]} - set(pair))
            raw = {k: v for k, v in raw.items() if k[0] in held}
            if extra:
                out("%s  the older vendor also holds %s, which the pull does not" % (d, ", ".join(extra)))
            old = {k: at_marks(v, MARKS) for k, v in raw.items() if k[0] in pair}
            old = {k: v for k, v in old.items() if v}
            for rank, e in zip(("front", "next"), pair):
                nxt = fy[days[i + 1]] if i + 1 < len(days) and e != d else None
                cells.append(cell(d, e, rank, fy[d], old, carry_f, carry_o, nxt, e not in shown))
            for k, v in fy[d].items():
                carry_f[k] = v[max(v)][1]
                shown.add(k[0])
            for k, v in raw.items():
                carry_o[k] = v[-1][2]
    out("day         rank   expiry      legs   leg %   CE %   PE %  | at %    m3 %   ctl %  | <10:00  >=10:00  absent %  OI lines")
    for c in cells:
        out("%s  %-5s  %s  %4d  %6.3f %6.3f %6.3f  | %6.3f %6.3f %s  | %6.3f  %7.3f  %8.3f  %s" % (c["day"], c["rank"], c["expiry"], c["legs"], c["leg"], c["ce"], c["pe"], c["at"], c["m3"],
            "   -  " if c["ctl"] is None else "%6.2f" % c["ctl"], c["before"], c["from"], c["absent"], ("pass" if c["ok"] else "FAIL") if c["judged"] else "n/j"))
    out("\nMINUTE TEST: sum of differences, minute before / same / after\nday         rank   used marks  price                          open interest                        equal price  equal OI")
    for c in cells:
        e = c["e"]
        out("%s  %-5s  %4d  %2d  %9.1f %9.1f %9.1f  %11.0f %11.0f %11.0f  %7.1f %%  %7.1f %%  %s" % (c["day"], c["rank"], c["used"], c["marks"], e["p before"], e["p now"], e["p after"], e["q before"],
            e["q now"], e["q after"], c["same_p"], c["same_q"], ("pass" if c["minute"] else "FAIL") if c["tested"] else "not tested"))
    res = {}
    for rank in ("front", "next"):
        x = [c for c in cells if c["rank"] == rank]
        j, t, k = [c for c in x if c["judged"]], [c for c in x if c["tested"]], [c for c in x if c["ctl"] is not None]
        missed = sum(c["ctl"] > LEG_LINE[rank] for c in k)
        good = j and all(c["ok"] for c in j) and all(c["minute"] for c in t) and k and missed == len(k)
        res[rank] = "FAIL" if not good else "NOT PROVEN" if 2 * len(t) < len(x) else "PASS"
        out("G1b %s %-5s  OI lines %d of %d judged cells  minute test %d of %d tested, %d cells  control misses on %d of %d  %s" % (
            sym, rank, sum(c["ok"] for c in j), len(j), sum(c["minute"] for c in t), len(t), len(x), missed, len(k), res[rank]))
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
