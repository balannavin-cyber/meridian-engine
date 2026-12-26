#!/usr/bin/env python3
"""MR-DATA gate G5, volatility (plan section 5, legs by section 9): our solve on the Fyers bars' last trades against THE SAME solve on the
quote mids we stored at the same run. NIFTY, October 2026, front and next. Box, read-only (merdian_ro). Nothing is written.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_g5.py )

Written before any comparison was run; confirmed by the engine on 26 Dec 2026 with two additions (a, b), written in before the run. Both sides go through one function, data1_solve.solve_mark; only the prices differ. No vendor figure
(IV, gamma, delta, forward) is read. Definitions:
  run        a stored chain within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 for the expiring contract); 5 to 30 Oct, 21 Oct
             left out. 5 Oct IS judged: no open interest is used, so nothing has to be carried
  ours       last trades as plan section 9: 15 minutes, forward 5 minutes
  reference  mid of a usable quote of that run: bid > 0, ask >= bid, spread at most 5 % of the mid or 4 ticks (the expiry lane's rule). Every
             usable mid counts as fresh; the same THIN rules apply. Strikes within 6 % of spot
  spot       the stored run's, on both sides; it only picks the strikes for the forward
  clock      T = minutes from the mark to the contract's stop, 15:40 in October, 365-day year, the same T on both sides
  ATM IV     total volatility at the forward / sqrt(T): nearest solved strike on each side, each within 1 % of the forward, straight line
  skew       put side: IV at 0.98 x forward less ATM IV; call side: IV at 1.02 x forward less ATM IV; volatility points. Found as ATM is
  front less next   ATM IV of the front less that of the next, volatility points
  expected move     (call + put at the strike nearest the forward) / 0.798, points: the expiry lane's formula. Ours needs both legs fresh
  lines      ATM IV within 2 % (median) and within 5 % on 95 % of runs; skew, each side, within 0.5 points (median); front less next within
             0.5 points (median); expected move within 2 % (median)
  groups     front on ordinary days, front on expiry days, next (all days); each before 10:00 and from 10:00
  verdicts   ONE FOR EACH QUANTITY in each group: they are separate series. Front less next is judged with the front's groups. Skew on expiry
             days is shown and NOT JUDGED: 2 % away, the expiring option is worth about a tick, so there is nothing to measure.
             (a) This covers ONLY the expiring contract on its own expiry day. The next contract's skew on that day stays judged, in the
             group `next`. In the rebuilt series an expiring-day skew carries the label SKEW_NOT_CHECKED
  blank      a reading ours lacks while the reference has it. Never a match, in no median, counted for each quantity. Over 10 % of the runs
             that have a reference = INCONCLUSIVE. A run without a reference is counted and not judged; over 10 % = INCONCLUSIVE too
  control    the same marks with ours of the NEXT session, same contract; on the expiry day, of the session before. It must miss the ATM line
             (either half), else nothing in the group has a verdict. Each other quantity's own control is shown; where it does not miss its line
             the verdict carries WEAK CONTROL: the quantity hardly moves from day to day, so a pass says little
  forward    (b) shown, NOT judged: our forward from last trades less the forward from the quote mids, in points: median with its sign, then
             median and 95th percentile of its size, for each group
  FILLED     does not apply: every reading here comes from solved strikes only
A quantity's verdict: FAIL if its line is missed; else INCONCLUSIVE; else PASS.
"""
import math
import os
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import data1_solve as S  # noqa: E402
from data1_g3_formula import FROM, SKIP, SYMBOL, TO, minute  # noqa: E402
from data1_g3_own import day_bars  # noqa: E402

SCOPE = "SCOPE: NIFTY, front and next expiry, October 2026, Fyers bars, stored spot and quotes. Nothing else is tested here."
STOP, ROOT_2_PI, SIDE, MAX_BLANK, TICK = 940, 0.798, 0.02, 0.10, 0.05
QUOTES = ("select extract(epoch from ts)::bigint as at_s, expiry_date::text as expiry_date, max(spot)::text as spot, string_agg(strike::text || '|' || option_type || '|' || bid::text || '|' || ask::text, ' ') "
          "as quotes from public.option_chain_snapshots where symbol = '{sym}' and ts >= '{day} 09:15+05:30' and ts < '{day} 15:12+05:30' and spot > 0 and abs(strike / spot - 1) <= 0.06 "
          "and bid > 0 and ask >= bid group by 1, 2")
NAMES = ("ATM IV", "skew put", "skew call", "front-next", "exp. move")


def mids(text):
    """{(strike, type): mid} of the usable quotes."""
    out = {}
    for q in text.split(" ") if text else ():
        k, o, b, a = q.split("|")
        b, a = float(b), float(a)
        if b > 0 and a >= b and (a - b <= 0.05 * (a + b) / 2 + 1e-12 or a - b <= 4 * TICK + 1e-9):
            out[(float(k), o)] = (a + b) / 2
    return out


def readings(spot, legs, mark, expiry, day):
    """{'ATM IV', 'skew put', 'skew call' (volatility points), 'exp. move' (points)}; a missing one is None. 'blank' names a THIN rule."""
    r = S.solve_mark(spot, legs, mark)
    if r["blank"]:
        return {"blank": r["blank"]}
    F, ok, K = r["forward"], r["solved"], r["K"]
    root = math.sqrt(((date.fromisoformat(expiry) - day).days * 1440 + STOP - mark) / 525600.0)
    both = np.where(np.isfinite(r["wc"]) & np.isfinite(r["wp"]), 0.5 * (r["wc"] + r["wp"]), np.where(np.isfinite(r["wc"]), r["wc"], r["wp"]))

    def at(x):
        lo, hi = np.flatnonzero(ok & (K <= x)), np.flatnonzero(ok & (K >= x))
        if not len(lo) or not len(hi) or K[lo[-1]] < x - S.ATM_BAND * F or K[hi[0]] > x + S.ATM_BAND * F:
            return None
        i, j = lo[-1], hi[0]
        return 100.0 / root * float(both[i] if i == j else np.interp(x, [K[i], K[j]], [both[i], both[j]]))
    atm, put, call, k = at(F), at((1 - SIDE) * F), at((1 + SIDE) * F), float(K[np.argmin(np.abs(K - F))])
    pair = [legs.get((k, o)) for o in ("CE", "PE")]
    fresh = all(p and p[0] is not None and p[2] is not None and 0 < mark - p[2] <= S.FRESH_MIN for p in pair)
    return {"blank": None, "forward": F, "ATM IV": atm, "skew put": None if put is None else put - atm, "skew call": None if call is None else call - atm,
            "exp. move": (pair[0][0] + pair[1][0]) / ROOT_2_PI if fresh else None}


def day_readings(read, day):
    """{(rank, expiry, mark): (reference, ours)}, front less next added to the front."""
    bars, runs = day_bars(read, day), defaultdict(dict)
    for q in read(QUOTES.format(sym=SYMBOL, day=day)):
        m = minute(q["at_s"])
        if m is not None and 560 <= m <= 910 and q["expiry_date"] >= day.isoformat():
            runs[m][q["expiry_date"]] = q
    out = {}
    for m, by in sorted(runs.items()):
        for rank, e in zip(("front", "next"), sorted(by)):
            if e == day.isoformat() and m > 900:
                continue
            q = by[e]
            ours = {k[1:]: v[m] for k, v in bars.items() if k[0] == e and m in v}
            ref = {k: (p, 0, m - 1) for k, p in mids(q["quotes"]).items()}
            out[(rank, e, m)] = tuple(readings(q["spot"], x, m, e, day) if x else {"blank": "no price"} for x in (ref, ours))
        f, n = (next((v for (r, _, mm), v in out.items() if r == rank and mm == m), None) for rank in ("front", "next"))
        if f and n:
            for a, b in zip(f, n):
                a["front-next"] = a["ATM IV"] - b["ATM IV"] if a.get("ATM IV") is not None and b.get("ATM IV") is not None else None
    return out


def score(pairs, group):
    """pairs: [(reference, ours)]. {quantity: (verdict, reasons, text)}; the line is missed when the verdict is FAIL."""
    out = {}
    for name in NAMES:
        if name == "front-next" and group == "next":
            continue
        have = [(a[name], b.get(name)) for a, b in pairs if a.get(name) is not None]
        got = [(a, b) for a, b in have if b is not None]
        none, blank = len(pairs) - len(have), len(have) - len(got)
        tail = "compared %d, ours blank %d, no reference %d" % (len(got), blank, none)
        if not got:
            out[name] = ("INCONCLUSIVE", ["nothing to compare"], tail)
            continue
        rel = name in ("ATM IV", "exp. move")
        gap = [100 * abs(b / a - 1) if rel else abs(b - a) for a, b in got]
        med, line, bad, open_, extra = median(gap), 2.0 if rel else 0.5, [], [], ""
        if med > line:
            bad.append("median")
        if name == "ATM IV":
            five = 100.0 * sum(g <= 5.0 for g in gap) / len(gap)
            extra = ", within 5 %% on %.2f %%" % five
            if five < 95.0:
                bad.append("within 5 %")
        if blank > MAX_BLANK * len(have):
            open_.append("blanks")
        if none > MAX_BLANK * len(pairs):
            open_.append("no reference")
        out[name] = ("FAIL" if bad else "INCONCLUSIVE" if open_ else "PASS", bad + open_, "median gap %6.3f %s (line %.1f)%s   %s" % (med, "%" if rel else "pt", line, extra, tail))
    return out


def main(read, days=None, out=print):
    days = days or [FROM + timedelta(n) for n in range((TO - FROM).days + 1) if (FROM + timedelta(n)).weekday() < 5 and FROM + timedelta(n) not in SKIP]
    got = {}
    out("day         runs front / next   blank, ours: %s   reference: any" % " ".join(("THIN_FWD", "THIN", "THIN_ATM", "no price")))
    for day in days:
        x = day_readings(read, day)
        if not x:
            out("%s  no stored quotes" % day)
            continue
        got[day] = x
        n = Counter(b["blank"] for _, b in x.values())
        out("%s  %4d / %4d  %29d %4d %8d %8d   %13d" % (day, sum(k[0] == "front" for k in x), sum(k[0] == "next" for k in x), n["THIN_FWD"], n["THIN"], n["THIN_ATM"], n["no price"],
                                                       sum(bool(a["blank"]) for a, _ in x.values())))
    order, pairs, ctl = sorted(got), defaultdict(list), defaultdict(list)
    for i, day in enumerate(order):
        for (rank, e, m), (a, b) in got[day].items():
            last = e == day.isoformat()
            g = ("next" if rank == "next" else "front, expiry days" if last else "front, ordinary days", "before 10:00" if m < 600 else "from 10:00")
            pairs[g].append((a, b))
            j = i - 1 if last else i + 1
            c = next((got[order[j]][(r, e, m)] for r in ("front", "next") if (r, e, m) in got[order[j]]), None) if 0 <= j < len(order) else None
            if c:
                ctl[g].append((a, c[1]))
    out("\nVERDICT, gate G5\n%s" % SCOPE)
    res = {}
    for g in [(a, b) for b in ("before 10:00", "from 10:00") for a in ("front, ordinary days", "front, expiry days", "next")]:
        mine, other = score(pairs[g], g[0]), score(ctl[g], g[0])
        misses = other["ATM IV"][0] == "FAIL"
        out("\n%s, %s   runs %d   control, %d runs: %s" % (g + (len(pairs[g]), len(ctl[g]), "MISSES the ATM line" if misses else "DOES NOT MISS THE ATM LINE: no verdict")))
        for name, (verdict, why, text) in mine.items():
            if not misses:
                verdict = "NO VERDICT"
            elif g[0] == "front, expiry days" and name.startswith("skew"):
                verdict = "NOT JUDGED"
            weak = "" if other[name][0] == "FAIL" else "   WEAK CONTROL"
            res[g + (name,)] = verdict
            out("   %-10s  %-12s %s%s%s" % (name, verdict, text, "   missed or open: " + ", ".join(why) if why else "", weak))
            out("      control               %s" % other[name][2])
    out("\nFORWARD, last trades less quote mids, points. Shown, not judged\n%-37s %5s  %9s  %9s  %9s" % ("", "runs", "median", "size: med", "95th pct"))
    for g in dict.fromkeys(k[:2] for k in res):
        d = [b["forward"] - a["forward"] for a, b in pairs[g] if a.get("forward") is not None and b.get("forward") is not None]
        z = sorted(abs(x) for x in d)
        out("   %-21s %-12s %5d  %s" % (g + (len(d), "%+9.2f  %9.2f  %9.2f" % (median(d), median(z), z[min(len(z) - 1, int(0.95 * len(z)))]) if d else "-")))
    out("\nSUMMARY                               %s" % "  ".join("%-12s" % n for n in NAMES))
    for g in dict.fromkeys(k[:2] for k in res):
        out("G5 %-21s %-12s %s" % (g + ("  ".join("%-12s" % res.get(g + (n,), "-") for n in NAMES),)))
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
