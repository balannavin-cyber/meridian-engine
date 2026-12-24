#!/usr/bin/env python3
"""MP-1P: MP-1's one-at-a-time, half-credit-harvest arm, with the next sale made on a pull-back. File only. EXPLORATORY.

The definition is docs/research/s110/meridian_trade_MP1P_pullback_v0.1_FOR_FREEZE_2026-12-24.md. This file builds what
that text defines and nothing else, and refuses to run if the text's sha256 is not the one below. It reads what MP-1
read: the stored baseline paths (runtime/s1/S1-paths-<INDEX>.json) and the margin lane's stored margin by day. No database.

MP-1 sold a side again at 10:00 on the day after it was emptied, wherever the index stood. Here one thing changes:

  ONE-H50   MP-1's arm, unchanged: one position a side, closed at half the credit, the 2 x stop, 13:30 on expiry day
            (the reference; it must reproduce MP-1's own figures)
  PB        a side emptied by a HARVEST is sold again only on a pull-back
  NS        a side that was STOPPED is not sold again on that expiry
  PB-NS     both

The pull-back, judged at a day's 10:00 entry: the index has come back toward the sold side by at least half of one
day's move from its most favourable point since the entry of the last position held on that side (puts: from the
highest stored index point; calls: from the lowest). A day's move is MP-1's: the sold leg's own implied volatility at
that entry times sqrt(1 / 252). A sale that is declined leaves the side empty, and the next day's 10:00 sale is judged
the same way against the same last-held position. Where the day's move cannot be formed, the sale is not made.

The stored files hold one entry a day, at 10:00, at that day's strikes. So "on a pull-back" here means "at 10:00, and
only if the index has pulled back". A sale at the moment of the pull-back needs the database and is not this run.

  python3 run_mp1p.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from datetime import datetime
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_mp1 as M  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402

VERSION = "MP1P-v1 (definition v0.1)"
DEFINITION = "meridian_trade_MP1P_pullback_v0.1_FOR_FREEZE_2026-12-24.md"
DEFINITION_SHA256 = "36d80708924d95142b9d01ca03eacb4634942863f155db9bed5c32fa326ddfa8"
HARVEST = "H50"
PULLBACK = 0.5                                                   # of one day's move
# name, the pull-back rule, no second sale of a stopped side
ARMS = (("ONE-H50", False, False), ("PB", True, False), ("NS", False, True), ("PB-NS", True, True))
BANDS = ((None, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, None))
RECORDED = {"NIFTY": {"n": 72, "PUT": -9617, "CALL": 2265}, "SENSEX": {"n": 70, "PUT": -14142, "CALL": -14262}}      # MP-1's ONE-H50, addendum 114
ZERO, LAKH = Decimal(0), Decimal(100000)
n0 = M.n0


# ------------------------------------------------------------------ the index through an expiry
def series_of(positions: list) -> dict:
    """{expiry: [(time, index)] in time order}: every stored index point of that expiry's positions."""
    out = {}
    for p in positions:
        pts = out.setdefault(p["week"], {})
        for c in ST.cycles_from(M.R.legs_of(p), p["path"]):
            if c.get("run") is not None and c["run"].get("spot") is not None:
                pts[c["cycle_ts"]] = float(c["run"]["spot"])
    return {wk: sorted(pts.items()) for wk, pts in out.items()}


def depth_of(r: dict, since: datetime, series: list):
    """How far the index has come back toward the sold side at r's entry, in day's moves, from its most favourable
    point since `since`. None: the entry checkpoint or the day's move cannot be formed."""
    p = r["p"]
    legs = M.R.legs_of(p)
    c = next((c for c in ST.cycles_from(legs, p["path"]) if c["cycle_ts"] == r["entry_ts"]), None)
    rr = None if c is None else M.reward_to_risk(legs, c.get("run"), r["entry_ts"], M.times_of(p)[5])
    if rr is None or not rr["move"]:
        return None
    spot = float(c["run"]["spot"])
    pts = [v for t, v in series if since <= t <= r["entry_ts"]] + [spot]
    back = (max(pts) - spot) if p["side"] == "PUT" else (spot - min(pts))
    return back / spot / rr["move"]


# ------------------------------------------------------------------ one at a time, with the two rules
def chain(results: list, series: list, pullback: bool, no_second: bool, depth=depth_of) -> tuple:
    """One index, expiry and side, in entry order: (held, not made). One at a time as in MP-1: a position is opened
    only if the one before it was closed strictly before its own entry checkpoint.
    pullback: after a HARVEST the side is sold again only where the index has pulled back by PULLBACK day's moves.
    no_second: after a stop nothing more is sold on this side of this expiry."""
    held, not_made, busy = [], [], None
    for r in sorted((r for r in results if r["status"] == "CLOSED"), key=lambda r: r["entry_ts"]):
        if busy is not None and not busy < r["entry_ts"]:
            continue
        prev = held[-1] if held else None
        d = None if prev is None else depth(r, prev["entry_ts"], series)
        if prev is not None and no_second and prev["exit_reason"] == "RISK_EXIT":
            not_made.append(dict(r, after="RISK_EXIT", depth=d))
            break
        if prev is not None and pullback and prev["exit_reason"] == "HARVEST" and (d is None or d < PULLBACK):
            not_made.append(dict(r, after="HARVEST", depth=d))
            continue
        held.append(dict(r, after=prev["exit_reason"] if prev else None, depth=d))
        busy = r["exit_ts"]
    return held, not_made


def run_arm(res: list, series: dict, pullback: bool, no_second: bool) -> tuple:
    held, not_made, groups = [], [], {}
    for r in res:
        groups.setdefault((r["p"]["week"], r["p"]["side"]), []).append(r)
    for key in sorted(groups):
        h, d = chain(groups[key], series.get(key[0], []), pullback, no_second)
        held += h
        not_made += d
    return held, not_made


def build(sym: str, store: dict, hist: dict) -> tuple:
    rates = {(i, e): v for i, e, v in store["rates"]}
    positions = [p for p in store["positions"] if p["method"] == "DELTA-0.30"]
    res = [M.manage(p, rates, HARVEST) for p in positions]
    series = series_of(positions)
    arms, sums, missed = {}, {}, {}
    for name, pb, ns in ARMS:
        arms[name], missed[name] = run_arm(res, series, pb, ns)
        sums[name] = M.summary(arms[name], hist)
    return rates, positions, arms, sums, missed


# ------------------------------------------------------------------ printing
def band_of(x):
    for lo, hi in BANDS:
        if (lo is None or x >= lo) and (hi is None or x < hi):
            return (lo, hi)
    return None


def band_name(b) -> str:
    lo, hi = b
    return f"under {hi:.2f} (at the extreme)" if lo is None else f"{lo:.2f} and over" if hi is None else f"{lo:.2f} to {hi:.2f}"


def sold_again(held: list) -> dict:
    """The sales made after a harvest, by how far the index had pulled back: {band: [positions]}; None: not judged."""
    out = {b: [] for b in BANDS}
    out[None] = []
    for r in held:
        if r["after"] == "HARVEST":
            out[None if r["depth"] is None else band_of(r["depth"])].append(r)
    return out


def tally(g: list) -> str:
    return (f"{len(g):>3}: {n0(sum((r['rupees'] for r in g), ZERO), 8)}, wins {sum(1 for r in g if r['rupees'] > 0):>2}, "
            f"stopped {sum(1 for r in g if r['exit_reason'] == 'RISK_EXIT'):>2}")


def report_index(sym: str, arms: dict, sums: dict, missed: dict) -> None:
    print(f"\n================ {sym}")
    print("1. THE ANSWER (rupees, one lot, after costs; margin is each open position's own exchange margin, added up)")
    print("   arm       positions |    rupees | wins | stopped harvested to-expiry | worst week  largest fall | peak margin  mean margin  days in market | rupees per lakh of margin per day")
    for name, _, _ in ARMS:
        s = sums[name]
        br = s["by_reason"]
        print(f"   {name:<9} {s['n']:>9} | {n0(s['rupees'])} | {s['wins']:>4} | {br['RISK_EXIT']:>7} {br['HARVEST']:>9} {br['PLANNED_EXIT']:>9}"
              f" | {n0(s['worst_week'], 10)} {n0(s['drawdown'], 13)} | {n0(s['peak'], 11)} {n0(s['mean'], 12)} {s['market_days']:>15} | {'-' if s['per_lakh_day'] is None else format(s['per_lakh_day'], '8.1f')}")
    print("\n2. PUTS AND CALLS APART (positions: rupees, wins, stopped)")
    for name, _, _ in ARMS:
        print(f"   {name:<9} " + " | ".join(f"{side.lower()}s {tally([r for r in arms[name] if r['p']['side'] == side])}" for side in ("PUT", "CALL")))
    print("\n3. BY EXPIRY WEEK (rupees)")
    print("   expiry      " + "".join(f"{name:>11}" for name, _, _ in ARMS))
    for wk in sorted({w for s in sums.values() for w in s["weeks"]}):
        print(f"   {wk}  " + "".join(n0(sums[name]["weeks"].get(wk), 11) for name, _, _ in ARMS))
    print("\n4. THE SALES, BY WHAT CAME BEFORE THEM ON THAT SIDE (positions: rupees, wins, stopped)")
    print("   arm       first of the week                      | after a harvest                        | after a stop")
    for name, _, _ in ARMS:
        print(f"   {name:<9} " + " | ".join(tally([r for r in arms[name] if r["after"] == key]) for key in (None, "HARVEST", "RISK_EXIT")))
    print("\n5. WHERE THE INDEX STOOD WHEN A WINNING SIDE WAS SOLD AGAIN: the reference arm's sales after a harvest (description)")
    print("   Pull-back: how far the index had come back toward the sold side, in day's moves, from its best point since the last sale on that side.")
    again = sold_again(arms["ONE-H50"])
    for b in BANDS:
        print(f"   {band_name(b):<28} {tally(again[b])}")
    print(f"   {'could not be judged':<28} {tally(again[None])}")
    print("\n6. THE SALES EACH RULE DID NOT MAKE (each one's own result under the same management, had it been made)")
    for name, pb, ns in ARMS:
        if pb:
            print(f"   {name:<9} declined after a harvest (no pull-back):   {tally([r for r in missed[name] if r['after'] == 'HARVEST'])}")
        if ns:
            print(f"   {name:<9} the first sale not made after each stop:   {tally([r for r in missed[name] if r['after'] == 'RISK_EXIT'])}")


def ledger_rows(sym: str, arms: dict, missed: dict) -> list:
    rows = []
    for name, _, _ in ARMS:
        for made, group in (("yes", arms[name]), ("no", missed[name])):
            for r in group:
                p = r["p"]
                rows.append({"index": sym, "arm": name, "made": made, "expiry": p["week"], "side": p["side"], "sessions_left": p["cohort"],
                             "entry_ts": r["entry_ts"].isoformat(), "exit_ts": r["exit_ts"].isoformat(), "exit_reason": r["exit_reason"],
                             "after": r["after"] or "", "pullback_day_moves": "" if r["depth"] is None else f"{r['depth']:.4f}",
                             "credit_quoted": r["credit_quoted"], "cost_quoted": r["cost_quoted"], "rupees": r["rupees"]})
    return rows


def checks(sym: str, positions: list, rates: dict, arms: dict, sums: dict) -> bool:
    key = lambda r: (id(r["p"]), r["entry_ts"], r["exit_ts"], r["exit_reason"], r["rupees"], r["after"])  # noqa: E731
    ref = M.run_arm(positions, rates, HARVEST, None, True)
    same = sorted(map(key, ref)) == sorted(map(key, arms["ONE-H50"]))
    sides = {s: int(round(sum((r["rupees"] for r in arms["ONE-H50"] if r["p"]["side"] == s), ZERO))) for s in ("PUT", "CALL")}
    want = RECORDED.get(sym, {})
    rec = bool(want) and all(sides[s] == want[s] for s in ("PUT", "CALL")) and len(arms["ONE-H50"]) == want["n"]
    alone = True
    for name, _, _ in ARMS:
        last = {}
        for r in sorted(arms[name], key=lambda r: r["entry_ts"]):
            k = (r["p"]["week"], r["p"]["side"])
            alone &= k not in last or last[k] < r["entry_ts"]
            last[k] = r["exit_ts"]
    rule_ns = all(r["after"] != "RISK_EXIT" for name, _, ns in ARMS if ns for r in arms[name])
    rule_pb = all(r["depth"] is not None and r["depth"] >= PULLBACK for name, pb, _ in ARMS if pb for r in arms[name] if r["after"] == "HARVEST")
    priced = all(s["missing"] == 0 for s in sums.values())
    print(f"   {sym}: the reference arm is MP-1's ONE-H50, position for position: {'YES' if same else 'NO'}; its totals equal the record: {'YES' if rec else 'NO'} "
          f"(puts {sides['PUT']}, calls {sides['CALL']}, {len(arms['ONE-H50'])} positions); never two positions of a side at once: {'YES' if alone else 'NO'}; "
          f"no sale follows a stop under NS: {'YES' if rule_ns else 'NO'}; every sale after a harvest under PB stood at the line: {'YES' if rule_pb else 'NO'}; "
          f"92 positions: {'YES' if len(positions) == 92 else 'NO'}; every held day has a margin figure: {'YES' if priced else 'NO'}")
    return same and rec and alone and rule_ns and rule_pb and len(positions) == 92 and priced


def main() -> int:
    text = os.path.join(ENGINE, "docs", "research", "s110", DEFINITION)
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}. EXPLORATORY: the thirteen used weeks. File only. Definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}.")
    if got != DEFINITION_SHA256:
        return 1
    hist = M.MV.load_days(os.path.join(M.MV.STAGE4, "L1_position_days.csv"))
    built, ok_all = {}, True
    for sym in ("NIFTY", "SENSEX"):
        with open(os.path.join(M.R.OUT_DIR, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            built[sym] = build(sym, json.load(fh), hist)
    for sym, (rates, positions, arms, sums, missed) in built.items():
        report_index(sym, arms, sums, missed)
        rows = ledger_rows(sym, arms, missed)
        path = os.path.join(M.R.OUT_DIR, f"MP1P-{sym}-ledger.csv")
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"   written runtime/s1/MP1P-{sym}-ledger.csv ({len(rows)} rows) sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()}")
    print("\n================ BOTH INDICES TOGETHER (rupees; the peak is of the two books added by date)")
    for name, _, _ in ARMS:
        tot = sum((built[s][3][name]["rupees"] for s in built), ZERO)
        days = {}
        for s in built:
            for d, m in built[s][3][name]["book"].items():
                days[d] = days.get(d, ZERO) + m
        md = sum(days.values(), ZERO)
        print(f"   {name:<9} {n0(tot)} on {sum(built[s][3][name]['n'] for s in built):>3} | peak margin {n0(max(days.values()) if days else None)} | mean {n0(md / len(days) if days else None)} | "
              f"rupees per lakh of margin per day {'-' if not md else format(float(tot / (md / LAKH)), '.1f')}")
    print("\n================ CHECKS")
    for sym, (rates, positions, arms, sums, missed) in built.items():
        ok_all &= checks(sym, positions, rates, arms, sums)
    print(f"   {'all checks pass' if ok_all else 'A CHECK FAILED: the tables above are not to be used'}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
