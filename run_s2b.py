#!/usr/bin/env python3
"""S2b: replay of a decision made at each session's close, one position at a time. File only; no database.

S110_S2B. EXPLORATORY: used weeks, overlapping positions. Nothing here is a trading rule.

Reads the quotes stored by `run_s1.py --stage paths` and, when it is there, the file stored by
`run_s2b_stage2.py --stage read` (the nearer strike's quotes, volatility and deltas at each close, the readings).
Each rule in RULES is a function of the facts known at the 15:25 checkpoint and returns HOLD, CLOSE, ROLL or ADD
(merdian_compute/situations/overnight.py). Everything else is S2a's provisional arm, unchanged.

RULES holds only NONE until a rule has been proposed, reviewed and frozen. NONE never acts, so it must reproduce
S2a position by position; that is the check that decides the exit code.

Usage:  python3 run_s2b.py --symbol NIFTY [--rule NAME ...]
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
import run_s2b_cases as S1C  # noqa: E402
from merdian_compute.situations import overnight as O  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "S2B-v1"
READINGS = ("H1", "H4", "H5", "H6", "H7", "H9", "H10", "H11", "B_PREV")
RULES = {"NONE": lambda f: "HOLD"}


def known_of(x: dict, obs: dict):
    """What stage 2 stored, given back only if it was stored by the decision time."""
    def known(t: datetime) -> dict:
        out = {}
        m = (x.get("marks") or {}).get(t.date().isoformat())
        if m and datetime.fromisoformat(m["close_ts"]) == t:
            iv, ivo = m.get("iv"), m.get("iv_open")
            out.update({"iv": iv, "iv_day": None if iv is None or ivo is None else iv - ivo,
                        "hedge": None if not m.get("d_short") or m.get("d_long") is None else m["d_long"] / m["d_short"],
                        "hedge_near": None if not m.get("d_short") or m.get("d_near") is None else m["d_near"] / m["d_short"]})
        o = obs.get(t.date().isoformat()) or {}
        if o.get("decision_ts") and datetime.fromisoformat(o["decision_ts"]) <= t and "left_out" not in o:
            out.update({r: (o.get("states") or {}).get(r) for r in READINGS})
            out["gamma_r"] = o.get("r")
        return out
    return known


def run_rule(p: dict, x: dict, obs: dict, rates: dict, decide) -> dict:
    entry = datetime.fromisoformat(p["entry_ts"]) if isinstance(p["entry_ts"], str) else p["entry_ts"]
    xd = date.fromisoformat(p["expiry_day"]) if isinstance(p["expiry_day"], str) else p["expiry_day"]

    def at(d, hm):
        return datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=entry.tzinfo)
    rows = O.rows_of(p["path"], x.get("path2"))
    days = sorted({r["ts"].date() for r in rows})
    res = O.replay(rows, p["side"], p["short"], entry, at(entry.date(), R.ENTRY_UNTIL), at(xd, S2.EXITS["S2a"]), at(xd, R.LAST_EXIT), xd, days,
                   decide, R.SLIP, "2", known_of(x, obs))
    res["rupees"] = O.rupees(res, int(p["lot"]), rates, p["exchange"])
    return res


def line(name: str, sel: list, key: str) -> str:
    s = R.stats([x[key]["rupees"] for x in sel])
    wk = {}
    for x in sel:
        if x[key]["rupees"] is not None:
            wk[x["p"]["week"]] = wk.get(x["p"]["week"], Decimal(0)) + x[key]["rupees"]
    ordered = [wk[k] for k in sorted(wk)]
    acts = [a for x in sel for _, a in x[key].get("actions", [])]
    return (f"{name:<10} {s['n']:>3} | {R.r(s['total'])} {R.r(s['mean'])} | {s['wins']:>4} {R.f(s['win_rate'], 5)} {R.r(s['worst'])}"
            f" | {R.r(min(ordered) if ordered else None, 10)} {R.r(ST.drawdown(ordered) if ordered else None)}"
            f" | {sum(1 for x in sel if x[key]['exit_reason'] == 'RISK_EXIT'):>5} {acts.count('CLOSE'):>6} {acts.count('ROLL'):>5} {acts.count('ADD'):>4}")


def report(symbol: str, store: dict, rows: list, names: list) -> dict:
    out = {"ok": True}
    print(f"{VERSION} {symbol}: {store['weeks']} weeks, {len(rows)} positions. Rules: {', '.join(names)}.")
    print("EXPLORATORY. Used weeks, overlapping positions. Rupees, one lot, after costs. A rule drawn from these weeks is fitted to them.")
    print("\n1. Reconciliation (NONE never acts, so it must be S2a)")
    diff = sum(1 for x in rows if x["NONE"]["rupees"] != x["S2a"]["rupees"] or x["NONE"]["exit_ts"] != x["S2a"]["exit_ts"])
    print(f"   positions where NONE differs from S2a: {diff} of {len(rows)}")
    out["ok"] = diff == 0
    for g in R.GROUPS:
        sel = [x for x in rows if (x["p"]["method"], x["p"]["side"]) == g]
        got = R.stats([x["NONE"]["rupees"] for x in sel])["total"]
        got = None if got is None else int(round(got))
        want = S1C.S2A_RECORDED.get(symbol, {}).get(g)
        out["ok"] = out["ok"] and got == want
        print(f"   NONE, {S1C.group_name(g)}: {got} against the record {want}: {'EQUAL' if got == want else 'NOT EQUAL'}")

    print("\n2. Each rule (after costs)")
    print("   group             rule         n |     total      mean | wins  rate     worst | worst week  drawdown | stops closes rolls adds")
    for g in R.GROUPS:
        sel = [x for x in rows if (x["p"]["method"], x["p"]["side"]) == g]
        print(f"   {S1C.group_name(g):<17} {line('S0 14:30', sel, 'S0')}")
        for n in names:
            print(f"   {'':<17} {line(n, sel, n)}")

    for n in [n for n in names if n != "NONE"]:
        print(f"\n3. {n} less NONE, by expiry week (after costs)")
        for g in R.GROUPS:
            sel = [x for x in rows if (x["p"]["method"], x["p"]["side"]) == g and x[n]["rupees"] is not None and x["NONE"]["rupees"] is not None]
            wk = {}
            for x in sel:
                wk[x["p"]["week"]] = wk.get(x["p"]["week"], Decimal(0)) + x[n]["rupees"] - x["NONE"]["rupees"]
            tot = sum(wk.values())
            big = max(wk.values(), key=abs) if wk else Decimal(0)
            changed = [x for x in sel if x[n]["rupees"] != x["NONE"]["rupees"]]
            print(f"   {S1C.group_name(g)}: positions changed {len(changed)} (better {sum(1 for x in changed if x[n]['rupees'] > x['NONE']['rupees'])},"
                  f" worse {sum(1 for x in changed if x[n]['rupees'] < x['NONE']['rupees'])}) | weeks better {sum(1 for v in wk.values() if v > 0)},"
                  f" worse {sum(1 for v in wk.values() if v < 0)} | total {float(tot):+,.0f}, without its biggest week {float(tot - big):+,.0f}")
            print("      " + "  ".join(f"{k[5:]} {float(v):+,.0f}" for k, v in sorted(wk.items())))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    ap.add_argument("--rule", action="append", choices=sorted(RULES))
    a = ap.parse_args()
    names = ["NONE"] + [n for n in (a.rule or []) if n != "NONE"]
    s1 = os.path.join(R.OUT_DIR, f"S1-paths-{a.symbol}.json")
    s2 = os.path.join(R.OUT_DIR, f"S2B2-{a.symbol}.json")
    if not os.path.exists(s1):
        raise SystemExit(f"STOP: {s1} not found; run `run_s1.py --stage paths` first.")
    with open(s1, encoding="utf-8") as fh:
        store = json.load(fh)
    extra = {"extras": [{} for _ in store["positions"]], "obs": {}}
    if os.path.exists(s2):
        import run_s2b_stage2 as G
        with open(s2, encoding="utf-8") as fh:
            extra = json.load(fh)
        if len(extra["extras"]) != len(store["positions"]) or not all(G.same_position(p, x) for p, x in zip(store["positions"], extra["extras"])):
            raise SystemExit(f"STOP: {s2} does not hold the same positions as {s1}.")
    elif names != ["NONE"]:
        raise SystemExit(f"STOP: {s2} not found; a rule needs it. Run `run_s2b_stage2.py --stage read` first.")
    else:
        print(f"note: {s2} not found; running NONE only, which needs no nearer strike and no reading.")
    rates = {(i, e): v for i, e, v in store["rates"]}
    rows = []
    for p, x in zip(store["positions"], extra["extras"]):
        arms = S2.arms_of(p, rates)
        row = {"p": p, "S0": dict(arms["S0"], actions=[]), "S2a": arms["S2a"]}
        for n in names:
            row[n] = run_rule(p, x, extra["obs"], rates, RULES[n])
        rows.append(row)
    out = report(a.symbol, store, rows, names)
    led = os.path.join(R.OUT_DIR, f"S2B-{a.symbol}-ledger.csv")
    with open(led, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["pos", "symbol", "week", "method", "side", "cohort", "rule", "exit_ts", "exit_reason", "rupees", "actions"])
        for i, x in enumerate(rows):
            for n in names:
                w.writerow([i, x["p"]["symbol"], x["p"]["week"], x["p"]["method"], x["p"]["side"], x["p"]["cohort"], n, x[n]["exit_ts"],
                            x[n]["exit_reason"], x[n]["rupees"], "; ".join(f"{t.isoformat()} {act}" for t, act in x[n]["actions"])])
    print(f"\nwritten {led}")
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
