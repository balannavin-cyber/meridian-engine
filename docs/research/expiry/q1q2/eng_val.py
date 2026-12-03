# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/eng_val.py
"""Engineering validation of the expiry-day own solve on the extracts already on disk (ruling R1-26).
Parts 2 and 3 of four, and the ordinary-day comparison of part 4. Days to 2026-11-30 only (all seen before):
this is an iterated engineering check, not a prospective test, and it changes no recorded research verdict.
No database. Refuses any later day.

  python3 eng_val.py Q1Q2_DIR Q1F_DIR OUT_DIR

Price: the mid of a usable quote (bid > 0, ask >= bid, spread <= 4 ticks or <= 5 % of the mid), as Q1-R.
Per index, source (hocs = March-June snapshots, ocs = own snapshots Aug-Nov), kind of day and band A to E:

 Part 2, inputs
  coverage     legs with OI inside 5 % of spot: quote usable or refused; strikes with both legs solved, one, none;
               share of the band's OI on strikes with at least one solved leg
  pin          runs with a solve, with a pin, near-ties; top-to-runner-up margin
  quote noise  each price redrawn uniformly between its bid and ask, NDRAW times: share of draws with the pin unchanged
  gates        G1 price floor: a leg under 1 rupee gets no gamma.  G2 tick sensitivity: a leg whose gamma moves more
               than 5 % for one tick of price gets no gamma. For each: legs removed, share of leg exposure removed,
               runs on which the pin changes or disappears
 Part 4 (ordinary days)
  vendor pin   the pin from the vendor's stored gammas (rule v1.2, what the Board shows on ordinary days) against the
               own-solve pin, on control days and on expiry days
 Part 3, sources (time-matched, the few overlap days there are)
  bars         vendor one-minute bars (last trade) against the snapshot mid: gate (a) days
  fyers        Fyers 3-minute bars (last trade) against the snapshot mid: 2026-06-01, 06-02, 08-26, 08-28

Engineering lines, written before the run; each is read per index, source and band, never pooled into one verdict:
  E1  a pin on >= 95 % of runs
  E2  pin unchanged on >= 90 % of quote-noise draws (runs that are not near-ties)
  E3  a gate changes or removes the pin on <= 5 % of runs; above that the gate is not safe as specified
  E4  control days: own-solve pin = vendor pin on >= 90 % of runs that are not near-ties
  E5  sources: pin the same on >= 90 % of paired runs that are not near-ties, and median gamma gap R2 <= 0.10
"""
from __future__ import annotations
import json, os, sys
from collections import Counter, defaultdict
from statistics import median
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")))
import run_q as rq  # noqa: E402
import expiry_solver as es  # noqa: E402
import a1_diag as ad  # noqa: E402
import run_qr as Q  # noqa: E402

NDRAW = 8
SEED = 20261203
FLOOR = 1.0     # G1, rupees
SENS = 0.05     # G2, relative change of gamma for one tick
BANDS = ("A", "B", "C", "D", "E")
GATES = (("hocs", "2026-03-31", "2026-06-03"), ("ocs", "2026-08-26", "2026-11-30"))
LINES = {"E1": 0.95, "E2": 0.90, "E3": 0.05, "E4": 0.90, "E5_pin": 0.90, "E5_R2": 0.10}


# ------------------------------------------------------------------ loading
def quotes(dirp, src, sym, d):
    """minute -> {(strike, side): (bid, ask, vendor gamma)}; thinning as run_q.load_snap."""
    rows = rq.read_csv(os.path.join(dirp, src, "%s_%s.csv" % (sym, d)))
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
                  (rq.fnum(r.get("bid")), rq.fnum(r.get("ask")), rq.fnum(r.get("gamma"))) for r in by_ts[ts]}
    return out


def load(dirp, src, sym, d, counts):
    """Runs with the last trade (C, P), the filtered mid (Cq, Pq), bid, ask and the vendor's gammas."""
    ad.guard(d)
    qs = quotes(dirp, src, sym, d)
    out = []
    for r in rq.load_snap(dirp, src, sym, d, counts):
        q = qs.get(r["t"], {})
        n = len(r["K"])
        a = {k: np.full(n, np.nan) for k in ("Cq", "Pq", "Cb", "Ca", "Pb", "Pa", "vgc", "vgp")}
        arms = {"C": [None] * n, "P": [None] * n}
        for i, k in enumerate(r["K"]):
            for side in ("C", "P"):
                v = q.get((float(k), side))
                if v is None:
                    continue
                if v[2] is not None and v[2] > 0:
                    a["vg" + side.lower()][i] = v[2]
                arm, mid = Q.quote_arm(v[0], v[1])
                if arm:
                    a[side + "q"][i] = mid; a[side + "b"][i] = v[0]; a[side + "a"][i] = v[1]; arms[side][i] = arm
        out.append(dict(r, arms=arms, **a))
    return out


# ------------------------------------------------------------------ one run
def leg_exposure(s, r):
    """Per-leg gamma x OI x S^2 inside the pin band (call array, put array); nan where no gamma or no OI."""
    S = s["S"]
    inb = np.abs(s["K"] - S) <= es.PIN_BAND * S
    with np.errstate(all="ignore"):
        ec = np.where(inb & (r["oic"] > 0) & np.isfinite(s["gc"]) & (s["gc"] > 0), s["gc"] * r["oic"] * S * S, np.nan)
        ep = np.where(inb & (r["oip"] > 0) & np.isfinite(s["gp"]) & (s["gp"] > 0), s["gp"] * r["oip"] * S * S, np.nan)
    return ec, ep


def margin(s, r):
    """Runner-up gross over top gross under rule v1.2 inside the band (1.0 = a tie); None with under two strikes."""
    S = s["S"]
    with np.errstate(all="ignore"):
        gs = np.nanmean(np.vstack([np.where(s["gc"] > 0, s["gc"], np.nan), np.where(s["gp"] > 0, s["gp"], np.nan)]), axis=0)
    g = gs * (r["oic"] + r["oip"])
    g = g[np.isfinite(g) & (g > 0) & (np.abs(s["K"] - S) <= es.PIN_BAND * S)]
    if len(g) < 2:
        return None
    g = np.sort(g)
    return float(g[-2] / g[-1])


def gated_pin(s, r, keep_c, keep_p):
    gc = np.where(keep_c, s["gc"], np.nan); gp = np.where(keep_p, s["gp"], np.nan)
    return es.pin(s["S"], s["K"], gc, gp, r["oic"], r["oip"])[0]


def run_metrics(r, rng):
    import warnings
    warnings.simplefilter("ignore", RuntimeWarning)
    S = r["S"]
    inb = np.abs(r["K"] - S) <= es.PIN_BAND * S
    m = {"legs_oi": 0, "legs_usable": 0, "arms": Counter()}
    for side, oi in (("C", r["oic"]), ("P", r["oip"])):
        for i in np.where(inb & (oi > 0))[0]:
            m["legs_oi"] += 1
            arm = r["arms"][side][i]
            m["arms"][arm or "refused"] += 1
            m["legs_usable"] += 1 if arm else 0
    m["arms"] = dict(m["arms"])
    s = es.solve_run(S, r["K"], r["Cq"], r["Pq"])
    m["solved"] = s is not None
    if s is None:
        return m, None
    oi = r["oic"] + r["oip"]
    st = inb & (oi > 0)
    hc, hp = np.isfinite(s["gc"]) & (s["gc"] > 0), np.isfinite(s["gp"]) & (s["gp"] > 0)
    m["strikes"] = int(st.sum()); m["both"] = int((st & hc & hp).sum()); m["one"] = int((st & (hc ^ hp)).sum())
    m["oi_share_solved"] = float(oi[st & (hc | hp)].sum() / oi[st].sum()) if st.any() else None
    pin0, near = es.pin(S, s["K"], s["gc"], s["gp"], r["oic"], r["oip"])
    m["pin"] = pin0; m["near"] = bool(near); m["margin"] = margin(s, r)
    if pin0 is None:
        return m, s
    # quote noise
    same = 0
    for _ in range(NDRAW):
        C = r["Cb"] + rng.random(len(r["K"])) * (r["Ca"] - r["Cb"])
        P = r["Pb"] + rng.random(len(r["K"])) * (r["Pa"] - r["Pb"])
        s2 = es.solve_run(S, r["K"], C, P)
        if s2 is not None and es.pin(S, s2["K"], s2["gc"], s2["gp"], r["oic"], r["oip"])[0] == pin0:
            same += 1
    m["noise_same"] = same; m["noise_n"] = NDRAW
    # gates
    ec, ep = leg_exposure(s, r)
    tot = float(np.nansum(ec) + np.nansum(ep))
    with np.errstate(all="ignore"):
        g2c = es.leg_gamma(S, s["F"], s["K"], es.solve_w(r["Cq"] + es.TICK, s["F"], s["K"], True))
        g2p = es.leg_gamma(S, s["F"], s["K"], es.solve_w(r["Pq"] + es.TICK, s["F"], s["K"], False))
        sc, sp = np.abs(g2c / s["gc"] - 1.0), np.abs(g2p / s["gp"] - 1.0)
    keep = {"G1": (~(r["Cq"] < FLOOR), ~(r["Pq"] < FLOOR)),
            "G2": (~(np.isfinite(s["gc"]) & ~(sc <= SENS)), ~(np.isfinite(s["gp"]) & ~(sp <= SENS)))}
    for g, (kc, kp) in keep.items():
        rem_c, rem_p = np.isfinite(ec) & ~kc, np.isfinite(ep) & ~kp
        pg = gated_pin(s, r, kc, kp)
        m[g] = {"legs": int(np.isfinite(ec).sum() + np.isfinite(ep).sum()), "removed": int(rem_c.sum() + rem_p.sum()),
                "exp_removed": (float(np.nansum(ec[rem_c]) + np.nansum(ep[rem_p])) / tot) if tot > 0 else None,
                "pin": "same" if pg == pin0 else ("none" if pg is None else "changed")}
    # the vendor's gammas
    if np.isfinite(r["vgc"]).any() or np.isfinite(r["vgp"]).any():
        vp, vnear = es.pin(S, r["K"], r["vgc"], r["vgp"], r["oic"], r["oip"])
        m["vendor_pin"] = vp; m["vendor_near"] = bool(vnear)
        if vp is not None and vp != pin0:
            step = float(np.median(np.diff(r["K"]))) if len(r["K"]) > 1 else 1.0
            m["vendor_gap_strikes"] = abs(vp - pin0) / step
    return m, s


# ------------------------------------------------------------------ aggregation
def share(n, d):
    return None if not d else round(n / d, 4)


def agg(rows):
    n = len(rows)
    sv = [x for x in rows if x["solved"]]
    pn = [x for x in sv if x.get("pin") is not None]
    out = {"runs": n, "solved": len(sv), "with_pin": len(pn), "pin_share": share(len(pn), n),
           "near_ties": sum(1 for x in pn if x["near"]),
           "legs_with_oi": sum(x["legs_oi"] for x in rows), "legs_usable_share": share(sum(x["legs_usable"] for x in rows), sum(x["legs_oi"] for x in rows)),
           "legs_by_arm": dict(sum((Counter(x["arms"]) for x in rows), Counter())),
           "strikes": sum(x.get("strikes", 0) for x in sv), "both_legs_share": share(sum(x.get("both", 0) for x in sv), sum(x.get("strikes", 0) for x in sv)),
           "one_leg_share": share(sum(x.get("one", 0) for x in sv), sum(x.get("strikes", 0) for x in sv)),
           "oi_share_solved_median": (round(median([x["oi_share_solved"] for x in sv if x.get("oi_share_solved") is not None]), 4) if sv else None),
           "margin_median": (round(median([x["margin"] for x in pn if x.get("margin") is not None]), 4) if any(x.get("margin") is not None for x in pn) else None)}
    clear = [x for x in pn if not x["near"]]
    out["noise"] = {"runs_not_near_tie": len(clear), "draws": sum(x["noise_n"] for x in clear),
                    "pin_unchanged_share": share(sum(x["noise_same"] for x in clear), sum(x["noise_n"] for x in clear)),
                    "near_tie_runs_pin_unchanged_share": share(sum(x["noise_same"] for x in pn if x["near"]), sum(x["noise_n"] for x in pn if x["near"]))}
    for g in ("G1", "G2"):
        v = [x[g] for x in pn]
        out[g] = {"runs": len(v), "legs": sum(x["legs"] for x in v), "legs_removed": sum(x["removed"] for x in v),
                  "exposure_removed_median": (round(median([x["exp_removed"] for x in v if x["exp_removed"] is not None]), 4) if v else None),
                  "exposure_removed_max": (round(max([x["exp_removed"] for x in v if x["exp_removed"] is not None] or [0]), 4) if v else None),
                  "pin_changed": sum(1 for x in v if x["pin"] == "changed"), "pin_removed": sum(1 for x in v if x["pin"] == "none"),
                  "pin_changed_or_removed_share": share(sum(1 for x in v if x["pin"] != "same"), len(v))}
    vv = [x for x in pn if x.get("vendor_pin") is not None]
    vc = [x for x in vv if not x["near"] and not x["vendor_near"]]
    gaps = [x["vendor_gap_strikes"] for x in vc if "vendor_gap_strikes" in x]
    out["vendor"] = {"runs_with_both_pins": len(vv), "not_near_tie": len(vc), "same_share": share(sum(1 for x in vc if x["vendor_pin"] == x["pin"]), len(vc)),
                     "gap_strikes_median_when_different": (round(median(gaps), 2) if gaps else None)}
    return out


def lines(a, kind):
    L = {"E1": None if not a["runs"] else a["pin_share"] >= LINES["E1"],
         "E2": None if a["noise"]["pin_unchanged_share"] is None else a["noise"]["pin_unchanged_share"] >= LINES["E2"],
         "E3_G1": None if a["G1"]["pin_changed_or_removed_share"] is None else a["G1"]["pin_changed_or_removed_share"] <= LINES["E3"],
         "E3_G2": None if a["G2"]["pin_changed_or_removed_share"] is None else a["G2"]["pin_changed_or_removed_share"] <= LINES["E3"]}
    if kind == "control":
        L["E4"] = None if a["vendor"]["same_share"] is None else a["vendor"]["same_share"] >= LINES["E4"]
    return L


# ------------------------------------------------------------------ part 3: sources
def pair_sources(other, snap, oic, oip):
    """other: a run priced on last trades (bars or Fyers). snap: a snapshot run. Both solved; the snapshot on the mid."""
    sa, sb = rq.solve(other), es.solve_run(snap["S"], snap["K"], snap["Cq"], snap["Pq"])
    if sa is None or sb is None:
        return None
    common = np.intersect1d(sa["K"], sb["K"])
    if len(common) < 3:
        return None
    q = es.p2(rq.sub(sb, common), rq.sub(sa, common), rq.sub_arr(snap, common, oic), rq.sub_arr(snap, common, oip))
    return {"R2": q["R2"], "A2": q["A2"], "near": q["near_tie"]}


def agg_src(vals):
    out = {}
    for b in BANDS:
        v = [x for x in vals if x["band"] == b]
        r2 = [x["R2"] for x in v if x["R2"] is not None]
        a2 = [x["A2"] for x in v if x["A2"] is not None]
        out[b] = {"paired_runs": len(v), "R2_median": round(median(r2), 4) if r2 else None, "R2_n": len(r2),
                  "pin_same_share": share(sum(1 for x in a2 if x), len(a2)), "pin_n_not_near_tie": len(a2)}
        out[b]["E5"] = None if (not r2 or not a2) else bool(out[b]["R2_median"] <= LINES["E5_R2"] and out[b]["pin_same_share"] >= LINES["E5_pin"])
    return out


def sources(dq, df, counts):
    res = {}
    for sym in rq.SYMS:
        e = "2026-03-24" if sym == "NIFTY" else "2026-03-25"
        days = [e, "2026-03-23"] + (["2026-03-24"] if sym == "SENSEX" else [])
        vals = []
        for d in days:
            bm = rq.load_bars(dq, sym, d, counts)
            for sr in (load(dq, "hocs", sym, d, counts) if bm else []):
                br = bm.get(int(sr["t"]) - 1)
                p = pair_sources(br, sr, "oic", "oip") if br is not None else None
                if p:
                    vals.append(dict(p, band=rq.band(sr["t"], 930)))
        res.setdefault(sym, {})["bars_vs_snapshot_mid"] = {"days": days, "bands": agg_src(vals)}
        vals, used = [], []
        for d, src in (("2026-06-01", "hocs"), ("2026-06-02", "hocs"), ("2026-08-26", "ocs"), ("2026-08-28", "ocs")):
            if (sym, d) in rq.D13 or not os.path.exists(os.path.join(df, "fyers", "%s_%s.csv" % (sym, d))):
                continue
            fr = {int(r["t"]): r for r in rq.load_fyers(df, sym, d, counts)}
            used.append(d)
            for sr in load(dq, src, sym, d, counts):
                start = int((sr["t"] - rq.OPEN) // 3) * 3 + rq.OPEN
                o = fr.get(start + 3)
                p = pair_sources(o, sr, "oic", "oip") if o is not None else None
                if p:
                    vals.append(dict(p, band=rq.band(sr["t"], rq.stop_for(d, sym))))
        res[sym]["fyers_vs_snapshot_mid"] = {"days": used, "bands": agg_src(vals)}
    return res


# ------------------------------------------------------------------ driver
def main():
    if len(sys.argv) != 4:
        print(__doc__); sys.exit(2)
    dq, df, out = (os.path.abspath(x) for x in sys.argv[1:])
    os.makedirs(out, exist_ok=True)
    man = rq.manifest(dq)
    counts = defaultdict(int)
    rng = np.random.default_rng(SEED)
    res = {"lines": LINES, "ndraw": NDRAW, "gates": {"G1_price_floor": FLOOR, "G2_tick_sensitivity": SENS}, "inputs": {}}
    for sym in rq.SYMS:
        for src, d0, d1 in GATES:
            rows = defaultdict(list); days = {"expiry": [], "control": []}
            for e in rq.expiry_days(man, src, sym, d0, d1):
                if (sym, e) in rq.D13:
                    continue
                stop = rq.stop_for(e, sym)
                for d, kind in [(e, "expiry")] + [(c, "control") for c, _ in rq.controls_for(man, src, sym, e)]:
                    if (sym, d) in rq.D13:
                        continue
                    days[kind].append(d)
                    runs = load(dq, src, sym, d, counts)
                    for r in runs:
                        b = rq.band(r["t"], stop)
                        if b in BANDS:
                            m, _ = run_metrics(r, rng)
                            rows[(kind, b)].append(m)
                    print("%s %s %s %s runs %d" % (sym, src, d, kind, len(runs)), flush=True)
            cell = {"expiry_days": len(days["expiry"]), "control_days": len(days["control"])}
            for kind in ("expiry", "control"):
                cell[kind] = {}
                for b in BANDS:
                    a = agg(rows[(kind, b)])
                    a["lines"] = lines(a, kind)
                    cell[kind][b] = a
            res["inputs"].setdefault(sym, {})[src] = cell
    res["sources"] = sources(dq, df, counts)
    res["counts"] = dict(counts)
    json.dump(res, open(os.path.join(out, "eng_val.json"), "w"), indent=1, sort_keys=True, default=Q.jd)
    s = summary(res)
    open(os.path.join(out, "eng_val_summary.md"), "w").write(s)
    print(s)
    print("ENGVAL DONE")


def summary(res):
    f = lambda x, n=2: "-" if x is None else ("%." + str(n) + "f") % x
    ok = lambda x: "-" if x is None else ("meets" if x else "MISSES")
    L = ["# Engineering validation on seen days: inputs, gates, the vendor pin, sources", "",
         "Mid prices behind the quote filter. Seen days only; an iterated engineering check, not a prospective test.",
         "Lines: E1 pin on >= 95 % of runs; E2 pin unchanged on >= 90 % of quote-noise draws; E3 a gate changes or removes the pin on <= 5 % of runs; E4 own pin = vendor pin on >= 90 % of control-day runs; E5 sources.", "",
         "## Inputs and gates", "",
         "| Index | Source | Kind | Band | Runs | Pin on (E1) | Usable legs | Both legs | OI on solved strikes | Near-ties | Margin | Noise: pin unchanged, draws (E2) | G1 floor: legs removed / exposure median, max / pin changed+removed (E3) | G2 sensitivity: same (E3) | Own = vendor pin, runs (E4 on control) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for sym in sorted(res["inputs"]):
        for src in sorted(res["inputs"][sym]):
            for kind in ("expiry", "control"):
                for b in BANDS:
                    a = res["inputs"][sym][src][kind][b]
                    if not a["runs"]:
                        continue
                    g = lambda k: "%d of %d / %s, %s / %d+%d of %d %s" % (a[k]["legs_removed"], a[k]["legs"], f(a[k]["exposure_removed_median"], 3), f(a[k]["exposure_removed_max"], 3),
                                                                        a[k]["pin_changed"], a[k]["pin_removed"], a[k]["runs"], ok(a["lines"]["E3_" + k]))
                    L.append("| %s | %s | %s | %s | %d | %s %s | %s | %s | %s | %d | %s | %s, %d %s | %s | %s | %s, %d %s |" % (
                        sym, src, kind, b, a["runs"], f(a["pin_share"]), ok(a["lines"]["E1"]), f(a["legs_usable_share"]), f(a["both_legs_share"]),
                        f(a["oi_share_solved_median"]), a["near_ties"], f(a["margin_median"]), f(a["noise"]["pin_unchanged_share"]), a["noise"]["draws"], ok(a["lines"]["E2"]),
                        g("G1"), g("G2"), f(a["vendor"]["same_share"]), a["vendor"]["not_near_tie"], ok(a["lines"].get("E4")) if kind == "control" else ""))
    L += ["", "## Sources (last trade against the snapshot mid, time-matched)", "",
          "| Index | Pair | Days | Band | Paired runs | Median gamma gap R2 (n) | Pin the same (n, not near-tie) | E5 |", "|---|---|---|---|---|---|---|---|"]
    for sym in sorted(res["sources"]):
        for name, v in res["sources"][sym].items():
            for b in BANDS:
                x = v["bands"][b]
                if x["paired_runs"]:
                    L.append("| %s | %s | %s | %s | %d | %s (%d) | %s (%d) | %s |" % (sym, name, ", ".join(v["days"]), b, x["paired_runs"], f(x["R2_median"], 3), x["R2_n"],
                                                                                 f(x["pin_same_share"]), x["pin_n_not_near_tie"], ok(x["E5"])))
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
