#!/usr/bin/env python3
"""run_co1_overlay.py: CO-1, a call credit spread sold against a losing put credit spread. Replay only, read-only.

Frozen text: claude/meridian_trade_CO1_call_overlay_experiment_v1.1_FOR_FREEZE_2026-12-15.md (operator freeze
2026-12-15 06:44 IST). Registered before the first run: experiment register, 2026-12-15, addendum 6. Rule OVERLAY-1.
Exploratory: every week here has been used. Nothing here authorises a trade.

    ( ulimit -v 700000; python3 run_co1_overlay.py --symbol NIFTY )

Positions: the put spreads of PA-1b (every PA-1 entry point, methods WALL and DELTA-0.30, one lot, width 1 % of
spot, slippage one tick). Policies on the same positions (merdian_compute.situations.campaign):
  P0 hold    P1 close the puts    P2 keep the puts, sell a call spread    P3 close the puts, sell a call spread
Trigger: the put spread costs 1.5 x its credit to close on two consecutive cycles (primary, "COST"); spot at or
below the short put strike on two consecutive cycles (sensitivity, "SPOT"). The put spread's own stop at 2 x comes
first. Call spread: short call at own absolute delta 0.30 above the forward, width 1 % of spot, harvest at half
its credit, stop at twice; at least 10 % of maximum loss (every result also without that floor).

Section 8 of the frozen text, as built: V2 net gamma (sign and R), the wall known at entry and its distance, the
ATM implied volatility now and at the same time one session earlier, sessions left, the spot move since the put
entry in expected moves and the put's cost over credit are recorded at the action cycle. Corridor and futures
readings are NOT read by this version: no stored value is readable to the read-only role for this window. That is
a gap against section 8 and is stated in the output. SENSEX readings built on open interest are labelled
QUARANTINED (ruling S110-15-3).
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
import run_pa1b_protect as PB  # noqa: E402
import run_x1_put_wall as X1  # noqa: E402
import run_x4_x3 as X4  # noqa: E402
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "CO1-v1"
SLIP = D("0.05")
METHODS = ("WALL", "DELTA-0.30")
TRIGGERS = ("COST", "SPOT")                 # primary, sensitivity
TRIGGER_AT = D("1.5")
CALL_DELTA = 0.30
CALL_HARVEST_AT, CALL_RISK_AT = D("0.5"), D("2")
FLOOR = D("0.10")
BAND = D("0.05")                            # strikes kept: within 5 % of the week's lowest and highest spot
MARGIN_DEC_2026 = {"NIFTY": D("49359"), "SENSEX": D("48445")}     # one spread-lot, operator's readings of 13 Dec 2026
MARGIN_NOTE = "margin is a December 2026 snapshot applied to earlier months; rough, not measured"
_STRIKES: dict = {}


def week_data(symbol: str, days: list, expiry: str, read) -> dict:
    """{day: [{"cycle_ts", "run": None | run}]} (rule G-1) for every day of one weekly cycle.

    Kept per run: bid and ask of every put and call whose strike is within BAND of the week's lowest and highest
    spot. Both legs of every spread this study opens lie inside that band; nothing else is read from the chain.
    """
    heads = {}
    for d in days:
        lo, hi = X1.ist(d, time(9, 0)).isoformat(), X1.ist(d, time(16, 0)).isoformat()
        scope = f"symbol = '{symbol}' and expiry_date = '{expiry}' and ts >= '{lo}' and ts < '{hi}'"
        heads[d] = (scope, read(f"select run_id::text as run_id, ts, max(spot) as spot from public.option_chain_snapshots where {scope} group by 1, 2"))
    spots = [D(h["spot"]) for _, hs in heads.values() for h in hs]
    if not spots:
        return {d: [] for d in days}
    k_lo, k_hi = min(spots) * (1 - BAND), max(spots) * (1 + BAND)
    out = {}
    for d in days:
        scope, hs = heads[d]
        runs = {h["run_id"]: {"run_id": h["run_id"], "run_ts": RS.ts(h["ts"]), "expiry": expiry, "spot": h["spot"], "rows": {}} for h in hs}
        rows = read("select run_id::text as run_id, strike, option_type, bid, ask from public.option_chain_snapshots "
                    f"where {scope} and strike >= {k_lo:.2f} and strike <= {k_hi:.2f}")
        for r in rows:
            k = _STRIKES.setdefault(r["strike"], D(r["strike"]))
            if k_lo <= k <= k_hi and r["run_id"] in runs:
                runs[r["run_id"]]["rows"][(k, "PE" if r["option_type"] == "PE" else "CE")] = {"bid": r["bid"], "ask": r["ask"]}
        del rows
        by_point = {}
        for x in sorted(runs.values(), key=lambda x: x["run_ts"]):
            by_point.setdefault(RS.grid_point(x["run_ts"]), x)
        cyc, t = [], X1.ist(d, time(9, 15))
        while t <= X1.ist(d, time(15, 40)):
            cyc.append({"cycle_ts": t, "run": by_point.get(t)})
            t += timedelta(minutes=5)
        out[d] = cyc
    return out


class Market:
    """Per-run quantities computed once: forward, time, own deltas, the call offer. From each run alone."""

    def __init__(self, expiry: str, stop):
        self.expiry, self.stop = expiry, stop
        self._ft, self._offer, self._delta = {}, {}, {}

    def ft(self, run: dict) -> tuple:
        if run["run_id"] not in self._ft:
            fwd = L.forward(run["rows"], run["spot"])
            self._ft[run["run_id"]] = (fwd["forward"] if fwd else None, L.years_to(run["run_ts"], self.stop))
        return self._ft[run["run_id"]]

    def offer(self, run: dict) -> dict:
        if run["run_id"] not in self._offer:
            F, T = self.ft(run)
            pick = C.pick_call_spread(run["rows"], run["spot"], F, T, CALL_DELTA, X1.WIDTH)
            self._offer[run["run_id"]] = {"pick": pick, "legs": C.call_legs(self.expiry, pick) if pick else None,
                                          "adequacy": C.call_adequacy(pick, run["rows"])}
        return self._offer[run["run_id"]]

    def leg_delta(self, run: dict, leg: dict):
        key = (run["run_id"], leg["strike"], leg["opt_type"])
        if key not in self._delta:
            F, T = self.ft(run)
            row = run["rows"].get((leg["strike"], leg["opt_type"]))
            d = (L.own_delta if leg["opt_type"] == "PE" else L.own_call_delta)(row, F, leg["strike"], T)
            self._delta[key] = None if d is None else (-d["delta"] if leg["opt_type"] == "PE" else d["delta"])
        return self._delta[key]

    def net_delta(self, run: dict, legs: list):
        total = 0.0
        for leg in legs:
            d = self.leg_delta(run, leg)
            if d is None:
                return None
            total += d * leg["lots"] * (-1 if leg["side"] == "SHORT" else 1)
        return total

    def atm_iv(self, run):
        if run is None:
            return None
        F, T = self.ft(run)
        if F is None:
            return None
        puts = [k for (k, typ) in run["rows"] if typ == "PE"]
        if not puts:
            return None
        k = min(puts, key=lambda k: (abs(k - F), k))
        d = L.own_delta(run["rows"].get((k, "PE")), F, k, T)
        return None if d is None else d["iv"]


def rupees(symbol: str, c: dict, lot: int, rates: dict):
    if c["status"] != "CLOSED":
        return None
    return c["pnl"] * lot - H.charges(C.campaign_orders(c, SLIP), rates, lot, RS.EXCHANGE[symbol])["total"]


def spread_rupees(symbol: str, s: dict, lot: int, rates: dict):
    if s["status"] != "CLOSED":
        return None
    orders = H.position_orders(s["legs"], s["entry_quotes"], s["exit_quotes"], SLIP)
    return s["pnl"] * lot - H.charges(orders, rates, lot, RS.EXCHANGE[symbol])["total"]


def arm_record(symbol: str, c: dict, lot: int, rates: dict) -> dict:
    return {"status": c["status"], "rupees": rupees(symbol, c, lot, rates), "qualified": c["qualified"],
            "stopped_first": c["stopped_first"], "trigger_ts": c["trigger_ts"], "action_ts": c["action_ts"],
            "first_call": c["first_call"], "second_call": c["second_call"], "crossed": c["crossed"],
            "low_value_rupees": None if c["low_value"] is None else c["low_value"] * lot, "low_ts": c["low_ts"],
            "peak_risk_rupees": None if c["peak_risk"] is None else c["peak_risk"] * lot,
            "delta_min": c["delta_min"], "delta_max": c["delta_max"],
            "both_sides_open": any(s["kind"] == "PUT" and x["kind"] == "CALL" and s["exit_ts"] is not None
                                   and x["entry_ts"] < s["exit_ts"] for s in c["spreads"] for x in c["spreads"]),
            "spreads": [{"kind": s["kind"], "n": s["n"], "short": s["pick"]["short"], "long": s["pick"]["long"],
                         "entry_ts": s["entry_ts"], "exit_ts": s["exit_ts"], "exit_reason": s["exit_reason"],
                         "credit": s["credit_quoted"], "pnl_points": s["pnl"], "rupees": spread_rupees(symbol, s, lot, rates)}
                        for s in c["spreads"]],
            "events": c["events"]}


def opportunity(symbol: str, e: dict, base: dict, cycles: list, data: dict, days: list, mkt: Market, v2: dict, cfg: dict) -> dict:
    """What was known at the action cycle, and the path from it to expiry-day 14:30. Recorded, never decided on."""
    t = base["action_ts"]
    by_ts = {c["cycle_ts"]: c for c in cycles}
    run = by_ts[t]["run"]
    F, _ = mkt.ft(run)
    em = L.expected_move(run["rows"], F)
    end = next((c["run"] for c in reversed(cycles) if c["cycle_ts"] <= cfg["exit_at"] and c["run"] is not None), None)
    s0, s1 = D(run["spot"]), (D(end["spot"]) if end is not None else None)
    i = days.index(t.date())
    prev_same = next((c["run"] for c in data[days[i - 1]] if c["cycle_ts"].time() == t.time()), None) if i > 0 else None
    g = v2.get(run["run_id"])
    net, absnet = (float(g["net"]), float(g["absnet"])) if g and g.get("net") is not None and g.get("absnet") else (None, None)
    r = (abs(net) / absnet) if absnet else None
    act = next((x for x in base["events"] if x["event"] == "ACTION"), {})
    wall = e["wall"]
    return {"action_ts": t, "s0": s0, "expected_move": em, "s1": s1, "path": C.path_of(s0, em, s1),
            "sessions_left": len(days) - 1 - i, "put_cost_x_credit": act.get("cost_x_credit"),
            "spot_move_in_entry_em": ((s0 - e["spot"]) / e["expected_move"]) if e.get("expected_move") else None,
            "atm_iv": mkt.atm_iv(run), "atm_iv_prev_session": mkt.atm_iv(prev_same),
            "v2_sign": None if r is None or r < 0.05 else ("NEG" if net < 0 else "POS"), "v2_r": r,
            "wall_at_entry": wall, "spot_minus_wall": (s0 - wall) if wall is not None else None,
            "oi_readings": "QUARANTINED" if symbol == "SENSEX" else "AS_STORED",
            "corridor": "NOT_READ", "futures": "NOT_READ"}


def run_position(symbol: str, expiry: str, days: list, method: str, pick: dict, e: dict, data: dict, v2: dict,
                 mkt: Market, lot: int, rates: dict) -> dict:
    d0, dx = e["cycle_ts"].date(), date.fromisoformat(expiry)
    held = [d for d in days if d >= d0]
    cycles = [c for d in held for c in data[d]]
    legs = H.spread_legs(expiry, pick)
    arms, opps = {}, {}
    for trig in TRIGGERS:
        cfg = {"entry_from": e["cycle_ts"], "entry_until": X1.ist(d0, X1.ENTRY_UNTIL), "exit_at": X1.ist(dx, X1.EXIT_AT),
               "last_exit": X1.ist(dx, X1.LAST_EXIT), "expiry_day": dx, "put_risk_at": X1.RISK_AT, "trigger_at": TRIGGER_AT,
               "trigger": trig, "call_harvest_at": CALL_HARVEST_AT, "call_risk_at": CALL_RISK_AT, "floor": None}
        sims = {}
        for pol in ("P0", "P1"):
            sims[(pol, "NA")] = C.simulate_campaign(legs, pick, cycles, cfg, pol, mkt.offer, SLIP, mkt.net_delta)
        for floor, tag in ((FLOOR, "FLOOR"), (None, "NOFLOOR")):
            for pol in ("P2", "P3"):
                sims[(pol, tag)] = C.simulate_campaign(legs, pick, cycles, {**cfg, "floor": floor}, pol, mkt.offer, SLIP, mkt.net_delta)
        base = sims[("P0", "NA")]
        for (pol, tag), c in sims.items():
            arms[f"{trig}|{pol}|{tag}"] = arm_record(symbol, c, lot, rates)
        opps[trig] = opportunity(symbol, e, base, cycles, data, held, mkt, v2, cfg) if base["qualified"] else None
        put = next((s for s in base["spreads"] if s["kind"] == "PUT"), None)
        arms[f"{trig}|P0|NA"]["put_exit_reason"] = put["exit_reason"] if put else None
    return {"symbol": symbol, "expiry": expiry, "method": method, "entry_ts": e["cycle_ts"], "sessions_left": len(held) - 1,
            "short": pick["short"], "long": pick["long"], "lot": lot, "arms": arms, "opportunity": opps}


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, Decimal):
        return str(x)
    if hasattr(x, "isoformat"):
        return x.isoformat()
    return x


# ------------------------------------------------------------------ tables (pure; tested offline)
def arm(p: dict, trig: str, pol: str, floor: bool = True) -> dict:
    return p["arms"][f"{trig}|{pol}|{'NA' if pol in ('P0', 'P1') else ('FLOOR' if floor else 'NOFLOOR')}"]


def totals(positions: list, trig: str, floor: bool) -> list:
    """Full cohort: per method and policy, the positions that closed under ALL four policies."""
    out = []
    for m in METHODS:
        ps = [p for p in positions if p["method"] == m and all(arm(p, trig, x, floor)["rupees"] is not None for x in C.POLICIES)]
        for pol in C.POLICIES:
            vals = [v for v in (arm(p, trig, pol, floor)["rupees"] for p in ps) if v is not None]
            out.append({"method": m, "policy": pol, "n": len(vals), "total": sum(vals, D(0)), "wins": sum(1 for v in vals if v > 0),
                        "worst": min(vals) if vals else None,
                        "worst_low": min((arm(p, trig, pol, floor)["low_value_rupees"] for p in ps), default=None),
                        "mean_peak_risk": (sum((arm(p, trig, pol, floor)["peak_risk_rupees"] for p in ps), D(0)) / len(ps)) if ps else None,
                        "both_sides": sum(1 for p in ps if arm(p, trig, pol, floor)["both_sides_open"])})
    return out


def counts(positions: list, trig: str) -> list:
    out = []
    for m in METHODS:
        ps = [p for p in positions if p["method"] == m]
        c = Counter()
        for p in ps:
            p0, p2 = arm(p, trig, "P0"), arm(p, trig, "P2", True)
            c["positions"] += 1
            c["stopped_first"] += p0["stopped_first"]
            c["qualified"] += p0["qualified"]
            for key, a in (("first", p2["first_call"]), ("second", p2["second_call"])):
                if a is not None:
                    c[f"{key}_{a['status'].lower()}" + ("" if a["status"] == "TAKEN" else f":{a['reason']}")] += 1
            c["crossed"] += p2["crossed"]
        out.append({"method": m, **dict(c)})
    return out


PAIRS = (("P2", "P0"), ("P3", "P1"), ("P2", "P3"), ("P1", "P0"))


def paired(positions: list, trig: str, floor: bool) -> list:
    """On trigger-qualified opportunities only: a - b per position, in total and by path."""
    out = []
    for m in METHODS:
        qs = [p for p in positions if p["method"] == m and arm(p, trig, "P0")["qualified"]]
        for a, b in PAIRS:
            for path in ("ALL", "A", "B", "C", None):
                rows = [arm(p, trig, a, floor)["rupees"] - arm(p, trig, b, floor)["rupees"] for p in qs
                        if (path == "ALL" or (p["opportunity"][trig] or {}).get("path") == path)
                        and arm(p, trig, a, floor)["rupees"] is not None and arm(p, trig, b, floor)["rupees"] is not None]
                if path in ("ALL",) or rows:
                    out.append({"method": m, "pair": f"{a}-{b}", "path": path if path is not None else "UNKNOWN", "n": len(rows),
                                "total": sum(rows, D(0)), "improved": sum(1 for r in rows if r > 0), "worsened": sum(1 for r in rows if r < 0)})
    return out


def expectations(positions: list, trig: str = "COST") -> dict:
    """The four measures stated before any run (frozen text, section 11). Numbers only; the verdict is the reader's."""
    risk = [p for p in positions if arm(p, trig, "P0").get("put_exit_reason") == "RISK_EXIT"]
    e1 = sum(1 for p in risk if (arm(p, trig, "P2", True)["first_call"] or {}).get("status") == "TAKEN")
    e2 = []
    for row in totals(positions, trig, True):
        if row["policy"] in ("P1", "P2"):
            e2.append((row["method"], row["policy"], row["total"]))
    by = {}
    for m, pol, t in e2:
        by.setdefault(m, {})[pol] = t
    firsts = [s for p in positions for s in arm(p, trig, "P2", True)["spreads"] if s["kind"] == "CALL" and s["n"] == 1 and s["rupees"] is not None]
    proposed = [p for p in positions if (arm(p, trig, "P2", False)["first_call"] or {}).get("status") == "TAKEN"]
    refused = sum(1 for p in proposed if (arm(p, trig, "P2", True)["first_call"] or {}).get("reason") == "BELOW_FLOOR")
    return {"e1_risk_exit_positions": len(risk), "e1_overlay_taken_before_stop": e1,
            "e2_p1_beats_p2": {m: (v.get("P1"), v.get("P2"), (v["P1"] > v["P2"]) if "P1" in v and "P2" in v else None) for m, v in by.items()},
            "e3_first_calls": len(firsts), "e3_first_calls_losing": sum(1 for s in firsts if s["rupees"] < 0),
            "e4_proposed": len(proposed), "e4_refused_by_floor": refused}


def on_margin(row: dict, margin) -> str:
    """Return on the December single-spread margin, per position. A policy that held both sides is NOT MEASURED:
    the one-spread figure is never substituted for a two-sided book (frozen text, section 7)."""
    if row["both_sides"]:
        return "NOT MEASURED"
    return f"{float(row['total'] / (row['n'] * D(margin)) * 100):.2f} %/pos" if row["n"] else "-"


def money(x) -> str:
    return "      -" if x is None else f"{float(x):>8.0f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    ap.add_argument("--out", default=os.path.join(ENGINE, "runtime", "x1_put_wall"))
    a = ap.parse_args()
    small = {}

    def read(sql):
        if sql not in small:
            small[sql] = RS.psql_json(sql)
        return small[sql]
    cycles, closed_n = X4.cycles_of(a.symbol, read)
    positions, skipped = [], Counter()
    for expiry, days in cycles:
        stop = PA.stop_ts(a.symbol, expiry, read)
        lot, rates, _ = X1.reference_tables(a.symbol, expiry, read)
        data = week_data(a.symbol, days, expiry, RS.psql_json)
        v2 = {}
        for d in days:
            v2.update(PB.v2_of(a.symbol, d, expiry, RS.psql_json))
        mkt = Market(expiry, stop)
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
                positions.append(run_position(a.symbol, expiry, days, m, pick, e, data, v2, mkt, lot, rates))
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"CO1-{a.symbol}.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for p in positions:
            f.write(json.dumps(jsonable({"version": VERSION, "rule": C.RULE, **p})) + "\n")
    try:                                  # the resource module exists on the box (Linux), not on Windows
        import resource
        peak = f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB"
    except ImportError:
        peak = "not measured on this platform"
    print(f"{VERSION} {a.symbol}: {len(cycles)} cycles, {len(positions)} positions; closed days read: {closed_n}; file {path}; "
          f"peak memory {peak}")
    print("not run:", dict(skipped))
    print("rupees per lot after charges, one tick. Exploratory: used weeks. Corridor and futures readings: NOT READ in this version.")
    margin = MARGIN_DEC_2026[a.symbol]
    for trig in TRIGGERS:
        print(f"\n===== trigger {trig} ({'primary' if trig == 'COST' else 'sensitivity'}) =====")
        print("counts:")
        for r in counts(positions, trig):
            print("  " + r["method"] + ": " + ", ".join(f"{k} {v}" for k, v in r.items() if k != "method"))
        for floor in (True, False):
            print(f"full cohort, call floor {'10 %' if floor else 'OFF'} (positions closed under all four policies):")
            print(f"  {'method':<11}{'pol':<4}{'n':>3} {'total':>8} {'wins':>4} {'worst':>8} {'lowest':>8} {'peakRisk':>8} {'on Dec margin':>14}")
            for r in totals(positions, trig, floor):
                ret = on_margin(r, margin)
                print(f"  {r['method']:<11}{r['policy']:<4}{r['n']:>3} {money(r['total'])} {r['wins']:>4} {money(r['worst'])} {money(r['worst_low'])} "
                      f"{money(r['mean_peak_risk'])} {ret:>14}")
        print(f"  ({MARGIN_NOTE}; P2 holds both sides, whose combined margin is NOT MEASURED)")
        print("paired differences on trigger-qualified opportunities, call floor 10 % (path A down, B rebound, C between):")
        for r in paired(positions, trig, True):
            print(f"  {r['method']:<11}{r['pair']:<6}{r['path']:<8}n {r['n']:>3} total {money(r['total'])} improved {r['improved']:>3} worsened {r['worsened']:>3}")
    ex = expectations(positions)
    print("\nthe four measures stated before the run (primary trigger, floor 10 %):")
    print(f"  1. positions ending in the put risk exit under P0: {ex['e1_risk_exit_positions']}; overlay taken before the stop: {ex['e1_overlay_taken_before_stop']}")
    for m, (p1, p2, beats) in ex["e2_p1_beats_p2"].items():
        print(f"  2. {m}: P1 total {money(p1)}  P2 total {money(p2)}  P1 beats P2: {beats}")
    print(f"  3. first call spreads closed: {ex['e3_first_calls']}; losing after charges: {ex['e3_first_calls_losing']}")
    print(f"  4. call entries proposed with a positive credit: {ex['e4_proposed']}; refused by the 10 % floor: {ex['e4_refused_by_floor']}")
    print("\nrebound opportunities (path B), primary trigger: entry | action | P0 | P1 | P2 | P3")
    for p in positions:
        o = p["opportunity"]["COST"]
        if o and o["path"] == "B":
            print(f"  {p['method']:<11}{p['entry_ts'].strftime('%m-%d')} exp {p['expiry'][5:]} | {o['action_ts'].strftime('%m-%d %H:%M')} | "
                  + " | ".join(money(arm(p, 'COST', x)['rupees']) for x in C.POLICIES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
