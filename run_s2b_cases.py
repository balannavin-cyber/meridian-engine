#!/usr/bin/env python3
"""S2b discovery: every night a spread was carried, as it stood at that session's last checkpoint. File only.

S110_S2B_CASES. Registered in register addendum 34 (18 Dec 2026) before its first run. DISCOVERY: it describes;
it tests no rule and sets no threshold. Used weeks, overlapping positions; one position gives several nights.

Reads the quotes stored by `run_s1.py --stage paths`. The position is managed as in S2a's provisional arm:
the 2 x stop at any 5-minute checkpoint, planned close at the first checkpoint at or after 13:30 on expiry day.
The 14:30 arm (S0) is computed beside it and both must equal their recorded totals.

A NIGHT is one position on one session before expiry day on which it is still open after 15:25. For each night:
  at the close   the last checkpoint at or before 15:25 with usable quotes on both legs
  close now      the whole spread closed there, at its quotes plus one tick a leg, after costs
  carried        what the position went on to make, after costs
  at the open    the next session's first checkpoint with usable quotes
Everything in "at the close" is known at that checkpoint. "Carried", "at the open" and the outcome are later facts
and are only ever shown as outcomes (rule 0a).

Usage:  python3 run_s2b_cases.py --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from datetime import date, datetime
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_s1 as R  # noqa: E402
import run_s2a as S2  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "S2B-CASES-v1"
CLOSE_UNTIL = (15, 25)
# S2a totals printed on 18 Dec 2026 (register addendum 33); the carried arm must reproduce them.
S2A_RECORDED = {"NIFTY": {("DELTA-0.30", "PUT"): 1854, ("DELTA-0.30", "CALL"): 25781, ("WALL", "PUT"): 32146},
                "SENSEX": {("DELTA-0.30", "PUT"): -46670, ("DELTA-0.30", "CALL"): -1823, ("WALL", "PUT"): 3503}}
# Bands written before any night was read. They sort the nights for reading; they are not thresholds.
RATIO_BANDS = (("under 0.50", 0.0, 0.50), ("0.50-0.75", 0.50, 0.75), ("0.75-1.00", 0.75, 1.00), ("1.00-1.25", 1.00, 1.25),
               ("1.25-1.50", 1.25, 1.50), ("1.50 and over", 1.50, 1e9))
DIST_BANDS = (("past the strike", -1e9, 0.0), ("0.0-0.5 %", 0.0, 0.5), ("0.5-1.0 %", 0.5, 1.0), ("1.0-1.5 %", 1.0, 1.5),
              ("1.5-2.5 %", 1.5, 2.5), ("2.5 % and over", 2.5, 1e9))
OUTCOMES = ("STOP AT NEXT OPEN", "STOP NEXT SESSION", "STOP LATER", "HELD, WON", "HELD, LOST")


def band(bands, v) -> str:
    return next(name for name, lo, hi in bands if lo <= v < hi)


def quote(legs, q, side, which):
    return next((b if which == "bid" else a) for leg, b, a in q if leg["side"] == side)


def nights_of(n: int, p: dict, rates: dict) -> tuple:
    """(arms, [night]) for one stored position."""
    a = S2.arms_of(p, rates)
    res = a["S2a"]
    if res["status"] != "CLOSED":
        return a, []
    legs = R.legs_of(p)
    cyc = sorted(ST.cycles_from(legs, p["path"]), key=lambda c: c["cycle_ts"])
    days = sorted({c["cycle_ts"].date() for c in cyc})
    xd = date.fromisoformat(p["expiry_day"]) if isinstance(p["expiry_day"], str) else p["expiry_day"]
    lot, sign = int(p["lot"]), (1 if p["side"] == "PUT" else -1)
    short_k, long_k, width = D(p["short"]), D(p["long"]), D(p["width"])
    credit = res["credit_quoted"]
    short_in, long_in = quote(legs, res["entry_quotes"], "SHORT", "bid"), quote(legs, res["entry_quotes"], "LONG", "ask")
    spot_in = next((D(c["run"]["spot"]) for c in cyc if c["cycle_ts"] == res["entry_ts"] and c["run"] and c["run"]["spot"] is not None), None)
    out = []
    for i, d in enumerate(days):
        if d < res["entry_ts"].date() or res["exit_ts"].date() <= d:        # the day it closed is not a night carried
            continue
        today = [c for c in cyc if c["cycle_ts"].date() == d]
        usable = [(c, H.leg_quotes(legs, c["run"])) for c in today
                  if c["cycle_ts"] > res["entry_ts"] and (c["cycle_ts"].hour, c["cycle_ts"].minute) <= CLOSE_UNTIL]
        usable = [(c, q) for c, q in usable if q is not None]
        nxt = [(c, H.leg_quotes(legs, c["run"])) for c in cyc if c["cycle_ts"].date() == days[i + 1]] if i + 1 < len(days) else []
        nxt = [(c, q) for c, q in nxt if q is not None]
        if not usable or not nxt:
            out.append({"pos": n, "day": d, "status": "NO_QUOTE"})
            continue
        c0, q0 = usable[-1]
        c1, q1 = nxt[0]
        cost = H.close_cost(q0)
        spot = D(c0["run"]["spot"])
        first_spot = next((D(c["run"]["spot"]) for c in today if c["run"] and c["run"]["spot"] is not None), spot)
        sold = (short_in - quote(legs, q0, "SHORT", "ask")) * lot
        bought = (quote(legs, q0, "LONG", "bid") - long_in) * lot
        now = K.campaign_rupees(legs, res["entry_quotes"], q0, lot, rates, p["exchange"], R.SLIP)
        if res["exit_reason"] == "RISK_EXIT":
            kind = ("STOP AT NEXT OPEN" if res["exit_ts"] == c1["cycle_ts"] else
                    "STOP NEXT SESSION" if res["exit_ts"].date() == days[i + 1] else "STOP LATER")
        else:
            kind = "HELD, WON" if res["rupees"] > 0 else "HELD, LOST"
        spot1 = D(c1["run"]["spot"])
        out.append({
            "pos": n, "day": d, "status": "OK", "week": p["week"], "method": p["method"], "side": p["side"], "cohort": p["cohort"],
            "left": sum(1 for x in days if d < x <= xd), "close_ts": c0["cycle_ts"], "credit": credit, "cost": cost,
            "ratio": float(cost / credit), "net": (credit - cost) * lot, "sold_leg": sold, "bought_leg": bought,
            "cover": float(bought / -sold) if sold < 0 else None,
            "to_earn": cost * lot, "at_risk": (width - cost) * lot,
            "earn_over_risk": float(cost / (width - cost)) if width > cost else None,
            "dist_short": float(sign * (spot - short_k) / spot * 100), "dist_long": float(sign * (spot - long_k) / spot * 100),
            "day_move": float(-sign * (spot / first_spot - 1) * 100),
            "since_entry": None if spot_in is None else float(-sign * (spot / spot_in - 1) * 100),
            "open_ts": c1["cycle_ts"], "open_ratio": float(H.close_cost(q1) / credit), "gap": float(-sign * (spot1 / spot - 1) * 100),
            "outcome": kind, "overrun": None if kind != "STOP AT NEXT OPEN" else float(res["cost_quoted"] / (2 * credit) - 1),
            "close_now": now, "carried": res["rupees"], "carried_1430": a["S0"]["rupees"], "diff": now - res["rupees"]})
    return a, out


def group_name(g) -> str:
    return f"{g[0]} {g[1]}"


def tally(rows: list) -> dict:
    oc = {k: sum(1 for x in rows if x["outcome"] == k) for k in OUTCOMES}
    diffs = [x["diff"] for x in rows]
    return {"n": len(rows), "outcomes": oc, "better": sum(1 for v in diffs if v > 0), "sum": sum(diffs) if diffs else Decimal(0),
            "mean": (sum(diffs) / len(diffs)) if diffs else None}


def table(title: str, rows: list, key, order) -> None:
    print(f"   {title:<24} nights | stop at open  stop next day  stop later  held won  held lost | close now better   sum (now - carried)    mean")
    for name in order:
        sel = [x for x in rows if key(x) == name]
        if not sel:
            continue
        t = tally(sel)
        o = t["outcomes"]
        print(f"   {str(name):<24} {t['n']:>6} | {o['STOP AT NEXT OPEN']:>12}  {o['STOP NEXT SESSION']:>13}  {o['STOP LATER']:>10}  {o['HELD, WON']:>8}  {o['HELD, LOST']:>9}"
              f" | {t['better']:>10} of {t['n']:<3} {R.r(t['sum'], 21)} {R.r(t['mean'], 7)}")


def report(symbol: str, store: dict, arms: list, nights: list) -> dict:
    out = {"ok": True}
    pos = store["positions"]
    ok_n = [x for x in nights if x["status"] == "OK"]
    print(f"{VERSION} {symbol}: {store['weeks']} weeks, {len(pos)} positions, {len(ok_n)} nights carried (no usable quote: {len(nights) - len(ok_n)}).")
    print("DISCOVERY. Used weeks; one position gives several nights, so nights are not independent. Rupees, one lot, after costs.")
    print("Facts 'at the close' were known then. The outcome, the open and 'carried' are later facts, shown as outcomes only.")
    print("'now - carried' above zero means closing the whole spread at that close would have ended better than carrying it.")
    print("Signs: a move or gap above zero is against the position (down for puts, up for calls).")

    print("\n1. Reconciliation")
    for g in R.GROUPS:
        idx = [i for i, p in enumerate(pos) if (p["method"], p["side"]) == g]
        for arm, rec in (("S0", S2.S0_RECORDED), ("S2a", S2A_RECORDED)):
            got = R.stats([arms[i][arm]["rupees"] for i in idx])["total"]
            got = None if got is None else int(round(got))
            want = rec.get(symbol, {}).get(g)
            out["ok"] = out["ok"] and got == want
            print(f"   {arm}, {group_name(g)}: {got} against the record {want}: {'EQUAL' if got == want else 'NOT EQUAL'}")

    print("\n2. Nights by what happened next")
    for g in R.GROUPS:
        sel = [x for x in ok_n if (x["method"], x["side"]) == g]
        t = tally(sel)
        print(f"   {group_name(g):<16} nights {t['n']:>3}: " + "; ".join(f"{k.lower()} {v}" for k, v in t["outcomes"].items())
              + f" | close now better on {t['better']}; sum (now - carried) {float(t['sum']):+,.0f}")

    print("\n3. Every stop taken at the next session's first checkpoint, as the spread stood at the close before it")
    print("   week   group            left | L/C  net at close  sold leg  bought leg  cover | to earn  at risk | to short  to long  day move | gap   L/C open  overrun | close now   carried   now - carried")
    for x in sorted((x for x in ok_n if x["outcome"] == "STOP AT NEXT OPEN"), key=lambda x: (x["method"], x["side"], x["day"])):
        print(f"   {x['day'].isoformat()[5:]}  {x['method'] + ' ' + x['side']:<16} {x['left']:>4} | {x['ratio']:>4.2f} {R.r(x['net'], 12)} {R.r(x['sold_leg'], 9)} {R.r(x['bought_leg'], 11)} {R.f(x['cover'], 6)}"
              f" | {R.r(x['to_earn'], 7)} {R.r(x['at_risk'], 8)} | {x['dist_short']:>7.2f}% {x['dist_long']:>7.2f}% {x['day_move']:>+8.2f}%"
              f" | {x['gap']:>+5.2f}% {x['open_ratio']:>7.2f} {x['overrun']:>+8.0%} | {R.r(x['close_now'])} {R.r(x['carried'])} {R.r(x['diff'], 15)}")

    print("\n4. All nights, sorted by how the spread stood at the close")
    for g in R.GROUPS:
        sel = [x for x in ok_n if (x["method"], x["side"]) == g]
        if not sel:
            continue
        print(f"   --- {group_name(g)} ---")
        table("price to close / credit", sel, lambda x: band(RATIO_BANDS, x["ratio"]), [b[0] for b in RATIO_BANDS])
        table("spot to sold strike", sel, lambda x: band(DIST_BANDS, x["dist_short"]), [b[0] for b in DIST_BANDS])
        table("sessions left", sel, lambda x: x["left"], (4, 3, 2, 1))

    print("\n5. The same close, different nights: each band that holds a stop at the next open, with the others in it")
    print("   group            L/C band       left | nights  stop at open  other stops  held won  held lost | carried: stopped at open   the others | now - carried: stopped at open   the others")
    for g in R.GROUPS:
        sel = [x for x in ok_n if (x["method"], x["side"]) == g]
        cells = sorted({(band(RATIO_BANDS, x["ratio"]), x["left"]) for x in sel if x["outcome"] == "STOP AT NEXT OPEN"},
                       key=lambda k: ([b[0] for b in RATIO_BANDS].index(k[0]), -k[1]))
        for b, left in cells:
            c = [x for x in sel if band(RATIO_BANDS, x["ratio"]) == b and x["left"] == left]
            hit = [x for x in c if x["outcome"] == "STOP AT NEXT OPEN"]
            rest = [x for x in c if x["outcome"] != "STOP AT NEXT OPEN"]
            o = tally(c)["outcomes"]
            print(f"   {group_name(g):<16} {b:<14} {left:>4} | {len(c):>6}  {len(hit):>12}  {o['STOP NEXT SESSION'] + o['STOP LATER']:>11}  {o['HELD, WON']:>8}  {o['HELD, LOST']:>9}"
                  f" | {R.r(sum(x['carried'] for x in hit), 24)} {R.r(sum(x['carried'] for x in rest) if rest else None, 12)}"
                  f" | {R.r(sum(x['diff'] for x in hit), 30)} {R.r(sum(x['diff'] for x in rest) if rest else None, 12)}")
    return out


FIELDS = ("pos", "week", "method", "side", "cohort", "day", "left", "close_ts", "ratio", "net", "sold_leg", "bought_leg", "cover", "to_earn",
          "at_risk", "earn_over_risk", "dist_short", "dist_long", "day_move", "since_entry", "open_ts", "open_ratio", "gap", "outcome",
          "overrun", "close_now", "carried", "carried_1430", "diff")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    a = ap.parse_args()
    path = os.path.join(R.OUT_DIR, f"S1-paths-{a.symbol}.json")
    if not os.path.exists(path):
        raise SystemExit(f"STOP: {path} not found; run `run_s1.py --stage paths` first.")
    with open(path, encoding="utf-8") as fh:
        store = json.load(fh)
    rates = {(i, e): v for i, e, v in store["rates"]}
    arms, nights = [], []
    for n, p in enumerate(store["positions"]):
        x, ns = nights_of(n, p, rates)
        arms.append(x)
        nights.extend(ns)
    out = report(a.symbol, store, arms, nights)
    led = os.path.join(R.OUT_DIR, f"S2B-CASES-{a.symbol}-nights.csv")
    with open(led, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(FIELDS)
        for x in nights:
            if x["status"] == "OK":
                w.writerow([x[k] for k in FIELDS])
    print(f"\nwritten {led}")
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
