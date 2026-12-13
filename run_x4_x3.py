#!/usr/bin/env python3
"""run_x4_x3.py: experiments X4, X3 and R3 on the X1 ledger, and the corrected weekly cycle list. Read-only.

Registered before the first run in claude/meridian_trade_experiment_register (v3, 2026-12-13). Rulings: consultant's
review of X1c, relayed by the operator 2026-12-13 20:32 IST.

    ( ulimit -v 700000; python3 run_x4_x3.py --symbol NIFTY )

Per index and weekly cycle, for the CONTROL entry (every cycle) and the WALL entry (cycles with a stored wall):
  BASE   HOLD and HARVEST exactly as X1 (risk exit at twice the credit).
  X4     HARVEST, then at most ONE redeployment: if the first position closed by HARVEST, a new spread is chosen by the
         same entry rule from the 10:00 run of the next session of the cycle, never on expiry day, one lot, managed by the
         same rules (harvest at half its own credit, risk exit at twice). No redeployment after a risk exit.
  X3     The X1 exits plus a wall exit: a signal when the stored put wall, as known at that cycle, is at or below the short
         strike on two consecutive stored rows, having been above it at some cycle since entry. The position is closed at the
         NEXT cycle with usable quotes (ledger rule). Rows with no wall are skipped, never read as a move.
  R3     HOLD and HARVEST with the risk exit at three times the credit. One exploratory variant; no other multiple is run.

Cycle list (correction of X1c): a day belongs to a cycle only if it is not closed in trading_calendar AND spot took more
than one value in that day's gamma runs. X1c took 2026-10-02 (a holiday with repeated closing prints) as an entry day.
As-of rules A-1 to A-4 of run_x1_put_wall.py apply unchanged.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, time

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import replay_situations as RS  # noqa: E402
import run_x1_put_wall as X1  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "X4X3-v1"
HISTORY_FROM = "2026-08-24"
MAX_DAYS_AFTER_EXPIRY = 5
MAX_REDEPLOYMENTS = 1
RISK_WIDE = D("3")
WALL_ROWS_NEEDED = 2
SLIP = D("0.05")                      # reported level; X1 showed the decision never depends on it


def closed_days(read) -> list:
    """Days marked closed in trading_calendar. An unreadable table gives [] and the spot test alone decides."""
    try:
        return sorted(r["d"] for r in read("select trade_date::text as d from public.trading_calendar where is_open = false "
                                           f"and trade_date >= date '{HISTORY_FROM}'"))
    except Exception:
        return None


def cycles_of(symbol: str, read) -> tuple:
    closed = closed_days(read)
    not_closed = f"and d not in ({', '.join(repr(x) for x in closed)})" if closed else ""
    rows = read(
        "with g as (select expiry_date, (ts at time zone 'Asia/Kolkata')::date as d, spot from public.gamma_metrics "
        f"where symbol = '{symbol}' and ts >= timestamptz '{HISTORY_FROM} 00:00+05:30' "
        f"and ts < timestamptz '{X1.WINDOW_END[symbol]} 00:00+05:30'), "
        f"live as (select d from g group by d having count(distinct spot) > 1), "
        f"h as (select distinct g.expiry_date, g.d from g join live using (d) where true {not_closed}), "
        "f as (select d, min(expiry_date) as fe from h where expiry_date >= d group by 1) "
        "select fe::text as expiry, d::text as day from f order by 2")
    by = {}
    for r in rows:
        by.setdefault(r["expiry"], []).append(date.fromisoformat(r["day"]))
    out, prev_ok, prev_expiry = [], False, None
    for expiry, days in sorted(by.items()):
        days = sorted(days)
        complete = date.fromisoformat(expiry) in days
        follows = prev_expiry is not None and 0 < (days[0] - prev_expiry).days <= MAX_DAYS_AFTER_EXPIRY
        if prev_ok and complete and follows:
            try:
                for d in days:
                    RS.refuse_reserved(symbol, d)
                out.append((expiry, days))
            except SystemExit:
                pass
        prev_ok, prev_expiry = complete, date.fromisoformat(expiry)
    return out, (None if closed is None else len(closed))


def wall_rows(symbol: str, expiry: str, days: list, read) -> list:
    rows = read("select ts, created_at, put_wall_strike from public.gex_cycle_history "
                f"where symbol = '{symbol}' and expiry_date = '{expiry}' and session_gate_state = 'OPEN' and put_wall_strike is not null "
                f"and ts >= '{X1.ist(days[0], time(9, 0)).isoformat()}' and ts < '{X1.ist(days[-1], time(16, 0)).isoformat()}'")
    return sorted(((RS.ts(r["ts"]), RS.ts(r["created_at"]), D(r["put_wall_strike"])) for r in rows), key=lambda x: x[0])


def wall_known(rows: list, known_by) -> list:
    """Walls of the rows stored by `known_by`, in cycle order. Rows with no wall were never selected."""
    return [w for t, stored, w in rows if stored <= known_by]


def with_wall_signal(cycles: list, rows: list, short, entry_from) -> list:
    """Copies of the cycles, each flagged when the X3 signal is true AT that cycle (from rows stored by its run)."""
    out, was_above = [], False
    for c in cycles:
        c = dict(c)
        if c["run"] is not None and c["cycle_ts"] >= entry_from:
            known = wall_known(rows, c["run"]["run_ts"])
            if known and known[-1] > short:
                was_above = True
            c["exit_signal"] = (was_above and len(known) >= WALL_ROWS_NEEDED
                                and all(w <= short for w in known[-WALL_ROWS_NEEDED:]))
        out.append(c)
    return out


def book(symbol: str, pick: dict, legs: list, r: dict, lot: int, rates: dict) -> dict:
    a = {"short": pick["short"], "long": pick["long"], "status": r["status"], "entry_ts": r["entry_ts"], "exit_ts": r["exit_ts"],
         "exit_reason": r["exit_reason"], "signal_ts": r["signal_ts"], "credit": r["credit"], "cost": r["cost"], "pnl_points": r["pnl"],
         "worst_cost": r["worst_cost"], "cycles_held": r["cycles_held"], "rupees": None, "max_loss_rupees": None,
         "worst_rupees": None, "charges": None}
    if r["status"] == "CLOSED":
        ch = H.charges(H.position_orders(legs, r["entry_quotes"], r["exit_quotes"], SLIP), rates, lot, RS.EXCHANGE[symbol])
        a.update({"charges": ch["total"], "rupees": r["pnl"] * lot - ch["total"], "max_loss_rupees": H.max_loss(pick, r["credit"]) * lot,
                  "worst_rupees": (r["credit"] - r["worst_cost"]) * lot if r["worst_cost"] is not None else None})
    return a


def policy(day0: date, expiry_day: date, harvest: bool, risk=X1.RISK_AT, signal: bool = False) -> dict:
    return {"entry_from": X1.ist(day0, X1.ENTRY_AT), "entry_until": X1.ist(day0, X1.ENTRY_UNTIL),
            "harvest_at": X1.HARVEST_AT if harvest else None, "risk_at": risk, "exit_at": X1.ist(expiry_day, X1.EXIT_AT),
            "last_exit": X1.ist(expiry_day, X1.LAST_EXIT), "signal_exit": signal}


def pick_at(symbol: str, expiry: str, day: date, entry: str, walls: list, read) -> tuple:
    """(pick or None, reason, spot, wall) from the 10:00 run of `day` alone (rule A-2) and the wall known by it (rule A-1)."""
    first, _ = X1.day_cycles(symbol, day, expiry, [], read)
    c = next((x for x in first if x["cycle_ts"].time() == X1.ENTRY_AT), None)
    if c is None or c["run"] is None:
        return None, "NO_RUN_AT_ENTRY", None, None
    run = c["run"]
    spot = D(run["spot"])
    listed = [D(x["strike"]) for x in read(
        f"select distinct strike from public.option_chain_snapshots where symbol = '{symbol}' and expiry_date = '{expiry}' "
        f"and run_id = '{run['run_id']}' and option_type = 'PE'")]
    known = wall_known(walls, run["run_ts"])
    wall = known[-1] if known else None
    if entry == "CONTROL":
        return H.pick_put_spread(listed, spot, spot * (1 - X1.CONTROL_DISTANCE), X1.WIDTH, strict=False), "OK", spot, wall
    if wall is None:
        return None, "NO_WALL_KNOWN", spot, wall
    if not spot > wall:
        return None, "SPOT_NOT_ABOVE_WALL", spot, wall
    return H.pick_put_spread(listed, spot, wall, X1.WIDTH, strict=True), "OK", spot, wall


def run_entry(symbol: str, expiry: str, days: list, entry: str, walls: list, lot: int, rates: dict, read) -> dict:
    d0, dx = days[0], date.fromisoformat(expiry)
    pick, why, spot, wall = pick_at(symbol, expiry, d0, entry, walls, read)
    out = {"entry": entry, "status": why if pick is None else "OK", "spot_at_entry": spot, "wall_at_entry": wall, "arms": {}}
    if pick is None:
        out["status"] = why if why != "OK" else "NO_STRIKES"
        return out
    legs = H.spread_legs(expiry, pick)
    cycles = []
    for d in days:
        cycles += X1.day_cycles(symbol, d, expiry, [pick["short"], pick["long"]], read)[0]

    def run(harvest, risk=X1.RISK_AT, signal=False, cy=cycles):
        return book(symbol, pick, legs, H.simulate(legs, cy, policy(d0, dx, harvest, risk, signal), SLIP), lot, rates)
    out["arms"]["HOLD"], out["arms"]["HARVEST"] = run(False), run(True)
    out["arms"]["R3-HOLD"], out["arms"]["R3-HARVEST"] = run(False, RISK_WIDE), run(True, RISK_WIDE)
    # X3: only where a wall history exists for the cycle
    if walls:
        flagged = with_wall_signal(cycles, walls, pick["short"], X1.ist(d0, X1.ENTRY_AT))
        out["arms"]["X3-HOLD"], out["arms"]["X3-HARVEST"] = run(False, signal=True, cy=flagged), run(True, signal=True, cy=flagged)
        out["wall_signal_cycles"] = sum(1 for c in flagged if c.get("exit_signal"))
    # X4: one redeployment after a harvest
    first = out["arms"]["HARVEST"]
    camp = {"positions": [first], "redeployed": False, "redeploy_status": "NOT_HARVESTED" if first["exit_reason"] != "HARVEST" else None}
    if first["exit_reason"] == "HARVEST":
        later = [d for d in days if d > first["exit_ts"].date() and d != dx]
        if not later:
            camp["redeploy_status"] = "NO_SESSION_LEFT"
        else:
            d1 = later[0]
            pick2, why2, _, _ = pick_at(symbol, expiry, d1, entry, walls, read)
            if pick2 is None:
                camp["redeploy_status"] = why2 if why2 != "OK" else "NO_STRIKES"
            else:
                legs2 = H.spread_legs(expiry, pick2)
                cy2 = []
                for d in [x for x in days if x >= d1]:
                    cy2 += X1.day_cycles(symbol, d, expiry, [pick2["short"], pick2["long"]], read)[0]
                second = book(symbol, pick2, legs2, H.simulate(legs2, cy2, policy(d1, dx, True), SLIP), lot, rates)
                camp["positions"].append(second)
                camp.update({"redeployed": second["status"] != "NO_ENTRY", "redeploy_status": second["status"], "redeploy_day": d1.isoformat()})
    done = [p for p in camp["positions"] if p["rupees"] is not None]
    camp.update({"rupees": sum(p["rupees"] for p in done) if done else None, "charges": sum(p["charges"] for p in done) if done else None,
                 "cycles_in_market": sum(p["cycles_held"] for p in camp["positions"]), "grid_points": len(cycles),
                 "peak_max_loss_rupees": max((p["max_loss_rupees"] for p in done), default=None),
                 "losing_redeployment": len(done) == 2 and done[1]["rupees"] < 0})
    out["arms"]["X4-CAMPAIGN"] = camp
    out["grid_points"] = len(cycles)
    return out


def run_cycle(symbol: str, expiry: str, days: list, read) -> dict:
    walls = wall_rows(symbol, expiry, days, read)
    lot, rates, rate_dates = X1.reference_tables(symbol, expiry, read)
    rec = {"version": VERSION, "symbol": symbol, "expiry": expiry, "entry_day": days[0].isoformat(), "session_days": len(days),
           "wall_rows": len(walls), "lot_size": lot, "charge_rates_read_on": rate_dates, "entries": {}}
    for entry in ("CONTROL", "WALL"):
        rec["entries"][entry] = run_entry(symbol, expiry, days, entry, walls, lot, rates, read)
    return rec


def money(x) -> str:
    return "      -" if x is None else f"{float(x):+8.0f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=sorted(RS.EXCHANGE))
    ap.add_argument("--out", default=os.path.join(ENGINE, "runtime", "x1_put_wall"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    seen = {}

    def read(sql):                                   # the same statement is asked several times per cycle; ask once
        if sql not in seen:
            seen[sql] = RS.psql_json(sql)
        return seen[sql]
    cycles, n_closed = cycles_of(a.symbol, read)
    recs = []
    for expiry, days in cycles:
        recs.append(run_cycle(a.symbol, expiry, days, read))
        seen.clear()
    path = os.path.join(a.out, f"X4X3-{a.symbol}.jsonl")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in recs:
            f.write(json.dumps(r, default=str, sort_keys=True) + "\n")
    print(f"{VERSION} {a.symbol}: {len(recs)} cycles; closed days read from the calendar: {n_closed}; file {path}")
    print("rupees per lot after charges, one tick of slippage. Columns: HOLD HARVEST | X4 campaign (redeploy status) | R3-HOLD R3-HARVEST | X3-HOLD X3-HARVEST (signal cycles)")
    for r in recs:
        for entry, e in r["entries"].items():
            head = f"{r['symbol']} {r['expiry'][5:]} entry {r['entry_day'][5:]} {entry:7s}"
            if e["status"] != "OK":
                print(f"{head} {e['status']}")
                continue
            m, x4 = e["arms"], e["arms"]["X4-CAMPAIGN"]
            x3 = (f"{money(m['X3-HOLD']['rupees'])} {m['X3-HOLD']['exit_reason'] or '-':12s} {money(m['X3-HARVEST']['rupees'])} "
                  f"{m['X3-HARVEST']['exit_reason'] or '-':12s} ({e.get('wall_signal_cycles')})") if "X3-HOLD" in m else "no wall history"
            print(f"{head} {money(m['HOLD']['rupees'])} {m['HOLD']['exit_reason'] or '-':12s} {money(m['HARVEST']['rupees'])} {m['HARVEST']['exit_reason'] or '-':12s}"
                  f" | {money(x4['rupees'])} ({x4['redeploy_status']}) | {money(m['R3-HOLD']['rupees'])} {m['R3-HOLD']['exit_reason'] or '-':12s}"
                  f" {money(m['R3-HARVEST']['rupees'])} | {x3}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
