# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/a1_diag.py
"""Diagnostic on days ALREADY SEEN by the one look of 2026-12-02 (Q1 gates b1 and b3, same days, same loaders).

  python3 a1_diag.py Q1Q2_DIR OUT_DIR [--p3noise]

Descriptive only. It changes no recorded verdict, refuses any day after 2026-11-30 (the fresh days of the
replacement study), opens no database connection and writes nothing but OUT_DIR/diag_*.json and diag_summary.md.

Part 1 (always): why the call-arm pin and the put-arm pin differ (A1 = False). Each miss is classed:
  absent          the strike one arm picked is not in the other arm at all (that leg has no usable gamma there);
                  with the missing leg's state: no_price | no_price_quote_present | at_intrinsic | no_w_other | guard
  both_not_units  both pin strikes are in both arms, and at least one is outside the unit zone of P1's R1
  both_units      both pin strikes are in both arms and both are units
and two candidate statistics are read on the same runs (development figures, not results):
  A1c  the two arms' pins on the common universe (strikes present in BOTH arms)
  A1u  the same on the common universe restricted to units
Part 2 (--p3noise): the size of P3's price noise against its signal, for last-traded and mid prices and for
steps of 5, 10 and 15 minutes: the spread of the quiet-step residual, the predicted convexity on big steps,
and the two-step ratio on all scored legs and on legs whose predicted convexity is at least twice the noise.
"""
from __future__ import annotations
import json, math, os, sys
from collections import Counter, defaultdict
from statistics import median
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import run_q as rq  # noqa: E402
import expiry_solver as es  # noqa: E402
from merdian_compute.gamma_v2 import strike_gamma_v2  # noqa: E402

LAST_SEEN = "2026-11-30"
GATES = (("b1", "hocs", "2026-03-31", "2026-06-03", rq.D13), ("b3", "ocs", "2026-08-26", "2026-11-30", frozenset()))
STEPS = (("5", (4, 6)), ("10", (9, 11)), ("15", (14, 16)))
BANDS = ("A", "B", "C", "D")


def guard(day):
    if day > LAST_SEEN:
        raise SystemExit("STOP: %s is after %s. This diagnostic reads seen days only." % (day, LAST_SEEN))


# ------------------------------------------------------------------ part 1: A1
def arm(S, K, g, oic, oip):
    """strike -> gross for one arm (g = that leg's gammas), built as es.pin builds it."""
    out = {}
    for k, a, oc, op in zip(K, g, oic, oip):
        if abs(k - S) > es.PIN_BAND * S or (oc + op) <= 0:
            continue
        gs, _ = strike_gamma_v2(es._g(a), None, float(k), float(S))
        if gs is None:
            continue
        gross = gs * (oc + op) * S * S / 1e7
        if gross > 0:
            out[float(k)] = gross
    return out


def top(g, S):
    """(pin, near_tie) of a strike -> gross map, with es.pin's ordering and near-tie rule."""
    if not g:
        return None, False
    rows = sorted((-v, abs(k - S), k) for k, v in g.items())
    near = len(rows) > 1 and (rows[1][0] / rows[0][0]) >= es.NEAR_TIE
    return rows[0][2], near


def leg_state(r, s, side, k):
    """Why a leg has no usable gamma at strike k. side: 'call' or 'put'."""
    i = int(np.argmin(np.abs(s["K"] - k)))
    px = s["C" if side == "call" else "P"][i]
    if not np.isfinite(px):
        q = r.get("Cm" if side == "call" else "Pm")
        return "no_price_quote_present" if (q is not None and np.isfinite(q[i])) else "no_price"
    w = s["wc" if side == "call" else "wp"][i]
    if not np.isfinite(w):
        intr = max(s["F"] - k, 0.0) if side == "call" else max(k - s["F"], 0.0)
        return "at_intrinsic" if px <= intr + es.TICK + 1e-9 else "no_w_other"
    return "guard"


def classify(r, s):
    """One run: the recorded A1 (from es.p1), the class of a miss, and the candidate statistics."""
    S, K = s["S"], s["K"]
    ca, pa = arm(S, K, s["gc"], r["oic"], r["oip"]), arm(S, K, s["gp"], r["oic"], r["oip"])
    pc, tc = top(ca, S)
    pp, tp = top(pa, S)
    q = es.p1(s, r["oic"], r["oip"])
    mine = None if (pc is None or pp is None or tc or tp) else (pc == pp)
    if mine != q["A1"]:
        raise SystemExit("STOP: the diagnostic's arms do not reproduce es.p1 (A1 %r against %r)" % (mine, q["A1"]))
    common = set(ca) & set(pa)
    uk = set(float(x) for x in K[es.units(s)])
    out = {"A1": q["A1"], "near": q["near_tie"], "n_call": len(ca), "n_put": len(pa), "n_common": len(common)}
    for name, keep in (("A1c", common), ("A1u", common & uk)):
        a, ta = top({k: ca[k] for k in keep}, S)
        b, tb = top({k: pa[k] for k in keep}, S)
        out[name] = None if (a is None or ta or tb) else (a == b)
        if name == "A1c" and out[name] is False:
            out["A1c_miss_units"] = bool(a in uk and b in uk)
    own, _ = es.pin(S, K, s["gc"], s["gp"], r["oic"], r["oip"])
    out["own_legs"] = None if own is None else ("both" if own in common else "call_only" if own in ca else
                                                "put_only" if own in pa else "none")
    if q["A1"] is False:
        absent = ([("put", pc)] if pc not in pa else []) + ([("call", pp)] if pp not in ca else [])
        if absent:
            out["cls"] = "absent"
            out["why"] = [side + ":" + leg_state(r, s, side, k) for side, k in absent]
        else:
            out["cls"] = "both_units" if (pc in uk and pp in uk) else "both_not_units"
            out["e"] = [abs(math.log(ca[k] / pa[k])) for k in (pc, pp)]
        out["dist_pct"] = abs(pc - pp) / S * 100.0
        out["own_is"] = "call_arm" if own == pc else "put_arm" if own == pp else "neither"
    return out


def rate(v):
    v = [x for x in v if x is not None]
    return (round(sum(1 for x in v if x) / len(v), 4), len(v)) if v else (None, 0)


def days_hold(rows, key):
    """Days on which the statistic holds on >= 90 % of its runs; a day counts with >= 6 runs having a value."""
    by = defaultdict(list)
    for x in rows:
        if x[key] is not None:
            by[x["day"]].append(x[key])
    cnt = [d for d, v in by.items() if len(v) >= 6]
    return sum(1 for d in cnt if sum(by[d]) / len(by[d]) >= 0.90), len(cnt)


def agg_a1(rows):
    miss = [x for x in rows if x["A1"] is False]
    why = Counter(w for x in miss for w in x.get("why", []))
    es_ = [e for x in miss for e in x.get("e", [])]
    out = {"runs": len(rows), "days": len({x["day"] for x in rows}), "near_tie_runs": sum(1 for x in rows if x["near"]),
           "A1": rate([x["A1"] for x in rows]), "misses": len(miss),
           "miss_class": dict(Counter(x["cls"] for x in miss)), "absent_why": dict(why),
           "miss_dist_pct_median": round(median(x["dist_pct"] for x in miss), 3) if miss else None,
           "miss_e_median_both_present": round(median(es_), 4) if es_ else None,
           "miss_rule_pin_is": dict(Counter(x["own_is"] for x in miss)),
           "A1c": rate([x["A1c"] for x in rows]), "A1c_days_hold": days_hold(rows, "A1c"),
           "A1c_miss_both_units": sum(1 for x in rows if x.get("A1c_miss_units") is True),
           "A1c_miss_not_units": sum(1 for x in rows if x.get("A1c_miss_units") is False),
           "A1u": rate([x["A1u"] for x in rows]), "A1u_days_hold": days_hold(rows, "A1u"),
           "A1_days_hold": days_hold(rows, "A1"),
           "rule_pin_legs": dict(Counter(x["own_legs"] for x in rows if x["own_legs"] is not None)),
           "strikes_median": {k: median(x[k] for x in rows) for k in ("n_call", "n_put", "n_common")} if rows else None}
    return out


# ------------------------------------------------------------------ part 2: P3 noise against signal
def pairs_for(solved, stop, dte, day, lohi):
    ts, out = sorted(solved), []
    for t in ts:
        b = rq.band(t, stop)
        if b not in BANDS:
            continue
        nxt = [u for u in ts if lohi[0] <= u - t <= lohi[1]]
        if not nxt:
            continue
        u2 = min(nxt)
        o = es.p3(solved[t], rq.align(solved[u2], solved[t]["K"]), (stop - t) + 375.0 * dte, u2 - t)
        if o is not None and o["full"]:  # keep only what the two-step statistic reads, as arrays (memory)
            out.append({"day": day, "band": b, "o": {"dF": o["dF"], **{q: np.asarray(o[q], dtype=float) for q in ("y", "x", "d")}}})
    return out


def two_step(pairs):
    """es.p3_two_step with the legs kept: per big step y, x, d (legs with x >= 2 ticks) and k; and per band the
    quiet-step residuals y - x - k_band*d on legs with >= 2 ticks of assumed decay."""
    tk = es.P3_MIN_TICKS * es.TICK
    moves = defaultdict(list)
    for p in pairs:
        moves[p["day"]].append(abs(p["o"]["dF"]))
    scale = {d: median(v) / 0.6745 for d, v in moves.items() if len(v) >= es.P3_SCALE_MIN and median(v) > 0}
    pairs = [p for p in pairs if p["day"] in scale]
    z = lambda p: abs(p["o"]["dF"]) / scale[p["day"]]
    arr = lambda o: tuple(np.asarray(o[q], dtype=float) for q in ("y", "x", "d"))
    by_db, by_b, quiet = defaultdict(list), defaultdict(list), defaultdict(list)
    for p in pairs:
        if z(p) >= es.P3_QUIET:
            continue
        y, x, d = arr(p["o"])
        m = d <= -tk
        if not m.any():
            continue
        k = float(np.sum((y - x)[m]) / np.sum(d[m]))
        by_db[(p["day"], p["band"])].append(k); by_b[p["band"]].append(k)
        quiet[p["band"]].append((y[m], x[m], d[m]))
    res = {b: np.concatenate([y - x - median(by_b[b]) * d for y, x, d in v]) for b, v in quiet.items()}
    big = []
    for p in pairs:
        if z(p) < es.P3_MOVE:
            continue
        v = by_db.get((p["day"], p["band"]), [])
        if len(v) < es.P3_QUIET_MIN:
            v = by_b.get(p["band"], [])
        if len(v) < es.P3_QUIET_MIN:
            continue
        k = median(v)
        y, x, d = arr(p["o"])
        m = x >= tk
        big.append({"day": p["day"], "band": p["band"], "k": k, "y": y[m], "x": x[m], "d": d[m]})
    return res, big, len(pairs), sum(1 for p in pairs if z(p) < es.P3_QUIET)


def ratio_block(big, xmin):
    by_day, eg, en = defaultdict(list), [], []
    for b in big:
        m = b["x"] >= xmin
        if not m.any():
            continue
        c = b["y"][m] - b["k"] * b["d"][m]
        by_day[b["day"]].extend((c / b["x"][m]).tolist())
        eg.extend(np.abs(c - b["x"][m]).tolist()); en.extend(np.abs(c).tolist())
    v, c = es.p3_verdict(by_day)
    if c is None:
        return {"legs": 0, "days": 0, "verdict": v}
    return {"legs": c[3], "days": c[4], "median": round(c[0], 3), "lo": round(c[1], 3), "hi": round(c[2], 3), "verdict": v,
            "err_with_over_without": round(median(eg) / median(en), 3) if en and median(en) > 0 else None}


def agg_p3(pairs):
    res, big, n_pairs, n_quiet = two_step(pairs)
    out = {}
    tk = es.P3_MIN_TICKS * es.TICK
    for b in BANDS:
        bb = [x for x in big if x["band"] == b]
        r = res.get(b)
        if r is None or len(r) < 30:
            out[b] = {"quiet_legs": 0 if r is None else int(len(r)), "big_steps": len(bb), "note": "under 30 quiet legs"}
            continue
        sd = 1.4826 * float(np.median(np.abs(r - np.median(r))))
        xs = np.concatenate([x["x"] for x in bb]) if bb else np.array([])
        q = lambda a, p: [round(float(v) / es.TICK, 2) for v in np.percentile(a, p)]
        out[b] = {"quiet_legs": int(len(r)), "big_steps": len(bb),
                  "residual_ticks_p5_25_50_75_95": q(r, [5, 25, 50, 75, 95]), "noise_sd_ticks": round(sd / es.TICK, 2),
                  "scored_legs": int(len(xs)), "x_ticks_p25_50_75_90": q(xs, [25, 50, 75, 90]) if len(xs) else None,
                  "all": ratio_block(bb, tk), "eligible_x_ge_2sd": ratio_block(bb, max(tk, 2 * sd))}
    out["steps_used"] = n_pairs; out["quiet_steps"] = n_quiet
    return out


# ------------------------------------------------------------------ driver
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__); sys.exit(2)
    p3n = "--p3noise" in sys.argv
    dq, out = (os.path.abspath(x) for x in args)
    os.makedirs(out, exist_ok=True)
    man = rq.manifest(dq)
    counts = defaultdict(int)
    a1, p3 = {}, {}
    for gate, src, d0, d1, skip in GATES:
        for sym in rq.SYMS:
            rows = []
            prs = defaultdict(list)  # (arm, kind, step) -> pairs
            for e in rq.expiry_days(man, src, sym, d0, d1):
                if (sym, e) in skip:
                    continue
                stop = rq.stop_for(e, sym)
                for d, kind, dte in [(e, "expiry", 0)] + [(c, "control", k) for c, k in rq.controls_for(man, src, sym, e)]:
                    if (sym, d) in skip:
                        continue
                    guard(d)
                    runs = rq.load_snap(dq, src, sym, d, counts)
                    sl, sm = {}, {}
                    for r in runs:
                        s = rq.solve(r)
                        if s is None:
                            continue
                        sl[r["t"]] = s
                        b = rq.band(r["t"], stop)
                        if b is not None:
                            c = classify(r, s)
                            c.update(day=d, kind=kind, band=b)
                            rows.append(c)
                        if p3n and src == "ocs":
                            m = rq.solve(r, use_mid=True)
                            if m is not None:
                                sm[r["t"]] = m
                    if p3n:
                        for name, lohi in STEPS:
                            prs[("ltp", kind, name)] += pairs_for(sl, stop, dte, d, lohi)
                            if sm:
                                prs[("mid", kind, name)] += pairs_for(sm, stop, dte, d, lohi)
                    print("%s %s %s %s runs %d" % (gate, sym, d, kind, len(runs)), flush=True)
            a1[gate + " " + sym] = {kind: {b: agg_a1([x for x in rows if x["kind"] == kind and x["band"] == b])
                                           for b in BANDS + ("E",) if any(x["kind"] == kind and x["band"] == b for x in rows)}
                                    for kind in ("expiry", "control")}
            for (arm_, kind, name), v in sorted(prs.items()):
                p3.setdefault("%s %s %s" % (gate, arm_, sym), {}).setdefault(kind, {})[name] = agg_p3(v)
    json.dump(a1, open(os.path.join(out, "diag_a1.json"), "w"), indent=1, sort_keys=True)
    if p3n:
        json.dump(p3, open(os.path.join(out, "diag_p3noise.json"), "w"), indent=1, sort_keys=True)
    s = summary(a1, p3)
    open(os.path.join(out, "diag_summary.md"), "w").write(s)
    print(s)
    print("DIAG DONE")


def summary(a1, p3):
    L = ["# Diagnostic on seen days (descriptive; no verdict changes)", "",
         "## Part 1: A1 misses and the candidate statistics", "",
         "| Gate, index | Kind | Band | A1 (runs) | Misses | Absent | Both, not units | Both, units | A1c (runs) | A1c days | A1u (runs) | Rule pin on both legs |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    f = lambda t: "-" if t[0] is None else "%.2f (%d)" % t
    for g in sorted(a1):
        for kind in ("expiry", "control"):
            for b, v in sorted(a1[g].get(kind, {}).items()):
                mc, legs = v["miss_class"], v["rule_pin_legs"]
                tot = sum(legs.values())
                L.append("| %s | %s | %s | %s | %d | %d | %d | %d | %s | %d of %d | %s | %s |" % (
                    g, kind, b, f(v["A1"]), v["misses"], mc.get("absent", 0), mc.get("both_not_units", 0), mc.get("both_units", 0),
                    f(v["A1c"]), v["A1c_days_hold"][0], v["A1c_days_hold"][1], f(v["A1u"]),
                    "-" if not tot else "%.2f (%d)" % (legs.get("both", 0) / tot, tot)))
    L += ["", "State of the missing leg where a miss is 'absent' (all bands, by gate, index and kind):", ""]
    for g in sorted(a1):
        for kind in ("expiry", "control"):
            c = Counter()
            for v in a1[g].get(kind, {}).values():
                c.update(v["absent_why"])
            L.append("- %s %s: %s" % (g, kind, ", ".join("%s %d" % kv for kv in sorted(c.items())) or "none"))
    if p3:
        L += ["", "## Part 2: P3 noise against signal (ticks of 0.05)", "",
              "| Gate, price, index | Kind | Step | Band | Quiet legs | Noise sd | Scored legs | x median | All: ratio [interval] legs/days | Eligible (x >= 2 sd): ratio [interval] legs/days | Error with / without convexity |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        rb = lambda r: "-" if not r.get("legs") else "%.2f [%.2f, %.2f] %d/%d %s" % (r["median"], r["lo"], r["hi"], r["legs"], r["days"], r["verdict"])
        for g in sorted(p3):
            for kind in ("expiry", "control"):
                for name, _ in STEPS:
                    for b in BANDS:
                        v = p3[g].get(kind, {}).get(name, {}).get(b)
                        if not v or "noise_sd_ticks" not in v:
                            continue
                        xm = v["x_ticks_p25_50_75_90"][1] if v["x_ticks_p25_50_75_90"] else None
                        L.append("| %s | %s | %s | %s | %d | %.1f | %d | %s | %s | %s | %s |" % (
                            g, kind, name, b, v["quiet_legs"], v["noise_sd_ticks"], v["scored_legs"], xm, rb(v["all"]),
                            rb(v["eligible_x_ge_2sd"]), v["eligible_x_ge_2sd"].get("err_with_over_without")))
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
