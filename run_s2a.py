#!/usr/bin/env python3
"""S2a: leave expiry day at 13:30 instead of 14:30, with the 2 x stop unchanged. File only; no database.

S110_S2A. Frozen text: docs/research/s110/meridian_trade_S2a_expiry_1330_exit_FOR_FREEZE_2026-12-18.md
EXPLORATORY: used weeks, overlapping positions. Nothing here is a trading rule.

Reads the quotes stored by `run_s1.py --stage paths`. Two arms on the same positions:
  S0    price to close at 2.00 x the credit closes the position, at any 5-minute checkpoint; planned close at the
        first checkpoint at or after 14:30 on expiry day
  S2a   the same, with the planned close at the first checkpoint at or after 13:30 on expiry day
A stop that fires before the planned close is kept exactly as it is.

Usage:  python3 run_s2a.py --symbol NIFTY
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
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402

VERSION = "S2A-v1"
EXITS = {"S0": (14, 30), "S2a": (13, 30)}
# S0 totals printed by S1 on 18 Dec 2026 (register addendum 31); this run must reproduce them.
S0_RECORDED = {"NIFTY": {("DELTA-0.30", "PUT"): 2863, ("DELTA-0.30", "CALL"): 20238, ("WALL", "PUT"): 33623},
               "SENSEX": {("DELTA-0.30", "PUT"): -48994, ("DELTA-0.30", "CALL"): -9129, ("WALL", "PUT"): 3621}}


def arms_of(p: dict, rates: dict) -> dict:
    legs = R.legs_of(p)
    cycles = ST.cycles_from(legs, p["path"])
    entry = datetime.fromisoformat(p["entry_ts"]) if isinstance(p["entry_ts"], str) else p["entry_ts"]
    xd = date.fromisoformat(p["expiry_day"]) if isinstance(p["expiry_day"], str) else p["expiry_day"]

    def at(d, hm):
        return datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=entry.tzinfo)
    out = {}
    for name, hm in EXITS.items():
        res = ST.staged_stop(legs, cycles, entry, at(entry.date(), R.ENTRY_UNTIL), at(xd, hm), at(xd, R.LAST_EXIT), ST.constant("2"), R.SLIP)
        res["rupees"] = None
        if res["status"] == "CLOSED":
            res["rupees"] = K.campaign_rupees(legs, res["entry_quotes"], res["exit_quotes"], int(p["lot"]), rates, p["exchange"], R.SLIP)
        out[name] = res
    out["mark"] = at(xd, EXITS["S2a"])
    return out


def kind(a: dict) -> str:
    """How the two arms differ for one position."""
    s0, s2 = a["S0"], a["S2a"]
    if s0["exit_ts"] == s2["exit_ts"]:
        return "SAME"                                   # closed before 13:30 on expiry day in both arms
    return "STOP_AVOIDED" if s0["exit_reason"] == "RISK_EXIT" else "EARLIER_EXIT"


def report(symbol: str, store: dict, arms: list) -> dict:
    rows = [{"p": p, "a": a, "k": kind(a)} for p, a in zip(store["positions"], arms)]
    out = {"ok": True, "tables": {}}
    print(f"{VERSION} {symbol}: {store['weeks']} weeks, {len(rows)} positions from stored quotes.")
    print("EXPLORATORY. Used weeks, overlapping positions. Rupees, one lot, after costs. One change: the planned close on expiry day.")

    print("\n1. Reconciliation")
    wrong = sum(1 for x in rows if x["k"] == "SAME" and x["a"]["S0"]["rupees"] != x["a"]["S2a"]["rupees"])
    early = sum(1 for x in rows if x["k"] != "SAME" and x["a"]["S0"]["exit_ts"] is not None and x["a"]["S0"]["exit_ts"] < x["a"]["mark"])
    print(f"   positions closed before 13:30 on expiry day whose result differs between the arms: {wrong}; arms differing before 13:30: {early}")
    out["ok"] = wrong == 0 and early == 0
    for g in R.GROUPS:
        sel = [x for x in rows if (x["p"]["method"], x["p"]["side"]) == g]
        got = R.stats([x["a"]["S0"]["rupees"] for x in sel])["total"]
        got = None if got is None else int(round(got))
        want = S0_RECORDED.get(symbol, {}).get(g)
        out["ok"] = out["ok"] and got == want
        print(f"   S0, {g[0]} {g[1]}: {got} against S1's record {want}: {'EQUAL' if got == want else 'NOT EQUAL'}")

    print("\n2. The two arms (after costs)")
    print("   group             arm     n |     total      mean | wins  rate     worst | worst week  drawdown | stops")
    for g in R.GROUPS:
        sel = [x for x in rows if (x["p"]["method"], x["p"]["side"]) == g]
        for arm in EXITS:
            s = R.stats([x["a"][arm]["rupees"] for x in sel])
            wk = {}
            for x in sel:
                if x["a"][arm]["rupees"] is not None:
                    wk[x["p"]["week"]] = wk.get(x["p"]["week"], Decimal(0)) + x["a"][arm]["rupees"]
            ordered = [wk[k] for k in sorted(wk)]
            out["tables"][f"{g[0]}:{g[1]}:{arm}"] = s
            print(f"   {g[0] + ' ' + g[1]:<17} {arm:<5} {s['n']:>3} | {R.r(s['total'])} {R.r(s['mean'])} | {s['wins']:>4} {R.f(s['win_rate'], 5)} {R.r(s['worst'])}"
                  f" | {R.r(min(ordered) if ordered else None, 10)} {R.r(ST.drawdown(ordered) if ordered else None)} | {sum(1 for x in sel if x['a'][arm]['exit_reason'] == 'RISK_EXIT'):>5}")

    print("\n3. What the earlier close changed (S2a less S0; positions open at 13:30 on expiry day)")
    print("   group               open at 13:30 | S0 stopped after 13:30: n   change | S0 planned close at 14:30: n   change  better  worse | all: change")
    for g in R.GROUPS:
        sel = [x for x in rows if (x["p"]["method"], x["p"]["side"]) == g and x["k"] != "SAME"
               and x["a"]["S0"]["rupees"] is not None and x["a"]["S2a"]["rupees"] is not None]
        av = [x["a"]["S2a"]["rupees"] - x["a"]["S0"]["rupees"] for x in sel if x["k"] == "STOP_AVOIDED"]
        ee = [x["a"]["S2a"]["rupees"] - x["a"]["S0"]["rupees"] for x in sel if x["k"] == "EARLIER_EXIT"]
        unknown = sum(1 for x in rows if (x["p"]["method"], x["p"]["side"]) == g and x["k"] != "SAME") - len(sel)
        print(f"   {g[0] + ' ' + g[1]:<17} {len(sel):>15} | {len(av):>25} {R.r(sum(av) if av else 0, 8)} | {len(ee):>28} {R.r(sum(ee) if ee else 0, 8)} {sum(1 for v in ee if v > 0):>7} {sum(1 for v in ee if v < 0):>6}"
              f" | {R.r(sum(av + ee) if av or ee else 0, 11)}" + (f"   (no usable quote in one arm: {unknown})" if unknown else ""))

    print("\n4. By sessions left at entry and by expiry week (S2a less S0, after costs)")
    for g in R.GROUPS:
        sel = [x for x in rows if (x["p"]["method"], x["p"]["side"]) == g and x["a"]["S0"]["rupees"] is not None and x["a"]["S2a"]["rupees"] is not None]
        by_left = {left: sum(x["a"]["S2a"]["rupees"] - x["a"]["S0"]["rupees"] for x in sel if x["p"]["cohort"] == left) for left in (4, 3, 2, 1)}
        wk = {}
        for x in sel:
            wk[x["p"]["week"]] = wk.get(x["p"]["week"], Decimal(0)) + x["a"]["S2a"]["rupees"] - x["a"]["S0"]["rupees"]
        tot = sum(wk.values())
        big = max(wk.values(), key=abs) if wk else Decimal(0)
        print(f"   {g[0]} {g[1]}: by sessions left " + "  ".join(f"{k}: {float(v):+,.0f}" for k, v in by_left.items())
              + f" | weeks better {sum(1 for v in wk.values() if v > 0)}, worse {sum(1 for v in wk.values() if v < 0)}, same {sum(1 for v in wk.values() if v == 0)}"
              + f" | total {float(tot):+,.0f}, without its biggest week {float(tot - big):+,.0f}")
        print("      " + "  ".join(f"{k[5:]} {float(v):+,.0f}" for k, v in sorted(wk.items())))
    return out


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
    arms = [arms_of(p, rates) for p in store["positions"]]
    out = report(a.symbol, store, arms)
    led = os.path.join(R.OUT_DIR, f"S2A-{a.symbol}-ledger.csv")
    with open(led, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["pos", "symbol", "week", "method", "side", "cohort", "difference", "s0_exit_ts", "s0_reason", "s0_rupees", "s2a_exit_ts", "s2a_reason", "s2a_rupees"])
        for n, (p, x) in enumerate(zip(store["positions"], arms)):
            w.writerow([n, p["symbol"], p["week"], p["method"], p["side"], p["cohort"], kind(x), x["S0"]["exit_ts"], x["S0"]["exit_reason"],
                        x["S0"]["rupees"], x["S2a"]["exit_ts"], x["S2a"]["exit_reason"], x["S2a"]["rupees"]])
    print(f"\nwritten {led}")
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
