#!/usr/bin/env python3
"""run_pa1b_protect.py: PA-1b, "protect the loser, keep the winner". Replay only, read-only.

Registered before the first run in claude/meridian_trade_experiment_register (2026-12-14, addendum 4). Rule accepted
by the operator 2026-12-14 08:34 IST, before any timeline was read. Exploratory: every week here has been used.

    ( ulimit -v 700000; python3 run_pa1b_protect.py --symbol NIFTY )

Positions: every PA-1 entry point (4, 3, 2, 1 sessions left) of every weekly cycle, two strike methods: WALL (first
listed strike below the stored put wall, known by the run) and DELTA-0.30 (absolute own put delta nearest 0.30).
One lot, width 1 % of spot, entry at the PA-1 decision run, planned close 14:30 on expiry day, slippage one tick.

Warning signs W1..W4 and the trigger: merdian_compute.situations.protect (rule PROTECT-1).
Policies on the same positions:
  BASE          hold; risk exit at twice the credit
  HARVEST       close at half the credit (for reference)
  DEF-EXIT      BASE plus: close at the cycle after the trigger (2 of 4 signs on two consecutive cycles)
  DEF-EXIT-k1 / -k3   the same with 1 of 4 and 3 of 4 (sensitivity only)
  DEF-HEDGE     BASE plus one extra lot of the long put, bought after the trigger and sold with the spread
  STATE-EXIT    harvest at half the credit only on a cycle with at least one sign on; close after the trigger
  STATE-HEDGE   the same harvest gate; the hedge overlay in place of the close

V2 net gamma is HISTORICALLY RECONSTRUCTED (rule v2-1.2-gss), not emitted at the time; it is joined by run id to the
chain run of the cycle. W1 and W2 use the wall known at entry; a position with no stored wall has both unknown.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import date, time, timedelta
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import replay_situations as RS  # noqa: E402
import run_pa1_premium as PA  # noqa: E402
import run_x1_put_wall as X1  # noqa: E402
import run_x4_x3 as X4  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations import protect as P  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "PA1B-v2"
SLIP = D("0.05")
K_PRIMARY, K_SENS = 2, (1, 3)
METHODS = ("WALL", "DELTA-0.30")
CASES = {("NIFTY", "2026-10-07"), ("NIFTY", "2026-10-08"), ("SENSEX", "2026-11-13"), ("SENSEX", "2026-11-18")}
POLICIES = ("BASE", "HARVEST", "DEF-EXIT", "DEF-HEDGE", "STATE-EXIT", "STATE-HEDGE", "DEF-EXIT-k1", "DEF-EXIT-k3")


CALL_BAND = "0.01"          # calls are kept only within 1 % of spot: they are needed for the forward and nothing else
_STRIKES: dict = {}          # one Decimal object per strike value


def day_data(symbol: str, day: date, expiry: str, read) -> list:
    """Every grid cycle of one day: [{"cycle_ts", "run": None | run}] (rule G-1).

    v2 (S110, 14 Dec): the first version kept every column of every row and ran out of the 700 MB cap on its first
    cycle. Kept now, per run: EVERY put of the expiry (legs, wall OI, the W4 basket, the IV strike) and the calls
    within 1 % of spot (the forward), each as bid, ask and oi only. Nothing the rule PROTECT-1 reads is dropped.
    """
    lo, hi = X1.ist(day, time(9, 0)).isoformat(), X1.ist(day, time(16, 0)).isoformat()
    scope = f"symbol = '{symbol}' and expiry_date = '{expiry}' and ts >= '{lo}' and ts < '{hi}'"
    heads = read(f"select run_id::text as run_id, ts, max(spot) as spot from public.option_chain_snapshots where {scope} group by 1, 2")
    runs = {h["run_id"]: {"run_id": h["run_id"], "run_ts": RS.ts(h["ts"]), "expiry": expiry, "spot": h["spot"], "rows": {}} for h in heads}
    rows = read("select run_id::text as run_id, strike, option_type, bid, ask, oi from public.option_chain_snapshots "
                f"where {scope} and (option_type = 'PE' or abs(strike - spot) <= spot * {CALL_BAND})")
    for r in rows:
        k = _STRIKES.setdefault(r["strike"], D(r["strike"]))
        runs[r["run_id"]]["rows"][(k, "PE" if r["option_type"] == "PE" else "CE")] = {"bid": r["bid"], "ask": r["ask"], "oi": r["oi"]}
    del rows
    by_point = {}
    for x in sorted(runs.values(), key=lambda x: x["run_ts"]):
        by_point.setdefault(RS.grid_point(x["run_ts"]), x)
    out, t = [], X1.ist(day, time(9, 15))
    while t <= X1.ist(day, time(15, 40)):
        out.append({"cycle_ts": t, "run": by_point.get(t)})
        t += timedelta(minutes=5)
    return out


def v2_of(symbol: str, day: date, expiry: str, read) -> dict:
    """{run_id: {'net', 'absnet'}} over the strikes inside the 5 % band (historically reconstructed V2)."""
    lo, hi = X1.ist(day, time(9, 0)).isoformat(), X1.ist(day, time(16, 0)).isoformat()
    rows = read("select run_id::text as run_id, sum(net_cr) as net, sum(abs(net_cr)) as absnet from public.gex_strike_v2 "
                f"where symbol = '{symbol}' and expiry_date = '{expiry}' and ts >= '{lo}' and ts < '{hi}' and in_band group by 1")
    return {r["run_id"]: r for r in rows}


def previous_day(symbol: str, expiry: str, first: date, closed: list, read):
    """The last session before `first` on which this expiry has chain rows and the market was not closed."""
    lo = X1.ist(first - timedelta(days=10), time(0, 0)).isoformat()
    rows = read("select distinct (ts at time zone 'Asia/Kolkata')::date::text as d from public.option_chain_snapshots "
                f"where symbol = '{symbol}' and expiry_date = '{expiry}' and ts >= '{lo}' and ts < '{X1.ist(first, time(0, 0)).isoformat()}'")
    days = sorted(date.fromisoformat(r["d"]) for r in rows if r["d"] not in (closed or []))
    return days[-1] if days else None


def cycle_signs(days: list, data: dict, v2: dict, prev_of: dict, wall, stop) -> tuple:
    """(cycles from the first of `days` to the last, sign row per cycle). Signs use the cycle's run and the previous session."""
    cycles, rows = [], []
    for d in days:
        prev = data.get(prev_of.get(d)) or []
        prev_at = {c["cycle_ts"].time(): c["run"] for c in prev}
        prev_last = next((c["run"] for c in reversed(prev) if c["run"] is not None), None)
        for c in data[d]:
            run = c["run"]
            cycles.append(c)
            rows.append(P.signs(run, prev_at.get(c["cycle_ts"].time()), prev_last,
                                v2.get(run["run_id"]) if run is not None else None, wall, stop))
    return cycles, rows


def policy(entry_ts, day: date, expiry_day: date, harvest: bool, signal: bool = False, gate: bool = False) -> dict:
    return {"entry_from": entry_ts, "entry_until": X1.ist(day, X1.ENTRY_UNTIL), "harvest_at": X1.HARVEST_AT if harvest else None,
            "risk_at": X1.RISK_AT, "exit_at": X1.ist(expiry_day, X1.EXIT_AT), "last_exit": X1.ist(expiry_day, X1.LAST_EXIT),
            "signal_exit": signal, "harvest_gate": gate}


def rupees(symbol: str, legs: list, r: dict, lot: int, rates: dict, hedge: dict = None):
    """Result in rupees after charges, or None when the position did not close. The hedge adds its own two orders."""
    if r["status"] != "CLOSED":
        return None
    orders = H.position_orders(legs, r["entry_quotes"], r["exit_quotes"], SLIP)
    pnl = r["pnl"]
    if hedge is not None and hedge["status"] == "HEDGED":
        orders += [{"side": "BUY", "price": hedge["buy"], "lots": 1}, {"side": "SELL", "price": hedge["sell"], "lots": 1}]
        pnl += hedge["pnl"]
    return pnl * lot - H.charges(orders, rates, lot, RS.EXCHANGE[symbol])["total"]


def run_position(symbol: str, expiry: str, days: list, method: str, pick: dict, entry_ts, wall, data: dict, v2: dict,
                 prev_of: dict, stop, lot: int, rates: dict) -> dict:
    d0, dx = entry_ts.date(), date.fromisoformat(expiry)
    held = [d for d in days if d >= d0]
    legs = H.spread_legs(expiry, pick)
    cycles, sign_rows = cycle_signs(held, data, v2, prev_of, wall, stop)
    flagged = {k: P.flag_cycles(cycles, sign_rows, entry_ts, k) for k in (K_PRIMARY,) + K_SENS}
    f2 = flagged[K_PRIMARY]

    def sim(cy, **kw):
        return H.simulate(legs, cy, policy(entry_ts, d0, dx, **kw), SLIP)
    base, state = sim(f2, harvest=False), sim(f2, harvest=True, gate=True)
    res = {"BASE": (base, None), "HARVEST": (sim(f2, harvest=True), None),
           "DEF-EXIT": (sim(f2, harvest=False, signal=True), None),
           "DEF-HEDGE": (base, P.hedge_overlay(f2, base, legs[1], SLIP)),
           "STATE-EXIT": (sim(f2, harvest=True, gate=True, signal=True), None),
           "STATE-HEDGE": (state, P.hedge_overlay(f2, state, legs[1], SLIP))}
    for k in K_SENS:
        res[f"DEF-EXIT-k{k}"] = (sim(flagged[k], harvest=False, signal=True), None)
    arms = {}
    for name, (r, hedge) in res.items():
        arms[name] = {"status": r["status"], "exit_reason": r["exit_reason"], "exit_ts": r["exit_ts"], "signal_ts": r["signal_ts"],
                      "credit": r["credit"], "pnl_points": r["pnl"], "worst_cost": r["worst_cost"],
                      "rupees": rupees(symbol, legs, r, lot, rates, hedge),
                      "hedge": None if hedge is None else {k: hedge[k] for k in ("status", "signal_ts", "buy_ts", "buy", "sell", "pnl")}}
    first_sig = next((c["cycle_ts"] for c in f2 if c.get("exit_signal")), None)
    held_signs = [s for c, s in zip(cycles, sign_rows) if s is not None and c["cycle_ts"] >= entry_ts]
    return {"symbol": symbol, "expiry": expiry, "method": method, "entry_ts": entry_ts, "sessions_left": len(held) - 1,
            "short": pick["short"], "long": pick["long"], "wall_at_entry": wall, "lot": lot, "arms": arms, "first_trigger_ts": first_sig,
            "sign_cycles": {k: sum(1 for s in held_signs if s[k] is True) for k in P.SIGNS},
            "sign_unknown": {k: sum(1 for s in held_signs if k in s["unknown"]) for k in P.SIGNS},
            "cycles_with_run": len(held_signs), "_timeline": (cycles, sign_rows, legs, base)}


def timeline(pos: dict) -> list:
    """One line per half hour (and the first trigger cycle) for a case study. Description only."""
    cycles, sign_rows, legs, base = pos["_timeline"]
    credit, wall, out = base.get("credit_quoted"), pos["wall_at_entry"], []
    for c, s in zip(cycles, sign_rows):
        t = c["cycle_ts"]
        if s is None or t < pos["entry_ts"] or not (t.minute in (15, 45) or t == pos["first_trigger_ts"]):
            continue
        run = c["run"]
        q = H.leg_quotes(legs, run)
        cost = H.close_cost(q) if q else None
        oi = run["rows"].get((wall, "PE"), {}).get("oi") if wall is not None else None
        out.append({"ts": t, "spot": D(run["spot"]), "spot_minus_wall": (D(run["spot"]) - wall) if wall is not None else None,
                    "oi_at_wall": oi, "cost_x_credit": (cost / credit) if cost is not None and credit else None,
                    "iv_now": s["w4"]["iv_now"], "iv_prev": s["w4"]["iv_prev"], "basket_oi_now": s["w4"]["oi_now"],
                    "basket_oi_prev": s["w4"]["oi_prev"], "signs": "".join(k[1] if s[k] is True else ("?" if s[k] is None else ".") for k in P.SIGNS),
                    "count": s["count"], "trigger": t == pos["first_trigger_ts"]})
    return out


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items() if k != "_timeline"}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, Decimal):
        return str(x)
    if hasattr(x, "isoformat"):
        return x.isoformat()
    return x


def table(positions: list) -> list:
    """Per method and policy: totals and, against BASE, what the policy saved and what it cost."""
    out = []
    for m in METHODS:
        ps = [p for p in positions if p["method"] == m and p["arms"]["BASE"]["rupees"] is not None]
        for name in POLICIES:
            rows = [{"base": p["arms"]["BASE"]["rupees"], "policy": p["arms"][name]["rupees"],
                     "fired": (p["arms"][name]["signal_ts"] is not None) or bool(p["arms"][name]["hedge"] and p["arms"][name]["hedge"]["status"] == "HEDGED")}
                    for p in ps if p["arms"][name]["rupees"] is not None]
            c = P.compare(rows)
            vals = [r["policy"] for r in rows]
            out.append({"method": m, "policy": name, **c, "wins": sum(1 for v in vals if v > 0), "worst": min(vals) if vals else None})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    ap.add_argument("--out", default=os.path.join(ENGINE, "runtime", "x1_put_wall"))
    a = ap.parse_args()
    small = {}

    def read(sql):                       # small reads are memoised; day data is held per cycle only
        if sql not in small:
            small[sql] = RS.psql_json(sql)
        return small[sql]
    cycles, closed_n = X4.cycles_of(a.symbol, read)
    closed = X4.closed_days(read) or []
    positions, skipped = [], Counter()
    for expiry, days in cycles:
        stop = PA.stop_ts(a.symbol, expiry, read)
        lot, rates, _ = X1.reference_tables(a.symbol, expiry, read)
        before = previous_day(a.symbol, expiry, days[0], closed, read)
        prev_of = {d: (days[i - 1] if i else before) for i, d in enumerate(days)}
        data = {d: day_data(a.symbol, d, expiry, RS.psql_json) for d in days + ([before] if before else [])}
        v2 = {}
        for d in days:
            v2.update(v2_of(a.symbol, d, expiry, RS.psql_json))
        for left in PA.SESSIONS_LEFT:
            e = PA.run_entry(a.symbol, expiry, days, left, stop, read)
            if e["status"] != "OK":
                skipped[e["status"]] += 1
                continue
            for m in METHODS:
                x = e["methods"].get(m, {})
                if x.get("short") is None or x.get("status") != "OK":
                    skipped[f"{m}:{x.get('status')}"] += 1
                    continue
                pick = {"short": x["short"], "long": x["long"], "width": x["width"]}
                positions.append(run_position(a.symbol, expiry, days, m, pick, e["cycle_ts"], e["wall"], data, v2, prev_of, stop, lot, rates))
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"PA1B-{a.symbol}.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for p in positions:
            f.write(json.dumps(jsonable({"version": VERSION, "rule": P.RULE, **p, "timeline": timeline(p)})) + "\n")
    import resource
    print(f"{VERSION} {a.symbol}: {len(cycles)} cycles, {len(positions)} positions; closed days read: {closed_n}; file {path}; "
          f"peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB")
    print("not run:", dict(skipped))
    print("rupees per lot after charges, one tick. V2 gamma is historically reconstructed.")
    print(f"{'method':<11}{'policy':<13}{'n':>3} {'total':>8} {'wins':>4} {'worst':>7} {'fired':>5} {'onWin':>5} {'onLose':>6} {'lossAvoided':>11} {'profitGivenUp':>13}")
    for r in table(positions):
        print(f"{r['method']:<11}{r['policy']:<13}{r['n']:>3} {r['policy_total']:>8.0f} {r['wins']:>4} {(r['worst'] if r['worst'] is not None else 0):>7.0f} "
              f"{r['fired']:>5} {r['fired_on_winners']:>5} {r['fired_on_losers']:>6} {r['loss_avoided']:>11.0f} {r['profit_given_up']:>13.0f}")
    print("sign-on cycles as a share of held cycles, and unknown share:")
    for m in METHODS:
        ps = [p for p in positions if p["method"] == m]
        tot = sum(p["cycles_with_run"] for p in ps) or 1
        print(f"  {m:<11}" + "  ".join(f"{k} on {sum(p['sign_cycles'][k] for p in ps) / tot * 100:4.1f}% unk {sum(p['sign_unknown'][k] for p in ps) / tot * 100:4.1f}%" for k in P.SIGNS))
    print("positions (BASE | HARVEST | DEF-EXIT | DEF-HEDGE | STATE-EXIT | STATE-HEDGE ; first trigger):")
    for p in positions:
        g = lambda n: f"{p['arms'][n]['rupees']:>7.0f}" if p["arms"][n]["rupees"] is not None else "      -"
        tr = p["first_trigger_ts"].strftime("%m-%d %H:%M") if p["first_trigger_ts"] else "-"
        print(f"  {p['method']:<11}{p['entry_ts'].strftime('%m-%d')} left {p['sessions_left']} exp {p['expiry'][5:]} | {g('BASE')} {p['arms']['BASE']['exit_reason'] or '':<13}| "
              f"{g('HARVEST')} | {g('DEF-EXIT')} | {g('DEF-HEDGE')} | {g('STATE-EXIT')} | {g('STATE-HEDGE')} ; {tr}")
    for p in positions:
        if p["method"] == "WALL" and (a.symbol, p["entry_ts"].date().isoformat()) in CASES:
            print(f"-- timeline {a.symbol} WALL entry {p['entry_ts'].strftime('%m-%d %H:%M')} short {p['short']} wall {p['wall_at_entry']} (signs: 1234 on, . off, ? unknown)")
            for x in timeline(p):
                f = lambda v, s="8.1f": format(float(v), s) if v is not None else "       -"
                print(f"   {x['ts'].strftime('%m-%d %H:%M')} spot {f(x['spot'])} vsWall {f(x['spot_minus_wall'], '7.1f')} oiWall {f(x['oi_at_wall'], '10.0f')} "
                      f"cost/credit {f(x['cost_x_credit'], '5.2f')} iv {f(x['iv_now'], '6.4f')} prev {f(x['iv_prev'], '6.4f')} [{x['signs']}] {x['count']}{' TRIGGER' if x['trigger'] else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
