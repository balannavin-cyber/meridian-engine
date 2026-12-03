# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/vol_diag.py
"""Final diagnostic on days ALREADY SEEN (Q1 gate b3, own snapshots, 2026-08-26 to 2026-11-30), mid prices,
15-minute steps. Exploratory; changes no recorded verdict; refuses any day after 2026-11-30; no database.

  python3 vol_diag.py Q1Q2_DIR OUT_DIR

Four outputs, and no more (operator's ruling of 2026-12-03 05:59):
 1. Does the solved volatility behave differently on quiet and on big steps, after elapsed time?
      a = ln( w_atm(next run) / (w_atm * sqrt((tau-step)/tau)) ): the change at the forward (fixed moneyness)
          beyond an even-clock decay. Its median on quiet steps IS the elapsed-time effect; the answer is the
          difference between big steps and quiet steps.
      Beside it, for unit legs: b = the same change at a FIXED STRIKE; slide = what the first run's own smile
      gives at the strike's new moneyness (K*F/F'), so b - slide is the part that is neither time nor skew.
 2. The same split by up moves and down moves.
 3. Does a volatility response explain the external check's residual? Three predictions of the price change
    after delta and measured decay, scored on days the response was NOT fitted on (two folds by alternate days):
      fixed     x                                   (the present check)
      slide     x + [B76(F',K,w'e^slide) - B76(F',K,w')]          (uses the first run's smile only)
      response  x + [B76(F',K,w'e^(slide+D)) - B76(F',K,w')]      D = median a(big, same direction) - median a(quiet),
                                                                  per band, from the OTHER fold's days
    Reported: ratio of realised to predicted and the median absolute error. This can show where an error comes
    from; it cannot certify the gamma, because both sides come from option prices.
 4. Bid-ask spread of the legs the solve would use, in ticks and as a share of the mid, and the share of legs
    with no usable quote.
"""
from __future__ import annotations
import json, math, os, sys
from collections import defaultdict
from statistics import median
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import run_q as rq  # noqa: E402
import expiry_solver as es  # noqa: E402
import a1_diag as ad  # noqa: E402

STEP = (14, 16)
BANDS = ("A", "B", "C", "D")
TK = es.P3_MIN_TICKS * es.TICK
MIN_FIT = 5  # steps a class needs in the fitting fold for a response to be used


# ------------------------------------------------------------------ one run pair
def smile(s):
    """Strikes and w of the run's smile: per strike the mean of the legs that have a w."""
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # a strike with no w on either leg: mean of nothing
        w = np.nanmean(np.vstack([s["wc"], s["wp"]]), axis=0) if len(s["K"]) else np.array([])
    m = np.isfinite(w)
    return s["K"][m], w[m]


def pair(s0, s1, tau0, step):
    """Leg-level quantities for one run pair. Formulas are es.p3's (y, x, d); the test compares them.
    Adds per leg: K, call flag, w' (= w * shrink), b (fixed-strike change beyond even decay), slide."""
    if s0 is None or s1 is None or s0["w_atm"] is None or s1["w_atm"] is None or tau0 <= step:
        return None
    u = es.units(s0)
    if not u.any():
        return None
    F0, F1 = s0["F"], s1["F"]
    shrink = math.sqrt((tau0 - step) / tau0)
    idx = {float(k): i for i, k in enumerate(s1["K"])}
    j = np.array([idx.get(float(k), -1) for k in s0["K"]])
    ks, ws = smile(s0)
    out = defaultdict(list)
    for is_call, w, p0, p1k, w1k in ((True, s0["wc"], s0["C"], s1["C"], s1["wc"]), (False, s0["wp"], s0["P"], s1["P"], s1["wp"])):
        pn = np.where(j >= 0, p1k[np.clip(j, 0, None)], np.nan)
        wn = np.where(j >= 0, w1k[np.clip(j, 0, None)], np.nan)
        m = u & np.isfinite(pn) & (pn > 0)
        K = s0["K"][m]; w0 = w[m]; w1 = w0 * shrink
        dl = es.leg_delta(F0, K, w0, is_call) * (F1 - F0)
        out["y"].extend(pn[m] - p0[m] - dl)
        out["x"].extend(es.b76(F1, K, w1, is_call) - es.b76(F0, K, w1, is_call) - dl)
        out["d"].extend(es.b76(F0, K, w1, is_call) - es.b76(F0, K, w0, is_call))
        out["K"].extend(K); out["call"].extend([is_call] * len(K)); out["w1"].extend(w1)
        with np.errstate(all="ignore"):
            out["b"].extend(np.log(wn[m] / w1))
            wk = np.interp(K, ks, ws) if len(ks) >= 2 else np.full(len(K), np.nan)
            wk2 = np.interp(K * F0 / F1, ks, ws) if len(ks) >= 2 else np.full(len(K), np.nan)
            out["slide"].extend(np.log(wk2 / wk))
    o = {k: np.asarray(v, dtype=float) for k, v in out.items() if k != "call"}
    o["call"] = np.asarray(out["call"], dtype=bool)
    o["F1"] = F1; o["dF"] = F1 - F0
    o["a"] = math.log(s1["w_atm"] / (s0["w_atm"] * shrink))
    return o


def pairs_for(solved, stop, dte, day):
    ts, out = sorted(solved), []
    for t in ts:
        b = rq.band(t, stop)
        if b not in BANDS:
            continue
        nxt = [u for u in ts if STEP[0] <= u - t <= STEP[1]]
        if not nxt:
            continue
        u2 = min(nxt)
        o = pair(solved[t], solved[u2], (stop - t) + 375.0 * dte, u2 - t)
        if o is not None and len(o["y"]):
            out.append({"day": day, "band": b, "o": o})
    return out


# ------------------------------------------------------------------ outputs 1 to 3
def classify(pairs):
    """Adds z (signed move in the day's realised step sds) and cls: quiet | up | down | mid. Drops days
    with too few steps for a scale (as P3)."""
    moves = defaultdict(list)
    for p in pairs:
        moves[p["day"]].append(abs(p["o"]["dF"]))
    scale = {d: median(v) / 0.6745 for d, v in moves.items() if len(v) >= es.P3_SCALE_MIN and median(v) > 0}
    out = []
    for p in pairs:
        if p["day"] not in scale:
            continue
        z = p["o"]["dF"] / scale[p["day"]]
        p = dict(p, z=z, cls="quiet" if abs(z) < es.P3_QUIET else ("up" if z >= es.P3_MOVE else "down" if z <= -es.P3_MOVE else "mid"))
        out.append(p)
    return out


def ci(by_day):
    c = es.clustered_median_ci(by_day)
    return None if c is None else {"median": round(c[0], 4), "lo": round(c[1], 4), "hi": round(c[2], 4), "n": c[3], "days": c[4]}


def out12(pairs):
    """Per band and class: the change at the forward (a), at a fixed strike (b), the slide, and b - slide."""
    res = {}
    for b in BANDS:
        row = {}
        for cls in ("quiet", "up", "down"):
            pp = [p for p in pairs if p["band"] == b and p["cls"] == cls]
            if not pp:
                continue
            ba, bb, bs, br = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
            for p in pp:
                o = p["o"]
                ba[p["day"]].append(o["a"])
                f = np.isfinite(o["b"]) & np.isfinite(o["slide"])
                if f.any():
                    bb[p["day"]].append(float(np.median(o["b"][f]))); bs[p["day"]].append(float(np.median(o["slide"][f])))
                    br[p["day"]].append(float(np.median((o["b"] - o["slide"])[f])))
            row[cls] = {"steps": len(pp), "a": ci(ba), "b_fixed_strike": ci(bb), "slide": ci(bs), "b_minus_slide": ci(br)}
        for cls in ("up", "down"):
            if cls in row and "quiet" in row and row[cls]["a"] and row["quiet"]["a"]:
                row[cls + "_minus_quiet_a"] = round(row[cls]["a"]["median"] - row["quiet"]["a"]["median"], 4)
        res[b] = row
    return res


def decay_k(pairs):
    """P3's measured decay: per day and band the median k of its quiet steps, else the band's."""
    by_db, by_b = defaultdict(list), defaultdict(list)
    for p in pairs:
        if p["cls"] != "quiet":
            continue
        o = p["o"]; m = o["d"] <= -TK
        if not m.any():
            continue
        k = float(np.sum((o["y"] - o["x"])[m]) / np.sum(o["d"][m]))
        by_db[(p["day"], p["band"])].append(k); by_b[p["band"]].append(k)

    def k_of(p):
        v = by_db.get((p["day"], p["band"]), [])
        if len(v) < es.P3_QUIET_MIN:
            v = by_b.get(p["band"], [])
        return median(v) if len(v) >= es.P3_QUIET_MIN else None
    return k_of


def response(train):
    """Per band and direction: median a on big steps minus median a on quiet steps, from the fitting days."""
    D = {}
    for b in BANDS:
        q = [p["o"]["a"] for p in train if p["band"] == b and p["cls"] == "quiet"]
        for cls in ("up", "down"):
            v = [p["o"]["a"] for p in train if p["band"] == b and p["cls"] == cls]
            D[(b, cls)] = (median(v) - median(q)) if (len(v) >= MIN_FIT and len(q) >= MIN_FIT) else None
    return D


def out3(pairs):
    """Cross-validated over two folds of alternate days: each day is scored with a response fitted on the other fold."""
    days = sorted({p["day"] for p in pairs})
    fold = {d: i % 2 for i, d in enumerate(days)}
    k_of = decay_k(pairs)
    acc = {b: {m: defaultdict(list) for m in ("fixed", "slide", "response")} for b in BANDS}
    err = {b: {m: [] for m in ("none", "fixed", "slide", "response")} for b in BANDS}
    unfit = defaultdict(int)
    Dfold = {f: response([p for p in pairs if fold[p["day"]] != f]) for f in (0, 1)}
    for p in pairs:
        if p["cls"] not in ("up", "down"):
            continue
        k = k_of(p)
        if k is None:
            continue
        o = p["o"]; b = p["band"]
        m = (o["x"] >= TK) & np.isfinite(o["slide"])
        if not m.any():
            continue
        D = Dfold[fold[p["day"]]][(b, p["cls"])]
        if D is None:
            unfit[b] += 1
            continue
        K, w1, call, x = o["K"][m], o["w1"][m], o["call"][m], o["x"][m]
        c = o["y"][m] - k * o["d"][m]

        def bump(lg):
            v = np.empty(len(K))
            for cflag in (True, False):
                s = call == cflag
                if s.any():
                    v[s] = es.b76(o["F1"], K[s], w1[s] * np.exp(lg[s]), cflag) - es.b76(o["F1"], K[s], w1[s], cflag)
            return v
        pred = {"fixed": x, "slide": x + bump(o["slide"][m]), "response": x + bump(o["slide"][m] + D)}
        err[b]["none"].extend(np.abs(c).tolist())
        for name, pr in pred.items():
            ok = pr >= TK  # a prediction under two ticks gives no usable ratio; the error still counts
            acc[b][name][p["day"]].extend((c[ok] / pr[ok]).tolist())
            err[b][name].extend(np.abs(c - pr).tolist())
    res = {}
    for b in BANDS:
        if not err[b]["none"]:
            continue
        res[b] = {"legs": len(err[b]["none"]), "steps_no_fitted_response": unfit[b],
                  "ratio": {m: ci(acc[b][m]) for m in acc[b]},
                  "median_abs_error_ticks": {m: round(median(v) / es.TICK, 2) for m, v in err[b].items()},
                  "response_log_w": {f: {c: (None if Dfold[f][(b, c)] is None else round(Dfold[f][(b, c)], 4)) for c in ("up", "down")} for f in (0, 1)}}
    return res


# ------------------------------------------------------------------ output 4: spreads
def load_quotes(dirp, sym, d):
    """minute -> {(strike, 'C'|'P'): (bid, ask, oi)} with run_q.load_snap's thinning (first stamp per 5-minute slot)."""
    rows = rq.read_csv(os.path.join(dirp, "ocs", "%s_%s.csv" % (sym, d)))
    by_ts = defaultdict(list)
    for r in rows or []:
        by_ts[r["ts_utc"]].append(r)
    out, slots = {}, set()
    for ts in sorted(by_ts):
        t = rq.ist_minute(ts, True)
        slot = int((t - rq.OPEN) // 5)
        if slot in slots:
            continue
        slots.add(slot)
        out[t] = {(rq.fnum(r["strike"]), "C" if r["option_type"].upper().startswith("C") else "P"):
                  (rq.fnum(r.get("bid")), rq.fnum(r.get("ask")), rq.fnum(r["oi"])) for r in by_ts[ts]}
    return out


def spread_rows(r, s, q, band, kind, acc):
    """Legs with OI inside the pin band (5 % of spot): quote usable or not; spread of the usable ones, for
    all such legs and for unit legs."""
    S = s["S"]; u = es.units(s)
    for i, k in enumerate(s["K"]):
        if abs(k - S) > es.PIN_BAND * S:
            continue
        for side in ("C", "P"):
            v = q.get((float(k), side))
            if v is None or not v[2] or v[2] <= 0:
                continue
            bid, ask = v[0], v[1]
            a = acc[(kind, band)]
            a["legs"] += 1
            if bid is None or ask is None or bid <= 0:
                a["no_bid"] += 1
                continue
            if ask < bid:
                a["crossed"] += 1
                continue
            sp = (ask - bid) / es.TICK; mid = (ask + bid) / 2
            a["sp"].append(sp); a["rel"].append((ask - bid) / mid)
            if u[i]:
                a["sp_u"].append(sp); a["rel_u"].append((ask - bid) / mid)


def out4(acc):
    res = {}
    q = lambda v, f=1.0: [round(float(x) * f, 3) for x in np.percentile(v, [50, 75, 90, 95])] if len(v) else None
    for (kind, band), a in sorted(acc.items()):
        res.setdefault(kind, {})[band] = {
            "legs_with_oi_in_pin_band": a["legs"], "no_bid": a["no_bid"], "crossed": a["crossed"],
            "usable": len(a["sp"]), "spread_ticks_p50_75_90_95": q(a["sp"]), "spread_over_mid_p50_75_90_95": q(a["rel"]),
            "unit_legs": len(a["sp_u"]), "unit_spread_ticks_p50_75_90_95": q(a["sp_u"]), "unit_spread_over_mid_p50_75_90_95": q(a["rel_u"])}
    return res


# ------------------------------------------------------------------ driver
def new_acc():
    return defaultdict(lambda: {"legs": 0, "no_bid": 0, "crossed": 0, "sp": [], "rel": [], "sp_u": [], "rel_u": []})


def main():
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(2)
    dq, out = (os.path.abspath(x) for x in sys.argv[1:])
    os.makedirs(out, exist_ok=True)
    man = rq.manifest(dq)
    counts = defaultdict(int)
    res = {}
    for sym in rq.SYMS:
        prs = {"expiry": [], "control": []}
        acc = new_acc()
        for e in rq.expiry_days(man, "ocs", sym, "2026-08-26", "2026-11-30"):
            stop = rq.stop_for(e, sym)
            for d, kind, dte in [(e, "expiry", 0)] + [(c, "control", k) for c, k in rq.controls_for(man, "ocs", sym, e)]:
                ad.guard(d)
                runs = rq.load_snap(dq, "ocs", sym, d, counts)
                quotes = load_quotes(dq, sym, d)
                if not {r["t"] for r in runs} <= set(quotes):
                    raise SystemExit("STOP: quote stamps do not cover the run stamps on %s %s" % (sym, d))
                solved = {}
                for r in runs:
                    s = rq.solve(r, use_mid=True)
                    if s is None:
                        continue
                    solved[r["t"]] = s
                    b = rq.band(r["t"], stop)
                    if b in BANDS:
                        spread_rows(r, s, quotes[r["t"]], b, kind, acc)
                prs[kind] += pairs_for(solved, stop, dte, d)
                print("%s %s %s runs %d" % (sym, d, kind, len(runs)), flush=True)
        res[sym] = {"spreads": out4(acc)}
        for kind in ("expiry", "control"):
            pc = classify(prs[kind])
            res[sym][kind] = {"steps": len(pc), "days": len({p["day"] for p in pc}), "vol_by_class": out12(pc), "external": out3(pc)}
    json.dump(res, open(os.path.join(out, "vol_diag.json"), "w"), indent=1, sort_keys=True)
    s = summary(res)
    open(os.path.join(out, "vol_diag_summary.md"), "w").write(s)
    print(s)
    print("VOLDIAG DONE")


def summary(res):
    f = lambda c: "-" if not c else "%+.4f [%+.4f, %+.4f] %d/%d" % (c["median"], c["lo"], c["hi"], c["n"], c["days"])
    g = lambda c: "-" if not c else "%.2f [%.2f, %.2f] %d/%d" % (c["median"], c["lo"], c["hi"], c["n"], c["days"])
    L = ["# Final diagnostic on seen days: volatility response and spreads (exploratory; no verdict changes)", "",
         "Gate (b3), mid prices, 15-minute steps. Log changes of w: +0.01 is about +1 %.", "",
         "## Outputs 1 and 2: change in solved volatility beyond an even-clock decay, by kind of step", "",
         "| Index | Kind | Band | Class | Steps | a, at the forward [interval] steps/days | b, fixed strike | slide (skew) | b - slide | a minus quiet |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for sym in sorted(res):
        for kind in ("expiry", "control"):
            for b, row in sorted(res[sym][kind]["vol_by_class"].items()):
                for cls in ("quiet", "up", "down"):
                    if cls not in row:
                        continue
                    v = row[cls]
                    L.append("| %s | %s | %s | %s | %d | %s | %s | %s | %s | %s |" % (
                        sym, kind, b, cls, v["steps"], f(v["a"]), f(v["b_fixed_strike"]), f(v["slide"]), f(v["b_minus_slide"]),
                        "" if cls == "quiet" else row.get(cls + "_minus_quiet_a", "-")))
    L += ["", "## Output 3: realised over predicted price change (after delta and measured decay), scored out of fold", "",
          "| Index | Kind | Band | Legs | Fixed volatility | + slide | + slide + fitted response | Median abs error, ticks: none / fixed / slide / response |",
          "|---|---|---|---|---|---|---|---|"]
    for sym in sorted(res):
        for kind in ("expiry", "control"):
            for b, v in sorted(res[sym][kind]["external"].items()):
                e = v["median_abs_error_ticks"]
                L.append("| %s | %s | %s | %d | %s | %s | %s | %s / %s / %s / %s |" % (
                    sym, kind, b, v["legs"], g(v["ratio"]["fixed"]), g(v["ratio"]["slide"]), g(v["ratio"]["response"]),
                    e["none"], e["fixed"], e["slide"], e["response"]))
    L += ["", "## Output 4: bid-ask spread of legs with OI inside 5 % of spot", "",
          "| Index | Kind | Band | Legs | No bid | Crossed | Spread, ticks p50/75/90/95 | Spread over mid p50/75/90/95 | Unit legs | Unit spread, ticks | Unit spread over mid |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for sym in sorted(res):
        for kind in ("expiry", "control"):
            for b, v in sorted(res[sym]["spreads"].get(kind, {}).items()):
                L.append("| %s | %s | %s | %d | %d | %d | %s | %s | %d | %s | %s |" % (
                    sym, kind, b, v["legs_with_oi_in_pin_band"], v["no_bid"], v["crossed"], v["spread_ticks_p50_75_90_95"],
                    v["spread_over_mid_p50_75_90_95"], v["unit_legs"], v["unit_spread_ticks_p50_75_90_95"], v["unit_spread_over_mid_p50_75_90_95"]))
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
