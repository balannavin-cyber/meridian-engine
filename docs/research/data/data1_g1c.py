#!/usr/bin/env python3
"""MR-DATA gate G1c (plan section 14.2, accepted by the engine 27 Dec 2026): the older vendor (hist_option_bars_1m) against Fyers, NIFTY, front and
next, four weeks not compared before: 19 to 23 May, 18 to 22 Aug, 10 to 14 Nov 2025, 19 to 23 Jan 2026. Box, read-only. Nothing is written.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_g1c.py )

Written before any comparison of these weeks. Every definition of data1_g1b.py holds and its code is used, except these:
  one-sided  a leg the older vendor lacks counts in full. A leg Fyers lacks (no reading that day or earlier in the week) is taken out of both sides,
             counted, and named
  cap        such legs hold over 2 % of the older vendor's open interest, call side or put side, summed over the marks: the cell is NOT TESTED
  lead       a reading of the minute test whose older open interest is not Fyers' at that minute but equals Fyers' one minute LATER, while Fyers
             shows the same figure at the minute and one before. Leads leave the three open-interest sums and are counted. Price is not touched
  minute     as G1b, on what is left; and a cell with leads on over 2 % of its readings misses it
  behind     shown only: the older figure equals Fyers' one minute EARLIER and not the present one. It stays a difference
Said here because section 14.2 leaves it open, before any comparison:
  - a cell NOT TESTED by the cap has no part in the verdict: neither in the lines, nor in the minute test, nor in the control
  - "tested" = under the cap and with 100 readings over 8 marks. Fewer than half of an index and rank's cells tested: NOT PROVEN
  - engine's addition (C): the share of leads is given for each cell, for each rank and overall, of all readings of the minute test
Verdict for front and next apart: FAIL if a judged cell misses a line, a tested cell misses the minute test, or a control does not miss; else NOT PROVEN
if fewer than half are tested; else PASS.
"""
import os
import sys
from collections import defaultdict
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_g1b as G  # noqa: E402

WEEKS = (date(2025, 5, 19), date(2025, 8, 18), date(2025, 11, 10), date(2026, 1, 19))
CAP, LEADS = 2.0, 2.0


def one_sided(day, expiry, fy, old, carry_f, carry_o):
    """old and carry_o without the legs Fyers never shows; those legs with their mean open interest; their share of each side in %."""
    lone = sorted({k for s in (old, carry_o) for k in s if k[0] == expiry and k not in fy and k not in carry_f})
    marks = [m for m in G.MARKS if expiry != day or m <= 900]
    tot, gone, mean = defaultdict(float), defaultdict(float), {}
    for k in {k for s in (old, carry_o) for k in s if k[0] == expiry}:
        x = sum(old[k][m][1] if k in old and m in old[k] else carry_o.get(k, 0) for m in marks)
        tot[k[2]] += x
        if k in lone:
            gone[k[2]] += x
            mean[k] = x / len(marks)
    cut = lambda s: {k: v for k, v in s.items() if k not in mean}
    return cut(old), cut(carry_o), mean, {o: 100.0 * gone[o] / tot[o] if tot[o] else 0.0 for o in ("CE", "PE")}


def minute_test(day, expiry, fy, old):
    e, used, seen, n = defaultdict(float), 0, set(), defaultdict(int)
    for m in G.HALF:
        for k in sorted(k for k in old if k[0] == expiry):
            a, f = old[k].get(m), fy.get(k, {})
            if a is None or a[2] != m - 1 or m not in f or f[m][2] != m - 1 or m - 1 not in f or m + 1 not in f:
                continue
            used += 1
            seen.add(m)
            q, before, now, after = a[1], f[m - 1][1], f[m][1], f[m + 1][1]
            for name, x in (("now", m), ("before", m - 1), ("after", m + 1)):
                e["p " + name] += abs(a[0] - f[x][0])
            n["same p"] += a[0] == f[m][0]
            n["same q"] += q == now
            n["behind"] += q != now and q == before
            if q != now and q == after and now == before:
                n["leads"] += 1
                continue
            for name, x in (("now", now), ("before", before), ("after", after)):
                e["q " + name] += abs(q - x)
    ok = all(e[x + " now"] < e[x + y] for x in "pq" for y in (" before", " after")) and n["leads"] <= LEADS / 100.0 * used
    return {"e": e, "used": used, "marks": len(seen), "n": n, "minute": ok, "enough": used >= G.MIN_READINGS and len(seen) >= G.MIN_MARKS}


def main(read, weeks=WEEKS, out=print):
    cells, named = [], defaultdict(list)
    for monday in weeks:
        days = [(monday + timedelta(n)).isoformat() for n in range(5)]
        fy = {d: G.day_bars(read, d, "NIFTY", tests=True) for d in days}
        absent = [d for d in days if not fy[d]]
        if absent:
            out("no Fyers rows on %s" % ", ".join(absent))
        days = [d for d in days if fy[d]]
        carry_f, carry_o, shown = {}, {}, set()
        for i, d in enumerate(days):
            held = {k[0] for k in fy[d]}
            pair = sorted(e for e in held if e >= d)[:2]
            raw = G.old_bars(read, "NIFTY", d, max(held))
            extra = sorted({k[0] for k in raw if k[0] <= pair[-1]} - set(pair))
            if extra:
                out("%s  the older vendor also holds %s, which the pull does not" % (d, ", ".join(extra)))
            raw = {k: v for k, v in raw.items() if k[0] in held}
            old = {k: v for k, v in ((k, G.at_marks(v, G.MARKS)) for k, v in raw.items() if k[0] in pair) if v}
            for rank, e in zip(("front", "next"), pair):
                nxt = fy[days[i + 1]] if i + 1 < len(days) and e != d else None
                o2, c2, lone, share = one_sided(d, e, fy[d], old, carry_f, carry_o)
                c = G.cell(d, e, rank, fy[d], o2, carry_f, c2, nxt, e not in shown)
                c.update(minute_test(d, e, fy[d], o2), lone=len(lone), share=share, capped=max(share.values()) > CAP)
                c["tested"] = c["enough"] and not c["capped"]
                for k, v in lone.items():
                    named[(e, k[1], k[2])].append("%s (%.0f)" % (d, v))
                cells.append(c)
            for k, v in fy[d].items():
                carry_f[k] = v[max(v)][1]
                shown.add(k[0])
            for k, v in raw.items():
                carry_o[k] = v[-1][2]
    out("SCOPE: NIFTY, front and next, 19 to 23 May, 18 to 22 Aug, 10 to 14 Nov 2025, 19 to 23 Jan 2026. The older vendor against Fyers, one-sided.")
    out("\nday         rank   expiry      legs   leg %   CE %   PE %  | at %    m3 %   ctl %  | <10:00  >=10:00  older lacks %  | Fyers lacks: legs, CE %, PE %   OI lines")
    for c in cells:
        out("%s  %-5s  %s  %4d  %6.3f %6.3f %6.3f  | %6.3f %6.3f %s  | %6.3f  %7.3f  %13.3f  | %4d %6.3f %6.3f   %s" % (
            c["day"], c["rank"], c["expiry"], c["legs"], c["leg"], c["ce"], c["pe"], c["at"], c["m3"], "   -  " if c["ctl"] is None else "%6.2f" % c["ctl"], c["before"], c["from"], c["absent"],
            c["lone"], c["share"]["CE"], c["share"]["PE"], "NOT TESTED, over the cap" if c["capped"] else "n/j" if not c["judged"] else "pass" if c["ok"] else "FAIL"))
    out("\nMINUTE TEST: sum of differences, minute before / same / after, leads left out of open interest")
    out("day         rank   used marks  price                          open interest                       equal price  equal OI   leads          behind")
    pct = lambda a, b: 100.0 * a / b if b else 0.0
    for c in cells:
        e, n, u = c["e"], c["n"], c["used"]
        out("%s  %-5s  %4d  %2d  %9.1f %9.1f %9.1f  %11.0f %11.0f %11.0f  %7.1f %%  %7.1f %%   %3d %6.2f %%   %3d   %s" % (
            c["day"], c["rank"], u, c["marks"], e["p before"], e["p now"], e["p after"], e["q before"], e["q now"], e["q after"], pct(n["same p"], u), pct(n["same q"], u),
            n["leads"], pct(n["leads"], u), n["behind"], "not tested" if not c["tested"] else "pass" if c["minute"] else "FAIL"))
    out("\nCONTRACTS FYERS DOES NOT SHOW, taken out, with the older vendor's mean open interest: %s" % ("none" if not named else ""))
    for (e, k, o), v in sorted(named.items()):
        out("   %s %7.0f %s   %s" % (e, k, o, ", ".join(v)))
    out("")
    res = {}
    for rank in ("front", "next", "both"):
        x = [c for c in cells if rank in (c["rank"], "both")]
        a, b, u = sum(c["n"]["leads"] for c in x), sum(c["n"]["behind"] for c in x), sum(c["used"] for c in x)
        out("LEADS %-5s  %d of %d readings, %.3f %%   behind %d, %.3f %%" % (rank, a, u, pct(a, u), b, pct(b, u)))
    for rank in ("front", "next"):
        x = [c for c in cells if c["rank"] == rank]
        y = [c for c in x if not c["capped"]]
        j, t, k = [c for c in y if c["judged"]], [c for c in y if c["tested"]], [c for c in y if c["ctl"] is not None]
        missed = sum(c["ctl"] > G.LEG_LINE[rank] for c in k)
        bad = any(not c["ok"] for c in j) or any(not c["minute"] for c in t) or missed != len(k)
        res[rank] = "FAIL" if bad else "NOT PROVEN" if not x or not j or not k or 2 * len(t) < len(x) else "PASS"
        out("G1c NIFTY %-5s  OI lines %d of %d judged cells  minute test %d of %d tested, %d cells  over the cap %d  control misses on %d of %d  %s" % (
            rank, sum(c["ok"] for c in j), len(j), sum(c["minute"] for c in t), len(t), len(x), len(x) - len(y), missed, len(k), res[rank]))
    return res


if __name__ == "__main__":
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        main(gate.read)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
