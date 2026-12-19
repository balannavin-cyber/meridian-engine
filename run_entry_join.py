#!/usr/bin/env python3
"""ENTRY-1: join results to the hashed classification. File only. EXPLORATORY: used weeks.

Runs only on the two classification files whose sha256 was entered in the register (addendum 44) BEFORE this code
was delivered; any other file is refused. The classification is not recomputed here and no rule can be changed here.

Every position is the baseline's own (0.30 delta, 1 % wide, one lot), managed the same way for every policy:
2 x stop, expiry-day close at 13:30 (the S2a arm). Only the choice of which positions to hold differs.

  MERIDIAN  the classified decision: the call spread, the put spread, or nothing
  BOTH      both sides at every entry (the direction-blind baseline)
  CALLS     the call spread at every entry        PUTS  the put spread at every entry

Margin is each position's own exchange margin (SPAN + ELM) at the start of each day it is held, summed; offsets
between positions held together are not modelled.

  python3 run_entry_join.py --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)

VERSION = "ENTRY-JOIN-v1"
REGISTERED = {"NIFTY": "ac4586c45778d17d3c76998913dc8f2d16db82741068434263871e9e4f5a0b0c",
              "SENSEX": "fea79a87e915f3eae92cbadded6f999a9a070b62af6ed02955db7fba06163277"}
POLICIES = ("MERIDIAN", "BOTH", "CALLS", "PUTS")
REASONS = ("cannot read", "not paid", "contested", "no lean", "premium thin")
LAKH = Decimal(100000)
S2A_RECORDED = {"NIFTY": {"PUT": 1854, "CALL": 25781}, "SENSEX": {"PUT": -46670, "CALL": -1823}}   # addendum 33



def sides_of(policy: str, c: dict) -> tuple:
    """Which sides a policy holds at one classified entry."""
    if policy == "MERIDIAN":
        return () if c["decision"] == "FLAT" else (c["decision"],)
    return {"BOTH": ("PUT", "CALL"), "CALLS": ("CALL",), "PUTS": ("PUT",)}[policy]


def held(policy: str, entries: list, results: dict) -> list:
    """The results a policy holds over `entries`. results: {(week, sessions_left, side): result}."""
    return [results[(c["week"], str(c["sessions_left"]), s)] for c in entries for s in sides_of(policy, c)
            if (c["week"], str(c["sessions_left"]), s) in results]


def drawdown(rs: list) -> Decimal:
    """Largest fall from a running peak, positions taken in the order they closed. A positive number of rupees."""
    peak = run = worst = Decimal(0)
    for x in sorted(rs, key=lambda x: x["exit_ts"]):
        run += x["rupees"]
        peak = max(peak, run)
        worst = max(worst, peak - run)
    return worst


def stats(rs: list) -> dict:
    rs = [x for x in rs if x["rupees"] is not None]
    weeks = {}
    for x in rs:
        weeks[x["week"]] = weeks.get(x["week"], Decimal(0)) + x["rupees"]
    md = sum((x["margin_days"] for x in rs if x["margin_days"] is not None), Decimal(0))
    tot = sum((x["rupees"] for x in rs), Decimal(0))
    return {"n": len(rs), "rupees": tot, "wins": sum(1 for x in rs if x["rupees"] > 0), "stopped": sum(1 for x in rs if x["stopped"]),
            "losses": sum((x["rupees"] for x in rs if x["rupees"] < 0), Decimal(0)), "worst_week": min(weeks.values()) if weeks else None,
            "weeks_down": sum(1 for v in weeks.values() if v < 0), "weeks": len(weeks), "drawdown": drawdown(rs) if rs else None,
            "lakh_days": md / LAKH, "per_lakh_day": (tot / (md / LAKH)) if md else None,
            "no_margin": sum(1 for x in rs if x["margin_days"] is None)}


def n0(v, w=9) -> str:
    return f"{'-':>{w}}" if v is None else f"{float(v):>{w},.0f}"


def line(label: str, s: dict) -> str:
    return (f"   {label:<26} {s['n']:>3} | {n0(s['rupees'])} | {s['wins']:>4} {s['stopped']:>7} | {n0(s['losses'])} {n0(s['worst_week'])} {n0(s['drawdown'])}"
            f" | {s['weeks_down']:>2} of {s['weeks']:<2} | {float(s['lakh_days']):>9,.1f} {('-' if s['per_lakh_day'] is None else format(float(s['per_lakh_day']), ',.0f')):>8}")


HEAD = ("   policy                       n |    rupees | wins stopped | sum of losses  worst week  largest fall | weeks down | lakh-days  per lakh-day")


def table(title: str, entries: list, results: dict, policies=POLICIES) -> dict:
    print(f"\n{title} ({len(entries)} entries)")
    print(HEAD)
    out = {}
    for p in policies:
        out[p] = stats(held(p, entries, results))
        print(line(p, out[p]))
    return out


def parity(symbol: str, cls: list, results: dict) -> bool:
    """The blind policies over all entries must give the totals already recorded for S2a, to the rupee."""
    ok = True
    for pol, side in (("PUTS", "PUT"), ("CALLS", "CALL")):
        got = int(round(stats(held(pol, cls, results))["rupees"]))
        want = S2A_RECORDED[symbol][side]
        ok &= got == want
        print(f"   check: {side} at every entry = {got:,}; recorded for S2a = {want:,}: {'EQUAL' if got == want else 'DIFFERENT'}")
    n = sum(1 for c in cls for s in ("PUT", "CALL") if (c["week"], str(c["sessions_left"]), s) not in results)
    print(f"   classified entries with a baseline position missing: {n}")
    return ok and n == 0


def report(symbol: str, cls: list, results: dict) -> bool:
    print(f"{VERSION} {symbol}: {len(cls)} classified entries; {len(results)} baseline positions. EXPLORATORY: used weeks; not a blind test.")
    print("Rupees, one lot, after costs. Every position: 0.30 delta, 1 % wide, 2 x stop, 13:30 expiry-day close. No live trade is authorised.")
    ok = parity(symbol, cls, results)
    taken = [c for c in cls if c["decision"] != "FLAT"]
    flat = [c for c in cls if c["decision"] == "FLAT"]
    table("1. The whole policy: all entries, a flat entry is zero", cls, results)
    table("2. Choosing the side: only the entries MERIDIAN took", taken, results)
    print(f"\n3. Staying out: the {len(flat)} entries MERIDIAN left flat, by reason. What the blind baseline made there.")
    print(HEAD)
    for r in REASONS:
        g = [c for c in flat if c["reason"] == r]
        if g:
            print(line(f"{r}: BOTH", stats(held("BOTH", g, results))))
            lean = [dict(c, decision="CALL" if c["lean"] == "DOWN" else "PUT") for c in g if c["lean"] in ("UP", "DOWN")]
            if lean:
                print(line("   its lean-aligned side", stats(held("MERIDIAN", lean, results))))
    print("\n4. MERIDIAN against BOTH, by month / sessions left / expiry week   (n rupees | n rupees)")
    for name, key in (("month", lambda c: c["entry_day"][:7]), ("sessions left", lambda c: str(c["sessions_left"])), ("expiry week", lambda c: c["week"])):
        print(f"   by {name}")
        for k in sorted({key(c) for c in cls}):
            g = [c for c in cls if key(c) == k]
            m, b = stats(held("MERIDIAN", g, results)), stats(held("BOTH", g, results))
            print(f"      {k:<12} MERIDIAN {m['n']:>2} {n0(m['rupees'])} | BOTH {b['n']:>2} {n0(b['rupees'])}")
    print("\n5. The positions taken, apart")
    print(HEAD)
    for label, g in (("call spreads", [c for c in taken if c["decision"] == "CALL"]), ("put spreads", [c for c in taken if c["decision"] == "PUT"]),
                     ("premium RICH", [c for c in taken if c["premium_test"] == "RICH"]), ("premium UNTESTED", [c for c in taken if c["premium_test"] == "UNTESTED"]),
                     ("negative gamma", [c for c in taken if c["gamma_flag"] == "negative gamma"]), ("gamma unknown", [c for c in taken if c["gamma_flag"] == "gamma unknown"]),
                     ("gamma positive", [c for c in taken if c["gamma_flag"] == ""])):
        print(line(label, stats(held("MERIDIAN", g, results))))
    miss = [x for x in results.values() if x["rupees"] is None]
    nom = [x for x in results.values() if x["margin_days"] is None]
    print(f"\n   baseline positions with no result (left out of every row): {len(miss)}; with no margin history: {len(nom)}")
    return ok


def load(symbol: str) -> tuple:
    import run_s1 as R
    import run_margin_view as MV
    cpath = os.path.join(R.OUT_DIR, f"ENTRY-CLASS-{symbol}.csv")
    with open(cpath, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    if digest != REGISTERED[symbol]:
        raise SystemExit(f"STOP: {cpath} has sha256 {digest}, not the registered {REGISTERED[symbol]}. Results are joined only to the registered classification.")
    with open(cpath, newline="", encoding="utf-8") as fh:
        cls = list(csv.DictReader(fh))
    with open(os.path.join(R.OUT_DIR, f"S1-paths-{symbol}.json"), encoding="utf-8") as fh:
        store = json.load(fh)
    rates = {(i, e): v for i, e, v in store["rates"]}
    hist = MV.load_days(os.path.join(MV.STAGE4, "L1_position_days.csv"))
    results = {}
    for p in store["positions"]:
        if p["method"] != "DELTA-0.30":
            continue
        res = MV.S2.arms_of(p, rates)["S2a"]
        entry = datetime.fromisoformat(p["entry_ts"]).date()
        days = hist.get(MV.campaign_id(p))
        m = MV.tied_up(days, entry, res["exit_ts"].date()) if days is not None and res["exit_ts"] is not None else {"margin_days": None}
        results[(p["week"], str(int(p["cohort"])), p["side"])] = {
            "week": p["week"], "side": p["side"], "rupees": res["rupees"], "exit_ts": res["exit_ts"],
            "stopped": res.get("exit_reason") == "RISK_EXIT", "margin_days": m["margin_days"]}
    return cls, results, digest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX", "ALL"))
    a = ap.parse_args()
    allc, allr, good = [], {}, True
    for sym in (("NIFTY", "SENSEX") if a.symbol == "ALL" else (a.symbol,)):
        cls, results, digest = load(sym)
        print(f"classification sha256 {digest} (registered)")
        good &= report(sym, cls, results)
        print()
        allc += [dict(c, week=f"{sym}|{c['week']}") for c in cls]
        allr.update({(f"{sym}|{k[0]}", k[1], k[2]): dict(v, week=f"{sym}|{v['week']}") for k, v in results.items()})
    if a.symbol == "ALL":
        print(f"{VERSION} BOTH INDICES")
        table("1. The whole policy: all entries, a flat entry is zero", allc, allr)
        table("2. Choosing the side: only the entries MERIDIAN took", [c for c in allc if c["decision"] != "FLAT"], allr)
    if not good:
        print("\nCHECK FAILED: the blind totals do not match the record. The tables above are not to be used.")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
