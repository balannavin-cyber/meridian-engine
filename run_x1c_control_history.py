#!/usr/bin/env python3
"""run_x1c_control_history.py: Experiment X1c. The X1 control entry, HOLD against HARVEST, over every complete
weekly cycle in the chain history (from 2026-08-24), not only the weeks that have a stored wall. Read-only.

Registered before its first run in claude/meridian_trade_experiment_register_2026-12-13.md. Nothing is changed
from X1: entry at 10:00 on the cycle's first day, short put at or below spot x 0.99, long put about 1 % of spot
lower, harvest at half the credit, risk exit at twice the credit, close 14:30 on expiry day, three slippage levels.

    ( ulimit -v 700000; python3 run_x1c_control_history.py --symbol NIFTY )

Cycles come from gamma_metrics (one row per run and expiry). A cycle is used only if (a) the previous expiry day is
itself in the data and the cycle's first day follows it within five calendar days, (b) its own
expiry day is in the data, and (c) every day is an unreserved Q1-R day.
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

VERSION = "X1c-v1"
HISTORY_FROM = "2026-08-24"
MAX_DAYS_AFTER_EXPIRY = 5      # calendar days from the previous expiry to the cycle's first day in the data (a weekend plus two closed days)


def cycles_of(symbol: str, read) -> list:
    rows = read(
        "with h as (select distinct expiry_date, (ts at time zone 'Asia/Kolkata')::date as d from public.gamma_metrics "
        f"where symbol = '{symbol}' and ts >= timestamptz '{HISTORY_FROM} 00:00+05:30' "
        f"and ts < timestamptz '{X1.WINDOW_END[symbol]} 00:00+05:30'), "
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
    return out


def run_cycle(symbol: str, expiry: str, days: list, read) -> dict:
    d0, dx = days[0], date.fromisoformat(expiry)
    first_day, _ = X1.day_cycles(symbol, d0, expiry, [], read)
    entry_cycle = next((c for c in first_day if c["cycle_ts"].time() == X1.ENTRY_AT), None)
    rec = {"version": VERSION, "symbol": symbol, "expiry": expiry, "entry_day": d0.isoformat(), "session_days": len(days),
           "days_to_expiry_at_entry": (dx - d0).days, "status": "OK", "arms": {}}
    if entry_cycle is None or entry_cycle["run"] is None:
        return dict(rec, status="SKIPPED_NO_RUN_AT_ENTRY")
    run = entry_cycle["run"]
    spot = D(run["spot"])
    listed = [D(x["strike"]) for x in read(
        f"select distinct strike from public.option_chain_snapshots where symbol = '{symbol}' and expiry_date = '{expiry}' "
        f"and run_id = '{run['run_id']}' and option_type = 'PE'")]
    pick = H.pick_put_spread(listed, spot, spot * (1 - X1.CONTROL_DISTANCE), X1.WIDTH, strict=False)
    rec["spot_at_entry"] = spot
    if pick is None:
        return dict(rec, status="SKIPPED_NO_STRIKES")
    cycles = []
    for d in days:
        cycles += X1.day_cycles(symbol, d, expiry, [pick["short"], pick["long"]], read)[0]
    lot, rates, rate_dates = X1.reference_tables(symbol, expiry, read)
    last_spot = next((D(c["run"]["spot"]) for c in reversed(cycles) if c["run"] is not None), None)
    rec.update({"lot_size": lot, "charge_rates_read_on": rate_dates, "grid_points": len(cycles),
                "grid_points_without_run": sum(1 for c in cycles if c["run"] is None),
                "spot_change_pct_entry_to_last_run": round((last_spot - spot) / spot * 100, 2) if last_spot is not None else None})
    legs = H.spread_legs(expiry, pick)
    for pname, harvest_at in X1.POLICIES.items():
        policy = {"entry_from": X1.ist(d0, X1.ENTRY_AT), "entry_until": X1.ist(d0, X1.ENTRY_UNTIL), "harvest_at": harvest_at,
                  "risk_at": X1.RISK_AT, "exit_at": X1.ist(dx, X1.EXIT_AT), "last_exit": X1.ist(dx, X1.LAST_EXIT)}
        for slip in X1.SLIPS:
            r = H.simulate(legs, cycles, policy, slip)
            a = {"short": pick["short"], "long": pick["long"], "width": pick["width"], "status": r["status"], "entry_ts": r["entry_ts"],
                 "exit_ts": r["exit_ts"], "exit_reason": r["exit_reason"], "credit": r["credit"], "cost": r["cost"], "pnl_points": r["pnl"],
                 "worst_cost": r["worst_cost"], "cycles_held": r["cycles_held"], "cycles_no_run": r["cycles_no_run"],
                 "cycles_no_quote": r["cycles_no_quote"]}
            if r["status"] == "CLOSED":
                ch = H.charges(H.position_orders(legs, r["entry_quotes"], r["exit_quotes"], slip), rates, lot, RS.EXCHANGE[symbol])
                risk = H.max_loss(pick, r["credit"])
                a.update({"charges_rupees": ch["total"], "pnl_rupees_after_charges": r["pnl"] * lot - ch["total"], "max_loss_rupees": risk * lot,
                          "pnl_share_of_max_loss": round((r["pnl"] * lot - ch["total"]) / (risk * lot), 4) if risk > 0 else None})
            rec["arms"][f"CONTROL-{pname}-slip{slip}"] = a
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=sorted(RS.EXCHANGE))
    ap.add_argument("--out", default=os.path.join(ENGINE, "runtime", "x1_put_wall"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"X1c-{a.symbol}.jsonl")
    recs = [run_cycle(a.symbol, expiry, days, RS.psql_json) for expiry, days in cycles_of(a.symbol, RS.psql_json)]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in recs:
            f.write(json.dumps(r, default=str, sort_keys=True) + "\n")
    print(f"X1c {VERSION} {a.symbol}: {len(recs)} cycles; file {path}")
    for r in recs:
        print(f"{r['symbol']} expiry {r['expiry']} entry {r['entry_day']} ({r['days_to_expiry_at_entry']}d, {r['session_days']} sessions) "
              f"status {r['status']} spot move {r.get('spot_change_pct_entry_to_last_run')}%")
        for name, x in r["arms"].items():
            if name.endswith("slip0.05"):
                print(f"  {name:22s} {x['short']}/{x['long']} {x['status']:12s} credit {x['credit']} exit {x['exit_reason']} "
                      f"{str(x['exit_ts'])[5:16]} pnl Rs {x.get('pnl_rupees_after_charges')} share {x.get('pnl_share_of_max_loss')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
