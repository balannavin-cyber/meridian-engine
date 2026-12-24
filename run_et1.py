#!/usr/bin/env python3
"""ET-1: the entry-time map. The same spread sold at every stored checkpoint of the day. File only. EXPLORATORY.

The definition is docs/research/s110/meridian_trade_ET1_entry_time_map_v0.1_FOR_FREEZE_2026-12-24.md. This file
builds what that text defines and nothing else, and refuses to run if the text's sha256 is not the one below. It reads
files only: the chain store written by run_chain_store.py and the stored baseline paths (for the check at 10:00). No
database.

Every test so far has sold at 10:00. This map sells the stored positions' own 0.30-delta spread at EVERY stored
checkpoint from 09:20 to 15:00, on every session before expiry day, on both sides, each sale standing alone and managed
as MP-1's ONE-H50 position is (closed at half the credit, at the 2 x stop, or at 13:30 on expiry day). It then reads the
sales three ways:

  1. by the clock: each start time's total, and each against the 10:00 sale of the same day and side
  2. how far a total moves when only the clock moves (the place of 10:00 among all start times)
  3. by what the index had done when the sale was made: moved toward or away from the sold strike since the open, at
     the day's or the week's extreme or pulled back from it, the first 45 and 75 minutes with or against the side,
     above or below the previous close

Sales of neighbouring checkpoints on one day are nearly the same trade. The unit of evidence is the day; every table
carries its count of days beside its count of sales.

  python3 run_et1.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from collections import Counter
from datetime import datetime, time
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_mp1pm as S  # noqa: E402

M, CS = S.M, S.CS
VERSION = "ET1-v1 (definition v0.1)"
DEFINITION = "meridian_trade_ET1_entry_time_map_v0.1_FOR_FREEZE_2026-12-24.md"
DEFINITION_SHA256 = "b0337c83437dfa2cc3385fc3fd4d609e94b1697523c636c40914bb70ab67a601"
HARVEST = S.HARVEST
SELL_FROM, SELL_UNTIL = time(9, 20), time(15, 0)
REF = time(10, 0)                                                # the clock every test so far has used
C45, C75 = time(10, 0), time(10, 30)                             # the first 45 and the first 75 minutes are complete here
BLOCKS = tuple(time(h, m) for h, m in ((9, 20), (10, 0), (10, 30), (11, 0), (11, 30), (12, 0), (12, 30), (13, 0), (13, 30), (14, 0), (14, 30)))
MOVED = ((None, -0.5), (-0.5, -0.25), (-0.25, 0.25), (0.25, 0.5), (0.5, None))      # day's moves since the open; above zero is away from the sold strike
BACK = ((None, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, None))                         # day's moves back from the extreme
SIDES = ("PUT", "CALL")
WEEKS = 13
ZERO = Decimal(0)
n0 = M.n0


def favour(side: str) -> float:
    """The index direction that takes it away from the sold strike: up for a put spread, down for a call spread."""
    return 1.0 if side == "PUT" else -1.0


def with_or_against(side: str, now, then):
    if now is None or then is None or now == then:
        return None
    return "WITH" if favour(side) * (now - then) > 0 else "AGAINST"


# ------------------------------------------------------------------ every sale of one expiry
def sales_of(week, rates: dict, exchange: str, prev_close=None) -> tuple:
    """(sales, skipped, last index point). One sale for each session before expiry day, each stored checkpoint from
    SELL_FROM to SELL_UNTIL and each side, where the rule can choose a spread that can be sold there."""
    sales, skipped = [], Counter()
    xd, wk_hi, wk_lo, last = week.days[-1], None, None, prev_close
    for d in week.days:
        first = hi = lo = p45 = p75 = None
        before = last                                             # the previous stored session's last index point
        for c in (x for x in week.cycles if x["cycle_ts"].date() == d):
            t, run = c["cycle_ts"], c["run"]
            spot = None if run is None or run.get("spot") is None else float(run["spot"])
            if spot is not None:
                first = spot if first is None else first
                hi, lo = (spot, spot) if hi is None else (max(hi, spot), min(lo, spot))
                wk_hi, wk_lo = (spot, spot) if wk_hi is None else (max(wk_hi, spot), min(wk_lo, spot))
                p45 = spot if t.time() == C45 else p45
                p75 = spot if t.time() == C75 else p75
                last = spot
            if d >= xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):
                continue
            if spot is None:
                skipped["no stored run"] += len(SIDES)
                continue
            for side in SIDES:
                choice = week.pick(side, c)
                if choice is None:
                    skipped["no spread could be sold"] += 1
                    continue
                r = S.manage_moment(S.position_of(week, side, c, choice, exchange, None), rates)
                if r["status"] != "CLOSED":
                    skipped["sold but could not be closed"] += 1
                    continue
                rr = M.reward_to_risk(choice["legs"], run, t, S.move_stop(week, t))
                move = None if rr is None or not rr["move"] else rr["move"]
                f = favour(side)
                sales.append({
                    "symbol": week.symbol, "week": week.expiry, "day": d, "left": week.left(d), "hm": t.time(), "ts": t, "side": side,
                    "short": choice["pick"]["short"], "long": choice["pick"]["long"], "credit": r["credit_quoted"], "exit_ts": r["exit_ts"],
                    "exit_reason": r["exit_reason"], "rupees": r["rupees"], "move": move,
                    "moved": None if move is None else f * (spot - first) / spot / move,
                    "back_day": None if move is None else ((hi - spot) if side == "PUT" else (spot - lo)) / spot / move,
                    "back_week": None if move is None else ((wk_hi - spot) if side == "PUT" else (spot - wk_lo)) / spot / move,
                    "c45": with_or_against(side, p45, first),      # known from the 10:00 checkpoint on
                    "c75": with_or_against(side, p75, first),      # known from the 10:30 checkpoint on
                    "pc": with_or_against(side, spot, before)})
    return sales, skipped, last


# ------------------------------------------------------------------ reading the sales
def cell(g: list) -> dict:
    """One group of sales: how many, rupees, how they ended, and on how many days (the unit of evidence)."""
    days = {}
    for r in g:
        days[r["day"]] = days.get(r["day"], ZERO) + r["rupees"]
    tot = sum((r["rupees"] for r in g), ZERO)
    return {"n": len(g), "rupees": tot, "each": (tot / len(g)) if g else None,
            "stopped": (sum(1 for r in g if r["exit_reason"] == "RISK_EXIT") / len(g)) if g else None,
            "harvested": (sum(1 for r in g if r["exit_reason"] == "HARVEST") / len(g)) if g else None,
            "days": len(days), "days_up": sum(1 for v in days.values() if v > 0)}


def band_of(x, bands):
    """The band holding x: at or above its lower edge, below its upper edge. None: x is not known."""
    if x is None:
        return None
    return next(b for b in bands if (b[0] is None or x >= b[0]) and (b[1] is None or x < b[1]))


def block_of(hm: time) -> time:
    return max(b for b in BLOCKS if b <= hm)


def paired(sales: list, hm: time) -> dict:
    """Sales at hm against the REF sale of the same day and side: pairs, mean difference, share better."""
    ref = {(r["day"], r["side"]): r["rupees"] for r in sales if r["hm"] == REF}
    d = [r["rupees"] - ref[(r["day"], r["side"])] for r in sales if r["hm"] == hm and (r["day"], r["side"]) in ref]
    return {"pairs": len(d), "mean": (sum(d, ZERO) / len(d)) if d else None, "better": (sum(1 for x in d if x > 0) / len(d)) if d else None}


def clock(sales: list) -> list:
    """One row for each start time: [time, cell, paired against REF]."""
    return [[hm, cell([r for r in sales if r["hm"] == hm]), paired(sales, hm)] for hm in sorted({r["hm"] for r in sales})]


def place_of_ref(rows: list) -> dict:
    """Where the REF start time stands among all start times, by total rupees (1 = the best)."""
    tot = sorted((c["rupees"] for _, c, _ in rows), reverse=True)
    mine = next((c["rupees"] for hm, c, _ in rows if hm == REF), None)
    q = lambda p: tot[min(len(tot) - 1, int(round(p * (len(tot) - 1))))]  # noqa: E731
    return {"times": len(rows), "ref": mine, "place": None if mine is None else 1 + sum(1 for x in tot if x > mine),
            "best": next(((hm, c["rupees"]) for hm, c, _ in rows if c["rupees"] == tot[0]), None),
            "worst": next(((hm, c["rupees"]) for hm, c, _ in rows if c["rupees"] == tot[-1]), None),
            "upper": q(0.25) if tot else None, "lower": q(0.75) if tot else None}


def by_state(sales: list) -> list:
    """[(heading, [(label, group)])] for every state the map reads."""
    name = lambda b, unit: (f"under {b[1]:g}" if b[0] is None else f"{b[0]:g} and over" if b[1] is None else f"{b[0]:g} to {b[1]:g}") + unit  # noqa: E731
    out = [("the index since the day's open, in day's moves (above zero: away from the sold strike)",
            [(name(b, ""), [r for r in sales if band_of(r["moved"], MOVED) == b]) for b in MOVED]),
           ("back from the day's extreme, in day's moves (puts: below the day's high; calls: above the day's low)",
            [(name(b, ""), [r for r in sales if band_of(r["back_day"], BACK) == b]) for b in BACK]),
           ("back from the week's extreme so far, in day's moves",
            [(name(b, ""), [r for r in sales if band_of(r["back_week"], BACK) == b]) for b in BACK])]
    for key, head in (("c45", "the first 45 minutes of the day (sales from 10:00)"), ("c75", "the first 75 minutes of the day (sales from 10:30)"),
                      ("pc", "the index against the previous session's last stored point")):
        out.append((head, [(lab, [r for r in sales if r[key] == lab]) for lab in ("WITH", "AGAINST")]))
    out.append(("sessions left at the sale", [(f"{k} left", [r for r in sales if r["left"] == k]) for k in sorted({r["left"] for r in sales}, reverse=True)]))
    return out


# ------------------------------------------------------------------ printing
def pct(x) -> str:
    return "  -" if x is None else f"{100 * x:3.0f}"


def line(g: list) -> str:
    c = cell(g)
    return f"{c['n']:>5}: {n0(c['each'], 7)} a sale, {pct(c['stopped'])} % stopped, days {c['days_up']:>2}/{c['days']:<2}"


def report_index(sym: str, sales: list, skipped: dict) -> None:
    print(f"\n================ {sym}")
    print(f"   {len(sales)} sales on {len({r['day'] for r in sales})} days; left out: " + ("; ".join(f"{k} {v}" for k, v in sorted(skipped.items())) or "none"))
    rows = clock(sales)
    print("\n1. BY THE CLOCK (one lot, rupees after costs; each sale stands alone)")
    print("   time   sales |    rupees  a sale | stopped harvested | against the 10:00 sale of the same day and side: pairs, mean difference, share better")
    for hm, c, p in rows:
        print(f"   {hm:%H:%M} {c['n']:>6} | {n0(c['rupees'])} {n0(c['each'], 7)} | {pct(c['stopped'])} %   {pct(c['harvested'])} %    | {p['pairs']:>4} {n0(p['mean'], 8)} {pct(p['better'])} %")
    pl = place_of_ref(rows)
    if pl["ref"] is not None:
        print(f"   10:00 made {n0(pl['ref']).strip()}: place {pl['place']} of {pl['times']} start times. Best {pl['best'][0]:%H:%M} {n0(pl['best'][1]).strip()}; "
              f"worst {pl['worst'][0]:%H:%M} {n0(pl['worst'][1]).strip()}; the middle half of start times lies from {n0(pl['lower']).strip()} to {n0(pl['upper']).strip()}")
    print("\n2. BY HALF HOUR (sales: rupees a sale, stopped, days above zero / days)")
    for i, b in enumerate(BLOCKS):
        end = BLOCKS[i + 1] if i + 1 < len(BLOCKS) else None
        print(f"   {b:%H:%M} to {'15:00' if end is None else format(end, '%H:%M') + ' (not incl.)':<17} " + " | ".join(
            f"{lab} {line([r for r in sales if block_of(r['hm']) == b and (side is None or r['side'] == side)])}" for lab, side in (("all", None), ("puts", "PUT"), ("calls", "CALL"))))
    print("\n3. BY WHAT THE INDEX HAD DONE WHEN THE SALE WAS MADE (all start times together)")
    for head, groups in by_state(sales):
        print(f"   {head}")
        for lab, g in groups:
            print(f"      {lab:<16} " + " | ".join(f"{name} {line([r for r in g if side is None or r['side'] == side])}" for name, side in (("all", None), ("puts", "PUT"), ("calls", "CALL"))))


def stored_check(sym: str, store: dict, sales: list) -> tuple:
    """The stored positions that opened at their own entry checkpoint, against the map's sale there: (equal, of)."""
    rates = {(i, e): v for i, e, v in store["rates"]}
    mine = {(r["ts"], r["side"]): r for r in sales}
    equal = of = 0
    for p in store["positions"]:
        if p["method"] != "DELTA-0.30":
            continue
        r = M.manage(p, rates, HARVEST)
        if r["status"] != "CLOSED" or r["entry_ts"] != datetime.fromisoformat(p["entry_ts"]):
            continue
        of += 1
        s = mine.get((r["entry_ts"], p["side"]))
        equal += s is not None and (s["short"], s["long"], s["exit_ts"], s["exit_reason"], s["rupees"]) == (Decimal(p["short"]), Decimal(p["long"]), r["exit_ts"], r["exit_reason"], r["rupees"])
    return equal, of


def checks(sym: str, b: dict) -> bool:
    sales = b["sales"]
    equal, of = b["stored"]
    hours = all(SELL_FROM <= r["hm"] <= SELL_UNTIL and r["left"] >= 1 and r["ts"].date() == r["day"] for r in sales)
    counted = len(sales) + sum(b["skipped"].values()) == len(SIDES) * b["checkpoints"]
    once = len({(r["ts"], r["side"]) for r in sales}) == len(sales)
    ok = b["weeks"] == b["weeks_wanted"] == WEEKS and equal == of and of > 0 and hours and counted and once
    print(f"   {sym}: {b['weeks']} of {WEEKS} weeks on file: {'YES' if b['weeks'] == b['weeks_wanted'] == WEEKS else 'NO'}; "
          f"the map's sale at each stored position's own entry is that stored position, to the rupee ({equal} of {of}): {'YES' if equal == of and of > 0 else 'NO'}; "
          f"every sale lies in the hours, before expiry day: {'YES' if hours else 'NO'}; every checkpoint and side is a sale or is counted as left out: {'YES' if counted else 'NO'}; "
          f"no checkpoint and side sold twice: {'YES' if once else 'NO'}")
    return ok


def build(sym: str, store: dict, out_dir: str = None) -> dict:
    rates = {(i, e): v for i, e, v in store["rates"]}
    positions = [p for p in store["positions"] if p["method"] == "DELTA-0.30"]
    wanted = sorted({p["week"] for p in positions})
    b = {"sales": [], "skipped": Counter(), "weeks": 0, "weeks_wanted": len(wanted), "checkpoints": 0}
    last = None
    for wk in wanted:
        path = CS.week_path(sym, wk, out_dir)
        if not os.path.exists(path):
            last = None
            continue
        week = S.Week(*CS.unpack(CS.load_week(path)))             # one week in memory at a time
        b["weeks"] += 1
        b["checkpoints"] += sum(1 for c in week.cycles if c["cycle_ts"].date() < week.days[-1] and SELL_FROM <= c["cycle_ts"].time() <= SELL_UNTIL)
        sales, skipped, last = sales_of(week, rates, positions[0]["exchange"], last)
        b["sales"] += sales
        b["skipped"].update(skipped)
        del week
    b["stored"] = stored_check(sym, store, b["sales"])
    return b


def ledger(sym: str, sales: list, path: str) -> None:
    cols = ("symbol", "week", "day", "left", "hm", "side", "short", "long", "credit", "exit_ts", "exit_reason", "rupees", "move", "moved", "back_day", "back_week", "c45", "c75", "pc")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in sales:
            w.writerow([r[k].isoformat() if hasattr(r[k], "isoformat") else ("" if r[k] is None else r[k]) for k in cols])


def main() -> int:
    text = os.path.join(ENGINE, "docs", "research", "s110", DEFINITION)
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}. EXPLORATORY: the thirteen used weeks. File only. Definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}.")
    if got != DEFINITION_SHA256:
        return 1
    built = {}
    for sym in ("NIFTY", "SENSEX"):
        with open(os.path.join(M.R.OUT_DIR, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            built[sym] = build(sym, json.load(fh))
    for sym, b in built.items():
        report_index(sym, b["sales"], b["skipped"])
        path = os.path.join(M.R.OUT_DIR, f"ET1-{sym}-sales.csv")
        ledger(sym, b["sales"], path)
        print(f"   written runtime/s1/ET1-{sym}-sales.csv ({len(b['sales'])} rows) sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()}")
    both = [r for b in built.values() for r in b["sales"]]
    print("\n================ BOTH INDICES TOGETHER (rupees; the two indices share market days)")
    rows = clock(both)
    pl = place_of_ref(rows)
    if pl["ref"] is not None:
        print(f"   10:00 made {n0(pl['ref']).strip()}: place {pl['place']} of {pl['times']} start times. Best {pl['best'][0]:%H:%M} {n0(pl['best'][1]).strip()}; "
              f"worst {pl['worst'][0]:%H:%M} {n0(pl['worst'][1]).strip()}; the middle half of start times lies from {n0(pl['lower']).strip()} to {n0(pl['upper']).strip()}")
    for head, groups in by_state(both):
        print(f"   {head}")
        for lab, g in groups:
            print(f"      {lab:<16} " + " | ".join(f"{sym} {line([r for r in g if r['symbol'] == sym])}" for sym in built))
    print("\n================ CHECKS")
    ok_all = True
    for sym, b in built.items():
        ok_all &= checks(sym, b)
    print(f"   {'all checks pass' if ok_all else 'A CHECK FAILED: the tables above are not to be used'}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
