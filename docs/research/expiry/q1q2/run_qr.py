# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/run_qr.py
"""Q1-R: the run script for expiry_q1r_prereg_FROZEN_2026-12-03.md. The frozen text governs; this adds no
check and no parameter. Reads the extracted files only; opens no database connection.

  python3 run_qr.py DATA_DIR OUT_DIR [--bse-stop MINUTE] [--exclude FILE]

DATA_DIR      ocs/<SYMBOL>_<YYYY-MM-DD>.csv and manifest.tsv, as q1q2/extract.py writes them
--bse-stop    the operator's confirmed BSE stop time from 2026-12-07 as a minute of the IST day (decision D10,
              e.g. 930 for 15:30). Without it, SENSEX days from that date are left out and counted
--exclude     a file of lines "SYMBOL,YYYY-MM-DD": days excluded for a reason recorded before any price was read
Writes OUT_DIR/results_q1r.json and summary_q1r.md.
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
import a1_diag as ad  # noqa: E402
import vol_diag as vd  # noqa: E402

D0, D1 = "2026-12-01", "2027-01-29"                    # section 3
FLOOR_DAYS = 8
RUN_FLOOR = {"A": 30, "B": 30, "C": 30, "D": 16}       # section 6
DAY_RUNS = {"A": 6, "B": 6, "C": 6, "D": 4}            # section 5, day rule
BANDS = ("A", "B", "C", "D")
SPREAD_TICKS, SPREAD_REL = 4, 0.05                      # section 4, usable quote
R_LINE, A_LINE, DAY_SHARE = 0.10, 0.90, 0.80
R_MARGIN, A_MARGIN = 0.05, 0.05
NC1_RISE = 0.03
P3_LEGS, P3_DAYS = 30, 4
SEED = 20261203
TK = es.P3_MIN_TICKS * es.TICK
# frozen response D (section 5): (symbol, kind, band, direction) -> log change of w
RESP = {("NIFTY", "expiry"): {"A": (0.0086, 0.0300), "B": (-0.0193, 0.0110), "C": (0.0256, -0.0211)},
        ("NIFTY", "control"): {"A": (-0.0031, 0.0087), "B": (-0.0037, 0.0108), "C": (0.0060, -0.0039)},
        ("SENSEX", "expiry"): {"A": (-0.0071, 0.0173), "B": (0.0108, 0.0268), "C": (-0.0224, -0.0420)},
        ("SENSEX", "control"): {"A": (-0.0010, 0.0087), "B": (0.0021, 0.0151), "C": (-0.0031, 0.0027)}}  # (up, down)


# ------------------------------------------------------------------ prices (section 4)
def quote_arm(bid, ask):
    """'pct' | 'tick' | None for a quote, and its mid. pct: spread <= 5 % of mid. tick: not pct, spread <= 4 ticks."""
    if bid is None or ask is None or bid <= 0 or ask < bid:
        return None, None
    mid = (bid + ask) / 2.0
    sp = ask - bid
    if sp <= SPREAD_REL * mid + 1e-12:
        return "pct", mid
    if sp <= SPREAD_TICKS * es.TICK + 1e-9:
        return "tick", mid
    return None, None


def load_day(dirp, sym, d, counts):
    """Runs of one day: the second price (last trade, Q1's screen) as rq.load_snap gives it, plus the primary
    price (mid of a usable quote) and each leg's admitting arm and spread over mid."""
    runs = rq.load_snap(dirp, "ocs", sym, d, counts)
    quotes = vd.load_quotes(dirp, sym, d)
    out = []
    for r in runs:
        q = quotes.get(r["t"])
        if q is None:
            raise SystemExit("STOP: no quote stamp for run %s %s %s" % (sym, d, r["t"]))
        n = len(r["K"])
        cq, pq = np.full(n, np.nan), np.full(n, np.nan)
        arms = {"C": [None] * n, "P": [None] * n}
        rel = {"C": np.full(n, np.nan), "P": np.full(n, np.nan)}
        for i, k in enumerate(r["K"]):
            for side, arr in (("C", cq), ("P", pq)):
                v = q.get((float(k), side))
                if v is None:
                    continue
                arm, mid = quote_arm(v[0], v[1])
                if arm:
                    arr[i] = mid; arms[side][i] = arm; rel[side][i] = (v[1] - v[0]) / mid
        r = dict(r, Cq=cq, Pq=pq, arms=arms, rel=rel)
        out.append(r)
    return out


def prim(r):
    """The run with the primary price in the C and P slots (for helpers written for one price)."""
    return dict(r, C=r["Cq"], P=r["Pq"])


# ------------------------------------------------------------------ per run (section 5)
def run_row(r, s, r_lag, prev_pin):
    rp = prim(r)
    c = ad.classify(rp, s)
    row = {"R1": es.p1(s, r["oic"], r["oip"])["R1"], "A1c": c["A1c"], "A1": c["A1"], "A1u": c["A1u"], "legs": c["own_legs"]}
    own, _ = es.pin(s["S"], s["K"], s["gc"], s["gp"], r["oic"], r["oip"])
    oi = es.oi_pin(s["S"], s["K"], r["oic"], r["oip"])
    row["pin"] = own
    row["oi_eq"] = None if (own is None or oi is None) else (own == oi)
    row["pin_same_as_prev"] = None if (own is None or prev_pin is None) else (own == prev_pin)
    row["R1_nc1"] = rq.nc1_r1(rp, prim(r_lag)) if r_lag is not None else None
    s2 = rq.solve(r)  # the second price
    if s2 is not None:
        q = es.p2(s, s2, r["oic"], r["oip"])
        row["R2"], row["A2"] = q["R2"], q["A2"]
        p2pin, _ = es.pin(s2["S"], s2["K"], s2["gc"], s2["gp"], r["oic"], r["oip"])
        row["pin_same_as_second"] = None if (own is None or p2pin is None) else (own == p2pin)
    else:
        row["R2"] = row["A2"] = row["pin_same_as_second"] = None
    # the quote filter (reported): legs with OI inside the pin band, by arm; exposure resting on tick-only legs
    S = s["S"]; f = Counter(); exp_all = exp_tick = 0.0
    for i, k in enumerate(s["K"]):
        if abs(k - S) > es.PIN_BAND * S:
            continue
        for side, g, oi_ in (("C", s["gc"][i], r["oic"][i]), ("P", s["gp"][i], r["oip"][i])):
            if not oi_ or oi_ <= 0:
                continue
            arm = r["arms"][side][i]
            f[arm or "refused"] += 1
            if arm and np.isfinite(g) and g > 0:
                e = g * oi_ * S * S
                exp_all += e
                exp_tick += e if arm == "tick" else 0.0
    row["filter"] = dict(f); row["exp_all"] = exp_all; row["exp_tick"] = exp_tick
    if own is not None:
        i = int(np.argmin(np.abs(s["K"] - own)))
        row["pin_arms"] = [r["arms"]["C"][i] or "refused", r["arms"]["P"][i] or "refused"]
        row["pin_rel"] = [None if not np.isfinite(r["rel"][x][i]) else float(r["rel"][x][i]) for x in ("C", "P")]
    return row


def day_rows(runs, kind, dte, stop, day):
    rows, solved, by_t = [], {}, {}
    prev_pin = None
    for r in runs:
        s = es.solve_run(r["S"], r["K"], r["Cq"], r["Pq"])
        if s is None:
            continue
        solved[r["t"]] = s; by_t[r["t"]] = r
    ts = sorted(solved)
    for t in ts:
        b = rq.band(t, stop)
        u = rq.find_run(ts, t, 14, 16)
        row = run_row(by_t[t], solved[t], by_t[u] if u is not None else None, prev_pin)
        prev_pin = row["pin"]
        if b is not None:
            row.update(day=day, band=b, kind=kind)
            rows.append(row)
    return rows, vd.pairs_for(solved, stop, dte, day)


# ------------------------------------------------------------------ aggregation: P1-R, P2-R, NC1, NC2
def med(v):
    v = [x for x in v if x is not None]
    return float(median(v)) if v else None


def rate(v):
    v = [x for x in v if x is not None]
    return (sum(1 for x in v if x) / len(v)) if v else None


def p1_stats(rows, band, n_days_index):
    """rows: one kind, one band. The figures section 6 decides on."""
    by_day = defaultdict(list)
    for x in rows:
        by_day[x["day"]].append(x)
    counted = {d: v for d, v in by_day.items() if len(v) >= DAY_RUNS[band]}
    dR = {d: med([x["R1"] for x in v]) for d, v in counted.items()}
    dA = {d: rate([x["A1c"] for x in v]) for d, v in counted.items()}
    hold = sum(1 for d in counted if dR[d] is not None and dR[d] <= R_LINE and dA[d] is not None and dA[d] >= A_LINE)
    n = len(rows)
    nR = sum(1 for x in rows if x["R1"] is not None); nA = sum(1 for x in rows if x["A1c"] is not None)
    return {"days_index": n_days_index, "runs": n, "R1_n": nR, "A1c_n": nA, "R1": med([x["R1"] for x in rows]),
            "A1c": rate([x["A1c"] for x in rows]), "days_counted": len(counted), "days_hold": hold,
            "days_R1_miss": sum(1 for d in counted if dR[d] is not None and dR[d] > R_LINE),
            "days_A1c_miss": sum(1 for d in counted if dA[d] is not None and dA[d] < A_LINE),
            "A1": rate([x["A1"] for x in rows]), "A1u": rate([x["A1u"] for x in rows]),
            "pin_legs": dict(Counter(x["legs"] for x in rows if x["legs"])),
            "pin_same_as_second": rate([x["pin_same_as_second"] for x in rows]),
            "pin_same_as_prev": rate([x["pin_same_as_prev"] for x in rows]),
            "own_pin_equals_oi_pin": rate([x["oi_eq"] for x in rows])}


def nc1_stats(rows):
    v = [(x["R1"], x["R1_nc1"]) for x in rows if x["R1"] is not None and x["R1_nc1"] is not None]
    if not v:
        return {"n": 0, "rise": None}
    return {"n": len(v), "rise": float(median(b for _, b in v)) - float(median(a for a, _ in v))}


def p2_stats(rows, band):
    by_day = defaultdict(list)
    for x in rows:
        if x["R2"] is not None:
            by_day[x["day"]].append(x)
    counted = {d: v for d, v in by_day.items() if len(v) >= DAY_RUNS[band]}
    agree = sum(1 for v in counted.values() if med([x["R2"] for x in v]) <= R_LINE
                and rate([x["A2"] for x in v]) is not None and rate([x["A2"] for x in v]) >= A_LINE)
    return {"runs": len(rows), "R2_n": sum(1 for x in rows if x["R2"] is not None), "R2": med([x["R2"] for x in rows]),
            "A2": rate([x["A2"] for x in rows]), "A2_n": sum(1 for x in rows if x["A2"] is not None),
            "days_counted": len(counted), "days_agree": agree}


def p2_result(st):
    """AGREES | PRICE-FIELD DISCREPANCY | UNAVAILABLE (section 5, P2-R). Decides neither conclusion."""
    if st["runs"] == 0 or st["R2_n"] < 0.5 * st["runs"] or st["R2"] is None or st["days_counted"] == 0:
        return "UNAVAILABLE"
    ok = (st["R2"] <= R_LINE and st["A2"] is not None and st["A2"] >= A_LINE
          and st["days_agree"] / st["days_counted"] >= DAY_SHARE)
    return "AGREES" if ok else "PRICE-FIELD DISCREPANCY"


def filter_stats(rows):
    f = Counter(); ea = et = 0.0; arms = Counter(); rel = []
    for x in rows:
        f.update(x["filter"]); ea += x["exp_all"]; et += x["exp_tick"]
        for a in x.get("pin_arms", []):
            arms[a] += 1
        rel += [v for v in x.get("pin_rel", []) if v is not None]
    return {"legs_by_arm": dict(f), "exposure_share_on_tick_only_legs": (et / ea) if ea > 0 else None,
            "pin_strike_legs_by_arm": dict(arms),
            "pin_strike_spread_over_mid_p50_p95": [round(float(v), 4) for v in np.percentile(rel, [50, 95])] if rel else None}


# ------------------------------------------------------------------ P3-R (section 5)
def p3r(pairs, sym, kind):
    """Three predictions on big steps; the statistic and error per band A to C. Coefficients are RESP, fixed."""
    pc = vd.classify(pairs)
    k_of = vd.decay_k(pc)
    acc = {b: {m: defaultdict(list) for m in ("fixed", "slide", "response")} for b in "ABC"}
    err = {b: {m: [] for m in ("none", "fixed", "slide", "response")} for b in "ABC"}
    days = {b: set() for b in "ABC"}
    for p in pc:
        b = p["band"]
        if b not in "ABC" or p["cls"] not in ("up", "down"):
            continue
        k = k_of(p)
        if k is None:
            continue
        o = p["o"]
        m = (o["x"] >= TK) & np.isfinite(o["slide"])
        if not m.any():
            continue
        D = RESP[(sym, kind)][b][0 if p["cls"] == "up" else 1]
        K, w1, call, x = o["K"][m], o["w1"][m], o["call"][m], o["x"][m]
        c = o["y"][m] - k * o["d"][m]

        def bump(lg):
            v = np.empty(len(K))
            for cf in (True, False):
                s_ = call == cf
                if s_.any():
                    v[s_] = es.b76(o["F1"], K[s_], w1[s_] * np.exp(lg[s_]), cf) - es.b76(o["F1"], K[s_], w1[s_], cf)
            return v
        pred = {"fixed": x, "slide": x + bump(o["slide"][m]), "response": x + bump(o["slide"][m] + D)}
        err[b]["none"].extend(np.abs(c).tolist()); days[b].add(p["day"])
        for name, pr in pred.items():
            ok = pr >= TK
            acc[b][name][p["day"]].extend((c[ok] / pr[ok]).tolist())
            err[b][name].extend(np.abs(c - pr).tolist())
    out = {}
    for b in "ABC":
        legs = len(err[b]["none"])
        r = {"legs": legs, "days": len(days[b]), "ratio": {}, "error_ticks": {}}
        for name in ("fixed", "slide", "response"):
            ci = es.clustered_median_ci(acc[b][name], seed=SEED)
            r["ratio"][name] = None if ci is None else {"median": ci[0], "lo": ci[1], "hi": ci[2], "n": ci[3], "days": ci[4]}
        for name in ("none", "fixed", "slide", "response"):
            r["error_ticks"][name] = (median(err[b][name]) / es.TICK) if err[b][name] else None
        r["result"] = p3_result(r)
        out[b] = r
    return out


def p3_result(r):
    """WITHIN 25 % | OUTSIDE 25 % | NO VERDICT, on prediction 2 (the slide)."""
    s = r["ratio"].get("slide")
    if r["legs"] < P3_LEGS or r["days"] < P3_DAYS or s is None:
        return "NO VERDICT"
    if s["lo"] > es.P3_PASS[1] or s["hi"] < es.P3_PASS[0]:
        return "OUTSIDE 25 %"
    e = r["error_ticks"]
    if (es.P3_PASS[0] <= s["median"] <= es.P3_PASS[1] and s["lo"] >= es.P3_CI[0] and s["hi"] <= es.P3_CI[1]
            and e["slide"] is not None and e["none"] is not None and e["slide"] < e["none"]):
        return "WITHIN 25 %"
    return "NO VERDICT"


def p3_floor(r):
    return r is not None and r["legs"] >= P3_LEGS and r["days"] >= P3_DAYS and r["ratio"].get("slide") is not None


# ------------------------------------------------------------------ the two conclusions (section 6)
def side_ok(st, band, key):
    """One side (expiry or control) has the evidence for R1 or A1c."""
    return st["days_index"] >= FLOOR_DAYS and st["runs"] >= RUN_FLOOR[band] and st[key + "_n"] >= 0.5 * st["runs"] and st[key] is not None


def conclusions(band, e, c, nc1, p3e, p3c):
    """e, c: p1_stats of expiry and control. nc1: nc1_stats of expiry. p3e, p3c: p3r results of the band (None in D)."""
    nc1_ok = True if band == "A" else (nc1["rise"] is not None and nc1["rise"] >= NC1_RISE)
    comp = {}
    for key, worse in (("R1", lambda: e["R1"] > c["R1"] + R_MARGIN), ("A1c", lambda: e["A1c"] < c["A1c"] - A_MARGIN)):
        avail = side_ok(e, band, key) and side_ok(c, band, key) and nc1_ok
        miss = e["days_counted"] > 0 and e["days_" + key + "_miss"] / e["days_counted"] >= DAY_SHARE
        comp[key] = {"available": avail, "worse": bool(avail and worse()), "misses_line_80pct_days": bool(miss)}
    if band != "D":
        avail = p3_floor(p3e) and p3_floor(p3c)
        worse = False
        if avail and p3e["result"] == "OUTSIDE 25 %":
            se, sc = p3e["ratio"]["slide"], p3c["ratio"]["slide"]
            further = abs(math.log(se["median"])) > abs(math.log(sc["median"])) if se["median"] > 0 and sc["median"] > 0 else True
            overlap = not (se["lo"] > sc["hi"] or se["hi"] < sc["lo"])
            worse = further and not overlap
        comp["P3-R"] = {"available": bool(avail), "worse": bool(worse), "misses_line_80pct_days": bool(avail and p3e["result"] == "OUTSIDE 25 %")}
    defect = [k for k, v in comp.items() if v["available"] and v["worse"] and v["misses_line_80pct_days"]]
    if defect:
        c1 = "EXPIRY-SPECIFIC DEFECT SHOWN"
    elif all(v["available"] for v in comp.values()):
        c1 = "NO EXPIRY-SPECIFIC DEFECT SHOWN" + (" (consistency checks only)" if band == "D" else "")
    else:
        c1 = "INADEQUATE"
    # conclusion 2
    floors = e["days_index"] >= FLOOR_DAYS and e["runs"] >= RUN_FLOOR[band]
    has = floors and e["R1_n"] >= 0.5 * e["runs"] and e["A1c_n"] >= 0.5 * e["runs"] and e["R1"] is not None and e["A1c"] is not None
    consistent = (has and e["R1"] <= R_LINE and e["A1c"] >= A_LINE and e["days_counted"] > 0
                  and e["days_hold"] / e["days_counted"] >= DAY_SHARE)
    misses = floors and e["days_counted"] > 0 and nc1_ok and (
        e["days_R1_miss"] / e["days_counted"] >= DAY_SHARE or e["days_A1c_miss"] / e["days_counted"] >= DAY_SHARE)
    if consistent:
        res = "not assessed" if band == "D" else p3e["result"]
        c2 = ("CONSISTENT; PRICE RESPONSE WITHIN 25 %" if res == "WITHIN 25 %" else
              "CONSISTENT; PRICE RESPONSE OUTSIDE 25 %" if res == "OUTSIDE 25 %" else "CONSISTENT; EXTERNAL UNRESOLVED")
    elif misses:
        c2 = "NOT CONSISTENT"
    else:
        c2 = "INADEQUATE"
    return {"conclusion_1": c1, "conclusion_2": c2, "comparisons": comp, "defect_on": defect, "NC1_behaves": nc1_ok}


# ------------------------------------------------------------------ driver
def controls_from_data(man, sym, e, excl):
    """The two sessions before the expiry day that have rows with the same front expiry."""
    ds = sorted(d for (s, y, d), v in man.items() if s == "ocs" and y == sym and v["rows"] > 0 and v["front"] == e and d < e
                and (sym, d) not in excl)
    return [(d, i) for i, d in enumerate(reversed(ds[-2:]), start=1)]


def run(dq, bse_stop=None, excl=frozenset()):
    man = rq.manifest(dq)
    counts = defaultdict(int)
    res = {"window": [D0, D1], "bse_stop": bse_stop, "excluded": sorted("%s,%s" % x for x in excl), "symbols": {}}
    for sym in rq.SYMS:
        rows = {"expiry": [], "control": []}; pairs = {"expiry": [], "control": []}
        days = {"expiry": [], "control": []}; held = []
        exps = sorted(d for (s, y, d), v in man.items() if s == "ocs" and y == sym and v["rows"] > 0 and v["front"] == d
                      and D0 <= d <= D1 and (sym, d) not in excl)
        for e in exps:
            try:
                stop = rq.stop_for(e, sym)
            except ValueError:
                if bse_stop is None:
                    held.append(e)
                    continue
                stop = bse_stop
            for d, kind, dte in [(e, "expiry", 0)] + [(c, "control", k) for c, k in controls_from_data(man, sym, e, excl)]:
                rr, pp = day_rows(load_day(dq, sym, d, counts), kind, dte, stop, d)
                rows[kind] += rr; pairs[kind] += pp; days[kind].append(d)
                print("%s %s %s runs %d" % (sym, d, kind, len(rr)), flush=True)
        p3 = {k: p3r(pairs[k], sym, k) for k in ("expiry", "control")}
        out = {"expiry_days": days["expiry"], "control_days": days["control"], "held_for_D10": held, "bands": {}}
        for b in BANDS:
            st = {k: p1_stats([x for x in rows[k] if x["band"] == b], b, len(days[k])) for k in ("expiry", "control")}
            nc1 = nc1_stats([x for x in rows["expiry"] if x["band"] == b])
            p2 = {k: p2_stats([x for x in rows[k] if x["band"] == b], b) for k in ("expiry", "control")}
            for k in p2:
                p2[k]["result"] = p2_result(p2[k])
            p2w = None
            if all(p2[k]["result"] != "UNAVAILABLE" and p2[k]["A2"] is not None for k in p2):
                p2w = bool(p2["expiry"]["R2"] > p2["control"]["R2"] + R_MARGIN or p2["expiry"]["A2"] < p2["control"]["A2"] - A_MARGIN)
            v = conclusions(b, st["expiry"], st["control"], nc1, p3["expiry"].get(b), p3["control"].get(b))
            v.update(P1=st, NC1=nc1, P2=p2, P2_expiry_worse_than_controls=p2w,
                     P3={k: p3[k].get(b) for k in p3} if b != "D" else "not assessed",
                     filter={k: filter_stats([x for x in rows[k] if x["band"] == b]) for k in ("expiry", "control")})
            if st["expiry"]["own_pin_equals_oi_pin"] is not None and st["expiry"]["own_pin_equals_oi_pin"] >= 0.95:
                v["NC2_note"] = "own pin = OI-only pin on >= 95 % of runs: pin agreement says nothing about gamma here"
            out["bands"][b] = v
        res["symbols"][sym] = out
    res["counts"] = dict(counts)
    return res


def jd(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, set):
        return sorted(o)
    raise TypeError(type(o))


def summary(res):
    L = ["# Q1-R result (frozen text: expiry_q1r_prereg_FROZEN_2026-12-03.md)", "",
         "Window %s to %s. BSE stop from 2026-12-07: %s. Excluded: %s." % (res["window"][0], res["window"][1],
                                                                          res["bse_stop"] or "not confirmed (D10)", ", ".join(res["excluded"]) or "none"), "",
         "No outcome below certifies the gamma.", ""]
    f = lambda x, n=3: "-" if x is None else ("%." + str(n) + "f") % x
    for sym, o in res["symbols"].items():
        L += ["## %s: %d expiry days, %d control days%s" % (sym, len(o["expiry_days"]), len(o["control_days"]),
                                                             ("; held for D10: %d" % len(o["held_for_D10"])) if o["held_for_D10"] else ""), "",
              "| Band | Conclusion 1 (expiry-specific) | Conclusion 2 (absolute) | R1 exp / ctl | A1c exp / ctl | Days hold | NC1 rise | P2-R exp / ctl | Slide ratio exp [interval] legs/days | ctl | Fixed / response (exp) | Error ticks none/fixed/slide/response |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for b, v in o["bands"].items():
            e, c = v["P1"]["expiry"], v["P1"]["control"]
            if b != "D":
                pe, pc_ = v["P3"]["expiry"], v["P3"]["control"]
                rr = lambda p, m: "-" if not p["ratio"][m] else "%.2f [%.2f, %.2f] %d/%d" % (p["ratio"][m]["median"], p["ratio"][m]["lo"], p["ratio"][m]["hi"], p["legs"], p["days"])
                p3s = [rr(pe, "slide") + " " + pe["result"], rr(pc_, "slide"),
                       "%s / %s" % (f(pe["ratio"]["fixed"]["median"], 2) if pe["ratio"]["fixed"] else "-", f(pe["ratio"]["response"]["median"], 2) if pe["ratio"]["response"] else "-"),
                       " / ".join(f(pe["error_ticks"][m], 1) for m in ("none", "fixed", "slide", "response"))]
            else:
                p3s = ["not assessed", "", "", ""]
            L.append("| %s | %s | %s | %s / %s | %s / %s | %d of %d | %s | %s / %s | %s | %s | %s | %s |" % (
                b, v["conclusion_1"], v["conclusion_2"], f(e["R1"]), f(c["R1"]), f(e["A1c"], 2), f(c["A1c"], 2), e["days_hold"], e["days_counted"],
                f(v["NC1"]["rise"]), v["P2"]["expiry"]["result"], v["P2"]["control"]["result"], *p3s))
        L.append("")
    L.append("Coverage, pin stability and the quote-filter tables are in results_q1r.json (P1, filter).")
    return "\n".join(L) + "\n"


def main():
    args = sys.argv[1:]
    bse = None; excl = set()
    if "--bse-stop" in args:
        i = args.index("--bse-stop"); bse = int(args[i + 1]); del args[i:i + 2]
    if "--exclude" in args:
        i = args.index("--exclude")
        excl = {tuple(x.strip().split(",")) for x in open(args[i + 1]) if x.strip()}
        del args[i:i + 2]
    if len(args) != 2:
        print(__doc__); sys.exit(2)
    dq, out = (os.path.abspath(x) for x in args)
    os.makedirs(out, exist_ok=True)
    res = run(dq, bse, frozenset(excl))
    json.dump(res, open(os.path.join(out, "results_q1r.json"), "w"), indent=1, sort_keys=True, default=jd)
    s = summary(res)
    open(os.path.join(out, "summary_q1r.md"), "w").write(s)
    print(s)
    print("Q1R DONE")


if __name__ == "__main__":
    main()
