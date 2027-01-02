#!/usr/bin/env python3
"""MR-DATA, SECOND DIAGNOSIS of gate S4's miss (SENSEX, net gamma, 2 Jan 2027): 6 AND 11 NOVEMBER. IT JUDGES NOTHING, changes no verdict and proposes no line and no gate. Box, read-only.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_s4_diag2.py )

ALLOWED by the engine, 2 Jan 2027, 08:05 IST. Definitions written before any figure of it was read. The same nine days, front, runs and legs as S4; no new day.
QUESTION     is the vendor's stored gamma consistent with the vendor's OWN stored volatility on 6 and 11 November, as it is on the other days?
WHY          on these two days our gamma parts from the vendor's. If the vendor's gamma also parts from the vendor's own volatility there, the fault is in the vendor's data. If it does not,
             the vendor's volatility itself differs from ours, and nothing is shown about who is right

G            the gamma that the vendor's volatility gives: Black-76 gamma at w = iv / 100 x sqrt(T), for spot, S4's forward (spot plus 10 % a year, no other rate), each leg with its own iv,
             rounded to five decimals as the vendor's legs are (pin lane, 29 Nov 2026: every far leg is a multiple of 0.00001)
TWO CLOCKS   the vendor's clock is not known (same study: its four conventions all passed). So everything is done twice, with T to the contract's stop, 15:40, and to midnight of the
             expiry day. An answer stands only if both clocks give it
LEGS         stored legs of the run inside the 5 % band with a gamma above 0 and a volatility from 1 to 100. Legs outside that range are counted
(a) SHARE    of these legs, how many agree: |stored gamma - G| at most 0.00001 + 3 % of G. By day; calls and puts apart; and the median of stored / G
(b) OWN NET  net by rule v1.2 with the stored open interest and G in place of the stored gamma, less the stored net, in % of the stored gross: median size by day
(c) CURE     S4's runs again, ours against the net of (b) in place of the stored net: how many are outside S4's line (2.5; expiry day 5.0), beside S4's own count
(d) SHOWN    the vendor's total volatility against ours, strikes within 2 % of spot: median of the ratio, by day and clock. It decides nothing
PAIRS        6 November has six days to expiry, as 13 November has; 11 November has one, as 4 November has. A clock error alone would hit both days of a pair. Shown side by side

WHAT WOULD POINT TO WHAT, said beforehand. For 6 and for 11 November apart, under each clock, against the other five ordinary days (2, 3, 4, 9, 13 November):
  1  the share in (a) lies below the lowest of the five
  2  the median in (b) is more than 1.5 times the largest of the five
  3  in (c) the outside runs of that day fall to half of S4's or fewer
  FAULT IN THE VENDOR'S DATA   all three, under both clocks
  CONSISTENT                   none of the three, under both clocks: the vendor's gamma follows its own volatility there as elsewhere, and the difference from ours lies in the volatility
  UNCLEAR                      anything else
A pointer, not a proof. What follows from it is the engine's and the operator's question, not this script's. Expiry days (5 and 12 November) are shown and take no part.
WHAT I EXPECT  nothing either way: I have no ground for a forecast
"""
import hashlib
import math
import os
import sys
from collections import defaultdict
from datetime import date
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILES = {"data1_s4.py": "62e88fcefa296943f94e22b6e3f5e91ecea235770eeba9644f36ee592413e18e", "data1_g3_sign.py": "c40b83daf4b61d3274074114616b6511f4c4a024336c166e6adddd99ad7dcc02"}
ASKED_DAYS, TOL_ABS, TOL_REL, FACTOR = ("2026-11-06", "2026-11-11"), 0.00001, 0.03, 1.5
PAIRS = (("2026-11-06", "2026-11-13"), ("2026-11-11", "2026-11-04"))
LEGS = ("select extract(epoch from ts)::bigint as at_s, run_id::text as run_id, expiry_date::text as expiry_date, string_agg(strike::text || '|' || option_type || '|' || coalesce(oi, 0)::text || '|' || coalesce(gamma::text, 'x') "
        "|| '|' || coalesce(iv::text, 'x'), ' ') as legs from public.option_chain_snapshots where {w} and expiry_date in ({e}) group by 1, 2, 3")
CLOCKS = ("to 15:40", "to midnight")


def form():
    for name, sha in FILES.items():
        with open(os.path.join(HERE, name), "rb") as f:
            if hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest() != sha:
                raise SystemExit("STOPPED: %s is not the file that was accepted" % name)
    import data1_s4 as A
    G, N = A.form()
    sys.modules.pop("data1_g3_sign", None)
    import data1_g3_sign as Q
    return A, G, N, Q


def legs_of(text):
    """{(strike, type): (open interest, gamma or None, volatility or None)}"""
    out = {}
    for q in text.split(" "):
        k, o, n, g, v = q.split("|")
        out[(float(k), o)] = (float(n), None if g == "x" else float(g), None if v == "x" else float(v))
    return out


def own_gamma(N, spot, F, years, stored):
    """{(strike, type): G} for the legs with a usable volatility."""
    keys = [k for k, (_, _, v) in stored.items() if v is not None and 1 <= v <= 100]
    if not keys:
        return {}
    np = N.np
    g = N.S.ES.leg_gamma(float(spot), F, np.array([k for k, _ in keys]), np.array([stored[k][2] for k in keys]) / 100.0 * math.sqrt(years))
    return {k: float(round(x, 5)) for k, x in zip(keys, g)}


def net_of(N, spot, stored, gamma):
    rows = [{"strike": repr(k), "option_type": o, "oi": n, "spot": spot, "gamma": gamma.get((k, o))} for (k, o), (n, _, _) in stored.items()]
    return N.S.V.summarise_v2_run(N.S.V.build_v2_strike_rows(rows, spot))["net_cr"]


def main(read, days=None, out=print, anchor=None, asked=ASKED_DAYS, pairs=PAIRS):
    A, G, N, Q = form()
    read, days, carry, runs, odd = A.front_only(read, G), days or N.NOV, {}, [], 0
    last = lambda bars: carry.update({k: v[max(v)][1] for k, v in bars.items() if v})
    last(Q.day_bars(read, anchor or N.ANCHOR))
    for day in days:
        d, bars = day.isoformat(), Q.day_bars(read, day)
        rows = sorted((r for r in read(Q.RUNS.format(w=Q.scope(day))) if Q.minute(r["at_s"]) is not None), key=lambda r: r["at_s"])
        chain = {r["run_id"]: r["legs"] for r in read(LEGS.format(w=Q.scope(day), e="date '%s'" % rows[0]["expiry_date"]))} if rows else {}
        for r in rows:
            m, e, spot = Q.minute(r["at_s"]), r["expiry_date"], r["spot"]
            if not 560 <= m <= (900 if e == d else 910):
                continue
            legs, t = Q.legs_at(bars, carry, e, m), N.years(day, e, m)
            if N.S.solve_mark(spot, legs, m)["blank"] or r["run_id"] not in chain:
                continue
            up, s = math.exp(N.RATE * t), float(spot)
            F, stored, gross, net = s * up, legs_of(chain[r["run_id"]]), Q.num(r["gross_band_cr"]), Q.num(r["net_cr"])
            ours = N.net_gamma(spot, legs, m, F, up)
            odd += sum(g is not None and g > 0 and (v is None or not 1 <= v <= 100) for (k, _), (_, g, v) in stored.items() if abs(k / s - 1) <= 0.05)
            K, _, wc, wp = N.on_forward(spot, legs, m, F, up)
            mine = {(float(k), o): float(w) for o, ws in (("CE", wc), ("PE", wp)) for k, w in zip(K, ws)}
            x = {"d": d, "kind": "expiry" if e == d else "ordinary", "dte": (date.fromisoformat(e) - day).days, "wide": 5.0 if e == d else 2.5, "gap": 100 * (ours - net) / gross,
                 "same": abs(net_of(N, spot, stored, {k: g for k, (_, g, _) in stored.items()}) - net) / gross * 100}
            for c, years in zip(CLOCKS, (t, t + (1440 - N.stop(day)) / 525600.0)):
                own = own_gamma(N, spot, F, years, stored)
                pairs_ = [(o, stored[(k, o)][1], g) for (k, o), g in own.items() if abs(k / s - 1) <= 0.05 and stored[(k, o)][1] and g > 0]
                alone = net_of(N, spot, stored, {k: own.get(k, stored[k][1]) for k in stored})
                x[c] = {"fits": {o: [abs(g - h) <= TOL_ABS + TOL_REL * h for p, g, h in pairs_ if p == o] for o in ("CE", "PE")}, "ratio": [g / h for _, g, h in pairs_], "own": 100 * (alone - net) / gross,
                        "cure": 100 * (ours - alone) / gross, "vol": [v / 100 * math.sqrt(years) / mine[k] for k, (_, _, v) in stored.items() if v and 1 <= v <= 100 and k in mine and abs(k[0] / s - 1) <= 0.02]}
            runs.append(x)
        last(bars)
    out("SECOND DIAGNOSIS OF GATE S4, SENSEX, 6 AND 11 NOVEMBER. NO VERDICT.\nSCOPE: front expiry, %s, stored chain, spot plus 10 %% a year, as S4." % ", ".join(x.isoformat() for x in days))
    worst = max((r["same"] for r in runs), default=0.0)
    out("CHECK: the stored legs by rule v1.2 against the stored net, largest difference %.9f %% of gross: %s. Legs in the band without a usable volatility: %d" % (worst, "ok" if worst < 1e-4 else "NOT THE STORED ROWS, nothing below counts", odd))
    table, names = {}, sorted({r["d"] for r in runs})
    for c in CLOCKS:
        out("\nCLOCK %s\nday         dte   runs   (a) share of legs that agree: calls / puts / all   stored / G, median   (b) own net: median size   (c) outside: S4 / cured   (d) vendor's volatility / ours" % c.upper())
        for d in names:
            x = [r for r in runs if r["d"] == d]
            f = {o: [y for r in x for y in r[c]["fits"][o]] for o in ("CE", "PE")}
            pc = lambda v: 100.0 * sum(v) / len(v) if v else float("nan")
            ratio, vol = [y for r in x for y in r[c]["ratio"]], [y for r in x for y in r[c]["vol"]]
            t = table[(c, d)] = {"share": pc(f["CE"] + f["PE"]), "own": median(abs(r[c]["own"]) for r in x), "s4": sum(abs(r["gap"]) > r["wide"] for r in x), "cured": sum(abs(r[c]["cure"]) > r["wide"] for r in x), "kind": x[0]["kind"]}
            out("%s  %3d   %4d   %26.2f / %6.2f / %6.2f   %18.4f   %24.2f   %16d / %3d   %28.4f%s" % (d, x[0]["dte"], len(x), pc(f["CE"]), pc(f["PE"]), t["share"], median(ratio) if ratio else float("nan"), t["own"], t["s4"], t["cured"],
                median(vol) if vol else float("nan"), "   EXPIRY DAY" if x[0]["kind"] == "expiry" else "   ASKED" if d in asked else ""))
    out("\nPAIRS of equal days to expiry, share of legs that agree / own net")
    for c in CLOCKS:
        for a, b in pairs:
            if (c, a) in table and (c, b) in table:
                out("%-12s %s %6.2f / %5.2f     %s %6.2f / %5.2f" % (c, a, table[(c, a)]["share"], table[(c, a)]["own"], b, table[(c, b)]["share"], table[(c, b)]["own"]))
    out("\nWHAT POINTS TO WHAT. A pointer, not a proof; no verdict")
    ans = {}
    for d in asked:
        said = []
        for c in CLOCKS:
            rest = [v for (cc, dd), v in table.items() if cc == c and dd not in asked and v["kind"] == "ordinary"]
            t = table.get((c, d))
            if not t or not rest:
                continue
            one, two, three = t["share"] < min(v["share"] for v in rest), t["own"] > FACTOR * max(v["own"] for v in rest), t["s4"] > 0 and t["cured"] <= 0.5 * t["s4"]
            said.append((one, two, three))
            out("%s  %-12s 1 share %.2f against the lowest of the others %.2f: %s   2 own net %.2f against the largest %.2f: %s   3 outside %d to %d: %s" % (
                d, c, t["share"], min(v["share"] for v in rest), "YES" if one else "no", t["own"], max(v["own"] for v in rest), "YES" if two else "no", t["s4"], t["cured"], "YES" if three else "no"))
        ans[d] = "UNCLEAR" if len(said) < 2 else "FAULT IN THE VENDOR'S DATA" if all(map(all, said)) else "CONSISTENT" if not any(map(any, said)) else "UNCLEAR"
        out("%s  %s" % (d, ans[d]))
    out("DIAGNOSIS ENDED. S4's verdict stays FAIL.")
    return ans, table, worst


if __name__ == "__main__":
    from datetime import datetime, timedelta, timezone
    now = lambda: datetime.now(timezone(timedelta(hours=5, minutes=30)))
    if now().weekday() < 5 and 830 <= now().hour * 100 + now().minute < 1555:
        sys.exit("STOPPED: %s IST. On a weekday this runs before 08:30 or after 15:55" % now().strftime("%H:%M"))
    form()                                                       # it also puts the engine's folder on the path
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    print("STARTED %s IST" % now().strftime("%d %b %Y %H:%M:%S"), flush=True)
    try:
        main(gate.read, out=lambda s: print(s, flush=True))
        print("RUN COMPLETE %s IST" % now().strftime("%H:%M:%S"))
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
