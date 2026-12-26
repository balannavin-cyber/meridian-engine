#!/usr/bin/env python3
"""MR-DATA, DIAGNOSIS of gate G3's missed line (net sign, expiry days from 10:00, 26 Dec 2026). It judges nothing and changes no verdict.
Same runs, legs and solve as data1_g3_own.py. NIFTY, October 2026, front expiry. Box, read-only (merdian_ro). Nothing is written.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_g3_sign.py )

For each run, ours less stored net gamma is split, strike by strike, into parts that add up exactly:
  gamma in     (our gamma - vendor's) x stored open interest, strikes inside the 5 % band
  gamma out    the same outside the band, where the vendor has a gamma
  no vendor    the same on strikes where the stored row has no gamma (after the rule's guard)
  OI           our gamma x (bars' open interest - stored open interest), all strikes
All in % of the stored gross in the band, the unit of the gate's 5 % floor. net = put side negative, call side positive.
Then: how many signs would still differ if only one of the two sources (gamma, open interest) had been changed.
Added at the engine's request, 26 Dec, before the first run:
  (a) stored net as a share of stored gross, on the runs with the right sign and on those with the wrong one (only runs at 5 % or more)
  (b) wrong and tested runs by day and by hour
  (c) net from our FILLED strikes outside the band: in % of stored gross, and in % of the size of our own net. On a wrong run our net is
      often near zero, so the second figure can be far over 100 %: read the first one
"""
import os
import sys
from collections import defaultdict
from datetime import timedelta
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import data1_solve as S  # noqa: E402
from data1_g3_formula import FROM, SKIP, TO, minute, num, scope  # noqa: E402
from data1_g3_own import FIRST, RUNS, day_bars, legs_at  # noqa: E402

STRIKES = ("select run_id::text as run_id, strike::text as strike, in_band, gamma_strike::text as gamma_strike, oi_call::text as oi_call, oi_put::text as oi_put "
           "from public.gex_strike_v2 where {w}")
PARTS = ("gamma in", "gamma out", "no vendor", "OI")


def our_rows(o, legs, spot):
    """{strike: (gamma, call less put open interest)} by rule v1.2, from a solve_mark() result."""
    s, rows = float(spot), []
    for t, w in (("CE", o["wc"]), ("PE", o["wp"])):
        with np.errstate(all="ignore"):
            g = S.ES.leg_gamma(s, o["forward"], o["K"], w)
        rows += [{"strike": repr(float(k)), "option_type": t, "oi": (legs.get((float(k), t)) or (0, 0))[1], "spot": spot, "gamma": float(x) if np.isfinite(x) else None} for k, x in zip(o["K"], g)]
    return {r["strike"]: (r["gamma_strike"] or 0.0, r["oi_call"] - r["oi_put"], r["in_band"]) for r in S.V.build_v2_strike_rows(rows, spot)}


def split(ours, stored, spot, gross):
    """Parts of (ours - stored) net in % of gross, the largest single strike, and the two what-if nets in % of gross."""
    unit, out, by = float(spot) ** 2 / 1e7 / gross * 100, dict.fromkeys(PARTS, 0.0), {}
    only_gamma = only_oi = 0.0
    for k in set(ours) | set(stored):
        go, do, band = ours.get(k, (0.0, 0.0, None))
        gs, ds, sb = stored.get(k, (None, 0.0, band))
        a, b = ((go - (gs or 0.0)) * ds * unit, go * (do - ds) * unit)
        out["no vendor" if gs is None else "gamma in" if sb else "gamma out"] += a
        out["OI"] += b
        by[k] = a + b
        only_gamma += go * ds * unit
        only_oi += (gs or 0.0) * do * unit
    top = max(by, key=lambda k: abs(by[k]))
    return out, (top, by[top]), only_gamma, only_oi


def main(read, days=None, out=print, first=FIRST):
    days = days or [FROM + timedelta(n) for n in range((TO - FROM).days + 1) if (FROM + timedelta(n)).weekday() < 5 and FROM + timedelta(n) not in SKIP]
    carry, runs, worst = {}, defaultdict(list), 0.0
    for day in days:
        d, bars, rows = day.isoformat(), day_bars(read, day), defaultdict(dict)
        for r in read(STRIKES.format(w=scope(day))):
            rows[r["run_id"]][num(r["strike"])] = (num(r["gamma_strike"]), num(r["oi_call"]) - num(r["oi_put"]), r["in_band"])
        for r in sorted(read(RUNS.format(w=scope(day))), key=lambda r: r["at_s"]):
            m, e = minute(r["at_s"]), r["expiry_date"]
            if d <= first or m is None or not 560 <= m <= (900 if e == d else 910):
                continue
            legs = legs_at(bars, carry, e, m)
            o = S.solve_mark(r["spot"], legs, m)
            if o["blank"]:
                continue
            gross, net = num(r["gross_band_cr"]), num(r["net_cr"])
            mine, filled = our_rows(o, legs, r["spot"]), {float(k) for k, ok in zip(o["K"], o["solved"]) if not ok}
            fo = sum(g * q for k, (g, q, band) in mine.items() if k in filled and not band) * float(r["spot"]) ** 2 / 1e7
            parts, top, og, oo = split(mine, rows[r["run_id"]], r["spot"], gross)
            a, b = 100 * net / gross, 100 * o["net_cr"] / gross
            worst = max(worst, abs(a + sum(parts.values()) - b))
            runs[("expiry days" if e == d else "ordinary days", "before 10:00" if m < 600 else "from 10:00")].append(
                {"d": d, "m": m, "spot": r["spot"], "a": a, "b": b, "parts": parts, "top": top, "og": og, "oo": oo, "fo": 100 * fo / gross, "fs": 100 * abs(fo / o["net_cr"]) if o["net_cr"] else 0.0,
                 "tested": abs(a) >= 5.0, "wrong": abs(a) >= 5.0 and (b > 0) != (a > 0)})
        for k, v in bars.items():
            if v:
                carry[k] = v[max(v)][1]
    p95 = lambda x: sorted(x)[min(len(x) - 1, int(0.95 * len(x)))]
    out("DIAGNOSIS, no verdict. All in %% of the stored gross. The parts add up to the difference within %.6f." % worst)
    out("\nSIZE OF THE DIFFERENCE, all runs: median / 95th percentile of its absolute value\n%-28s %5s  %15s  %s" % ("group", "runs", "net", "  ".join("%15s" % p for p in PARTS)))
    for g, x in sorted(runs.items()):
        f = lambda v: "%6.2f / %6.2f" % (median(v), p95(v))
        out("%-28s %5d  %15s  %s" % ("%s, %s" % g, len(x), f([abs(r["b"] - r["a"]) for r in x]), "  ".join("%15s" % f([abs(r["parts"][p]) for r in x]) for p in PARTS)))
    out("\nWRONG SIGNS BY SIZE OF THE STORED NET (wrong / runs)\n%-28s %9s %9s %9s %9s   %s" % ("group", "5 to 6 %", "6 to 8 %", "8 to 12 %", "over 12 %", "wrong if only gamma is ours / only OI is ours"))
    for g, x in sorted(runs.items()):
        big = [r for r in x if abs(r["a"]) >= 5.0]
        wrong = lambda rs, key="b": sum((r[key] > 0) != (r["a"] > 0) for r in rs)
        cells = [[r for r in big if lo <= abs(r["a"]) < hi] for lo, hi in ((5, 6), (6, 8), (8, 12), (12, 1e9))]
        out("%-28s %9s %9s %9s %9s   %d / %d of %d" % (("%s, %s" % g,) + tuple("%d / %d" % (wrong(c), len(c)) for c in cells) + (wrong(big, "og"), wrong(big, "oo"), len(big))))
    three = lambda v: "%6.2f %6.2f %6.2f" % (min(v), median(v), max(v)) if v else "     -      -      -"
    out("\n(a) STORED NET, size in %% of stored gross, and (c) NET FROM OUR FILLED STRIKES OUTSIDE THE BAND. lowest, median, highest\n%-28s %-6s %5s  %-22s %-22s %s" % (
        "group", "sign", "runs", "(a) stored net", "(c) in % of gross", "(c) in % of our net"))
    for g, x in sorted(runs.items()):
        for name, rs in (("right", [r for r in x if r["tested"] and not r["wrong"]]), ("WRONG", [r for r in x if r["wrong"]])):
            out("%-28s %-6s %5d  %-22s %-22s %s" % ("%s, %s" % g, name, len(rs), three([abs(r["a"]) for r in rs]), three([abs(r["fo"]) for r in rs]), three([r["fs"] for r in rs])))
    out("\n(b) WRONG / TESTED BY DAY AND HOUR (E = expiry day)\nday             %s     all" % "  ".join("%6s" % ("%02dh" % h) for h in range(9, 16)))
    every = [dict(r, e=g[0] == "expiry days") for g, x in runs.items() for r in x if r["tested"]]
    line = lambda name, rs: out("%-14s  %s  %6s" % (name, "  ".join("%6s" % ("%d/%d" % (sum(r["wrong"] for r in h), len(h)) if h else "-") for h in ([r for r in rs if r["m"] // 60 == n] for n in range(9, 16))),
                                                    "%d/%d" % (sum(r["wrong"] for r in rs), len(rs))))
    for d, e in sorted({(r["d"], r["e"]) for r in every}):
        line(d + (" E" if e else ""), [r for r in every if r["d"] == d])
    line("ordinary", [r for r in every if not r["e"]])
    line("expiry", [r for r in every if r["e"]])
    out("\nEVERY RUN WITH THE WRONG SIGN\nday         time   spot      stored    ours  | %s | filled out | largest strike" % "  ".join("%9s" % p for p in PARTS))
    for g, x in sorted(runs.items()):
        for r in x:
            if abs(r["a"]) >= 5.0 and (r["b"] > 0) != (r["a"] > 0):
                out("%s  %02d:%02d  %-8s %7.2f %7.2f  | %s | %10.2f | %.0f  %+.2f%s" % (r["d"], r["m"] // 60, r["m"] % 60, r["spot"][:8], r["a"], r["b"], "  ".join("%9.2f" % r["parts"][p] for p in PARTS),
                    r["fo"], r["top"][0], r["top"][1], "   expiry day" if g[0] == "expiry days" else ""))
    return runs


if __name__ == "__main__":
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        main(gate.read)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
