#!/usr/bin/env python3
"""CARRY-1: is the premium left worth the risk of holding? Read-only replay on stored history.

S110_CARRY1. Frozen text: docs/research/s110/meridian_trade_CARRY1_hold_or_close_v1.1_FOR_FREEZE_2026-12-16.md
(frozen Wed 16 Dec 2026 15:30 IST). EXPLORATORY: the weeks are used. Nothing here is a trading rule.

Stages (section 9):
  cuts  the fixed upper-third cuts of RQ and MOVE from the pin study's 12-month run file. No outcome exists in it.
  0     counts and the comparability check. No outcome is computed.
  1     everything in section 8.

Reading made while building: tables by sessions remaining are written to the output file for every discriminator;
the RQ lines of 8.1 by sessions remaining are also printed.

Usage:
  python3 run_carry1.py --stage cuts --file ~/meridian-cc/docs/research/pin_proof/lookback_v5/runs.csv
  python3 run_carry1.py --stage 0 --symbol NIFTY
  python3 run_carry1.py --stage 1 --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, time
from decimal import Decimal
from statistics import mean, median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "CARRY1-v1"
RUNS_SHA256 = "305dc48d561112906352fa3a3e90832a8cc409118fb6c368ebf5b7f698d7cd9f"
OUT_DIR = os.path.join(ENGINE, "runtime", "carry1")
CUTS_FILE = os.path.join(OUT_DIR, "CARRY1-cuts.json")
SLIP = D("0.05")
METHOD = "DELTA-0.30"


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, Decimal):
        return float(x)
    if isinstance(x, (datetime, date, time)):
        return x.isoformat()
    return x


def _s(v, w=7, p=3) -> str:
    return f"{'-':>{w}}" if v is None else f"{float(v):>{w}.{p}f}"


def _r(v, w=9) -> str:
    return f"{'-':>{w}}" if v is None else f"{float(v):>{w},.0f}"


# ------------------------------------------------------------------ cuts
def stage_cuts(path: str) -> int:
    with open(path, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()
    if got != RUNS_SHA256:
        print(f"STOP: not the pin study's run file. sha256 {got}")
        return 2
    with open(path, newline="", encoding="utf-8") as fh:
        cuts = K.cuts_from_runs(list(csv.DictReader(fh)))
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(CUTS_FILE, "w", encoding="utf-8") as fh:
        json.dump({"version": VERSION, "source_sha256": got, "cuts": cuts}, fh, indent=1)
    print(f"{VERSION} cuts from the 12-month run file (readings only; the file holds no outcome). Written {CUTS_FILE}")
    print("index  decision  reading    n   lower-third cut   median   UPPER-THIRD CUT (the flag line)")
    for sym, kinds in cuts.items():
        for kind, d in kinds.items():
            for k in ("rq", "move"):
                x = d[k]
                print(f"{sym:<6} {kind:<8}  {k:<6} {x['n']:>4}   {_s(x['lower_cut'], 12, 5)}   {_s(x['median'], 8, 5)}   {_s(x['upper_cut'], 12, 5)}")
    return 0


def load_cuts(symbol: str) -> tuple:
    if not os.path.exists(CUTS_FILE):
        raise SystemExit("STOP: run --stage cuts first; the cuts are fixed before any CARRY-1 week is read.")
    with open(CUTS_FILE, encoding="utf-8") as fh:
        raw = json.load(fh)["cuts"][symbol]
    return {kind: {k: raw[kind][k]["upper_cut"] for k in ("rq", "move")} for kind in raw}, raw


# ------------------------------------------------------------------ build (database reads)
def build(symbol: str, cuts: dict) -> tuple:
    import replay_situations as RS
    import run_co1_overlay as CO
    import run_pa1_premium as PA
    import run_x1_put_wall as X1
    import run_x4_x3 as X4
    small = {}

    def read(sql):
        if sql not in small:
            small[sql] = RS.psql_json(sql)
        return small[sql]
    cycles, _closed = X4.cycles_of(symbol, read)
    positions, skipped = [], Counter()
    for expiry, days in cycles:
        stop = PA.stop_ts(symbol, expiry, read)
        lot, rates, _ = X1.reference_tables(symbol, expiry, read)
        data = CO.week_data(symbol, days, expiry, RS.psql_json)
        mkt = CO.Market(expiry, stop)
        lo, hi = X1.ist(days[0], time(9, 0)).isoformat(), X1.ist(days[-1], time(16, 0)).isoformat()
        pts = sorted((RS.ts(r["ts"]), float(r["spot"])) for r in RS.psql_json(
            f"select ts, spot from public.market_spot_snapshots where symbol = '{symbol}' and ts >= '{lo}' and ts < '{hi}' and spot is not null"))
        atm = K.atm_table(days, data, mkt.ft)
        for left in PA.SESSIONS_LEFT:
            e = PA.run_entry(symbol, expiry, days, left, stop, read)
            if e["status"] != "OK":
                skipped[e["status"]] += 1
                continue
            cyc = next((c for c in data[e["day"]] if c["cycle_ts"] == e["cycle_ts"] and c["run"] is not None), None)
            if cyc is None:
                skipped["NO_ENTRY_CYCLE"] += 1
                continue
            meta = {"symbol": symbol, "week": expiry, "left": left, "lot": lot, "rates": rates, "exchange": RS.EXCHANGE[symbol]}
            x = e["methods"].get(METHOD, {})
            if x.get("short") is None or x.get("status") != "OK":
                skipped[f"PUT:{x.get('status')}"] += 1
            else:
                pick = {"short": x["short"], "long": x["long"], "width": x["width"]}
                positions.append(K.build_position("PUT", H.spread_legs(expiry, pick), pick, cyc, days, data, mkt.ft, pts, atm, cuts, meta))
            F, T = mkt.ft(cyc["run"])
            cp = C.pick_call_spread(cyc["run"]["rows"], cyc["run"]["spot"], F, T, K.TARGET_DELTA, K.WIDTH)
            if cp is None:
                skipped["CALL:NO_PICK"] += 1
            else:
                positions.append(K.build_position("CALL", C.call_legs(expiry, cp), cp, cyc, days, data, mkt.ft, pts, atm, cuts, meta))
        del data
    return positions, skipped, len(cycles)


# ------------------------------------------------------------------ stage 0: counts and comparability, no outcome
def stage0_report(symbol: str, positions: list, skipped: Counter, weeks: int, raw_cuts: dict) -> dict:
    ok = [p for p in positions if p["status"] == "OK"]
    steps = [(p, s) for p in ok for s in p["steps"]]
    print(f"{VERSION} stage 0, {symbol}: counts and comparability only. No outcome is computed.")
    print(f"weeks {weeks}; positions built {len(positions)} (PUT {sum(p['side'] == 'PUT' for p in ok)}, CALL {sum(p['side'] == 'CALL' for p in ok)} usable); "
          f"not built: {dict(skipped)}; no entry quote: {sum(p['status'] != 'OK' for p in positions)}")
    marks = {"decision": sum(s["L"] is not None for _, s in steps), "close": sum(s["close"] is not None for _, s in steps),
             "open": sum(s["open"] is not None for _, s in steps), "end": sum(s["end"] is not None for _, s in steps)}
    print(f"CARRY steps {len(steps)}; usable quotes at decision {marks['decision']}, closing {marks['close']}, opening {marks['open']}, step end {marks['end']}")
    print(f"reasons a decision has no liability: {dict(Counter(s['why'] for _, s in steps if s['why']))}")
    print("flags at CARRY decisions (steps):  discriminator  side    flagged  unflagged  unknown  weeks with both")
    table = {}
    for disc in K.DISCRIMINATORS:
        for side in K.SIDES:
            g = [(p, s) for p, s in steps if side == "POOLED" or p["side"] == side]
            f = [x for x in g if x[1]["flags"][disc] is True]
            u = [x for x in g if x[1]["flags"][disc] is False]
            both = len({p["week"] for p, _ in f} & {p["week"] for p, _ in u})
            table[f"{disc}:{side}"] = {"flagged": len(f), "unflagged": len(u), "unknown": len(g) - len(f) - len(u), "weeks_both": both}
            print(f"                                   {disc:<13} {side:<7} {len(f):>7} {len(u):>10} {len(g) - len(f) - len(u):>8} {both:>10}")
    dec = {}
    for p, s in steps:
        dec.setdefault((p["week"], s["day"]), s)
    comp = {}
    for k, key in (("rq", "rq"), ("move", "move")):
        mine, ref = K.describe([s.get(key) for s in dec.values()]), raw_cuts["carry"][k]
        shift = (mine["median"] is not None and ref["lower_cut"] is not None
                 and not ref["lower_cut"] <= mine["median"] <= ref["upper_cut"])
        comp[k] = {"carry1": mine, "twelve_month": ref, "level_shift": shift}
        print(f"comparability {k.upper():<4}: CARRY-1 decisions n {mine['n']}, median {_s(mine['median'], 9, 5)}, thirds {_s(mine['lower_cut'], 9, 5)} / {_s(mine['upper_cut'], 9, 5)}"
              f"  |  12-month n {ref['n']}, median {_s(ref['median'], 9, 5)}, thirds {_s(ref['lower_cut'], 9, 5)} / {_s(ref['upper_cut'], 9, 5)}"
              f"  {'LEVEL SHIFT' if shift else 'no level shift'}")
    unavailable = Counter("no spot mark or volatility" for s in dec.values() if s.get("rq") is None)
    ratios = [s["atm_vol"] / s["em_vol"] for s in dec.values() if s.get("atm_vol") and s.get("em_vol")]
    print(f"RQ cannot be formed at {sum(unavailable.values())} of {len(dec)} decisions; solved volatility over expected-move volatility: "
          f"median {_s(median(ratios) if ratios else None, 7, 4)} (n {len(ratios)})")
    return {"marks": marks, "flags": table, "comparability": comp, "decisions": len(dec)}


# ------------------------------------------------------------------ stage 1
def rows_of(positions: list) -> tuple:
    carry, morning, outs_by = [], [], {}
    for n, p in enumerate(positions):
        if p["status"] != "OK":
            continue
        outs = [K.step_outcome(p, s, p["lot"], p["rates"], p["exchange"], SLIP) for s in p["steps"]]
        outs_by[n] = outs
        for s, o in zip(p["steps"] + [p["morning"]], outs + [K.step_outcome(p, p["morning"], p["lot"], p["rates"], p["exchange"], SLIP)]):
            row = {"week": p["week"], "side": p["side"], "left": p["left"], "sessions_left": s["sessions_left"], "day": s["day"],
                   "flags": s["flags"], "dL_w": o["dL_w"], "adverse": o["adverse"], "rupees": o.get("rupees"), "dP": o["dP"],
                   "dL_risk": o.get("dL_risk"), "rest": o["parts"]["rest"], "gap": o["parts"]["gap"], "next": o["parts"]["next"],
                   "ratio": s.get("ratio"), "atm_vol": s.get("atm_vol"), "L_over_W": s.get("L_over_W")}
            (morning if s["kind"] == "MORNING" else carry).append(row)
    return carry, morning, outs_by


def sep_line(tag: str, r: dict) -> str:
    return (f"  {tag:<24} {r['word']:<11} weeks {r['weeks']:>2} positive {r['positive']:>2} need {str(r['need'] or '-'):>2} | steps flagged {r['steps_flagged']:>3} unflagged {r['steps_unflagged']:>3}"
            f" | mean dL/W flagged {_s(r['mean_flagged'])} unflagged {_s(r['mean_unflagged'])} | weekly diff mean {_s(r['mean_diff'])} min {_s(r['min_diff'])} max {_s(r['max_diff'])}"
            f" | adverse flagged {_s(r['adverse_flagged'], 5, 2)} unflagged {_s(r['adverse_unflagged'], 5, 2)}")


def stage1_report(symbol: str, positions: list, level_shift: bool) -> dict:
    carry, morning, outs_by = rows_of(positions)
    tag = "  [RQ: LEVEL SHIFT against the 12-month history]" if level_shift else ""
    out = {"s81": {}, "s82": {}, "s83": {}, "s84": {}, "s85": {}, "by_sessions": {}}
    print(f"\n{VERSION} stage 1, {symbol}. EXPLORATORY and underpowered: used weeks, about 13 an index. dL/W: gross result of holding one step, share of width.{tag}")
    print("\n8.1 Does the reading separate holding periods? (CARRY steps)")
    for side in K.SIDES:
        g = K.select(carry, side)
        for disc in K.DISCRIMINATORS:
            r = K.separation(g, disc)
            out["s81"][f"{side}:{disc}"] = r
            print(sep_line(f"{side} {disc}", r))
        for part in ("rest", "gap", "next"):
            r = K.separation(g, "RQ", part)
            out["s81"][f"{side}:RQ:{part}"] = r
            print(f"    RQ, part '{part}': weekly diff mean {_s(r['mean_diff'])} positive {r['positive']} of {r['weeks']} | mean flagged {_s(r['mean_flagged'])} unflagged {_s(r['mean_unflagged'])}")
        r = out["s81"][f"{side}:RQ"]
        print("    RQ week by week (unflagged minus flagged): " + "  ".join(f"{w[5:]} {v:+.3f}" for w, v in r["by_week"].items()))
        vals = [x["rupees"] for x in g if x["rupees"] is not None]
        print(f"    {side}: steps with a result {len(vals)}; mean rupees {_r(mean(vals) if vals else None)}; worst single step {_r(min(vals) if vals else None)}; "
              f"adverse steps {sum(1 for x in g if x['adverse'])}")
        for left in sorted({x["sessions_left"] for x in g}, reverse=True):
            for disc in K.DISCRIMINATORS:
                r = K.separation([x for x in g if x["sessions_left"] == left], disc)
                out["by_sessions"][f"{side}:{disc}:{left}"] = r
                if disc == "RQ":
                    print(sep_line(f"{side} RQ, {left} session(s) left", r))
    print("\n8.2 Does RQ add beyond what is priced? (descriptive; thirds fixed by the reading alone)")
    for side in K.SIDES:
        g = K.select(carry, side)
        for key, name in (("ratio", "reward-to-stress"), ("atm_vol", "at-the-money volatility"), ("L_over_W", "liability over width")):
            cells = K.crossed(g, key)
            out["s82"][f"{side}:{key}"] = cells
            print(f"  {side} by {name}: " + " | ".join(f"{c['third']} {'RQ' if c['flag'] else 'no'}: {_s(c['mean'], 6)} adv {_s(c['adverse'], 4, 2)} n{c['steps']}/w{c['weeks']}" for c in cells))
        r = K.separation([x for x in g if x["flags"]["MOVE"] is False], "RQ")
        out["s82"][f"{side}:beyond_move"] = r
        print(sep_line(f"{side} RQ where MOVE is quiet", r))
    print("\n8.3 Does acting on it improve the campaign? (rupees per lot, all in; the mechanical policy is CHECKPOINT-ONLY)")
    print("  side    policy                  n  unknown |     total      mean     worst  worst week | adverse avoided  loss avoided  gain given up  days released")
    recon_bad = 0
    for side in K.SIDES:
        for pol in K.POLICIES:
            res = []
            for n, p in enumerate(positions):
                if p["status"] == "OK" and (side == "POOLED" or p["side"] == side):
                    x = K.policy_result(p, pol, outs_by[n], p["lot"], p["rates"], p["exchange"], SLIP)
                    res.append(dict(x, week=p["week"]))
                    if pol == "HOLD" and side == "POOLED":
                        rc = K.reconcile(p, outs_by[n])
                        recon_bad += rc is not None and rc["sum_of_segments"] != rc["credit_minus_exit"]
            known = [x for x in res if x["rupees"] is not None]
            wk = {}
            for x in known:
                wk[x["week"]] = wk.get(x["week"], 0) + x["rupees"]
            row = {"n": len(known), "unknown": len(res) - len(known), "total": sum(x["rupees"] for x in known) if known else None,
                   "mean": mean(x["rupees"] for x in known) if known else None, "worst": min((x["rupees"] for x in known), default=None),
                   "worst_week": min(wk.values(), default=None), "by_week": wk,
                   "adverse_avoided": sum(x["adverse_avoided"] for x in known), "loss_avoided": sum(x["loss_avoided"] for x in known),
                   "gain_given_up": sum(x["gain_given_up"] for x in known), "days_released": sum(x["days_released"] for x in known)}
            out["s83"][f"{side}:{pol}"] = row
            print(f"  {side:<7} {pol:<22} {row['n']:>3} {row['unknown']:>7} | {_r(row['total'])} {_r(row['mean'])} {_r(row['worst'])} {_r(row['worst_week'], 11)} |"
                  f" {row['adverse_avoided']:>15} {_r(row['loss_avoided'], 13)} {_r(row['gain_given_up'], 14)} {row['days_released']:>14}")
    out["reconcile_bad"] = recon_bad
    print(f"  full-campaign reconciliation (entry to first decision + steps + final segment = credit minus exit liability): {recon_bad} positions do not reconcile")
    print("\n8.4 The last hour of expiry day (gross rupees per lot; positive = holding on earned)")
    for side in K.SIDES:
        g = [p for p in positions if p["status"] == "OK" and (side == "POOLED" or p["side"] == side) and all(p["exits"].values())]
        for a, b in (("14:15", "15:15"), ("14:15", "14:30"), ("14:30", "15:15")):
            d = [(p["exits"][a]["L"] - p["exits"][b]["L"]) * p["lot"] for p in g]
            row = {"n": len(d), "mean": mean(d) if d else None, "earned_share": (sum(x > 0 for x in d) / len(d)) if d else None,
                   "given_up_by_leaving": sum(x for x in d if x > 0), "avoided_by_leaving": sum(-x for x in d if x < 0), "worst": min(d, default=None)}
            out["s84"][f"{side}:{a}>{b}"] = row
            print(f"  {side:<7} hold from {a} to {b}: n {row['n']:>3} | mean {_r(row['mean'])} | share where holding earned {_s(row['earned_share'], 5, 2)} |"
                  f" premium given up by leaving {_r(row['given_up_by_leaving'])} | losses avoided by leaving {_r(row['avoided_by_leaving'])} | worst {_r(row['worst'])}")
    wk = {}
    for p in positions:
        if p["status"] == "OK" and all(p["exits"].values()):
            wk[p["week"]] = wk.get(p["week"], 0) + (p["exits"]["14:15"]["L"] - p["exits"]["15:15"]["L"]) * p["lot"]
    print("  by week, 14:15 to 15:15, both sides: " + "  ".join(f"{w[5:]} {float(v):+,.0f}" for w, v in sorted(wk.items())))
    print("\n8.5 EXPIRY-MORNING steps (10:00 to 14:15 on expiry day; reported, no word carried forward)")
    for side in K.SIDES:
        for disc in K.DISCRIMINATORS:
            r = K.separation(K.select(morning, side), disc)
            out["s85"][f"{side}:{disc}"] = r
            print(sep_line(f"{side} {disc}", r))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=("cuts", "0", "1"))
    ap.add_argument("--symbol", choices=("NIFTY", "SENSEX"))
    ap.add_argument("--file")
    a = ap.parse_args()
    if a.stage == "cuts":
        if not a.file:
            ap.error("--stage cuts needs --file")
        return stage_cuts(os.path.expanduser(a.file))
    if not a.symbol:
        ap.error("stages 0 and 1 need --symbol")
    cuts, raw = load_cuts(a.symbol)
    print(f"fixed cuts for {a.symbol}: CARRY rq {cuts['carry']['rq']:.5f} move {cuts['carry']['move']:.5f}; EXPIRY-MORNING rq {cuts['morning']['rq']:.5f} move {cuts['morning']['move']:.5f}")
    positions, skipped, weeks = build(a.symbol, cuts)
    s0 = stage0_report(a.symbol, positions, skipped, weeks, raw)
    payload = {"version": VERSION, "symbol": a.symbol, "stage": a.stage, "cuts": cuts, "stage0": s0}
    if a.stage == "1":
        payload["stage1"] = stage1_report(a.symbol, positions, s0["comparability"]["rq"]["level_shift"])
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"CARRY1-S{a.stage}-{a.symbol}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(jsonable(payload), fh, indent=1)
    print(f"\nwritten {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
