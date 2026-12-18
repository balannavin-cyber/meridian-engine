#!/usr/bin/env python3
"""S1: early-stage loss limits of 25 % and 50 % of the credit, against the existing stop. Read-only.

S110_S1. Frozen text: docs/research/s110/meridian_trade_S1_early_stop_limits_FOR_FREEZE_2026-12-18.md
EXPLORATORY: used weeks, overlapping positions. Nothing here is a trading rule.

Arms, on the unchanged LIFE-1 positions (entries, strikes, lots, planned exit 14:30 on expiry day, costs):
  HOLD  no stop
  S0    close when the price to close is 2.00 x the credit, at any 5-minute checkpoint
  S1a   on the entry date close at 1.25 x the credit (a loss of 25 % of it); from the next session, S0's rule
  S1b   on the entry date close at 1.50 x the credit (a loss of 50 % of it); from the next session, S0's rule

Two stages, so that every arm is computed from one stored set of quotes:
  paths  reads the database once and stores each position's 5-minute quotes. Computes no result.
  eval   reads that file only. No database. May be run again without a new read.

Usage:
  python3 run_s1.py --stage paths --symbol NIFTY
  python3 run_s1.py --stage eval --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from collections import Counter
from datetime import date, datetime
from decimal import Decimal
from statistics import mean, median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "S1-v1"
OUT_DIR = os.path.join(ENGINE, "runtime", "s1")
SLIP = D("0.05")
ARMS = {"HOLD": ST.constant(ST.NO_STOP), "S0": ST.constant("2"), "S1a": ST.early_then("1.25", "2"), "S1b": ST.early_then("1.50", "2")}
GROUPS = (("DELTA-0.30", "PUT"), ("DELTA-0.30", "CALL"), ("WALL", "PUT"))
# Recorded results the run must reproduce (rule 0: a parity claim is a comparison, made here at run time).
LIFE1_HOLD = {"NIFTY": {"PUT": -22563, "CALL": -2151}, "SENSEX": {"PUT": -79461, "CALL": -46947}}      # register addendum 29
PA1B_BASE = {"NIFTY": {"DELTA-0.30": (46, 2863), "WALL": (23, 33623)},                                   # PA-1b result, 14 Dec 2026
             "SENSEX": {"DELTA-0.30": (46, -48994), "WALL": (25, 3621)}}
# SENSEX days with a registered open-interest defect (data_contamination_ranges ids 2 and 6, read 17 Dec 2026).
# The put wall is built from open interest, so a WALL entry on such a day is labelled, not removed.
OI_DEFECT = {"SENSEX": [(date(2026, 9, 25), date(2026, 9, 29)), (date(2026, 11, 16), date(2026, 11, 19))]}
ENTRY_UNTIL, EXIT_AT, LAST_EXIT = (10, 30), (14, 30), (15, 25)       # as run_x1_put_wall (X1, PA-1b)


def r(v, w=9) -> str:
    return f"{'-':>{w}}" if v is None else f"{float(v):>{w},.0f}"


def f(v, w=6, p=2) -> str:
    return f"{'-':>{w}}" if v is None else f"{float(v):>{w}.{p}f}"


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, Decimal):
        return str(x)
    if isinstance(x, (datetime, date)):
        return x.isoformat()
    return x


# ------------------------------------------------------------------ stage "paths" (database; no result)
def build_paths(symbol: str) -> dict:
    import replay_situations as RS
    import run_co1_overlay as CO
    import run_pa1_premium as PA
    import run_x1_put_wall as X1
    import run_x4_x3 as X4
    small = {}

    def read(sql):
        if sql not in small:
            small[sql] = RS.psql_json(sql)
        return small[sql]
    cycles, _closed = X4.cycles_of(symbol, read)
    positions, skipped, rates_out = [], Counter(), None
    for expiry, days in cycles:
        stop = PA.stop_ts(symbol, expiry, read)
        lot, rates, _ = X1.reference_tables(symbol, expiry, read)
        rates_out = [[k[0], k[1], v] for k, v in sorted(rates.items())]
        data = CO.week_data(symbol, days, expiry, RS.psql_json)
        mkt = CO.Market(expiry, stop)
        for left in PA.SESSIONS_LEFT:
            e = PA.run_entry(symbol, expiry, days, left, stop, read)
            if e["status"] != "OK":
                skipped[e["status"]] += 1
                continue
            held = [d for d in days if d >= e["day"]]
            cyc = [c for d in held for c in data[d]]
            wall_ok = e["methods"].get("WALL", {}).get("status") == "OK"

            def add(method, side, legs, pick):
                positions.append({"symbol": symbol, "week": expiry, "method": method, "side": side, "cohort": left,
                                  "short": pick["short"], "long": pick["long"], "width": abs(pick["short"] - pick["long"]),
                                  "lot": lot, "exchange": RS.EXCHANGE[symbol], "entry_ts": e["cycle_ts"], "wall_ok": wall_ok,
                                  "expiry_day": days[-1], "path": ST.path_of(legs, cyc, e["cycle_ts"])})
            for method in ("DELTA-0.30", "WALL"):
                x = e["methods"].get(method, {})
                if x.get("short") is None or x.get("status") != "OK":
                    skipped[f"PUT {method}:{x.get('status')}"] += 1
                    continue
                pick = {"short": x["short"], "long": x["long"], "width": x["width"]}
                add(method, "PUT", H.spread_legs(expiry, pick), pick)
            entry_cyc = next((c for c in data[e["day"]] if c["cycle_ts"] == e["cycle_ts"] and c["run"] is not None), None)
            cp = None
            if entry_cyc is not None:
                F, T = mkt.ft(entry_cyc["run"])
                cp = C.pick_call_spread(entry_cyc["run"]["rows"], entry_cyc["run"]["spot"], F, T, K.TARGET_DELTA, K.WIDTH)
            if cp is None:
                skipped["CALL DELTA-0.30:NO_PICK"] += 1
            else:
                add("DELTA-0.30", "CALL", C.call_legs(expiry, cp), cp)
        del data
    return {"version": VERSION, "symbol": symbol, "weeks": len(cycles), "skipped": dict(skipped), "rates": rates_out, "positions": positions}


# ------------------------------------------------------------------ stage "eval" (file only)
def legs_of(p: dict) -> list:
    pick = {"short": D(p["short"]), "long": D(p["long"])}
    return H.spread_legs(p["week"], pick) if p["side"] == "PUT" else C.call_legs(p["week"], pick)


def evaluate(p: dict, rates: dict) -> dict:
    """Every arm of one position, from its stored quotes. Also S0 by harvest.simulate, for the parity check."""
    legs, cycles = legs_of(p), None
    cycles = ST.cycles_from(legs, p["path"])
    entry = datetime.fromisoformat(p["entry_ts"]) if isinstance(p["entry_ts"], str) else p["entry_ts"]
    xd = date.fromisoformat(p["expiry_day"]) if isinstance(p["expiry_day"], str) else p["expiry_day"]

    def at(d, hm):
        return datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=entry.tzinfo)
    times = (entry, at(entry.date(), ENTRY_UNTIL), at(xd, EXIT_AT), at(xd, LAST_EXIT))
    lot = int(p["lot"])
    out = {"legs": legs, "arms": {}}
    for name, rule in ARMS.items():
        res = ST.staged_stop(legs, cycles, *times, rule, SLIP)
        rupees = None
        if res["status"] == "CLOSED":
            rupees = K.campaign_rupees(legs, res["entry_quotes"], res["exit_quotes"], lot, rates, p["exchange"], SLIP)
        out["arms"][name] = dict(res, rupees=rupees, facts=ST.stop_facts(legs, cycles, res, lot))
    old = H.simulate(legs, cycles, {"entry_from": times[0], "entry_until": times[1], "harvest_at": None, "risk_at": D("2"),
                                    "exit_at": times[2], "last_exit": times[3]}, SLIP)
    new = out["arms"]["S0"]
    out["parity"] = all(old[k] == new[k] for k in ("status", "entry_ts", "exit_ts", "exit_reason", "credit_quoted", "cost_quoted", "pnl"))
    return out


def stats(vals: list) -> dict:
    v = [float(x) for x in vals if x is not None]
    win, lose = [x for x in v if x > 0], [x for x in v if x <= 0]
    return {"n": len(v), "unknown": len(vals) - len(v), "total": sum(v) if v else None, "mean": mean(v) if v else None,
            "median": median(v) if v else None, "wins": len(win), "win_rate": (len(win) / len(v)) if v else None,
            "mean_win": mean(win) if win else None, "mean_loss": mean(lose) if lose else None, "worst": min(v) if v else None}


def week_stats(rows: list, arm: str) -> tuple:
    wk = {}
    for x in rows:
        v = x["ev"]["arms"][arm]["rupees"]
        if v is not None:
            wk[x["p"]["week"]] = wk.get(x["p"]["week"], Decimal(0)) + v
    ordered = [wk[k] for k in sorted(wk)]
    return (min(ordered) if ordered else None, ST.drawdown(ordered) if ordered else None, wk)


def report(symbol: str, store: dict, evs: list) -> dict:
    rows = [{"p": p, "ev": ev} for p, ev in zip(store["positions"], evs)]
    out = {"parity": {}, "tables": {}}
    print(f"{VERSION} {symbol}: {store['weeks']} weeks, {len(rows)} positions from stored quotes (not built: {store['skipped']}).")
    print("EXPLORATORY. Used weeks, overlapping positions; 13 weeks, not independent trades. Rupees, one lot, after costs.")
    print("A stop is a rule about when to close, not a ceiling on the loss. Margin and return on capital: NOT MEASURED.")

    print("\n1. Reconciliation")
    bad = sum(1 for x in rows if not x["ev"]["parity"])
    print(f"   S0 by the new code against the existing ledger code, position by position: {len(rows) - bad} equal, {bad} not equal")
    ok = bad == 0
    for method, side in GROUPS:
        g = [x for x in rows if x["p"]["method"] == method and x["p"]["side"] == side]
        hold = stats([x["ev"]["arms"]["HOLD"]["rupees"] for x in g])
        s0 = stats([x["ev"]["arms"]["S0"]["rupees"] for x in g])
        if method == "DELTA-0.30":
            want = LIFE1_HOLD.get(symbol, {}).get(side)
            got = None if hold["total"] is None else int(round(hold["total"]))
            same = got == want
            ok = ok and same
            print(f"   HOLD, {method} {side}: {got} against LIFE-1 {want}: {'EQUAL' if same else 'NOT EQUAL'}")
        if side == "PUT":
            n_want, want = PA1B_BASE.get(symbol, {}).get(method, (None, None))
            got = None if s0["total"] is None else int(round(s0["total"]))
            same = got == want and s0["n"] == n_want
            ok = ok and same
            print(f"   S0, {method} {side}: {got} on {s0['n']} against PA-1b {want} on {n_want}: {'EQUAL' if same else 'NOT EQUAL'}")
        else:
            print(f"   S0, {method} {side}: no earlier record exists (calls were never run with a stop)")
    out["parity"]["ok"] = ok

    print("\n2. Each arm (after costs)")
    print("   group             arm     n |     total      mean    median | wins  rate  mean win  mean loss     worst | worst week  drawdown | stops: early later at-open")
    for method, side in GROUPS:
        g = [x for x in rows if x["p"]["method"] == method and x["p"]["side"] == side]
        if not g:
            continue
        for arm in ARMS:
            s = stats([x["ev"]["arms"][arm]["rupees"] for x in g])
            ww, dd, _ = week_stats(g, arm)
            fx = [x["ev"]["arms"][arm]["facts"] for x in g if x["ev"]["arms"][arm]["facts"]]
            early = sum(1 for x in g if x["ev"]["arms"][arm]["stage"] == "EARLY")
            later = sum(1 for x in g if x["ev"]["arms"][arm]["stage"] == "LATER")
            out["tables"][f"{method}:{side}:{arm}"] = dict(s, worst_week=None if ww is None else float(ww), drawdown=None if dd is None else float(dd),
                                                             early=early, later=later)
            print(f"   {method + ' ' + side:<17} {arm:<5} {s['n']:>3} | {r(s['total'])} {r(s['mean'])} {r(s['median'])} | {s['wins']:>4} {f(s['win_rate'], 5)} {r(s['mean_win'])} {r(s['mean_loss'], 10)} {r(s['worst'])}"
                  f" | {r(ww, 10)} {r(dd)} | {early:>12} {later:>5} {sum(1 for x in fx if x['at_open']):>7}")

    print("\n3. By sessions left at entry (total after costs; wins of n; early stops)")
    print("   group             left   n |" + "".join(f" {a + ' total':>11} {'wins':>5} {'early':>5} |" for a in ARMS))
    for method, side in GROUPS:
        for left in (4, 3, 2, 1):
            g = [x for x in rows if x["p"]["method"] == method and x["p"]["side"] == side and x["p"]["cohort"] == left]
            if not g:
                continue
            line = f"   {method + ' ' + side:<17} {left:>4} {len(g):>3} |"
            for arm in ARMS:
                s = stats([x["ev"]["arms"][arm]["rupees"] for x in g])
                line += f" {r(s['total'], 11)} {s['wins']:>5} {sum(1 for x in g if x['ev']['arms'][arm]['stage'] == 'EARLY'):>5} |"
            print(line)

    print("\n4. The stops themselves (rupees; overrun = how far past the line the price to close was when the stop was filled)")
    print("   group             arm   stage    n | mean line loss  mean loss at fill  mean overrun  worst overrun | at open  back under the line within 15 min | sold leg  bought leg  cover")
    for method, side in GROUPS:
        g = [x for x in rows if x["p"]["method"] == method and x["p"]["side"] == side]
        for arm in ("S0", "S1a", "S1b"):
            for stage in ("EARLY", "LATER"):
                fx = [x["ev"]["arms"][arm]["facts"] for x in g if x["ev"]["arms"][arm]["stage"] == stage]
                if not fx:
                    continue
                cover = [v["cover"] for v in fx if v["cover"] is not None]
                print(f"   {method + ' ' + side:<17} {arm:<5} {stage:<6} {len(fx):>3} | {r(mean(float(v['intended_loss']) for v in fx), 14)} {r(mean(float(v['gross_loss']) for v in fx), 18)}"
                      f" {f(mean(v['overrun'] for v in fx), 13, 3)} {f(max(v['overrun'] for v in fx), 14, 3)} | {sum(1 for v in fx if v['at_open']):>7} {sum(1 for v in fx if v['brief']):>34} |"
                      f" {r(mean(float(v['sold_leg']) for v in fx), 8)} {r(mean(float(v['bought_leg']) for v in fx), 11)} {f(mean(cover) if cover else None)}")

    print("\n5. What the early stops gave up and saved (positions stopped on the entry date; their results under the other arms)")
    print("   group             arm     n | this arm      HOLD        S0 | HOLD would have won: n  given up | HOLD would have lost: n     saved | S0 would have won: n  S0 would have lost: n")
    for method, side in GROUPS:
        g = [x for x in rows if x["p"]["method"] == method and x["p"]["side"] == side]
        for arm in ("S1a", "S1b"):
            st = [x for x in g if x["ev"]["arms"][arm]["stage"] == "EARLY" and x["ev"]["arms"]["HOLD"]["rupees"] is not None
                  and x["ev"]["arms"]["S0"]["rupees"] is not None]
            if not st:
                print(f"   {method + ' ' + side:<17} {arm:<5} {0:>3} |")
                continue
            a = [x["ev"]["arms"][arm]["rupees"] for x in st]
            h = [x["ev"]["arms"]["HOLD"]["rupees"] for x in st]
            s0 = [x["ev"]["arms"]["S0"]["rupees"] for x in st]
            won = [(av, hv) for av, hv in zip(a, h) if hv > 0]
            lost = [(av, hv) for av, hv in zip(a, h) if hv <= 0]
            out["tables"][f"early:{method}:{side}:{arm}"] = {"n": len(st), "hold_won": len(won), "hold_lost": len(lost)}
            print(f"   {method + ' ' + side:<17} {arm:<5} {len(st):>3} | {r(sum(a))} {r(sum(h))} {r(sum(s0))} | {len(won):>22} {r(sum(hv - av for av, hv in won))} |"
                  f" {len(lost):>23} {r(sum(av - hv for av, hv in lost))} | {sum(1 for v in s0 if v > 0):>20} {sum(1 for v in s0 if v <= 0):>22}")

    print("\n6. By expiry week (after costs)")
    for method, side in GROUPS:
        g = [x for x in rows if x["p"]["method"] == method and x["p"]["side"] == side]
        if not g:
            continue
        weeks = {arm: week_stats(g, arm)[2] for arm in ARMS}
        print(f"   {method} {side}:  week        " + "".join(f"{a:>10}" for a in ARMS))
        for wk in sorted({k for d in weeks.values() for k in d}):
            print(f"   {'':<17} {wk}  " + "".join(r(weeks[a].get(wk), 10) for a in ARMS))

    g = [x for x in rows if x["p"]["method"] == "WALL"]
    defect = [x for x in g if any(lo <= datetime.fromisoformat(str(x["p"]["entry_ts"])).date() <= hi for lo, hi in OI_DEFECT.get(symbol, []))]
    print(f"\nWALL entries made on a day with a registered open-interest defect: {len(defect)} of {len(g)} (labelled, not removed).")
    print(f"DELTA-0.30 puts entered where a wall trade also existed: {sum(1 for x in rows if x['p']['method'] == 'DELTA-0.30' and x['p']['side'] == 'PUT' and x['p']['wall_ok'])} "
          f"of {sum(1 for x in rows if x['p']['method'] == 'DELTA-0.30' and x['p']['side'] == 'PUT')} (flag wall_ok in the ledger).")
    return out


def ledger_rows(store: dict, evs: list) -> list:
    out = []
    for n, (p, ev) in enumerate(zip(store["positions"], evs)):
        for arm, a in ev["arms"].items():
            fx = a["facts"] or {}
            out.append({"pos": n, "symbol": p["symbol"], "week": p["week"], "method": p["method"], "side": p["side"], "cohort": p["cohort"],
                        "short": p["short"], "long": p["long"], "lot": p["lot"], "wall_ok": p["wall_ok"], "arm": arm,
                        "status": a["status"], "entry_ts": a["entry_ts"], "exit_ts": a["exit_ts"], "exit_reason": a["exit_reason"],
                        "stage": a["stage"], "multiple": a["multiple"], "credit_quoted": a["credit_quoted"], "cost_quoted": a["cost_quoted"],
                        "pnl_points": a["pnl"], "rupees": a["rupees"], "line": fx.get("line"), "overrun": fx.get("overrun"),
                        "intended_loss_rs": fx.get("intended_loss"), "gross_loss_rs": fx.get("gross_loss"), "at_open": fx.get("at_open"),
                        "back_under_line": fx.get("brief"), "sold_leg_rs": fx.get("sold_leg"), "bought_leg_rs": fx.get("bought_leg"),
                        "cover": fx.get("cover"), "hold_rupees": ev["arms"]["HOLD"]["rupees"], "s0_rupees": ev["arms"]["S0"]["rupees"]})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=("paths", "eval"))
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    a = ap.parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"S1-paths-{a.symbol}.json")
    if a.stage == "paths":
        store = build_paths(a.symbol)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(jsonable(store), fh)
        ps = store["positions"]
        print(f"{VERSION} paths {a.symbol}: {store['weeks']} weeks; positions stored {len(ps)} "
              f"({dict(Counter(p['method'] + ' ' + p['side'] for p in ps))}); not built: {store['skipped']}; "
              f"quote rows {sum(len(p['path']) for p in ps)}; no result computed. Written {path}")
        return 0
    if not os.path.exists(path):
        raise SystemExit(f"STOP: {path} not found; run --stage paths first.")
    with open(path, encoding="utf-8") as fh:
        store = json.load(fh)
    rates = {(i, e): v for i, e, v in store["rates"]}
    evs = [evaluate(p, rates) for p in store["positions"]]
    out = report(a.symbol, store, evs)
    led = os.path.join(OUT_DIR, f"S1-{a.symbol}-ledger.csv")
    rows = ledger_rows(store, evs)
    with open(led, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        for row in rows:
            w.writerow({k: ("" if v is None else v) for k, v in row.items()})
    print(f"\nwritten {led} ({len(rows)} rows: one for each position and arm)")
    return 0 if out["parity"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
