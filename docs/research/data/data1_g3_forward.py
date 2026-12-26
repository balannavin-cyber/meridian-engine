#!/usr/bin/env python3
"""MR-DATA, second DIAGNOSIS of the net difference in gate G3. It judges nothing and changes no verdict.
Question: does the difference come from our prices, or from the vendor's assumed forward?

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_g3_forward.py )

Fixed before the run, nothing is fitted. The engine's note of 18 Nov 2026 (docs/research/s106, section 5) found that the vendor behaves as if
the forward were spot plus about 10 % a year, not the forward the option prices imply. So the SAME bars, legs and runs as the gate are solved
once more on forward = spot x exp(r x T), r = 10 %, price taken undiscounted at the same r, each leg on its own volatility, mean of the two
gammas by rule v1.2, as the vendor's gamma is used. T = calendar time from the mark to the contract's stop, 15:40, 365-day year. r = 0 and r = 6.5 % (the older house solver's rate) are
shown beside it. If r = 10 % brings our net onto the stored net, the prices are not the cause.
Only the gammas change: open interest, spot, filled strikes and the band are as in the gate. Differences in % of the stored gross.
NIFTY, October 2026, front expiry, the same 1,199 runs. Box, read-only (merdian_ro). Nothing is written.
"""
import math
import os
import sys
from collections import defaultdict
from datetime import date, timedelta
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import data1_solve as S  # noqa: E402
from data1_g3_formula import FROM, SKIP, TO, num  # noqa: E402
from data1_g3_own import FIRST, day_bars, legs_at, stored_runs  # noqa: E402

RATES, STOP = (0.0, 0.065, 0.10), 940
COLS = ("ours",) + tuple("r %.1f %%" % (100 * r) for r in RATES)


def on_rate(spot, legs, mark, o, minutes, r):
    """Run figures by rule v1.2, the legs' own volatilities solved on the forward spot x exp(r x T)."""
    s, t = float(spot), minutes / 525600.0
    F, K, grow, rows = s * math.exp(r * t), o["K"], math.exp(r * t), []
    ws = []
    for t_, call in (("CE", True), ("PE", False)):
        px = np.full(len(K), np.nan)
        for i, k in enumerate(K):
            p, _, tr = legs.get((float(k), t_), (None, 0, None))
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
    for t_, w in (("CE", np.where(ok, wc, fill)), ("PE", np.where(ok, wp, fill))):
        with np.errstate(all="ignore"):
            g = S.ES.leg_gamma(s, F, K, w)
        rows += [{"strike": repr(float(k)), "option_type": t_, "oi": (legs.get((float(k), t_)) or (0, 0))[1], "spot": spot, "gamma": float(x) if np.isfinite(x) else None} for k, x in zip(K, g)]
    return S.V.summarise_v2_run(S.V.build_v2_strike_rows(rows, spot))


def main(read, days=None, out=print, first=FIRST):
    days = days or [FROM + timedelta(n) for n in range((TO - FROM).days + 1) if (FROM + timedelta(n)).weekday() < 5 and FROM + timedelta(n) not in SKIP]
    carry, runs = {}, []
    for day in days:
        d, bars = day.isoformat(), day_bars(read, day)
        for m, s in sorted(stored_runs(read, day).items()):
            if d <= first:
                continue
            legs = legs_at(bars, carry, s["expiry"], m)
            o = S.solve_mark(s["spot"], legs, m)
            if o["blank"]:
                continue
            minutes = (date.fromisoformat(s["expiry"]) - day).days * 1440 + STOP - m
            figs = [o] + [on_rate(s["spot"], legs, m, o, minutes, r) for r in RATES]
            if any(f is None for f in figs):
                continue
            spot, u = float(s["spot"]), 100 / s["gross"]
            runs.append({"d": d, "e": s["expiry"] == d, "early": m < 600, "a": s["net"] * u, "net": [f["net_cr"] * u for f in figs], "gross": [f["gross_band_cr"] * u for f in figs],
                         "ours_f": o["forward"] - spot, "vend_f": spot * math.expm1(0.10 * minutes / 525600.0)})
        for k, v in bars.items():
            if v:
                carry[k] = v[max(v)][1]
    p95 = lambda x: sorted(x)[min(len(x) - 1, int(0.95 * len(x)))]
    groups = [("%s, %s" % ("expiry days" if e else "ordinary days", "before 10:00" if b else "from 10:00"), [r for r in runs if (r["e"], r["early"]) == (e, b)]) for e in (False, True) for b in (True, False)]
    out("SECOND DIAGNOSIS, no verdict. %d runs. 'ours' = the gate's solve on the forward of put-call parity; the others = the same prices on spot x exp(r x T)" % len(runs))
    out("\nNET, size of the difference from the stored net, %% of stored gross: median / 95th percentile\n%-28s %5s  %s" % ("group", "runs", "  ".join("%15s" % c for c in COLS)))
    for name, x in groups:
        out("%-28s %5d  %s" % (name, len(x), "  ".join("%15s" % ("%.2f / %.2f" % (median(v), p95(v))) for v in ([abs(r["net"][i] - r["a"]) for r in x] for i in range(len(COLS)))) if x else ""))
    out("\nGROSS, the same\n%-28s %5s  %s" % ("group", "runs", "  ".join("%15s" % c for c in COLS)))
    for name, x in groups:
        out("%-28s %5d  %s" % (name, len(x), "  ".join("%15s" % ("%.2f / %.2f" % (median(v), p95(v))) for v in ([abs(r["gross"][i] - 100) for r in x] for i in range(len(COLS)))) if x else ""))
    out("\nWRONG SIGNS, runs with a stored net of 5 %% of gross or more\n%-28s %5s  %s" % ("group", "runs", "  ".join("%15s" % c for c in COLS)))
    for name, x in groups:
        t = [r for r in x if abs(r["a"]) >= 5.0]
        out("%-28s %5d  %s" % (name, len(t), "  ".join("%15d" % sum((r["net"][i] > 0) != (r["a"] > 0) for r in t) for i in range(len(COLS)))))
    out("\nBY DAY, medians. forward less spot in points; net less stored net WITH its sign, %% of gross\nday           runs  %9s  %9s  %s" % ("parity", "at 10 %", "  ".join("%9s" % c for c in COLS)))
    for d in sorted({r["d"] for r in runs}):
        x = [r for r in runs if r["d"] == d]
        out("%s %s %4d  %9.1f  %9.1f  %s" % (d, "E" if x[0]["e"] else " ", len(x), median(r["ours_f"] for r in x), median(r["vend_f"] for r in x),
            "  ".join("%+9.2f" % median(r["net"][i] - r["a"] for r in x) for i in range(len(COLS)))))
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
