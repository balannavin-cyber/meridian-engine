#!/usr/bin/env python3
"""run_x1_put_wall.py: Experiment X1, put-wall premium harvesting. Replay only, read-only.

Question: is the Board's put wall a better place to sell a protected put, early in the weekly cycle, than a
fixed distance from spot? One put credit spread per index per weekly expiry cycle, two entries (WALL, CONTROL),
two managements (HOLD, HARVEST), on the same cycles. Rules: claude/meridian_trade_X1_put_wall_harvest_experiment
(frozen text). The numbers below are that text's; changing one is a new version of this file.

    ( ulimit -v 700000; python3 run_x1_put_wall.py --symbol NIFTY )

Reads gex_cycle_history, option_chain_snapshots, expiry_contract_stop, contract_lot_sizes, trade_charge_rates and
gamma_metrics through bin/roq.sh (merdian_ro). Writes one JSONL file locally. Writes nothing to the database.

As-of rules (rule 0a), each asserted by a test:
  A-1  The wall is `gex_cycle_history.put_wall_strike` of the front expiry from the latest OPEN row whose
       created_at is at or before the entry run's ts. A row stored later is not known yet (before 2026-10-26
       these rows were stored about six minutes after their cycle).
  A-2  Strikes are chosen from the entry run alone: its listed puts and its spot.
  A-3  The ledger sees one cycle at a time (merdian_compute.situations.harvest).
  A-4  A cycle is used only if every session day from entry to expiry is an unreserved Q1-R day and the expiry
       day itself is in the data. Reserved days are refused before any price is read.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime, time, timedelta
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import replay_situations as RS  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "X1-v1"
ENTRY_AT, ENTRY_UNTIL = time(10, 0), time(10, 30)
EXIT_AT, LAST_EXIT = time(14, 30), time(15, 25)     # on expiry day (operator ruling 2026-12-13: 14:30)
CONTROL_DISTANCE = Decimal("0.01")                  # control short: at or below spot x (1 - 1 %)
WIDTH = Decimal("0.01")                             # long put about 1 % of spot below the short
HARVEST_AT = Decimal("0.5")                         # close when the cost to close is half the credit or less
RISK_AT = Decimal("2")                              # close when the cost to close is twice the credit or more
SLIPS = (Decimal("0"), Decimal("0.05"), Decimal("0.10"))
POLICIES = {"HOLD": None, "HARVEST": HARVEST_AT}
WINDOW_END = {"NIFTY": "2026-11-27", "SENSEX": "2026-12-01"}   # first reserved day of the Q1-R window, per index


def ist(day: date, t: time) -> datetime:
    return datetime.combine(day, t, RS.IST)


def cycles_of(symbol: str, read) -> list:
    """Weekly cycles from the stored Board history: [(front_expiry, [session days])], complete and unreserved only."""
    rows = read(
        "with h as (select expiry_date, (ts at time zone 'Asia/Kolkata')::date as d from public.gex_cycle_history "
        f"where symbol = '{symbol}' and session_gate_state = 'OPEN' and ts < timestamptz '{WINDOW_END[symbol]} 00:00+05:30'), "
        "f as (select d, min(expiry_date) as fe from h where expiry_date >= d group by 1) "
        "select fe::text as expiry, d::text as day from f order by 2")
    by = {}
    for r in rows:
        by.setdefault(r["expiry"], []).append(date.fromisoformat(r["day"]))
    out = []
    for expiry, days in sorted(by.items()):
        days = sorted(days)
        if date.fromisoformat(expiry) not in days:           # the expiry day is not in the data (window end, or a gap)
            continue
        try:
            for d in days:
                RS.refuse_reserved(symbol, d)
        except SystemExit:
            continue
        out.append((expiry, days))
    return out


def day_cycles(symbol: str, day: date, expiry: str, strikes: list, read) -> tuple:
    """(grid cycles of one day for one expiry, session end). Rule G-1 of the replay: earliest run per grid point."""
    lo, hi = ist(day, time(9, 0)).isoformat(), ist(day, time(16, 0)).isoformat()
    scope = f"symbol = '{symbol}' and expiry_date = '{expiry}' and ts >= '{lo}' and ts < '{hi}'"
    stop = read("select stop_time_ist::text as stop, nonexpiring_close_ist::text as close from public.expiry_contract_stop "
                f"where exchange = '{RS.EXCHANGE[symbol]}' and valid_from <= '{day}' and (valid_to is null or valid_to >= '{day}')")
    if len(stop) != 1:
        raise SystemExit(f"expiry_contract_stop: {len(stop)} rows for {day}")
    session_end = ist(day, time.fromisoformat(stop[0]["close"]))
    runs = read(f"select run_id::text as run_id, ts, max(spot) as spot from public.option_chain_snapshots where {scope} group by 1, 2")
    quotes = read(f"select run_id::text as run_id, strike, option_type, bid, ask from public.option_chain_snapshots where {scope} "
                  f"and option_type = 'PE' and strike in ({', '.join(str(k) for k in strikes)})") if strikes else []
    rows = {}
    for q in quotes:
        rows.setdefault(q["run_id"], {})[(D(q["strike"]), q["option_type"])] = q
    by_point = {}
    for r in sorted(runs, key=lambda r: RS.ts(r["ts"])):
        by_point.setdefault(RS.grid_point(RS.ts(r["ts"])), r)
    cycles, t = [], ist(day, time(9, 15))
    while t <= session_end:
        r = by_point.get(t)
        cycles.append({"cycle_ts": t, "run": None if r is None else {
            "run_id": r["run_id"], "run_ts": RS.ts(r["ts"]), "expiry": expiry, "spot": r["spot"], "rows": rows.get(r["run_id"], {})}})
        t += timedelta(minutes=5)
    return cycles, session_end


def wall_as_of(symbol: str, expiry: str, day: date, known_by: datetime, read) -> dict:
    """Rule A-1. Also returns the day's later wall values, for the record only (never used by a rule)."""
    rows = read("select ts, created_at, put_wall_strike, pin_leader_strike, run_id::text as run_id from public.gex_cycle_history "
                f"where symbol = '{symbol}' and expiry_date = '{expiry}' and session_gate_state = 'OPEN' "
                f"and ts >= '{ist(day, time(9, 0)).isoformat()}' and ts < '{ist(day, time(16, 0)).isoformat()}'")
    known = [r for r in rows if RS.ts(r["created_at"]) <= known_by]
    if not known:
        return {"wall": None}
    r = max(known, key=lambda r: RS.ts(r["ts"]))
    return {"wall": D(r["put_wall_strike"]) if r["put_wall_strike"] is not None else None, "wall_row_ts": RS.ts(r["ts"]),
            "wall_row_stored": RS.ts(r["created_at"]), "pin": D(r["pin_leader_strike"]) if r.get("pin_leader_strike") is not None else None,
            "run_id": r["run_id"]}


def wall_path(symbol: str, expiry: str, days: list, read) -> list:
    """Every change of the stored put wall across the cycle: [(ts, strike)]. Context for later experiments."""
    rows = read("select ts, put_wall_strike from public.gex_cycle_history "
                f"where symbol = '{symbol}' and expiry_date = '{expiry}' and session_gate_state = 'OPEN' "
                f"and ts >= '{ist(days[0], time(9, 0)).isoformat()}' and ts < '{ist(days[-1], time(16, 0)).isoformat()}'")
    out, last = [], object()
    for r in sorted(rows, key=lambda r: RS.ts(r["ts"])):
        if r["put_wall_strike"] != last:
            out.append((RS.ts(r["ts"]).isoformat(), r["put_wall_strike"]))
            last = r["put_wall_strike"]
    return out


def reference_tables(symbol: str, expiry: str, read) -> tuple:
    lot = read(f"select lot_size from public.contract_lot_sizes where symbol = '{symbol}' and first_expiry <= '{expiry}' "
               "order by first_expiry desc limit 1")
    if len(lot) != 1:
        raise SystemExit(f"no lot size for {symbol} {expiry}")
    rates = read("select distinct on (item, exchange) item, exchange, rate::text as rate, valid_from::text as valid_from "
                 "from public.trade_charge_rates order by item, exchange, valid_from desc")
    return int(lot[0]["lot_size"]), {(r["item"], r["exchange"]): r["rate"] for r in rates}, sorted({r["valid_from"] for r in rates})


def run_cycle(symbol: str, expiry: str, days: list, read) -> dict:
    d0, dx = days[0], date.fromisoformat(expiry)
    first_day, _ = day_cycles(symbol, d0, expiry, [], read)
    entry_cycle = next((c for c in first_day if c["cycle_ts"].time() == ENTRY_AT), None)
    rec = {"version": VERSION, "symbol": symbol, "expiry": expiry, "entry_day": d0.isoformat(), "session_days": len(days),
           "days_to_expiry_at_entry": (dx - d0).days, "status": "OK", "arms": {}}
    if entry_cycle is None or entry_cycle["run"] is None:
        return dict(rec, status="SKIPPED_NO_RUN_AT_ENTRY")
    run = entry_cycle["run"]
    spot = D(run["spot"])
    w = wall_as_of(symbol, expiry, d0, run["run_ts"], read)
    listed = [D(x["strike"]) for x in read(
        f"select distinct strike from public.option_chain_snapshots where symbol = '{symbol}' and expiry_date = '{expiry}' "
        f"and run_id = '{run['run_id']}' and option_type = 'PE'")]
    rec.update({"spot_at_entry": spot, "wall": w.get("wall"), "wall_row_ts": w.get("wall_row_ts"), "wall_row_stored": w.get("wall_row_stored"),
                "pin_at_entry": w.get("pin")})
    if w.get("wall") is None:
        return dict(rec, status="SKIPPED_NO_WALL_KNOWN")
    if not spot > w["wall"]:
        return dict(rec, status="SKIPPED_SPOT_NOT_ABOVE_WALL")
    picks = {"WALL": H.pick_put_spread(listed, spot, w["wall"], WIDTH, strict=True),
             "CONTROL": H.pick_put_spread(listed, spot, spot * (1 - CONTROL_DISTANCE), WIDTH, strict=False)}
    if picks["WALL"] is None or picks["CONTROL"] is None:
        return dict(rec, status="SKIPPED_NO_STRIKES")
    rec["wall_distance_pct"] = round((spot - w["wall"]) / spot * 100, 3)
    strikes = sorted({k for p in picks.values() for k in (p["short"], p["long"])})
    cycles = []
    for d in days:
        cycles += day_cycles(symbol, d, expiry, strikes, read)[0]
    lot, rates, rate_dates = reference_tables(symbol, expiry, read)
    rec.update({"lot_size": lot, "charge_rates_read_on": rate_dates, "wall_changes": wall_path(symbol, expiry, days, read),
                "grid_points": len(cycles), "grid_points_without_run": sum(1 for c in cycles if c["run"] is None)})
    for entry, pick in picks.items():
        legs = H.spread_legs(expiry, pick)
        for pname, harvest_at in POLICIES.items():
            policy = {"entry_from": ist(d0, ENTRY_AT), "entry_until": ist(d0, ENTRY_UNTIL), "harvest_at": harvest_at, "risk_at": RISK_AT,
                      "exit_at": ist(dx, EXIT_AT), "last_exit": ist(dx, LAST_EXIT)}
            for slip in SLIPS:
                r = H.simulate(legs, cycles, policy, slip)
                a = {"short": pick["short"], "long": pick["long"], "width": pick["width"], "status": r["status"], "entry_ts": r["entry_ts"],
                     "exit_ts": r["exit_ts"], "exit_reason": r["exit_reason"], "credit": r["credit"], "cost": r["cost"], "pnl_points": r["pnl"],
                     "worst_cost": r["worst_cost"], "worst_ts": r["worst_ts"], "best_cost": r["best_cost"],
                     "cycles_held": r["cycles_held"], "cycles_no_run": r["cycles_no_run"], "cycles_no_quote": r["cycles_no_quote"],
                     "exit_delayed_cycles": r["exit_delayed_cycles"]}
                if r["status"] == "CLOSED":
                    ch = H.charges(H.position_orders(legs, r["entry_quotes"], r["exit_quotes"], slip), rates, lot, RS.EXCHANGE[symbol])
                    risk = H.max_loss(pick, r["credit"])
                    a.update({"charges_rupees": ch["total"], "ipft_rupees": ch["ipft"], "pnl_rupees": r["pnl"] * lot,
                              "pnl_rupees_after_charges": r["pnl"] * lot - ch["total"], "max_loss_points": risk,
                              "max_loss_rupees": risk * lot,
                              "pnl_share_of_max_loss": round((r["pnl"] * lot - ch["total"]) / (risk * lot), 4) if risk > 0 else None})
                rec["arms"][f"{entry}-{pname}-slip{slip}"] = a
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=sorted(RS.EXCHANGE))
    ap.add_argument("--out", default=os.path.join(ENGINE, "runtime", "x1_put_wall"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"X1-{a.symbol}.jsonl")
    recs = [run_cycle(a.symbol, expiry, days, RS.psql_json) for expiry, days in cycles_of(a.symbol, RS.psql_json)]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in recs:
            f.write(json.dumps(r, default=str, sort_keys=True) + "\n")
    print(f"X1 {VERSION} {a.symbol}: {len(recs)} cycles; file {path}")
    for r in recs:
        print(f"\n{r['symbol']} expiry {r['expiry']} entry {r['entry_day']} ({r['days_to_expiry_at_entry']} days) status {r['status']}"
              + (f" wall {r['wall']} spot {r['spot_at_entry']} dist {r.get('wall_distance_pct')}% wall changes {len(r.get('wall_changes', [])) - 1}"
                 if r.get("wall") is not None else ""))
        for name, x in r["arms"].items():
            if not name.endswith("slip0.05"):
                continue
            print(f"  {name:24s} {x['short']}/{x['long']} {x['status']:12s} credit {x['credit']} exit {x['exit_reason']} "
                  f"{str(x['exit_ts'])[5:16]} pnl Rs {x.get('pnl_rupees_after_charges')} share of max loss {x.get('pnl_share_of_max_loss')} "
                  f"worst cost {x['worst_cost']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
