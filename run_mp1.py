#!/usr/bin/env python3
"""MP-1: the baseline's positions held one pair at a time, harvested, and checked before each night. File only. EXPLORATORY.

The definition is docs/research/s110/meridian_trade_MP1_managed_position_v0.1_FOR_FREEZE_2026-12-22.md. This file builds
what that text defines and nothing else, and refuses to run if the text's sha256 is not the one below. It reads the
stored baseline paths (runtime/s1/S1-paths-<INDEX>.json) and the margin lane's stored margin by day. No database.

The baseline opened a put spread and a call spread at 10:00 with 4, 3, 2 and 1 sessions left on one expiry and held
every one of them to 13:30 on expiry day unless the price to close reached twice the credit. Up to four pairs were open
together and nothing but that stop was ever checked. Here the same stored positions are run as they would be held:

  STACK      the baseline as it was (the reference; it must reproduce the recorded totals)
  ONE        one position a side at a time: a day's 10:00 position is opened only if that side holds nothing
  ONE-H50    ONE, and a position is closed when the price to close is at or under 50 % of its credit
  ONE-H75    ONE, closed when the price to close is at or under 25 % of its credit (75 % of the credit earned)
  ONE-R      ONE, with carry check 1 (little left for the risk) at the close of every session before expiry day
  ONE-H50-T  ONE-H50, with carry check 2 (threatened on a day that went against it)
  ONE-R-T    ONE, with both checks

The carry checks, at the first checkpoint from 15:10 to 15:20 with usable quotes on both legs:
  premium left   the price to close, as quoted
  a day's move   the sold leg's own implied volatility times sqrt(1 / 252), as a share of the index
  loss on it     the spread's modelled price with the index moved that far against the position, less its modelled
                 price now (Black 1976, each leg at its own volatility from its own mid, forward taken as the index,
                 time to 15:30 on expiry day, volatilities unchanged)
  R              premium left / loss on it
  check 1        R under 0.20: little is left to earn for the risk of one day's move
  check 2        the sold strike is within half a day's move of the index, AND the index has moved against the position
                 by half a day's move or more since the day's first stored point (the entry, on the entry day)
A position that fails a check is not carried: it is closed at the next checkpoint with usable quotes. Where the model
cannot be formed, a position whose price to close is at or above its credit is not carried, under any of the three.

Order of tests at a checkpoint, as in the existing ledger (harvest.simulate): the 2 x stop, the harvest, the close
called by an earlier carry check, the planned close at 13:30 on expiry day.

  python3 run_mp1.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import sys
from datetime import date, datetime, time
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_margin_view as MV  # noqa: E402
import run_s1 as R  # noqa: E402
import run_s2a as S2  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "MP1-v1 (definition v0.1)"
DEFINITION = "meridian_trade_MP1_managed_position_v0.1_FOR_FREEZE_2026-12-22.md"
DEFINITION_SHA256 = "3fa8a6704e5167ed45a929c38d06e343142501075bc262cc30df0d98cf8d871a"
RISK_AT = D("2")
HARVEST = {"H50": D("0.50"), "H75": D("0.25")}                  # the price to close, as a share of the credit
CARRY_MIN = 0.20
NEAR_MOVES, ADVERSE_MOVES = 0.5, 0.5
CHECK_FROM, CHECK_TO = time(15, 10), time(15, 20)
STOP_AT = (15, 30)                                               # the contract's stop on expiry day, taken as 15:30
YEAR_DAYS = 252.0
# name, harvest, carry checks, one at a time
ARMS = (("STACK", None, None, False), ("ONE", None, None, True), ("ONE-H50", "H50", None, True), ("ONE-H75", "H75", None, True),
        ("ONE-R", None, "C1", True), ("ONE-H50-T", "H50", "C2", True), ("ONE-R-T", None, "C", True))
RECORDED = {"NIFTY": {"PUT": 1854, "CALL": 25781}, "SENSEX": {"PUT": -46670, "CALL": -1823}}        # addendum 33: 2 x stop, 13:30
BANDS = ((None, 0.10), (0.10, 0.20), (0.20, 0.40), (0.40, None))
REASONS = (("RISK_EXIT", "stopped"), ("HARVEST", "harvested"), ("SIGNAL_EXIT", "not carried"), ("PLANNED_EXIT", "to expiry"))
ZERO, LAKH = Decimal(0), Decimal(100000)


# ------------------------------------------------------------------ one position
def times_of(p: dict) -> tuple:
    entry = datetime.fromisoformat(p["entry_ts"]) if isinstance(p["entry_ts"], str) else p["entry_ts"]
    xd = date.fromisoformat(p["expiry_day"]) if isinstance(p["expiry_day"], str) else p["expiry_day"]

    def at(d, hm):
        return datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=entry.tzinfo)
    return entry, at(entry.date(), R.ENTRY_UNTIL), at(xd, S2.EXITS["S2a"]), at(xd, R.LAST_EXIT), xd, at(xd, STOP_AT)


def reward_to_risk(legs: list, run, t: datetime, stop: datetime, day_first=None):
    """One checkpoint: the premium left over the loss on one day's move against the position; whether the sold strike is
    within a day's move; whether the index has moved against the position since day_first. None: no usable quote."""
    q = H.leg_quotes(legs, run)
    if q is None or run.get("spot") is None:
        return None
    out = {"left": H.close_cost(q), "R": None, "loss": None, "move": None, "near": None, "adverse": None, "q": q}
    F, T = float(run["spot"]), L.years_to(t, stop)
    vols = [(L.own_delta if leg["opt_type"] == "PE" else L.own_call_delta)(run["rows"].get((D(leg["strike"]), leg["opt_type"])), F, leg["strike"], T)
            for leg in legs]
    if T is None or any(v is None for v in vols):
        return out
    move = next(v for leg, v in zip(legs, vols) if leg["side"] == "SHORT")["iv"] * math.sqrt(1.0 / YEAR_DAYS)
    against = -1.0 if legs[0]["opt_type"] == "PE" else 1.0
    loss = K.model_liability(legs, vols, F, T, shift=against * move) - K.model_liability(legs, vols, F, T)
    short = float(next(leg for leg in legs if leg["side"] == "SHORT")["strike"])
    out.update(move=move, loss=loss, R=(float(out["left"]) / loss) if loss > 0 else None, near=abs(F - short) <= NEAR_MOVES * move * F,
               adverse=None if day_first is None else against * (F - float(day_first)) / float(day_first) >= ADVERSE_MOVES * move)
    return out


def checks_of(p: dict, legs: list, cycles: list) -> list:
    """The close of every session before expiry day: the first checkpoint from 15:10 to 15:20 with usable quotes."""
    entry, _, _, _, xd, stop = times_of(p)
    out, done, first = [], set(), {}
    for c in sorted(cycles, key=lambda c: c["cycle_ts"]):
        t = c["cycle_ts"]
        if c.get("run") is not None and c["run"].get("spot") is not None:
            first.setdefault(t.date(), c["run"]["spot"])                  # the day's first stored index point (a stored path begins at the entry)
        if t <= entry or t.date() >= xd or t.date() in done or not (CHECK_FROM <= t.time() <= CHECK_TO):
            continue
        rr = reward_to_risk(legs, c.get("run"), t, stop, first.get(t.date()))
        if rr is None:
            continue
        done.add(t.date())
        out.append(dict(rr, ts=t))
    return out


def not_carried(chk: dict, credit) -> dict:
    """{"C1", "C2", "C"}: whether each carry rule closes the position at this check.
    Where the model cannot be formed: a position whose price to close is at or above its credit, under every rule."""
    if chk["R"] is None:
        lost = chk["left"] >= credit
        return {"C1": lost, "C2": lost, "C": lost}
    c1, c2 = chk["R"] < CARRY_MIN, bool(chk["near"] and chk["adverse"])
    return {"C1": c1, "C2": c2, "C": c1 or c2}


def manage(p: dict, rates: dict, harvest=None, carry=None) -> dict:
    """One stored position under one arm's rules, from its own stored quotes."""
    legs = R.legs_of(p)
    cyc = ST.cycles_from(legs, p["path"])
    entry, until, exit_at, last, _, _ = times_of(p)
    policy = {"entry_from": entry, "entry_until": until, "harvest_at": None if harvest is None else HARVEST[harvest], "risk_at": RISK_AT,
              "exit_at": exit_at, "last_exit": last}
    first = H.simulate(legs, cyc, dict(policy, harvest_at=None), R.SLIP)
    checks = []
    if first["entry_ts"] is not None:
        checks = [dict(c, stop_carry=not_carried(c, first["credit_quoted"])) for c in checks_of(p, legs, cyc)]
    if carry:
        flagged = {c["ts"] for c in checks if c["stop_carry"][carry]}
        cyc = [dict(c, exit_signal=c["cycle_ts"] in flagged) for c in cyc]
        policy["signal_exit"] = True
    res = H.simulate(legs, cyc, policy, R.SLIP)
    lot = int(p["lot"])
    res["rupees"] = None
    if res["status"] == "CLOSED":
        res["rupees"] = K.campaign_rupees(legs, res["entry_quotes"], res["exit_quotes"], lot, rates, p["exchange"], R.SLIP)
    res["checks"] = [dict(c, value=K.campaign_rupees(legs, res["entry_quotes"], c["q"], lot, rates, p["exchange"], R.SLIP))
                     for c in checks if res["status"] == "CLOSED" and res["entry_ts"] < c["ts"] < res["exit_ts"]]
    res["p"] = p
    return res


def chain(results: list) -> list:
    """One at a time. results: one index, expiry and side, in entry order. A position is opened only if the one before
    it was closed strictly before its own entry checkpoint. A position that never opened or could not be closed is not held."""
    taken, busy = [], None
    for r in sorted((r for r in results if r["status"] == "CLOSED"), key=lambda r: r["entry_ts"]):
        if busy is None or busy < r["entry_ts"]:
            taken.append(dict(r, after=taken[-1]["exit_reason"] if taken else None))
            busy = r["exit_ts"]
    return taken


def run_arm(positions: list, rates: dict, harvest, carry, one: bool) -> list:
    """Every position an arm holds, for one index. positions: the stored DELTA-0.30 positions."""
    res = [manage(p, rates, harvest, carry) for p in positions]
    if not one:
        return [dict(r, after=None) for r in res if r["status"] == "CLOSED"]
    out, groups = [], {}
    for r in res:
        groups.setdefault((r["p"]["week"], r["p"]["side"]), []).append(r)
    for key in sorted(groups):
        out += chain(groups[key])
    return out


# ------------------------------------------------------------------ margin
def book_of(held: list, hist: dict) -> dict:
    """{date: the sum of the own margins of the positions open that day}, and the held days with no margin figure."""
    book, missing = {}, 0
    for r in held:
        days = hist.get(MV.campaign_id(r["p"]), {})
        for d in sorted(days):
            if r["entry_ts"].date() <= d <= r["exit_ts"].date():
                if days[d] is None:
                    missing += 1
                else:
                    book[d] = book.get(d, ZERO) + days[d]
    return {"days": book, "missing": missing}


def summary(held: list, hist: dict) -> dict:
    v = [r["rupees"] for r in held]
    wk = {}
    for r in held:
        wk[r["p"]["week"]] = wk.get(r["p"]["week"], ZERO) + r["rupees"]
    b = book_of(held, hist)
    md = sum(b["days"].values(), ZERO)
    return {"n": len(held), "rupees": sum(v, ZERO), "wins": sum(1 for x in v if x > 0), "weeks": wk,
            "by_reason": {k: sum(1 for r in held if r["exit_reason"] == k) for k, _ in REASONS},
            "worst_week": min(wk.values()) if wk else None, "drawdown": ST.drawdown([wk[k] for k in sorted(wk)]) if wk else None,
            "peak": max(b["days"].values()) if b["days"] else None, "mean": (md / len(b["days"])) if b["days"] else None,
            "market_days": len(b["days"]), "margin_days": md, "missing": b["missing"], "book": b["days"],
            "per_lakh_day": float(sum(v, ZERO) / (md / LAKH)) if md else None}


# ------------------------------------------------------------------ printing
def n0(v, w=9):
    return f"{'-':>{w}}" if v is None else f"{float(v) + 0.0:>{w},.0f}"


def band_of(x):
    for lo, hi in BANDS:
        if (lo is None or x >= lo) and (hi is None or x < hi):
            return (lo, hi)
    return None


def band_name(b) -> str:
    lo, hi = b
    return f"under {hi:.2f}" if lo is None else f"{lo:.2f} and over" if hi is None else f"{lo:.2f} to {hi:.2f}"


def report_index(sym: str, arms: dict, sums: dict) -> None:
    print(f"\n================ {sym}")
    print("1. THE ANSWER (rupees, one lot, after costs; margin is each open position's own exchange margin, added up)")
    print("   arm          positions |    rupees | wins | stopped harvested not-carried to-expiry | worst week  largest fall | peak margin  mean margin  days in market | rupees per lakh of margin per day")
    for name, _, _, _ in ARMS:
        s = sums[name]
        br = s["by_reason"]
        print(f"   {name:<12} {s['n']:>9} | {n0(s['rupees'])} | {s['wins']:>4} | {br['RISK_EXIT']:>7} {br['HARVEST']:>9} {br['SIGNAL_EXIT']:>11} {br['PLANNED_EXIT']:>9}"
              f" | {n0(s['worst_week'], 10)} {n0(s['drawdown'], 13)} | {n0(s['peak'], 11)} {n0(s['mean'], 12)} {s['market_days']:>15} | {'-' if s['per_lakh_day'] is None else format(s['per_lakh_day'], '8.1f')}")
    print("\n2. PUTS AND CALLS APART (rupees; positions)")
    for name, _, _, _ in ARMS:
        row = []
        for side in ("PUT", "CALL"):
            g = [r for r in arms[name] if r["p"]["side"] == side]
            row.append(f"{side.lower()}s {n0(sum((r['rupees'] for r in g), ZERO))} on {len(g):>3}, stopped {sum(1 for r in g if r['exit_reason'] == 'RISK_EXIT'):>2}")
        print(f"   {name:<12} " + " | ".join(row))
    print("\n3. BY EXPIRY WEEK (rupees; the week's peak margin for STACK and for ONE-R-T)")
    print("   expiry      " + "".join(f"{name:>11}" for name, _, _, _ in ARMS) + " | peak margin: STACK    ONE-R-T")
    for wk in sorted({w for s in sums.values() for w in s["weeks"]}):
        peaks = []
        for name in ("STACK", "ONE-R-T"):
            days = {}
            for r in arms[name]:
                if r["p"]["week"] == wk:
                    for d, m in sums[name]["own"].get(id(r), {}).items():
                        days[d] = days.get(d, ZERO) + m
            peaks.append(max(days.values()) if days else None)
        print(f"   {wk}  " + "".join(n0(sums[name]["weeks"].get(wk), 11) for name, _, _, _ in ARMS) + f" | {n0(peaks[0], 18)} {n0(peaks[1], 10)}")
    print("\n4. WHAT THE REFILLS DID (a position opened because the side was empty; by how the one before it ended)")
    print("   arm          first of the week          | after a harvest            | after a stop               | after a carry check")
    for name, _, _, one in ARMS:
        if not one:
            continue
        cells = []
        for key in (None, "HARVEST", "RISK_EXIT", "SIGNAL_EXIT"):
            g = [r for r in arms[name] if r["after"] == key]
            cells.append(f"{len(g):>3}: {n0(sum((r['rupees'] for r in g), ZERO), 8)}, stopped {sum(1 for r in g if r['exit_reason'] == 'RISK_EXIT'):>2}")
        print(f"   {name:<12} " + " | ".join(cells))
    print("\n5. THE CARRY CHECKS, described on ONE's positions (that arm closes nothing by them)")
    print("   IHV = what holding on from that close added: the position's final result less its value at the check.")
    chk = [(c, r) for r in arms["ONE"] for c in r["checks"]]
    formed = [(c, r) for c, r in chk if c["R"] is not None]
    print(f"   closes checked {len(chk)}; R formed {len(formed)}; not formed {len(chk) - len(formed)} (of those at or above the credit: {sum(1 for c, r in chk if c['R'] is None and c['stop_carry']['C'])})")
    near = [(c, r) for c, r in formed if c["near"] and c["adverse"]]
    ihv2 = [r["rupees"] - c["value"] for c, r in near]
    print(f"   check 2 (sold strike within half a day's move, on a day that went half a day's move against it): closes {len(near)}; IHV sum {n0(sum(ihv2, ZERO)).strip()}; holding on lost at {sum(1 for x in ihv2 if x < 0)}; then stopped {sum(1 for c, r in near if r['exit_reason'] == 'RISK_EXIT')}")
    print("   check 1, by R:")
    print("   R               closes | premium left (mean)  loss on a day's move (mean) | IHV sum      mean | holding on lost | then stopped")
    for b in BANDS:
        g = [(c, r) for c, r in formed if band_of(c["R"]) == b]
        if not g:
            print(f"   {band_name(b):<15} {0:>6} |")
            continue
        lot = [int(r["p"]["lot"]) for c, r in g]
        ihv = [r["rupees"] - c["value"] for c, r in g]
        print(f"   {band_name(b):<15} {len(g):>6} | {n0(sum(float(c['left']) * k for (c, r), k in zip(g, lot)) / len(g), 19)} {n0(sum(c['loss'] * k for (c, r), k in zip(g, lot)) / len(g), 27)}"
              f" | {n0(sum(ihv, ZERO), 7)} {n0(sum(ihv, ZERO) / len(g), 9)} | {sum(1 for x in ihv if x < 0):>15} | {sum(1 for c, r in g if r['exit_reason'] == 'RISK_EXIT'):>12}")


def placement(sym: str, store: dict, rates: dict) -> dict:
    """Puts only: the 0.30-delta spread against the spread sold below the Board's put wall, at the entries that have both."""
    by = {}
    for p in store["positions"]:
        if p["side"] == "PUT":
            by.setdefault((p["week"], p["cohort"]), {})[p["method"]] = p
    pairs = [v for _, v in sorted(by.items()) if "DELTA-0.30" in v and "WALL" in v]
    out = {}
    print(f"\n6. WHERE THE STRIKE SITS, puts only: 0.30 delta against below the Board's put wall, at the {len(pairs)} entries that have both ({sym})")
    print("   Position by position, not one at a time. Rupees; wins; stopped.")
    print("   management                   | 0.30 delta                               | below the wall")
    for label, harvest, carry in (("2 x stop, to expiry", None, None), ("harvest at 50 %", "H50", None), ("both carry checks", None, "C")):
        cells = []
        for method in ("DELTA-0.30", "WALL"):
            res = [manage(v[method], rates, harvest, carry) for v in pairs]
            ok = [r for r in res if r["status"] == "CLOSED"]
            tot = sum((r["rupees"] for r in ok), ZERO)
            out[(label, method)] = {"n": len(ok), "rupees": tot}
            cells.append(f"{n0(tot)} on {len(ok):>2}; wins {sum(1 for r in ok if r['rupees'] > 0):>2}; stopped {sum(1 for r in ok if r['exit_reason'] == 'RISK_EXIT'):>2}")
        print(f"   {label:<28} | " + " | ".join(cells))
    return out


def ledger_rows(sym: str, arms: dict) -> list:
    rows = []
    for name, _, _, _ in ARMS:
        for r in arms[name]:
            p = r["p"]
            rows.append({"index": sym, "arm": name, "expiry": p["week"], "side": p["side"], "sessions_left": p["cohort"], "entry_ts": r["entry_ts"].isoformat(),
                         "exit_ts": r["exit_ts"].isoformat(), "exit_reason": r["exit_reason"], "after": r["after"] or "", "credit_quoted": r["credit_quoted"],
                         "cost_quoted": r["cost_quoted"], "rupees": r["rupees"]})
    return rows


def build(sym: str, store: dict, hist: dict) -> tuple:
    rates = {(i, e): v for i, e, v in store["rates"]}
    positions = [p for p in store["positions"] if p["method"] == "DELTA-0.30"]
    arms, sums = {}, {}
    for name, harvest, carry, one in ARMS:
        arms[name] = run_arm(positions, rates, harvest, carry, one)
        sums[name] = summary(arms[name], hist)
        sums[name]["own"] = {id(r): {d: m for d, m in hist.get(MV.campaign_id(r["p"]), {}).items() if m is not None and r["entry_ts"].date() <= d <= r["exit_ts"].date()}
                             for r in arms[name]}
    return rates, positions, arms, sums


def checks(sym: str, positions: list, rates: dict, arms: dict, sums: dict) -> bool:
    sides = {s: int(round(sum((r["rupees"] for r in arms["STACK"] if r["p"]["side"] == s), ZERO))) for s in ("PUT", "CALL")}
    rec = all(sides[s] == want for s, want in RECORDED.get(sym, {}).items())
    same = 0
    for p in positions:
        a, b = manage(p, rates), S2.arms_of(p, rates)["S2a"]
        same += (a["status"], a["exit_ts"], a["exit_reason"], a["rupees"]) == (b["status"], b["exit_ts"], b["exit_reason"], b["rupees"])
    alone = True
    for name, _, _, one in ARMS:
        if one:
            last = {}
            for r in sorted(arms[name], key=lambda r: r["entry_ts"]):
                key = (r["p"]["week"], r["p"]["side"])
                alone &= key not in last or last[key] < r["entry_ts"]
                last[key] = r["exit_ts"]
    priced = all(s["missing"] == 0 for s in sums.values())
    print(f"   {sym}: STACK's totals by side equal the record: {'YES' if rec else 'NO'} (puts {sides['PUT']}, calls {sides['CALL']}); each position equals the recorded arm's own: "
          f"{'YES' if same == len(positions) else 'NO'} ({same} of {len(positions)}); never two positions of a side at once: {'YES' if alone else 'NO'}; "
          f"92 positions: {'YES' if len(positions) == 92 else 'NO'}; every held day has a margin figure: {'YES' if priced else 'NO'}")
    return rec and same == len(positions) and alone and len(positions) == 92 and priced


def main() -> int:
    text = os.path.join(ENGINE, "docs", "research", "s110", DEFINITION)
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}. EXPLORATORY: the thirteen used weeks. File only. Definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}.")
    if got != DEFINITION_SHA256:
        return 1
    hist = MV.load_days(os.path.join(MV.STAGE4, "L1_position_days.csv"))
    built, ok_all, stores = {}, True, {}
    for sym in ("NIFTY", "SENSEX"):
        with open(os.path.join(R.OUT_DIR, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            stores[sym] = json.load(fh)
        built[sym] = build(sym, stores[sym], hist)
    for sym, (rates, positions, arms, sums) in built.items():
        report_index(sym, arms, sums)
        placement(sym, stores[sym], rates)
        rows = ledger_rows(sym, arms)
        path = os.path.join(R.OUT_DIR, f"MP1-{sym}-ledger.csv")
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"   written runtime/s1/MP1-{sym}-ledger.csv ({len(rows)} rows) sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()}")
    print("\n================ BOTH INDICES TOGETHER (rupees; the peak is of the two books added by date)")
    for name, _, _, _ in ARMS:
        tot = sum((built[s][3][name]["rupees"] for s in built), ZERO)
        days = {}
        for s in built:
            for d, m in built[s][3][name]["book"].items():
                days[d] = days.get(d, ZERO) + m
        md = sum(days.values(), ZERO)
        print(f"   {name:<12} {n0(tot)} | peak margin {n0(max(days.values()) if days else None)} | mean {n0(md / len(days) if days else None)} | "
              f"rupees per lakh of margin per day {'-' if not md else format(float(tot / (md / LAKH)), '.1f')}")
    print("\n================ CHECKS")
    for sym, (rates, positions, arms, sums) in built.items():
        ok_all &= checks(sym, positions, rates, arms, sums)
    print(f"   {'all checks pass' if ok_all else 'A CHECK FAILED: the tables above are not to be used'}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
