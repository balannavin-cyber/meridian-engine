# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/run_q.py
"""Run script for the frozen Q1, Q2 and Q1-F studies (expiry lane). Reads only the extracted files.

  python3 docs/research/expiry/q1q2/run_q.py Q1Q2_DIR Q1F_DIR OUT_DIR

Q1Q2_DIR holds hocs/, ocs/, bars/, spotbars/ and manifest.tsv (extract.py); Q1F_DIR holds fyers/, spotbars/
and manifest.tsv (extract_f.py). Writes OUT_DIR/results_q1.json, results_q2.json, results_q1f.json and
summary.md. Opens no database connection.
Fix of 2026-12-02 18:45 IST (before any result was written; the first run stopped in gate (a) with a shape error):
P3 lays the next run's prices on this run's strikes (align()), because real runs list different strikes. The frozen texts are the authority; section numbers below refer
to them (Q1 = expiry_q1_prereg_FROZEN_2026-12-01.md, Q2 = ..._q2_..., Q1F = expiry_q1f_prereg_FROZEN_2026-12-02.md).
"""
from __future__ import annotations
import csv, json, math, os, sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from statistics import median
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import expiry_solver as es  # noqa: E402

TICK = es.TICK
# NSE 2026 trading holidays. Source: the exchange list as reported (web, 2026-12-02) and corroborated by the
# extracts (zero rows on each in the March-June and August-November tables). Sessions are weekdays not here.
HOLIDAYS = {date(2026, 1, 26), date(2026, 3, 3), date(2026, 3, 26), date(2026, 3, 31), date(2026, 4, 3),
            date(2026, 4, 14), date(2026, 5, 1), date(2026, 5, 28), date(2026, 6, 26), date(2026, 9, 14),
            date(2026, 10, 2), date(2026, 10, 20), date(2026, 11, 10), date(2026, 11, 24), date(2026, 12, 25)}
SEEN = {("NIFTY", "2026-08-27"), ("SENSEX", "2026-08-27"), ("NIFTY", "2026-09-29"), ("SENSEX", "2026-10-01"),
        ("NIFTY", "2025-11-25")}
D13 = {("NIFTY", "2026-04-16"), ("SENSEX", "2026-04-16"), ("SENSEX", "2026-06-03")}  # breeze_backfill rows, excluded
SYMS = ("NIFTY", "SENSEX")
OPEN = 555  # 09:15 IST in minutes


def is_session(d):
    return d.weekday() < 5 and d not in HOLIDAYS


def prev_sessions(d, n):
    out, x = [], d
    while len(out) < n:
        x -= timedelta(days=1)
        if is_session(x):
            out.append(x)
    return out


def band(t, stop):
    if 560 <= t <= 719: return "A"
    if 720 <= t <= 839: return "B"
    if 840 <= t <= 899: return "C"
    if 900 <= t <= 924: return "D"
    if 925 <= t <= stop - 5: return "E"
    return None


def ist_minute(iso, true_utc):
    """Minutes of the IST day (fractional) from 'YYYY-MM-DDTHH:MM:SS'. true_utc: add 5 h 30."""
    dt = datetime.fromisoformat(iso)
    m = dt.hour * 60 + dt.minute + dt.second / 60.0
    return m + 330.0 if true_utc else m


def fnum(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def read_csv(path):
    if not os.path.exists(path):
        return None
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def manifest(dirp):
    m = {}
    with open(os.path.join(dirp, "manifest.tsv")) as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    for r in rows[1:]:
        m[(r[0], r[1], r[2])] = {"front": r[3], "rows": int(r[4])}
    return m


# ------------------------------------------------------------------ loaders: one run = one solve input
def mk_run(t, S, legs, extra=None):
    """legs: strike -> dict with C, P, oic, oip (+ optional Cm, Pm, ivc, ivp, vgc, vgp)."""
    K = np.array(sorted(legs), dtype=float)
    r = {"t": t, "S": S, "K": K}
    for k in ("C", "P", "Cm", "Pm", "ivc", "ivp", "vgc", "vgp"):
        r[k] = np.array([np.nan if legs[x].get(k) is None else legs[x][k] for x in K], dtype=float)
    r["oic"] = np.array([legs[x].get("oic") or 0.0 for x in K], dtype=float)
    r["oip"] = np.array([legs[x].get("oip") or 0.0 for x in K], dtype=float)
    if extra:
        r.update(extra)
    return r


def load_snap(dirp, src, sym, d, counts):
    rows = read_csv(os.path.join(dirp, src, "%s_%s.csv" % (sym, d)))
    if not rows:
        return []
    by_ts = defaultdict(list)
    for r in rows:
        by_ts[r["ts_utc"]].append(r)
    runs, slots = [], set()
    for ts in sorted(by_ts):
        t = ist_minute(ts, True)
        slot = int((t - OPEN) // 5)
        if slot in slots:
            counts["thinned"] += 1
            continue
        slots.add(slot)
        legs, S = {}, None
        for r in by_ts[ts]:
            S = S or fnum(r["spot"])
            k = fnum(r["strike"]); side = "C" if r["option_type"].upper().startswith("C") else "P"
            px, bid, ask = fnum(r["ltp"]), fnum(r.get("bid")), fnum(r.get("ask"))
            L = legs.setdefault(k, {})
            if bid is not None and ask is not None and bid > 0 and ask >= bid:
                L[side + "m"] = (bid + ask) / 2
                if px is not None and not (bid - TICK <= px <= ask + TICK):
                    counts["stale_dropped"] += 1; px = None
            L[side] = px if (px is not None and px > 0) else None
            L["oi" + ("c" if side == "C" else "p")] = fnum(r["oi"])
            L["iv" + ("c" if side == "C" else "p")] = fnum(r.get("iv"))
            L["vg" + ("c" if side == "C" else "p")] = fnum(r.get("vega"))
        if S is None:
            counts["no_spot"] += 1
            continue
        runs.append(mk_run(t, S, legs))
    return runs


def load_bars(dirp, sym, d, counts):
    rows = read_csv(os.path.join(dirp, "bars", "%s_%s.csv" % (sym, d)))
    sp = read_csv(os.path.join(dirp, "spotbars", "%s_%s.csv" % (sym, d))) or []
    if not rows:
        return {}
    spot = {int(ist_minute(r["bar_label"], False)): fnum(r["close"]) for r in sp}
    by_m = defaultdict(dict)
    for r in rows:
        m = int(ist_minute(r["bar_label"], False))
        k = fnum(r["strike"]); side = "C" if r["option_type"].upper().startswith("C") else "P"
        L = by_m[m].setdefault(k, {})
        px = fnum(r["close"]); L[side] = px if (px and px > 0) else None
        L["oi" + ("c" if side == "C" else "p")] = fnum(r["oi"])
    out = {}
    for m, legs in by_m.items():
        if spot.get(m) is None:
            counts["no_spot"] += 1
            continue
        out[m] = mk_run(float(m), spot[m], legs)
    return out  # minute -> run (every minute; the caller picks the 5-minute grid)


def load_fyers(dirp, sym, d, counts):
    rows = read_csv(os.path.join(dirp, "fyers", "%s_%s.csv" % (sym, d)))
    sp = read_csv(os.path.join(dirp, "spotbars", "%s_%s.csv" % (sym, d))) or []
    if not rows:
        return []
    spot = {int(round(ist_minute(r["bar_utc"], True))): fnum(r["close"]) for r in sp}
    by_start = defaultdict(list)
    for r in rows:
        by_start[int(round(ist_minute(r["ts_utc"], True)))].append(r)
    oi_now = {}
    runs = []
    for s in sorted(by_start):
        for r in by_start[s]:  # OI as of the last completed bar, carried forward (Q1F section 3)
            k = fnum(r["strike"]); side = "c" if r["option_type"].upper().startswith("C") else "p"
            oi_now[(k, side)] = fnum(r["oi"])
        T = s + 3
        if T < 558 or T > 927:
            continue
        S = spot.get(T - 1)
        if S is None:
            back = [spot[m] for m in range(T - 15, T - 1) if spot.get(m) is not None]
            if back:
                S = back[-1]; counts["spot_carried"] += 1
        if S is None:
            counts["no_spot"] += 1
            continue
        legs = {}
        for r in by_start[s]:
            k = fnum(r["strike"]); side = "C" if r["option_type"].upper().startswith("C") else "P"
            px = fnum(r["close"])
            legs.setdefault(k, {})[side] = px if (px and px > 0) else None
        for (k, side), v in oi_now.items():
            legs.setdefault(k, {})["oi" + side] = v
        runs.append(mk_run(float(T), S, legs))
    return runs


# ------------------------------------------------------------------ per-run computations
def solve(r, use_mid=False):
    C = r["Cm"] if use_mid else r["C"]; P = r["Pm"] if use_mid else r["P"]
    return es.solve_run(r["S"], r["K"], C, P)


def bracket_w_ratio(s):
    K, F = s["K"], s["F"]
    lo = [i for i in range(len(K)) if K[i] <= F]; hi = [i for i in range(len(K)) if K[i] >= F]
    v = []
    for i in ([max(lo, key=lambda a: K[a])] if lo else []) + ([min(hi, key=lambda a: K[a])] if hi else []):
        if np.isfinite(s["wc"][i]) and np.isfinite(s["wp"][i]) and s["wc"][i] > 0 and s["wp"][i] > 0:
            v.append(abs(math.log(s["wc"][i] / s["wp"][i])))
    return float(np.median(v)) if v else None


def run_metrics(r, s):
    q = es.p1(s, r["oic"], r["oip"])
    own, _ = es.pin(s["S"], s["K"], s["gc"], s["gp"], r["oic"], r["oip"])
    oip_ = es.oi_pin(s["S"], s["K"], r["oic"], r["oip"])
    j = int(np.argmin(np.abs(s["K"] - s["S"])))
    strd = (s["C"][j] + s["P"][j]) / 0.798 if np.isfinite(s["C"][j]) and np.isfinite(s["P"][j]) else None
    sig = es.sigma_to_stop(s)
    return {"R1": q["R1"], "A1": q["A1"], "near": q["near_tie"], "n_units": q["n_units"],
            "oi_eq": (own == oip_) if own is not None and oip_ is not None else None,
            "wratio": bracket_w_ratio(s), "sig": sig, "strd_ratio": (strd / sig) if (strd and sig) else None}


def nc1_r1(r, r_lag):
    """Call at t with the put from the run 15 minutes earlier (Q1 section 7)."""
    legs_k = {k: i for i, k in enumerate(r_lag["K"])}
    P = np.array([r_lag["P"][legs_k[k]] if k in legs_k else np.nan for k in r["K"]], dtype=float)
    s = es.solve_run(r["S"], r["K"], r["C"], P)
    return None if s is None else es.p1(s, r["oic"], r["oip"])["R1"]


def align(s1, K0):
    """The next run's solve with its prices laid on this run's strikes (NaN where a strike has no price then).
    p3() compares leg by leg on one strike grid; real runs list different strikes from one run to the next."""
    idx = {k: i for i, k in enumerate(s1["K"])}
    pick = lambda a: np.array([a[idx[k]] if k in idx else np.nan for k in K0], dtype=float)
    return dict(s1, K=np.asarray(K0, dtype=float), C=pick(s1["C"]), P=pick(s1["P"]))


def find_run(runs_by_t, t, lo, hi):
    best = None
    for u in runs_by_t:
        if lo <= t - u <= hi and (best is None or abs((t - u) - (lo + hi) / 2) < abs((t - best) - (lo + hi) / 2)):
            best = u
    return best


# ------------------------------------------------------------------ one day of one gate
def day_rows(runs, day_kind, dte, stop, p3_step, sym, day, arm_pairs, counts, mid=False):
    """Returns per-run rows; appends P3 run pairs to arm_pairs. runs: list sorted by t."""
    out = []
    solved = {}
    for r in runs:
        s = solve(r)
        if s is None:
            counts["no_forward"] += 1
            continue
        counts["legs_no_w"] += int(np.sum(~np.isfinite(s["wc"]) & np.isfinite(s["C"])) + np.sum(~np.isfinite(s["wp"]) & np.isfinite(s["P"])))
        solved[r["t"]] = (r, s)
    ts = sorted(solved)
    for t in ts:
        r, s = solved[t]
        b = band(t, stop)
        row = {"day": day, "t": t, "band": b, "kind": day_kind, "dte": dte}
        row.update(run_metrics(r, s))
        u = find_run(ts, t, 14, 16)
        row["R1_nc1"] = nc1_r1(r, solved[u][0]) if u is not None else None
        if mid:
            sm = solve(r, use_mid=True)
            if sm is not None:
                q = es.p2(s, sm, r["oic"], r["oip"]); row["R2"] = q["R2"]; row["A2"] = q["A2"]; row["near2"] = q["near_tie"]
        out.append(row)
        # P3 pair: the next run p3_step minutes later (snapshots: 4 to 6)
        nxt = [u2 for u2 in ts if p3_step[0] <= u2 - t <= p3_step[1]]
        if nxt and b is not None:
            u2 = min(nxt)
            tau0 = (stop - t) + 375.0 * dte
            o = es.p3(s, align(solved[u2][1], s["K"]), tau0, u2 - t)
            if o is not None and o["full"]:
                arm_pairs.append({"day": day, "band": b, "o": o})
    return out


# ------------------------------------------------------------------ verdicts (Q1 section 6)
def med(v):
    v = [x for x in v if x is not None]
    return float(median(v)) if v else None


def rate(v):
    v = [x for x in v if x is not None]
    return (sum(1 for x in v if x) / len(v)) if v else None


def p1_block(rows, rkey, akey, nkey):
    """Absolute-line and per-day figures for one band and arm."""
    runs = len(rows)
    vals = [r[rkey] for r in rows if r.get(rkey) is not None]
    agree = [r[akey] for r in rows if r.get(akey) is not None and not r.get(nkey)]
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(r)
    days = {}
    for d, rs in by_day.items():
        if len(rs) < 6:
            continue
        mr = med([x[rkey] for x in rs]); ar = rate([x[akey] for x in rs if not x.get(nkey)])
        days[d] = {"median_R": mr, "agree": ar,
                   "holds": (mr is not None and mr <= 0.10 and ar is not None and ar >= 0.90),
                   "fails": (mr is not None and mr > 0.10) or (ar is not None and ar < 0.90)}
    return {"runs": runs, "runs_with_value": len(vals), "median_R": med(vals), "agree_rate": rate(agree),
            "agree_n": len(agree), "near_ties": sum(1 for r in rows if r.get(nkey)),
            "days_counted": len(days), "days_hold": sum(1 for v in days.values() if v["holds"]),
            "days_fail": sum(1 for v in days.values() if v["fails"]), "per_day": days}


def check_lines(e, c):
    """Absolute and against-controls lines; e/c are p1_block results. None means no value."""
    enough = e["runs"] > 0 and e["runs_with_value"] >= 0.5 * e["runs"]
    if not enough or e["median_R"] is None or e["agree_rate"] is None:
        return {"has_value": False}
    absl = e["median_R"] <= 0.10 and e["agree_rate"] >= 0.90
    ctl = None
    if c and c["median_R"] is not None and c["agree_rate"] is not None:
        ctl = e["median_R"] <= c["median_R"] + 0.05 and e["agree_rate"] >= c["agree_rate"] - 0.05
    dh = e["days_counted"] and e["days_hold"] / e["days_counted"] >= 0.80
    df = e["days_counted"] and e["days_fail"] / e["days_counted"] >= 0.80
    return {"has_value": True, "absolute": absl, "vs_controls": ctl, "holds_80pct_days": bool(dh), "fails_80pct_days": bool(df)}


def band_verdict(exp_rows, ctl_rows, exp_days, p3v, p2e, p2c, nc1_ok, band_name):
    has_p2 = p2e is not None
    e1, c1 = p1_block(exp_rows, "R1", "A1", "near"), p1_block(ctl_rows, "R1", "A1", "near")
    l1 = check_lines(e1, c1)
    res = {"P1_expiry": strip(e1), "P1_controls": strip(c1), "P1_lines": l1, "NC1_ok": nc1_ok}
    l2 = None
    if has_p2:
        e2, c2 = p1_block(p2e, "R2", "A2", "near2"), p1_block(p2c, "R2", "A2", "near2")
        l2 = check_lines(e2, c2); res.update({"P2_expiry": strip(e2), "P2_controls": strip(c2), "P2_lines": l2})
    nruns = len(exp_rows)
    floors = exp_days >= 4 and nruns >= 30
    res["floors"] = {"expiry_days": exp_days, "runs": nruns, "met": floors}
    p3 = p3v["verdict"] if p3v else "NO VERDICT"
    ok = lambda l: l is not None and l.get("has_value") and l["absolute"] and l["vs_controls"] is not False and l["holds_80pct_days"]
    bad = lambda l: l is not None and l.get("has_value") and l["fails_80pct_days"]
    if band_name == "E":
        v = "DESCRIPTIVE (band E)"
    elif not floors:
        v = "NO VERDICT (floor)"
    elif nc1_ok is False:
        v = "NO VERDICT (NC1: P1 cannot see inconsistent prices in this band)"
    elif (bad(l1) or (has_p2 and bad(l2))) or p3 == "FAIL":
        v = "NOT COMPUTABLE"
    elif ok(l1) and (not has_p2 or ok(l2)):
        v = "COMPUTABLE" if p3 == "PASS" else "COMPUTABLE, consistency only"
    else:
        v = "NO VERDICT"
    res["P3"] = p3v; res["verdict"] = v
    return res


def strip(b):
    return {k: v for k, v in b.items() if k != "per_day"} | {"per_day": {d: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in x.items()} for d, x in b["per_day"].items()}}


def p3_band(exp_pairs, ctl_pairs, b):
    """Two-step P3 by band; control must pass first (Q1 section 6)."""
    def one(pairs):
        rows = es.p3_two_step(pairs)
        byday = defaultdict(list); first = []; eg = []; en = []; ks = []
        for r in rows:
            if r["band"] != b:
                continue
            byday[r["day"]].extend(r["ratio"]); first.extend(r["first"]); eg.extend(r["err_gamma"]); en.extend(r["err_no_gamma"])
            if r["k"] is not None:
                ks.append(r["k"])
        v, c = es.p3_verdict(byday)
        return {"verdict": v, "median": c and round(c[0], 4), "ci": c and [round(c[1], 4), round(c[2], 4)],
                "legs": c and c[3], "days": c and c[4], "first_stat_median": med(first), "decay_k_median": med(ks),
                "err_with_convexity": med(eg), "err_without": med(en)}
    e, c = one(exp_pairs), one(ctl_pairs)
    out = {"expiry": e, "controls": c}
    if c["verdict"] != "PASS" and e["verdict"] == "PASS":
        out["verdict"] = "NO VERDICT (controls do not pass)"
    elif c["verdict"] != "PASS":
        out["verdict"] = "NO VERDICT (controls do not pass)" if e["verdict"] != "FAIL" else "NO VERDICT (controls do not pass)"
    else:
        out["verdict"] = e["verdict"]
    return out


def sigma_leg(exp_rows, p3v):
    by_day = defaultdict(list)
    for r in exp_rows:
        if r["wratio"] is not None:
            by_day[r["day"]].append(r["wratio"])
    dm = [median(v) for v in by_day.values()]
    ok_days = sum(1 for x in dm if x <= 0.05)
    usable = bool(dm) and ok_days / len(dm) >= 0.80 and p3v and p3v.get("verdict") == "PASS"
    return {"days": len(dm), "days_ratio_ok": ok_days, "usable": usable,
            "straddle_over_Fw_median": med([r["strd_ratio"] for r in exp_rows])}


def nc1_band(exp_rows):
    d = [r["R1_nc1"] - r["R1"] for r in exp_rows if r.get("R1_nc1") is not None and r.get("R1") is not None]
    rise = med([r["R1_nc1"] for r in exp_rows if r.get("R1_nc1") is not None])
    base = med([r["R1"] for r in exp_rows if r.get("R1_nc1") is not None])
    return {"median_R1_stale": rise, "median_R1_matched": base, "rise": (rise - base) if (rise is not None and base is not None) else None,
            "n": len(d)}


def nc2_band(exp_rows):
    return {"own_pin_equals_oi_pin": rate([r["oi_eq"] for r in exp_rows]), "n": sum(1 for r in exp_rows if r["oi_eq"] is not None)}


def gate_report(rows, pairs_e, pairs_c, has_p2, stop_note, p2rows=None):
    """rows: all per-run rows of one gate and index. Returns verdicts by band."""
    out = {}
    exp_days = len({r["day"] for r in rows if r["kind"] == "expiry"})
    for b in ("A", "B", "C", "D", "E"):
        er = [r for r in rows if r["kind"] == "expiry" and r["band"] == b]
        cr = [r for r in rows if r["kind"] == "control" and r["band"] == b]
        if not er and not cr:
            continue
        p3v = p3_band(pairs_e, pairs_c, b) if b != "E" else None
        nc1 = nc1_band(er)
        nc1_ok = None if b in ("A", "E") else (nc1["rise"] is not None and nc1["rise"] >= 0.03)
        src = rows if p2rows is None else p2rows
        p2e = [r for r in src if r["kind"] == "expiry" and r["band"] == b and r.get("R2") is not None] if has_p2 else None
        p2c = [r for r in src if r["kind"] == "control" and r["band"] == b and r.get("R2") is not None] if has_p2 else None
        v = band_verdict(er, cr, len({r["day"] for r in er}), p3v, p2e, p2c, nc1_ok, b)
        v["NC1"] = nc1; v["NC2"] = nc2_band(er); v["sigma_to_stop"] = sigma_leg(er, p3v)
        if v["NC2"]["own_pin_equals_oi_pin"] is not None and v["NC2"]["own_pin_equals_oi_pin"] >= 0.95:
            v["NC2_note"] = "own pin = OI-only pin on >= 95 % of runs: pin agreement says nothing about gamma here"
        out[b] = v
    return {"expiry_days": exp_days, "bands": out, "note": stop_note}


# ------------------------------------------------------------------ Q1 gates
def expiry_days(man, src, sym, d0, d1):
    out = []
    for (s, y, d), v in man.items():
        if s == src and y == sym and v["rows"] > 0 and v["front"] == d and d0 <= d <= d1 and (y, d) not in SEEN:
            out.append(d)
    return sorted(out)


def controls_for(man, src, sym, e):
    out = []
    for dte, c in enumerate(prev_sessions(date.fromisoformat(e), 2), start=1):
        k = (src, sym, str(c))
        if k in man and man[k]["rows"] > 0 and man[k]["front"] == e and (sym, str(c)) not in SEEN:
            out.append((str(c), dte))
    return out


def stop_for(d, sym):
    return es.stop_minute(d, "NSE" if sym == "NIFTY" else "BSE")


def snap_gate(dirp, man, src, sym, d0, d1, counts, mid=False, skip=frozenset()):
    rows, pe, pc, days = [], [], [], []
    for e in expiry_days(man, src, sym, d0, d1):
        if (sym, e) in skip:
            counts["excluded_d13"] += 1
            continue
        stop = stop_for(e, sym)
        days.append(e)
        for d, kind, dte in [(e, "expiry", 0)] + [(c, "control", k) for c, k in controls_for(man, src, sym, e)]:
            if (sym, d) in skip:
                continue
            runs = load_snap(dirp, src, sym, d, counts)
            rows += day_rows(runs, kind, dte, stop, (4, 6), sym, d, pe if kind == "expiry" else pc, counts, mid=mid)
    return rows, pe, pc, days


def q1(dq, counts):
    man = manifest(dq)
    res = {}
    for sym in SYMS:
        r = {}
        # gate (b1): March-June snapshots, from 2026-03-31; D13 days excluded
        rows, pe, pc, days = snap_gate(dq, man, "hocs", sym, "2026-03-31", "2026-06-03", counts, skip=D13)
        r["b1"] = gate_report(rows, pe, pc, False, "stop 15:30"); r["b1"]["days"] = days
        # gate (b3): own snapshots, ltp with P2 ltp-vs-mid
        rows, pe, pc, days = snap_gate(dq, man, "ocs", sym, "2026-08-26", "2026-11-30", counts, mid=True)
        r["b3"] = gate_report(rows, pe, pc, True, "stop 15:40 (2026-08-03 to 12-04)"); r["b3"]["days"] = days
        r["a"] = gate_a(dq, sym, counts)
        res[sym] = r
    res["combining"] = combine(res)
    return res


def gate_a(dq, sym, counts):
    """Vendor bars (GFDL) on the gate (a) days; P1/P3 on bars, P2 bars against snapshot ltp."""
    e = "2026-03-24" if sym == "NIFTY" else "2026-03-25"
    ctl = [("2026-03-23", 1)] if sym == "NIFTY" else [("2026-03-24", 1), ("2026-03-23", 2)]
    stop = 930
    rows, pe, pc, p2rows = [], [], [], []
    for d, kind, dte in [(e, "expiry", 0)] + [(c, "control", k) for c, k in ctl]:
        bm = load_bars(dq, sym, d, counts)
        grid = [bm[m] for m in sorted(bm) if (m - OPEN) % 5 == 0 and m >= 560]
        rr = day_rows(grid, kind, dte, stop, (5, 5), sym, d, pe if kind == "expiry" else pc, counts)
        # P2: each snapshot run at t against the last completed bar (minute floor(t) - 1)
        for sr in load_snap(dq, "hocs", sym, d, counts):
            br = bm.get(int(sr["t"]) - 1)
            if br is None:
                continue
            sa, sb = solve(br), solve(sr)
            if sa is None or sb is None:
                continue
            common = np.intersect1d(sa["K"], sb["K"])
            if len(common) < 3:
                continue
            q = es.p2(sub(sa, common), sub(sb, common), sub_arr(br, common, "oic"), sub_arr(br, common, "oip"))
            p2rows.append({"day": d, "t": sr["t"], "band": band(sr["t"], stop), "kind": kind, "R2": q["R2"], "A2": q["A2"], "near2": q["near_tie"]})
        rows += rr
    rep = gate_report(rows, pe, pc, True, "two expiry sessions: can block, cannot confirm", p2rows=p2rows)
    rep["P2_pairs"] = len(p2rows)
    blocks = any(v["verdict"] == "NOT COMPUTABLE" or (v.get("P1_lines", {}).get("has_value") and not v["P1_lines"]["absolute"])
                 for v in rep["bands"].values())
    rep["blocks_history_route"] = blocks
    return rep


def sub(s, common):
    idx = [int(np.where(s["K"] == k)[0][0]) for k in common]
    out = dict(s)
    for k in ("K", "C", "P", "wc", "wp", "gc", "gp"):
        out[k] = s[k][idx]
    out["w_atm"] = es.w_atm(s["F"], out["K"], out["wc"], out["wp"])
    return out


def sub_arr(r, common, key):
    idx = [int(np.where(r["K"] == k)[0][0]) for k in common]
    return r[key][idx]


def combine(res):
    out = {}
    for b in ("A", "B", "C", "D"):
        live = all(any(res[s][g]["bands"].get(b, {}).get("verdict", "").startswith("COMPUTABLE") for g in ("b1", "b3")) for s in SYMS)
        blocked = any(res[s][g]["bands"].get(b, {}).get("verdict") == "NOT COMPUTABLE" for s in SYMS for g in ("b1", "b3", "a"))
        out[b] = {"live_use": live and not blocked,
                  "history_route": live and not blocked and not any(res[s]["a"]["blocks_history_route"] for s in SYMS)}
    return out


# ------------------------------------------------------------------ Q1-F
def q1f(df, dq, counts):
    man = manifest(df)
    manq = manifest(dq)
    res = {}
    for sym in SYMS:
        rows, pe, pc, days = [], [], [], []
        for e in expiry_days(man, "fyers", sym, "2026-06-01", "2026-08-28"):
            stop = stop_for(e, sym); days.append(e)
            for d, kind, dte in [(e, "expiry", 0)] + [(c, "control", k) for c, k in controls_for(man, "fyers", sym, e)]:
                runs = load_fyers(df, sym, d, counts)
                rows += day_rows(runs, kind, dte, stop, (6, 6), sym, d, pe if kind == "expiry" else pc, counts)
        rep = gate_report(rows, pe, pc, False, "Fyers 3-minute bars")
        rep["days"] = days
        rep["P2_overlap_descriptive"] = q1f_p2(df, dq, sym, counts)
        res[sym] = rep
    return res


def q1f_p2(df, dq, sym, counts):
    out = {}
    for d, src in (("2026-06-01", "hocs"), ("2026-06-02", "hocs"), ("2026-08-26", "ocs"), ("2026-08-28", "ocs")):
        if (sym, d) in D13:
            continue
        fr = {int(r["t"]): r for r in load_fyers(df, sym, d, counts)}
        sn = load_snap(dq, src, sym, d, counts)
        vals = []
        for sr in sn:
            # the Fyers bar containing t starts at floor((t-555)/3)*3+555; that bar's run is at start+3
            start = int((sr["t"] - OPEN) // 3) * 3 + OPEN
            fr_run = fr.get(start + 3)
            if fr_run is None:
                continue
            sa, sb = solve(fr_run), solve(sr)
            if sa is None or sb is None:
                continue
            common = np.intersect1d(sa["K"], sb["K"])
            if len(common) < 3:
                continue
            q = es.p2(sub(sa, common), sub(sb, common), sub_arr(sr, common, "oic"), sub_arr(sr, common, "oip"))
            vals.append({"t": sr["t"], "band": band(sr["t"], 930), "R2": q["R2"], "A2": q["A2"], "near": q["near_tie"]})
        out[d] = {b: {"runs": len([v for v in vals if v["band"] == b]),
                      "median_R2": med([v["R2"] for v in vals if v["band"] == b]),
                      "A2_rate": rate([v["A2"] for v in vals if v["band"] == b and not v["near"]])}
                  for b in ("A", "B", "C", "D")}
    return out


# ------------------------------------------------------------------ Q2
HYPS_R1 = {"H-stop": 0.0, "H-utc": 330.0, "H-utc-seg": 330.0, "H-2110": 340.0, "H-midnight": 510.0}
HYPS_R2 = {"H-stop": 0.0, "H-utc": 330.0, "H-utc-seg": 330.0, "H-2110": 330.0, "H-midnight": 500.0}


def q2_day(runs, stop, spec, extra_tau=0.0, own_iv=False, cal_days=0):
    """Implied vendor-expiry offsets (minutes after the stop) for one day; bands A-C only."""
    allv, calls, puts, by_band, vega_ok = [], [], [], defaultdict(list), []
    for r in runs:
        b = band(r["t"], stop)
        if b not in ("A", "B", "C"):
            continue
        s = solve(r)
        if s is None:
            continue
        tau = stop - r["t"] + 1440.0 * cal_days
        if spec == "S":  # spot with a flat 6.5 % rate to the stop
            Fs = r["S"] * math.exp(0.065 * tau / 525600.0)
            s = dict(s, F=Fs, wc=es.solve_w(r["C"], Fs, r["K"], True), wp=es.solve_w(r["P"], Fs, r["K"], False))
        ivc, ivp = r["ivc"], r["ivp"]
        if own_iv:
            ivc = s["wc"] / math.sqrt(tau / 525600.0) * 100; ivp = s["wp"] / math.sqrt(tau / 525600.0) * 100
        o = es.implied_expiry_offset(s, ivc, ivp, tau + extra_tau, by_leg=True)
        calls += o["C"]; puts += o["P"]; allv += o["C"] + o["P"]; by_band[b] += o["C"] + o["P"]
        # one clock across greeks: T from vendor vega (vega per vol point assumed), against T from IV
        for w, iv, vg in ((s["wc"], r["ivc"], r["vgc"]), (s["wp"], r["ivp"], r["vgp"])):
            m = np.isfinite(w) & np.isfinite(iv) & np.isfinite(vg) & (iv >= 1) & (iv <= 100) & (vg > 0) & (np.abs(r["K"] / s["F"] - 1) <= 0.01)
            if m.any():
                d1 = np.log(s["F"] / r["K"][m]) / w[m] + 0.5 * w[m]
                tv_vega = (100.0 * vg[m] / (r["S"] * es.npdf(d1))) ** 2 * 525600.0
                tv_iv = (w[m] / (iv[m] / 100.0)) ** 2 * 525600.0
                vega_ok += list(np.abs(tv_vega - tv_iv) <= 30.0)
    return allv, calls, puts, by_band, vega_ok


def q2_period(days_runs, hyps, label):
    """days_runs: list of (day, runs, stop). Applies Q2 section 5 for specs F and S."""
    out = {"days": [d for d, _, _ in days_runs]}
    for spec in ("F", "S"):
        dm, cm, pm, iqr_ok, band_ok, units, vega = [], [], [], 0, 0, 0, []
        per_day = {}
        for d, runs, stop in days_runs:
            allv, calls, puts, bb, vok = q2_day(runs, stop, spec)
            vega += vok
            if not allv:
                continue
            units += len(allv)
            q = np.percentile(allv, [25, 75]); m = float(np.median(allv))
            bms = [float(np.median(v)) for v in bb.values() if v]
            per_day[d] = {"median": round(m, 2), "iqr": round(float(q[1] - q[0]), 2), "bands": {k: round(float(np.median(v)), 2) for k, v in bb.items() if v}, "units": len(allv)}
            dm.append(m); cm.append(float(np.median(calls)) if calls else m); pm.append(float(np.median(puts)) if puts else m)
            iqr_ok += (q[1] - q[0]) <= 30.0
            band_ok += (max(bms) - min(bms)) <= 40.0 if bms else 0  # within +/-20 of each other
        n = len(dm)
        res = {"expiry_days": n, "units": units, "per_day": per_day}
        if n < 5 or units < 200:
            res["verdict"] = "INSUFFICIENT (fewer than 5 expiry days or 200 units): no verdict"
        else:
            fixed = iqr_ok / n >= 0.80 and band_ok / n >= 0.80 and (max(dm) - min(dm)) <= 30.0
            res["fixed_clock"] = {"iqr_ok_days": iqr_ok, "band_ok_days": band_ok, "span": round(max(dm) - min(dm), 2), "met": fixed}
            if fixed:
                dec = es.q2_decide(dm, hyps, calls=cm, puts=pm)
                res["decision"] = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in dec.items()}
                res["verdict"] = dec["verdict"]
            else:
                res["verdict"] = "not a fixed clock"
        res["one_clock_across_greeks"] = {"units": len(vega), "share_within_30min": (sum(vega) / len(vega)) if vega else None,
                                          "met": bool(vega) and sum(vega) / len(vega) >= 0.80}
        out["spec_" + spec] = res
    vf, vs = out["spec_F"]["verdict"], out["spec_S"]["verdict"]
    out["verdict"] = vf if vf == vs else "depends on the forward convention, no verdict (F: %s; S: %s)" % (vf, vs)
    out["label"] = label
    return out


def q2(dq, counts):
    man = manifest(dq)
    res = {}
    for sym in SYMS:
        r1, r1_nc1, r1_nc3, ctl = [], [], [], {1: [], 2: []}
        for e in expiry_days(man, "hocs", sym, "2026-03-16", "2026-06-03"):
            if (sym, e) in D13:
                continue
            stop = stop_for(e, sym)
            runs = load_snap(dq, "hocs", sym, e, counts)
            r1.append((e, runs, stop))
            for c, k in controls_for(man, "hocs", sym, e):
                if (sym, c) not in D13:
                    ctl[k].append((c, load_snap(dq, "hocs", sym, c, counts), stop, (date.fromisoformat(e) - date.fromisoformat(c)).days))
        rep = q2_period(r1, HYPS_R1, "R1 confirmatory (March to June)")
        # NC1: own IV on the stop clock must return the stop +/- 5 minutes on every day
        nc1 = []
        for d, runs, stop in r1:
            allv, *_ = q2_day(runs, stop, "F", own_iv=True)
            if allv:
                nc1.append(float(np.median(allv)))
        rep["NC1"] = {"day_medians": [round(x, 3) for x in nc1], "met": bool(nc1) and all(abs(x) <= 5 for x in nc1)}
        # NC3: minutes-to-stop from the run 30 minutes earlier
        nb = 0; nd = 0
        for d, runs, stop in r1:
            _, _, _, bb, _ = q2_day(runs, stop, "F", extra_tau=30.0)
            bms = [float(np.median(v)) for v in bb.values() if v]
            if bms:
                nd += 1; nb += (max(bms) - min(bms)) <= 40.0
        rep["NC3"] = {"days": nd, "band_line_holds_days": nb,
                      "note": "a constant 30-minute shift moves every band median by the same amount, so this control cannot fail the band-median line; recorded as mis-specified, not loosened"}
        # descriptive: August to November own snapshots (period R2), and controls at dte 1 and 2
        r2 = []
        for e in expiry_days(man, "ocs", sym, "2026-08-26", "2026-11-30"):
            r2.append((e, load_snap(dq, "ocs", sym, e, counts), stop_for(e, sym)))
        rep["R2_descriptive"] = q2_period(r2, HYPS_R2, "R2 descriptive (August to November); no verdict by construction")
        rep["R2_descriptive"]["verdict"] = "descriptive only: " + rep["R2_descriptive"]["verdict"]
        rep["controls_descriptive"] = {}
        for k, lst in ctl.items():
            dm = []
            for c, runs, stop, cd in lst:
                allv, *_ = q2_day(runs, stop, "F", cal_days=cd)
                if allv:
                    dm.append(round(float(np.median(allv)), 2))
            rep["controls_descriptive"]["dte%d" % k] = {"days": len(dm), "day_medians": dm, "median": med(dm)}
        res[sym] = rep
    return res


# ------------------------------------------------------------------ main
def jdump(o, path):
    def conv(x):
        if isinstance(x, (np.floating,)): return float(x)
        if isinstance(x, (np.integer,)): return int(x)
        if isinstance(x, (np.bool_,)): return bool(x)
        if isinstance(x, set): return sorted(x)
        return str(x)
    with open(path, "w") as fh:
        json.dump(o, fh, indent=1, default=conv, sort_keys=True)


def summary(q1r, q2r, qfr, counts):
    L = ["# Q1 / Q2 / Q1-F run summary", "", "Counts: " + ", ".join("%s %d" % kv for kv in sorted(counts.items())), ""]
    for name, res, gates in (("Q1", q1r, ("a", "b1", "b3")), ("Q1-F", {s: {"b2": qfr[s]} for s in SYMS}, ("b2",))):
        L.append("## %s verdicts (index, gate, band)" % name)
        L.append("| Index | Gate | Expiry days | A | B | C | D |")
        L.append("|---|---|---|---|---|---|---|")
        for s in SYMS:
            for g in gates:
                rep = res[s][g]
                L.append("| %s | %s | %d | %s |" % (s, g, rep["expiry_days"], " | ".join(rep["bands"].get(b, {}).get("verdict", "-") for b in "ABCD")))
        L.append("")
    L.append("Q1 combining: " + json.dumps(q1r["combining"]))
    L.append("")
    L.append("## Q2 (period R1, March to June)")
    for s in SYMS:
        L.append("- %s: %s (F: %s; S: %s); NC1 met %s" % (s, q2r[s]["verdict"], q2r[s]["spec_F"]["verdict"], q2r[s]["spec_S"]["verdict"], q2r[s]["NC1"]["met"]))
    return "\n".join(L) + "\n"


def main():
    if len(sys.argv) != 4:
        print(__doc__); sys.exit(2)
    dq, df, out = (os.path.abspath(x) for x in sys.argv[1:])
    os.makedirs(out, exist_ok=True)
    counts = defaultdict(int)
    q1r = q1(dq, counts); jdump(q1r, os.path.join(out, "results_q1.json"))
    q2r = q2(dq, counts); jdump(q2r, os.path.join(out, "results_q2.json"))
    qfr = q1f(df, dq, counts); jdump(qfr, os.path.join(out, "results_q1f.json"))
    s = summary(q1r, q2r, qfr, dict(counts))
    open(os.path.join(out, "summary.md"), "w").write(s)
    print(s)
    print("RUN DONE")


if __name__ == "__main__":
    main()
