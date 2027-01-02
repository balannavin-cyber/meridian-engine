#!/usr/bin/env python3
"""MR-DATA, DIAGNOSIS of gate S4's miss (SENSEX, net gamma and DEX on the vendor's forward, 2 Jan 2027). IT JUDGES NOTHING, changes no verdict and proposes no line. Box, read-only.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_s4_diag.py )

ORDERED by the engine, 2 Jan 2027, 06:24 IST. Definitions written before any figure by day was seen. The same nine days, front, runs, legs, solve and 10 % a year as S4; no other rate is
tried. Counts and gaps in % of the stored gross (N1: gross gamma in the 5 % band; DEX: gross of the stored book). OUTSIDE = a run outside S4's wide line: N1 2.5 (expiry day 5.0), DEX 3.0.
Code of S4, data1_net.py and data1_g3_sign.py (NIFTY's diagnosis of 26 Dec), unchanged, sha256 in FILES.

CHECK FIRST  ours is built here strike by strike. It must equal S4's own net on every run, and the counts of outside runs must be S4's: N1 ordinary 8 and 49, expiry 0 and 0, DEX 6 and 6.
             If not: NOT THE SAME RUNS, and nothing below counts
(a) BY DAY   for N1 and DEX: days to expiry, runs, outside before and from 10:00, median and 95th percentile of the size, and the median WITH its sign. And outside runs by day and hour
(b) ONE INPUT AT A TIME   stored -> only the gamma (delta) ours -> only the open interest ours -> both (S4). For each: outside runs, median, 95th percentile
(c) WHERE    the gap of a run is split strike by strike into parts that add up to it:
               gamma in    (our gamma - vendor's) x stored open interest, strikes inside the 5 % band
               gamma out   the same outside the band, where the vendor has a gamma
               no vendor   the same where the stored row has no gamma, or 0
               OI          our gamma x (bars' open interest - stored), on strikes of our chain
               strikes     our gamma x the bars' open interest on strikes without a stored row: not in our chain, or there without open interest
             beside them, overlapping: FILLED, what of the first three stands on strikes without a price of their own. DEX: delta in, delta out, OI
             ROUNDING: our gamma rounded to five decimals before the sum, everything else as in S4. How many runs are outside then; and how many stored gammas have more than five decimals
(d) NEW FRONT  6 and 13 November apart: first sessions of a new front

WHAT WOULD POINT TO WHAT, said beforehand. Each is answered YES or NO with its figures, on the 57 outside runs of N1's ordinary days; several can be YES. A YES is a pointer, not a proof.
  ONE DAY       one day holds 80 % or more of them
  NEW FRONT     6 and 13 November together hold 80 % or more of them: the carried reading of the day before
  OPEN INTEREST half or more of them stay outside when only the open interest is ours, and less than half when only the gamma is ours: the bars' open interest, by day
  GAMMA         the other way round
  FAR STRIKES   gamma out and no vendor together make half or more of the gap (median of the shares): the sum over all strikes against a gross over the band only
  ROUNDING      half or more of them come inside when our gamma is rounded to five decimals
  OUR FILL      filled strikes make half or more of the gap: OUR METHOD, to be repaired first
  ONE SIDE      on 90 % or more of them the gap has the sign of its day, GAMMA is YES, and the days that hold 80 % of them hold half or more of DEX's outside runs too. That is what another
                forward or clock at the vendor on those days would look like: one direction, inside the band, in both series. It cannot tell a forward from a clock, and no rate is tried
  NONE          no YES, or GAMMA alone with both signs: the two solves differ in shape, and the cause is not found here
"""
import hashlib
import os
import sys
from collections import Counter, defaultdict
from datetime import date
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILES = {"data1_s4.py": "62e88fcefa296943f94e22b6e3f5e91ecea235770eeba9644f36ee592413e18e", "data1_g3_sign.py": "c40b83daf4b61d3274074114616b6511f4c4a024336c166e6adddd99ad7dcc02"}
AS_S4 = {("N1", "ordinary", 0): 8, ("N1", "ordinary", 1): 49, ("N1", "expiry", 0): 0, ("N1", "expiry", 1): 0, ("DEX", "ordinary", 0): 6, ("DEX", "ordinary", 1): 6}
NEW_FRONT = ("2026-11-06", "2026-11-13")
N1_PARTS, DEX_PARTS = ("gamma in", "gamma out", "no vendor", "OI", "strikes"), ("delta in", "delta out", "OI")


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


def own_price(N, legs, mark, K, F, grow):
    """Strikes that have a volatility of their own, by data1_net's rule; the others are filled."""
    good, S, np = set(), N.S, N.np
    for o, call in (("CE", True), ("PE", False)):
        px = np.full(len(K), np.nan)
        for i, k in enumerate(K):
            p, _, tr = legs.get((float(k), o), (None, 0, None))
            if p is not None and tr is not None and 0 < mark - tr <= S.FRESH_MIN:
                px[i] = p * grow
        good |= {float(k) for k, w in zip(K, S.ES.solve_w(px, F, K, call)) if np.isfinite(w)}
    return good


def rounded_rows(N, Q, x, legs, spot):
    """our_rows with our gamma rounded to five decimals, as the vendor's is stored."""
    plain = N.S.ES.leg_gamma
    try:
        N.S.ES.leg_gamma = lambda *a: N.np.round(plain(*a), 5)
        return Q.our_rows(x, legs, spot)
    finally:
        N.S.ES.leg_gamma = plain


def gamma_run(N, Q, spot, legs, mark, F, grow, stored, net, gross):
    """One run of N1. stored: {strike: (gamma or None, call less put open interest, in band)}."""
    K, _, wc, wp = N.on_forward(spot, legs, mark, F, grow)
    x = {"forward": F, "K": K, "wc": wc, "wp": wp}
    ours, unit = Q.our_rows(x, legs, spot), float(spot) ** 2 / 1e7 / gross * 100
    parts, _, og, oo = Q.split(ours, stored, spot, gross)
    extra = sum(g * q for k, (g, q, _) in ours.items() if k not in stored) * unit
    parts["strikes"], parts["OI"] = extra, parts["OI"] - extra
    a, own = 100 * net / gross, own_price(N, legs, mark, K, F, grow)
    filled = sum(((ours[k][0] if k in ours else 0.0) - (gs or 0.0)) * ds for k, (gs, ds, _) in stored.items() if k not in own) * unit
    r5 = sum(g * q for g, q, _ in rounded_rows(N, Q, x, legs, spot).values()) * unit
    both = sum(g * q for g, q, _ in ours.values()) * unit
    return {"gap": both - a, "parts": parts, "gamma": og - a, "OI": oo - a, "round": r5 - a, "filled": filled, "net": both * gross / 100}


def delta_run(N, spot, legs, mark, F, grow, text):
    """One run of DEX: stored book, and the exchange of delta and open interest."""
    np, s = N.np, float(spot)
    vend, oi, by_put = N.vendor_delta(spot, text)
    K, wd, _, wp = N.on_forward(spot, legs, mark, F, grow)
    wd = np.where([float(k) in by_put for k in K], np.where(np.isfinite(wp), wp, wd), wd)
    d = {float(k): float(v) for k, v in zip(K, np.asarray(N.S.ES.ncdf(np.log(F / K) / wd + 0.5 * wd)))}
    q = lambda book, k: tuple((book.get((k, o)) or 0) for o in ("CE", "PE"))
    bars = {k: (v[1] or 0) for k, v in legs.items()}
    u, parts, gross = s / 1e7, dict.fromkeys(DEX_PARTS, 0.0), 0.0
    net = lambda dd, c, p: (dd * c + (dd - 1) * p) * u
    tot = Counter()
    for k, dv in vend.items():
        (c, p), (bc, bp) = q(oi, k), q(bars, k)
        gross += (abs(dv) * c + abs(dv - 1) * p) * u
        do, mine = d.get(k, dv), k in d                          # a strike the bars do not have counts as open interest 0 there
        bc, bp = (bc, bp) if mine else (0, 0)
        tot["stored"] += net(dv, c, p); tot["delta"] += net(do, c, p); tot["OI"] += net(dv, bc, bp); tot["both"] += net(do, bc, bp)
        parts["delta in" if abs(k / s - 1) <= 0.05 else "delta out"] += net(do, c, p) - net(dv, c, p)
        parts["OI"] += net(do, bc, bp) - net(do, c, p)
    pc = lambda v: 100 * v / gross
    return {"gap": pc(tot["both"] - tot["stored"]), "parts": {k: pc(v) for k, v in parts.items()}, "delta": pc(tot["delta"] - tot["stored"]), "OI": pc(tot["OI"] - tot["stored"]), "net": tot["both"]}


def main(read, days=None, out=print, anchor=None, as_s4=None, new_front=NEW_FRONT):
    A, G, N, Q = form()
    read, days, as_s4 = A.front_only(read, G), days or N.NOV, AS_S4 if as_s4 is None else as_s4
    carry, runs, worst, adds, fine, stored_n = {}, [], 0.0, 0.0, 0, 0
    last = lambda bars: carry.update({k: v[max(v)][1] for k, v in bars.items() if v})
    last(Q.day_bars(read, anchor or N.ANCHOR))
    for day in days:
        d, bars, rows = day.isoformat(), Q.day_bars(read, day), defaultdict(dict)
        for r in read(Q.STRIKES.format(w=Q.scope(day))):
            g = Q.num(r["gamma_strike"])
            rows[r["run_id"]][Q.num(r["strike"])] = (g or None, Q.num(r["oi_call"]) - Q.num(r["oi_put"]), r["in_band"])
            stored_n += bool(g)
            fine += bool(g) and abs(g * 1e5 - round(g * 1e5)) > 1e-6
        front = None
        for r in sorted(read(Q.RUNS.format(w=Q.scope(day))), key=lambda r: r["at_s"]):
            m, e = Q.minute(r["at_s"]), r["expiry_date"]
            if m is None or not 560 <= m <= (900 if e == d else 910):
                continue
            front, t = e, N.years(day, e, m)
            legs, up = Q.legs_at(bars, carry, e, m), N.math.exp(N.RATE * t)
            if N.S.solve_mark(r["spot"], legs, m)["blank"]:
                continue
            x = gamma_run(N, Q, r["spot"], legs, m, float(r["spot"]) * up, up, rows[r["run_id"]], Q.num(r["net_cr"]), Q.num(r["gross_band_cr"]))
            s4 = N.net_gamma(r["spot"], legs, m, float(r["spot"]) * up, up)
            worst, adds = max(worst, abs(x["net"] - s4) / Q.num(r["gross_band_cr"]) * 100), max(adds, abs(sum(x["parts"].values()) - x["gap"]))
            runs.append(dict(x, p="N1", d=d, m=m, kind="expiry" if e == d else "ordinary", wide=5.0 if e == d else 2.5, dte=(date.fromisoformat(e) - day).days))
        for r in read(N.CHAIN.format(w=Q.scope(day), e="date '%s'" % front)) if front and front != d else ():
            m, e = Q.minute(r["at_s"]), r["expiry_date"]
            if m is None or not 560 <= m <= 910 or e != front:
                continue
            legs, up = Q.legs_at(bars, carry, e, m), N.math.exp(N.RATE * N.years(day, e, m))
            if N.S.solve_mark(r["spot"], legs, m)["blank"]:
                continue
            x, (vend, _, by_put) = delta_run(N, r["spot"], legs, m, float(r["spot"]) * up, up, r["legs"]), N.vendor_delta(r["spot"], r["legs"])
            s4 = N.our_book(r["spot"], legs, m, float(r["spot"]) * up, up, vend, by_put)
            worst, adds = max(worst, abs(x["net"] - s4[0]) / s4[1] * 100), max(adds, abs(sum(x["parts"].values()) - x["gap"]))
            runs.append(dict(x, p="DEX", d=d, m=m, kind="ordinary", wide=3.0, dte=(date.fromisoformat(e) - day).days))
        last(bars)
    for r in runs:
        r["out"] = abs(r["gap"]) > r["wide"]
    p95 = lambda v: sorted(v)[min(len(v) - 1, int(0.95 * len(v)))]
    size = lambda v: "%6.2f / %6.2f" % (median(map(abs, v)), p95(list(map(abs, v)))) if v else "     - /      -"
    pick = lambda p, **k: [r for r in runs if r["p"] == p and all(r[a] == b for a, b in k.items())]
    out("DIAGNOSIS OF GATE S4, SENSEX. NO VERDICT. All in %% of the stored gross.\nSCOPE: front expiry, %s, Fyers bars, stored spot, spot plus 10 %% a year, as S4." % ", ".join(d.isoformat() for d in days))
    counts = {(p, k, h): sum(r["out"] for r in pick(p, kind=k) if (r["m"] >= 600) == bool(h)) for p, k, h in as_s4}
    same = counts == as_s4 and worst < 1e-6 and adds < 1e-6
    out("CHECK: outside runs %s\n       ours here against S4's ours, largest difference %.9f; the parts add up within %.9f: %s" % (
        "  ".join("%s %s %s %d (S4 %d)" % (p, k, "from 10:00" if h else "before 10:00", counts[(p, k, h)], as_s4[(p, k, h)]) for p, k, h in as_s4), worst, adds, "THE SAME RUNS" if same else "NOT THE SAME RUNS: nothing below counts"))
    names = sorted({(r["d"], r["dte"]) for r in runs})
    for p in ("N1", "DEX"):
        out("\n(a) %s BY DAY\nday         dte   runs  outside: before / from 10:00   size: median / 95th pct   median with sign   outside above / below" % p)
        for d, dte in names:
            x = pick(p, d=d)
            if x:
                o = [r for r in x if r["out"]]
                out("%s  %3d   %4d  %16d / %3d           %s         %+7.2f            %3d / %3d%s" % (d, dte, len(x), sum(r["m"] < 600 for r in o), sum(r["m"] >= 600 for r in o), size([r["gap"] for r in x]),
                    median(r["gap"] for r in x), sum(r["gap"] > 0 for r in o), sum(r["gap"] < 0 for r in o), "   EXPIRY DAY" if dte == 0 else "   NEW FRONT" if d in new_front else ""))
        out("    outside by hour: " + "   ".join("%s %s" % (d[5:], " ".join("%02dh %d" % (h, n) for h, n in sorted(Counter(r["m"] // 60 for r in pick(p, d=d, out=True)).items()))) for d, _ in names if pick(p, d=d, out=True)))
    for p, one in (("N1", "gamma"), ("DEX", "delta")):
        out("\n(b) %s, ONE INPUT AT A TIME. outside, then size: median / 95th pct\nday          runs   only the %s ours       only the open interest ours   both, as S4%s" % (p, one, "           our gamma rounded to 5 decimals" if p == "N1" else ""))
        for d, _ in names + [("ordinary", None)]:
            x = pick(p, d=d) if d != "ordinary" else pick(p, kind="ordinary")
            if x:
                out("%-10s   %4d   " % (d, len(x)) + "       ".join("%3d  %s" % (sum(abs(r[k]) > r["wide"] for r in x), size([r[k] for r in x])) for k in (one, "OI", "gap") + (("round",) if p == "N1" else ())))
    out("stored gammas with more than five decimals: %d of %d" % (fine, stored_n))
    for p, parts in (("N1", N1_PARTS), ("DEX", DEX_PARTS)):
        out("\n(c) %s, WHERE THE GAP SITS. median with sign, then median size; all runs of the day, and the outside ones of all ordinary days\n%-18s %5s  %s%s" % (p, "", "runs", "  ".join("%16s" % q for q in parts), "            FILLED" if p == "N1" else ""))
        rowsets = [(d, pick(p, d=d)) for d, _ in names] + [("OUTSIDE, ordinary", pick(p, kind="ordinary", out=True))]
        for name, x in rowsets:
            if x:
                f = lambda v: "%+7.2f  %7.2f" % (median(v), median(map(abs, v)))
                out("%-18s %5d  %s%s" % (name, len(x), "  ".join("%16s" % f([r["parts"][q] for r in x]) for q in parts), "  %16s" % f([r["filled"] for r in x]) if p == "N1" else ""))
    bad, dex = pick("N1", kind="ordinary", out=True), pick("DEX", out=True)
    out("\nWHAT POINTS TO WHAT, on the %d outside runs of N1's ordinary days. A pointer, not a proof; no verdict" % len(bad))
    ans, n = {}, len(bad)
    if n:
        say = lambda name, yes, text: (ans.__setitem__(name, bool(yes)), out("%-14s %-4s %s" % (name, "YES" if yes else "no", text)))
        by = Counter(r["d"] for r in bad).most_common()
        say("ONE DAY", by[0][1] >= 0.8 * n, "%s holds %d of %d" % (by[0] + (n,)))
        new = sum(c for d, c in by if d in new_front)
        say("NEW FRONT", new >= 0.8 * n, "%s hold %d of %d" % (" and ".join(new_front), new, n))
        go, oo = (sum(abs(r[k]) > r["wide"] for r in bad) for k in ("gamma", "OI"))
        say("OPEN INTEREST", oo >= 0.5 * n > go, "outside with only the open interest ours %d, with only the gamma ours %d, of %d" % (oo, go, n))
        say("GAMMA", go >= 0.5 * n > oo, "the same figures")
        share = lambda f: median(100 * f(r) / r["gap"] for r in bad)
        far, fill, inside = share(lambda r: r["parts"]["gamma out"] + r["parts"]["no vendor"]), share(lambda r: r["filled"]), sum(abs(r["round"]) <= r["wide"] for r in bad)
        say("FAR STRIKES", far >= 50, "median share of the gap %.1f %%" % far)
        say("ROUNDING", inside >= 0.5 * n, "%d of %d come inside with our gamma rounded" % (inside, n))
        say("OUR FILL", fill >= 50, "median share of the gap %.1f %%" % fill)
        sign = {d: median(r["gap"] for r in pick("N1", d=d)) > 0 for d, _ in by}
        one, hold, tot = sum((r["gap"] > 0) == sign[r["d"]] for r in bad), [], 0
        for d, c in by:
            if tot < 0.8 * n:
                hold.append(d)
                tot += c
        both = sum(r["d"] in hold for r in dex)
        say("ONE SIDE", one >= 0.9 * n and ans["GAMMA"] and dex and both >= 0.5 * len(dex), "%d of %d have the sign of their day; the days %s hold %d of DEX's %d outside runs" % (one, n, ", ".join(x[5:] for x in hold), both, len(dex)))
        say("NONE", not any(ans.values()) or [k for k, v in ans.items() if v] == ["GAMMA"], "")
    out("DIAGNOSIS ENDED. S4's verdict stays FAIL.")
    return same, ans, counts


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
