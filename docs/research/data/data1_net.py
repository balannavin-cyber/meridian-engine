#!/usr/bin/env python3
"""MR-DATA: the gates for net gamma, for the forward, and the new gate G4 for DEX (engine, 26 Dec 2026, ~22:25 IST, rulings 4 and 5).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_net.py repro )       parts N1 and G4
  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_net.py forward )     part N2

NIFTY. Box, read-only (merdian_ro). Nothing is written. Written before any comparison was run; accepted by the engine on 27 Dec 2026 with two
additions, (A) and (B) under N2, written in before the run.
WHY TWO STEPS. The stored net and the vendor's deltas rest on the vendor's forward, spot plus about 10 % a year (TD-DATA1-NEW-14). So
  reproduction: on THAT forward our bars, open interest and solver must give the stored figures. This proves everything but the forward.
  forward:      our own forward, put-call parity, must be the market's. The future says so on days when it expires with the option.
Both passed = net gamma and DEX on our own forward are proven for the days whose prices are proven. Neither alone is enough.

SCALES, from which every line below is derived (index about 24,000; one point = 0.0042 %)
  a. Moving the forward one point moves net gamma by about 0.14 % of gross on an ordinary day and 0.5 % on an expiry day. Read off October:
     26 Oct 48 points and 5.8 %; 16 Oct 37 points and 5.2 %; 19 Oct (expiry) 10 points and 5.2 %. October is not used in these gates.
  b. The forward from last trades differs from the one from quotes by 1.7 to 4.1 points (median), 6.4 to 12.9 (95th percentile): gate G5.
  c. The 10 % is itself a reading, good to about 1 %: at six days that is 4 points.
  d. The vendor's gamma is rounded to 1e-5, about 1 % of an at-the-money gamma: over ten strikes about 0.2 % of gross.
  e. The index moves about 9 points in one minute (one standard deviation at 12 % volatility), and an option and a future seldom trade in the
     same second.
  f. Moving the forward one point moves an at-the-money delta by 0.001 to 0.003.

N1  NET GAMMA, REPRODUCTION. 2 to 13 Nov 2026 (nine sessions, expiry days 3 and 9), front, marks 09:20 to 15:10 (to 15:00 on expiry day)
  ours       the legs, freshness and fill of gate G3; both legs' volatilities solved on spot x exp(0.10 x T); rule v1.2. Open interest as G3
  gap        |ours - stored net| in % of the stored gross in the 5 % band
  line       ordinary days: median at most 1.0, and at most 2.5 on 95 % of runs. From a, b, c, d: about 0.6 and 2 expected
             expiry days: median at most 2.0, and at most 5.0 on 95 % of runs. From a and b: about 1.3 and 4 expected
  sign       same sign on 95 % of runs where the stored net is at or over the 95 % line above (2.5 or 5.0 % of gross). Below it the sign is
             inside the error, and the rebuilt series gives none: label NET_SMALL, set on OUR net
G4  DEX, REPRODUCTION (replaces the line of plan section 5 before any run). The same days, front and next. The expiring contract on its expiry
             day is left out (the vendor's delta runs on another clock there)
  book       sum over strikes of [d x call OI + (d - 1) x put OI] x spot / 1e7; gross the same with sizes. d = call delta
  stored     the vendor's call delta; below spot, where it is missing (none, or 0), one plus its put delta, and there ours comes from the put
             too; any other strike without a call delta is left out on both sides, and a run with over 10 % of its open interest left out is
             a blank
  ours       d = N(d1) on spot x exp(0.10 x T) from the call's own volatility. A call without one takes the out-of-the-money side's: above the
             forward the line between solved calls, below it the put's. (An in-the-money put on a forward that is not the market's gives a call
             worth one tick a delta near 0.1; found on artificial data, before the run.) Open interest from the bars
  line       |net difference| at most 3 % of the stored gross on 95 % of runs; same sign on 95 % of runs where the stored net is 5 % of gross or
             more. The numbers of section 5 stay; from b, c and f about 1 % (median) and 2.5 % (95th percentile) are expected
  not judged an expiry's first loaded day (4 and 11 Nov, next): no earlier open interest for a leg not yet traded
N2  THE FORWARD. Every day on which the front option and a future expire together, held by us, outside the reserve (from 30 Mar 2026), the
             hold-out and October 2026 (seen). Source V: the older vendor's bars, Apr 2025 to 27 Mar 2026. Source Q: our stored quote mids,
             23 to 29 Sep and 18 to 23 Nov 2026
  ours       data1_solve.solve_mark's forward: strikes within 0.4 % of spot, call and put traded in the last 5 minutes (for Q: usable mids)
  (A)        SEPARATE VERDICTS for V and Q; neither stands in for the other. Said beforehand: a pass on Q with a fail on V points at the older
             vendor's prices or clock, not at the method
  (B)        the older year's spot is hist_spot_bars_1m, 1-minute bars labelled in IST written as UTC. Only a bar finished by the mark is used,
             begun no more than 5 minutes before it. For Q the spot is the stored run's. Spot only picks the strikes
  future     last finished 1-minute close at the mark, not older than 5 minutes
  gap        (our forward - future) / future, in % of the index
  lines      day median at most 0.035 % (8 points: 1 % of gross by a) on ordinary days, 0.020 % (5 points: 2.5 %) on expiry days, on 90 % of
             the days; and single runs at most 0.085 % (20 points: e, two standard deviations) on 95 % of runs
  contest    on days where our forward and the vendor's (10 %) differ by 0.07 % or more (median), ours is nearer the future on 90 % of them.
             Fewer than 5 such days: NOT TESTED
IN ALL PARTS
  halves     every verdict before 10:00 and from 10:00
  blanks     never a match, in no median; over 10 % of a group's runs = INCONCLUSIVE
  control    the same marks with ours of the next session (same contract; on its last day, of the session before). It must miss a line, else no
             verdict. Shown beside N1 and G4, without a line: ours on our own forward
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
from data1_g1b import at_marks  # noqa: E402
from data1_g3_formula import SYMBOL, minute, scope  # noqa: E402
from data1_g3_own import day_bars, legs_at, stored_runs  # noqa: E402
from data1_g5 import QUOTES, mids  # noqa: E402

RATE, CAP = 0.10, 0.10
ANCHOR, NOV = date(2026, 10, 30), [date(2026, 11, d) for d in (2, 3, 4, 5, 6, 9, 11, 12, 13)]
MARKS = range(560, 911, 5)
CHAIN = ("select extract(epoch from ts)::bigint as at_s, expiry_date::text as expiry_date, max(spot)::text as spot, string_agg(strike::text || '|' || option_type || '|' || coalesce(oi, 0)::text || '|' || "
         "coalesce(delta::text, 'x'), ' ') as legs from public.option_chain_snapshots where {w} and expiry_date in ({e}) group by 1, 2")
FUTS = ("select expiry_date::text as expiry_date, string_agg((((extract(epoch from ts)::bigint + 19800) % 86400) / 60)::text || '|' || close::text, ' ') as px from public.fyers_futures_bars_1m "
        "where underlying = 'NIFTY' and ts >= '{day} 09:15+05:30' and ts < '{day} 15:11+05:30' and expiry_date between date '{day}' and date '{day}' + 7 group by 1")
SPOT = ("select string_agg((extract(epoch from bar_ts)::bigint % 86400 / 60)::text || '|' || close::text, ' ') as px from public.hist_spot_bars_1m "
        "where instrument_id = '9992f600-51b3-4009-b487-f878692a0bc5' and bar_ts >= '{day} 09:15:00+00' and bar_ts < '{day} 15:11:00+00'")
OPTS = ("select expiry_date::text as expiry_date, strike::text as strike, option_type, string_agg((extract(epoch from bar_ts)::bigint % 86400 / 60)::text || '|' || close::text, ' ') as px "
        "from public.hist_option_bars_1m where instrument_id = (select id from public.instruments where symbol = 'NIFTY') and trade_date = date '{day}' and bar_ts >= '{day} 09:15:00+00' "
        "and bar_ts < '{day} 15:11:00+00' and expiry_date between date '{day}' and date '{e}' and strike between {lo} and {hi} group by 1, 2, 3")


def stop(day):
    """The contracts' stop on that day, minute of the day: 15:40 from 3 Aug to 4 Dec 2026, else 15:30."""
    return 940 if date(2026, 8, 3) <= day <= date(2026, 12, 4) else 930


def years(day, expiry, mark):
    return ((date.fromisoformat(expiry) - day).days * 1440 + stop(day) - mark) / 525600.0


def on_forward(spot, legs, mark, F, grow):
    """K, the volatility behind the call delta, and each leg's for gamma as rule v1.2 takes them (a leg without a price of its own beside one
    that has it stays empty; a strike with neither is filled as in data1_solve). None: fewer than two strikes with a volatility.
    Call delta: the call's own volatility; where it has none, that of the OUT-of-the-money side: above F the straight line between solved calls,
    below F the put's own or the line between solved puts. On a forward that is not the market's, an in-the-money leg's volatility is distorted."""
    K = np.array(sorted({k for k, _ in legs}), dtype=float)
    ws = []
    for o, call in (("CE", True), ("PE", False)):
        px = np.full(len(K), np.nan)
        for i, k in enumerate(K):
            p, _, tr = legs.get((float(k), o), (None, 0, None))
            if p is not None and tr is not None and 0 < mark - tr <= S.FRESH_MIN:
                px[i] = p * grow
        ws.append(S.ES.solve_w(px, F, K, call))
    wc, wp = ws
    both = np.isfinite(wc) & np.isfinite(wp)
    mean = np.where(both, 0.5 * (wc + wp), np.where(np.isfinite(wc), wc, wp))
    ok = np.isfinite(mean)
    if ok.sum() < 2:
        return None
    fill = np.interp(K, K[ok], mean[ok])
    def line(w, side):
        good = np.isfinite(w) & side
        return np.interp(K, K[good], w[good]) if good.any() else fill
    wd = np.where(np.isfinite(wc), wc, np.where(K >= F, line(wc, K >= F), line(wp, K < F)))
    return K, wd, np.where(ok, wc, fill), np.where(ok, wp, fill)


def oi_of(legs, K, o):
    return np.array([(legs.get((float(k), o)) or (0, 0))[1] or 0 for k in K], dtype=float)


def net_gamma(spot, legs, mark, F, grow):
    x = on_forward(spot, legs, mark, F, grow)
    if x is None:
        return None
    K, _, wc, wp = x
    rows = []
    for o, w in (("CE", wc), ("PE", wp)):
        with np.errstate(all="ignore"):
            g = S.ES.leg_gamma(float(spot), F, K, w)
        rows += [{"strike": repr(float(k)), "option_type": o, "oi": q, "spot": spot, "gamma": float(y) if np.isfinite(y) else None} for k, y, q in zip(K, g, oi_of(legs, K, o))]
    return S.V.summarise_v2_run(S.V.build_v2_strike_rows(rows, spot))["net_cr"]


def book(spot, K, d, oc, op):
    """(net, gross) of the delta book, Crore."""
    u = float(spot) / 1e7
    return float(np.sum(d * oc + (d - 1) * op)) * u, float(np.sum(np.abs(d) * oc + np.abs(d - 1) * op)) * u


def vendor_delta(spot, text):
    """{strike: call delta}, {(strike, type): open interest}, and the strikes whose delta came from the put. A strike without a usable one is left out."""
    s, raw, oi = float(spot), {}, {}
    for q in text.split(" "):
        k, o, n, d = q.split("|")
        k = float(k)
        oi[(k, o)] = float(n)
        v = None if d == "x" else float(d)
        if v is not None and not (v == 0 and (k < s if o == "CE" else k > s)):
            raw[(k, o)] = v
    out, by_put = {}, set()
    for k in {k for k, _ in oi}:
        if (k, "CE") in raw:
            out[k] = raw[(k, "CE")]
        elif k < s and (k, "PE") in raw:
            out[k] = 1 + raw[(k, "PE")]
            by_put.add(k)
    return out, oi, by_put


def our_book(spot, legs, mark, F, grow, strikes, by_put):
    x = on_forward(spot, legs, mark, F, grow)
    if x is None:
        return None
    K, wd = x[0], x[1]
    wd = np.where([float(k) in by_put for k in K], np.where(np.isfinite(x[3]), x[3], wd), wd)
    d = np.asarray(S.ES.ncdf(np.log(F / K) / wd + 0.5 * wd))
    keep = np.array([float(k) in strikes for k in K])
    return book(spot, K[keep], d[keep], oi_of(legs, K, "CE")[keep], oi_of(legs, K, "PE")[keep])


def judge(gaps, blanks, med, wide, share=95.0):
    """gaps: [(stored, ours, unit)]. Lines on |ours - stored| / unit in %: median (or None) and `share` % within `wide`; sign where |stored| >= floor."""
    n = len(gaps)
    if not n:
        return "INCONCLUSIVE", "no run", ["no run"]
    x = [100 * abs(b - a) / u for a, b, u, _ in gaps]
    tested = [(a, b) for a, b, u, f in gaps if 100 * abs(a) / u >= f]
    inside, right = 100.0 * sum(v <= wide for v in x) / n, sum((a > 0) == (b > 0) for a, b in tested)
    bad = ["median"] * (med is not None and median(x) > med) + ["share"] * (inside < share) + ["sign"] * (bool(tested) and 100.0 * right / len(tested) < 95.0)
    open_ = ["blanks"] * (blanks > CAP * (n + blanks)) + ["no run to test the sign on"] * (not tested)
    text = "runs %4d  blank %3d  median %6.3f  95th pct %6.3f  within %.1f: %6.2f %%  sign right %d of %d" % (n, blanks, median(x), sorted(x)[min(n - 1, int(.95 * n))], wide, inside, right, len(tested))
    return "FAIL" if bad else "INCONCLUSIVE" if open_ else "PASS", text, bad + open_


def table(out, title, groups, lines):
    """groups: {name: {'gate': gaps, 'control': gaps, 'own': gaps, 'blank': n}}; lines: name -> (median line, wide line)"""
    out("\n%s" % title)
    res = {}
    for g in groups:
        x, (med, wide) = groups[g], lines(g)
        v, text, why = judge(x["gate"], x["blank"], med, wide)
        cv, ctext, _ = judge(x["control"], 0, med, wide)
        res[g] = v if cv == "FAIL" else "NO VERDICT"
        out("%-34s %-12s %s%s" % (g, res[g], text, "   missed or open: " + ", ".join(why) if why else ""))
        out("   %-31s %-12s %s" % ("control", "MISSES" if cv == "FAIL" else "NO MISS", ctext))
        out("   %-44s %s" % ("shown: ours on our own forward", judge(x["own"], 0, None, wide)[1]))
    return res


def repro(read, days=None, out=print, anchor=ANCHOR):
    days, carry, seen, got = days or NOV, {}, set(), {}

    def keep(bars):
        for k, v in bars.items():
            if v:
                carry[k] = v[max(v)][1]
                seen.add(k[0])
    keep(day_bars(read, anchor))
    out("day         runs  gamma blank   DEX front / next  blank   judged from the first loaded day on")
    for day in days:
        d, bars, stored = day.isoformat(), day_bars(read, day), stored_runs(read, day)
        exps = sorted({k[0] for k in bars if k[0] >= d})[:2]
        n = Counter()
        for m, s in sorted(stored.items()):
            legs, t = legs_at(bars, carry, s["expiry"], m), years(day, s["expiry"], m)
            o, up = S.solve_mark(s["spot"], legs, m), math.exp(RATE * t)
            net = None if o["blank"] else net_gamma(s["spot"], legs, m, float(s["spot"]) * up, up)
            n["gamma"] += 1
            n["gamma blank"] += net is None
            got[("N1", d, s["expiry"], m)] = (s["net"], net, s["gross"], None if o["blank"] else o["net_cr"], True)
        for r in read(CHAIN.format(w=scope(day), e=", ".join("date '%s'" % e for e in exps) or "null")):
            m, e = minute(r["at_s"]), r["expiry_date"]
            if m is None or not 560 <= m <= 910 or e == d:
                continue
            rank, legs, t = "front" if e == exps[0] else "next", legs_at(bars, carry, e, m), years(day, e, m)
            vend, oi, by_put = vendor_delta(r["spot"], r["legs"])
            K = np.array(sorted(vend), dtype=float)
            total = sum(oi.values())
            o, up = S.solve_mark(r["spot"], legs, m) if legs else {"blank": "no bars"}, math.exp(RATE * t)
            ours = own = None
            lost = 1 - sum(q for (k, _), q in oi.items() if k in vend) / total if total else 1.0
            a = book(r["spot"], K, np.array([vend[k] for k in K]), *(np.array([oi.get((k, x), 0) for k in K]) for x in ("CE", "PE"))) if len(K) else (0.0, 0.0)
            if not o["blank"] and lost <= CAP:
                ours = our_book(r["spot"], legs, m, float(r["spot"]) * up, up, vend, by_put)
                own = our_book(r["spot"], legs, m, o["forward"], 1.0, vend, by_put)
            n["DEX " + rank] += 1
            n["DEX blank"] += ours is None
            got[("G4", d, e, m)] = (a[0], ours and ours[0], a[1], own and own[0], e in seen, rank)
        out("%s  %4d  %11d   %9d / %4d  %5d   %s" % (d, n["gamma"], n["gamma blank"], n["DEX front"], n["DEX next"], n["DEX blank"], "" if all(e in seen for e in exps) else "next: first loaded day, not judged"))
        keep(bars)
    order = [x.isoformat() for x in days]
    groups = {p: defaultdict(lambda: {"gate": [], "control": [], "own": [], "blank": 0}) for p in ("N1", "G4")}
    for (p, d, e, m), v in sorted(got.items(), key=lambda x: (x[0][3] >= 600, x[0])):
        half = "before 10:00" if m < 600 else "from 10:00"
        name = "%s, %s" % (("expiry days" if e == d else "ordinary days") if p == "N1" else v[5], half)
        if not v[4]:
            continue
        x, floor = groups[p][name], (5.0 if e == d else 2.5) if p == "N1" else 5.0
        if v[1] is None:
            x["blank"] += 1
            continue
        x["gate"].append((v[0], v[1], v[2], floor))
        if v[3] is not None:
            x["own"].append((v[0], v[3], v[2], floor))
        i = order.index(d)
        near = [j for j in (i + 1, i - 1) if 0 <= j < len(order) and (p, order[j], e, m) in got and got[(p, order[j], e, m)][1] is not None]
        if near:
            x["control"].append((v[0], got[(p, order[near[0]], e, m)][1], v[2], floor))
    out("\nSCOPE: NIFTY, 2 to 13 November 2026, Fyers bars, stored spot, on the VENDOR'S forward (spot plus 10 % a year). Gaps in % of the stored gross.")
    a = table(out, "N1, NET GAMMA, front", groups["N1"], lambda g: (2.0, 5.0) if g.startswith("expiry") else (1.0, 2.5))
    b = table(out, "G4, DEX, front (without its expiry day) and next", groups["G4"], lambda g: (None, 3.0))
    out("")
    for p, r in (("N1", a), ("G4", b)):
        for g, v in r.items():
            out("%s %-32s %s" % (p, g, v))
    return {"N1": a, "G4": b}


def pairs(text):
    return sorted((int(m), float(c)) for m, c in (x.split("|") for x in (text or "").split(" ") if x))


def at(px, mark, old=5):
    """Last close whose minute is over at the mark and began no more than `old` minutes before it."""
    got = [(m, c) for m, c in px if mark - old <= m <= mark - 1]
    return got[-1][1] if got else None


def forward_day(read, day, source):
    """{mark: (our forward or None, the future, the vendor's forward)}, or a text why the day is not used."""
    futs = {r["expiry_date"]: pairs(r["px"]) for r in read(FUTS.format(day=day))}
    if not futs:
        return "no future expires within a week"
    e, out = min(futs), {}
    if source == "Q":
        rows = [r for r in read(QUOTES.format(sym=SYMBOL, day=day)) if r["expiry_date"] >= day.isoformat()]
        if not rows or min(r["expiry_date"] for r in rows) != e:
            return "the front option expires on another day"
        for r in rows:
            m = minute(r["at_s"])
            if r["expiry_date"] == e and m is not None and 560 <= m <= 910:
                out[m] = (r["spot"], {k: (p, 0, m - 1) for k, p in mids(r["quotes"]).items()})
    else:
        spot = pairs((read(SPOT.format(day=day)) or [{"px": ""}])[0]["px"])
        if not spot:
            return "no index bars"
        lo, hi = min(c for _, c in spot) * 0.97, max(c for _, c in spot) * 1.03
        rows = read(OPTS.format(day=day, e=e, lo=int(lo), hi=int(hi) + 1))
        if not rows or min(r["expiry_date"] for r in rows) != e:
            return "the front option expires on another day" if rows else "no option bars"
        bars = {(float(r["strike"]), r["option_type"]): at_marks([(m, c, 0) for m, c in pairs(r["px"])], MARKS) for r in rows}
        for m in MARKS:
            s = at(spot, m)
            if s is not None:
                out[m] = (repr(s), {k: (v[m][0], 0, v[m][2]) for k, v in bars.items() if m in v})
    res = {}
    for m, (s, legs) in sorted(out.items()):
        f = at(futs[e], m)
        if f is None or (e == day.isoformat() and m > 900):
            continue
        r = S.solve_mark(s, legs, m) if legs else {"blank": "no price"}
        res[m] = (None if r["blank"] else r["forward"], f, float(s) * math.exp(RATE * years(day, e, m)))
    return (e == day.isoformat(), res) if res else "no mark with a future"


def forward(read, days=None, out=print):
    span = lambda a, b: [a + timedelta(n) for n in range((b - a).days + 1) if (a + timedelta(n)).weekday() < 5]
    days = days or [("V", d) for d in span(date(2025, 4, 1), date(2026, 3, 27))] + [("Q", d) for d in span(date(2026, 9, 23), date(2026, 9, 29)) + span(date(2026, 11, 18), date(2026, 11, 23))]
    got, why = {}, Counter()
    out("day         source      runs  blank   medians: ours less future, %   vendor's (10 %) less future, %   in points")
    for source, day in days:
        x = forward_day(read, day, source)
        if isinstance(x, str):
            why[x] += 1
            continue
        got[(source, day)] = x
        good = [(o, f, v) for o, f, v in x[1].values() if o is not None]
        if good:
            a, b = median((o / f - 1) * 100 for o, f, v in good), median((v / f - 1) * 100 for o, f, v in good)
            out("%s  %s %-9s %4d  %5d   %+29.4f   %+30.4f   %+7.1f %+7.1f" % (day, source, "expiry" if x[0] else "", len(x[1]), len(x[1]) - len(good), a, b, a * good[0][1] / 100, b * good[0][1] / 100))
    out("days not used: %s" % (dict(why) or "none"))
    out("\nSCOPE: NIFTY, days on which the front option and the future expire together. V = older vendor's bars, Q = our stored quotes. Gaps in % of the index.\nVERDICT, N2, the forward. V and Q have separate verdicts. A pass on Q with a fail on V points at the older vendor's prices or clock, not at the method.\nSpot for V: hist_spot_bars_1m, the last bar finished by the mark; for Q: the stored run's.")
    res = {}
    for source in ("V", "Q"):
        for name, last, line in (("ordinary days", False, 0.035), ("expiry days", True, 0.020)):
            for half, inside in (("before 10:00", lambda m: m < 600), ("from 10:00", lambda m: m >= 600)):
                sel = {d: [v for m, v in x[1].items() if inside(m)] for (s, d), x in got.items() if s == source and x[0] == last}
                runs = [v for x in sel.values() for v in x]
                good = {d: [(o, f, v) for o, f, v in x if o is not None] for d, x in sel.items()}
                good = {d: x for d, x in good.items() if x}
                key = "%s %s, %s" % (source, name, half)
                if not good:
                    res[key] = "INCONCLUSIVE"
                    out("%-32s INCONCLUSIVE  no day" % key)
                    continue
                gap = {d: [(o / f - 1) * 100 for o, f, v in x] for d, x in good.items()}
                far = {d: x for d, x in good.items() if abs(median((o - v) / f * 100 for o, f, v in x)) >= 0.07}
                win = sum(abs(median((o / f - 1) * 100 for o, f, v in x)) < abs(median((v / f - 1) * 100 for o, f, v in x)) for x in far.values())
                near = sum(abs(median(g)) <= line for g in gap.values())
                every = [g for x in gap.values() for g in x]
                ok = 100.0 * sum(abs(g) <= 0.085 for g in every) / len(every)
                order, ctl = sorted(d for s, d in got if s == source), []
                for d in good:
                    i = order.index(d)
                    j = next((order[k] for k in (i + 1, i - 1) if 0 <= k < len(order)), None)
                    for m, (o, f, v) in got[(source, d)][1].items():
                        c = got[(source, j)][1].get(m) if j else None
                        if inside(m) and c and c[0] is not None:
                            ctl.append(abs(c[0] / f - 1) * 100 <= 0.085)
                misses = bool(ctl) and 100.0 * sum(ctl) / len(ctl) < 95.0
                blank = len(runs) - len(every)
                bad = ["day medians"] * (near < 0.9 * len(gap)) + ["runs"] * (ok < 95.0) + ["contest"] * (len(far) >= 5 and win < 0.9 * len(far))
                v = "NO VERDICT" if not misses else "FAIL" if bad else "INCONCLUSIVE" if blank > CAP * len(runs) else "PASS"
                res[key] = v
                out("%-32s %-12s days within %.3f: %d of %d   runs within 0.085: %.2f %% of %d   contest %s   blank %d%s" % (
                    key, v, line, near, len(gap), ok, len(every), "%d of %d" % (win, len(far)) + ("" if len(far) >= 5 else " NOT TESTED"), blank, "   missed: " + ", ".join(bad) if bad else ""))
                out("   control: %.2f %% of %d runs within 0.085: %s" % (100.0 * sum(ctl) / len(ctl) if ctl else 0.0, len(ctl), "MISSES" if misses else "NO MISS: no verdict"))
    return res


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("repro", "forward"):
        sys.exit("say one of: repro, forward")
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        (repro if sys.argv[1] == "repro" else forward)(gate.read)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
