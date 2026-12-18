#!/usr/bin/env python3
"""S1: the staged stop, its facts and the stored-quote round trip, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  T1  the new stop code differs from the existing ledger code when the multiple is constant (parity, both ways)
  T2  the trigger or the fill is at the wrong side of the quote, or the fill is awarded at the line itself
  T3  the early multiple is applied on the wrong day (after the entry date, or not on it)
  T4  PREFIX PROPERTY (rule 0a): data after the exit changes the exit or its result
  T5  a checkpoint with an unusable quote is tested or filled
  T6  a stop through an overnight gap is not marked as at the open, or its overrun is not reported
  T7  "back under the line" looks beyond three checkpoints or across the session; the legs do not add up
  T8  the stored quotes do not give back the same result as the live cycles
  T9  the drawdown is not the largest fall from a running peak
  T10 the line is set from the credit after slippage; the planned exit outranks a stop; a blank checkpoint is filled
  E1  the runner's eval does not run end to end from a stored file, or mis-states parity
"""
from __future__ import annotations

import contextlib
import importlib
import io
import json
import sys
import types
from datetime import datetime, time
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_carry1 as TC  # noqa: E402  (the synthetic week and its chain)
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402

SRC = (REPO / "merdian_compute" / "situations" / "stops.py").read_text(encoding="utf-8")
D1, D2, D3, IST, SLIP, LOT = TC.D1, TC.D2, TC.D3, TC.IST, TC.SLIP, TC.LOT


def load(src: str):
    importlib.import_module("merdian_compute.situations")
    m = types.ModuleType("merdian_compute.situations.stops_under_test")
    m.__package__ = "merdian_compute.situations"
    exec(compile(src, "stops.py", "exec"), m.__dict__)
    return m


def at(d, hh, mm):
    return datetime(d.year, d.month, d.day, hh, mm, tzinfo=IST)


ENTRY, TIMES = at(D1, 10, 0), (at(D1, 10, 0), at(D1, 10, 30), at(D3, 14, 30), at(D3, 15, 25))


def setup(spot=None, drop=None):
    """(put legs, call legs, all cycles) for a world; the strikes are picked in the calm world so they never move."""
    calm, _ = TC.world()
    run = K.mark_at(calm[D1], ENTRY)["run"]
    F, T = TC.ft(run)
    k = L.select_by_delta(L.put_deltas(run["rows"], F, T, run["spot"]), 0.30)
    pp = H.pick_put_spread(sorted(s for s, typ in run["rows"] if typ == "PE"), run["spot"], k, K.WIDTH, strict=False)
    cp = C.pick_call_spread(run["rows"], run["spot"], F, T, 0.30, K.WIDTH)
    data, _ = TC.world(spot=spot or TC.base_spot, drop=drop)
    return H.spread_legs(TC.EXP, pp), C.call_legs(TC.EXP, cp), [c for d in TC.DAYS for c in data[d]]


def fall(day, t0, t1, pts):
    """The calm path with `pts` taken off between two times of one day."""
    return lambda ts: TC.base_spot(ts) - (pts if ts.date() == day and t0 <= ts.time() <= t1 else 0.0)


def ratio(legs, cycles, day):
    """Highest price to close on `day` after entry, over the quoted credit."""
    q0 = H.leg_quotes(legs, next(c for c in cycles if c["cycle_ts"] == ENTRY)["run"])
    costs = [H.close_cost(H.leg_quotes(legs, c["run"])) for c in cycles if c["cycle_ts"].date() == day and c["cycle_ts"] > ENTRY]
    return float(max(costs) / H.open_credit(q0))


_FOUND: dict = {}


def find(day, t0, t1, lo, hi):
    """A fall, in points, that takes the put spread's price to close into [lo, hi) x credit on that day.
    Depends only on the synthetic week, never on the code under test, so it is worked out once."""
    key = (day, t0, t1, lo, hi)
    if key not in _FOUND:
        for pts in range(10, 600, 5):
            legs, _, cyc = setup(fall(day, t0, t1, pts))
            if lo <= ratio(legs, cyc, day) < hi:
                _FOUND[key] = pts
                break
        else:
            raise AssertionError(f"no fall gives a ratio in [{lo}, {hi})")
    return _FOUND[key]


def cells(src=None) -> list:
    ST = load(src or SRC)
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:  # a mutant may crash; that is a caught cell
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def run(legs, cyc, rule):
        return ST.staged_stop(legs, cyc, *TIMES, rule, SLIP)

    def old(legs, cyc, m):
        return H.simulate(legs, cyc, {"entry_from": TIMES[0], "entry_until": TIMES[1], "harvest_at": None, "risk_at": Dec(m),
                                      "exit_at": TIMES[2], "last_exit": TIMES[3]}, SLIP)
    keys = ("status", "entry_ts", "exit_ts", "exit_reason", "credit_quoted", "credit", "cost_quoted", "cost", "pnl")
    big = find(D2, time(11, 0), time(12, 0), 2.2, 3.5)
    mid = find(D1, time(11, 0), time(11, 10), 1.3, 1.45)
    mid2 = find(D1, time(11, 0), time(11, 10), 1.6, 1.9)

    def t1():
        ok = True
        for spot in (None, fall(D2, time(11, 0), time(12, 0), big), fall(D1, time(11, 0), time(11, 10), mid2)):
            pl, cl, cyc = setup(spot)
            for legs in (pl, cl):
                for m in ("2", "1.5", "1e9"):
                    a, b = run(legs, cyc, ST.constant(m)), old(legs, cyc, m)
                    ok = ok and all(a[k] == b[k] for k in keys)
        pl, _, cyc = setup(fall(D2, time(11, 0), time(12, 0), big))
        return ok and run(pl, cyc, ST.constant("2"))["exit_reason"] == "RISK_EXIT" and run(pl, cyc, ST.constant(ST.NO_STOP))["exit_reason"] == "PLANNED_EXIT", \
            "constant multiple equals the existing ledger on calm, shock and dip paths, puts and calls"
    cell("T1", t1)

    def t2():
        pl, _, cyc = setup(fall(D2, time(11, 0), time(12, 0), big))
        x = run(pl, cyc, ST.constant("2"))
        c = next(c for c in cyc if c["cycle_ts"] == x["exit_ts"])
        q = H.leg_quotes(pl, c["run"])
        sa = next(a for leg, b, a in q if leg["side"] == "SHORT")
        lb = next(b for leg, b, a in q if leg["side"] == "LONG")
        before = [H.close_cost(H.leg_quotes(pl, c2["run"])) for c2 in cyc if ENTRY < c2["cycle_ts"] < x["exit_ts"]]
        line = 2 * x["credit_quoted"]
        ok = (time(11, 0) <= x["exit_ts"].time() <= time(12, 0) and x["exit_ts"].date() == D2 and x["cost_quoted"] == sa - lb and x["cost"] == sa - lb + 2 * SLIP and x["cost_quoted"] > line
              and all(v < line for v in before) and x["pnl"] == x["credit"] - x["cost"] and x["multiple"] == 2 and x["stage"] == "LATER")
        return ok, f"filled at the checkpoint's own quote {x['cost_quoted']} (line {line}), not at the line"
    cell("T2", t2)

    def t3():
        pl, _, c1 = setup(fall(D1, time(11, 0), time(11, 10), mid))          # 1.3-1.45 x on the entry date
        _, _, c2 = setup(fall(D2, time(11, 0), time(11, 10), find(D2, time(11, 0), time(11, 10), 1.6, 1.9)))   # 1.6-1.9 x the day after
        a, b, s0 = ST.early_then("1.25", "2"), ST.early_then("1.50", "2"), ST.constant("2")
        ra, rb, r0 = run(pl, c1, a), run(pl, c1, b), run(pl, c1, s0)
        la, lb_, _ = run(pl, c2, a), run(pl, c2, b), run(pl, c2, s0)
        pl2, _, c3 = setup(fall(D1, time(11, 0), time(11, 10), mid2))       # 1.6-1.9 x on the entry date
        ok = (ra["exit_reason"] == "RISK_EXIT" and ra["stage"] == "EARLY" and ra["exit_ts"] == at(D1, 11, 0) and ra["multiple"] == Dec("1.25")
              and rb["exit_reason"] == "PLANNED_EXIT" and r0["exit_reason"] == "PLANNED_EXIT"
              and la["exit_reason"] == "PLANNED_EXIT" and lb_["exit_reason"] == "PLANNED_EXIT"
              and run(pl2, c3, b)["stage"] == "EARLY" and run(pl2, c3, s0)["exit_reason"] == "PLANNED_EXIT")
        return ok, "1.25 and 1.50 bite on the entry date only; the same dip a day later stops neither"
    cell("T3", t3)

    def t4():
        def later(ts):
            base = fall(D1, time(11, 0), time(11, 10), mid)(ts)
            return base - (300.0 if (ts.date(), ts.time()) > (D1, time(11, 0)) else 0.0)
        pl, _, c1 = setup(fall(D1, time(11, 0), time(11, 10), mid))
        _, _, c2 = setup(later)
        a, b = run(pl, c1, ST.early_then("1.25", "2")), run(pl, c2, ST.early_then("1.25", "2"))
        return all(a[k] == b[k] for k in keys) and a["exit_ts"] == at(D1, 11, 0), "the exit and its result do not change with later data"
    cell("T4", t4)

    def t5():
        pl, _, _ = setup()
        short = pl[0]["strike"]
        _, _, cyc = setup(fall(D1, time(11, 0), time(11, 10), mid), drop={(D1, "11:00"): [(short, "PE")]})
        x = run(pl, cyc, ST.early_then("1.25", "2"))
        return x["exit_ts"] == at(D1, 11, 5) and x["exit_reason"] == "RISK_EXIT", f"unusable quote at 11:00: exit at {x['exit_ts'].time()}"
    cell("T5", t5)

    def t6():
        def gap(ts):
            return TC.base_spot(ts) - (float(big) + 200.0 if ts.date() >= D2 else 0.0)
        pl, _, cyc = setup(gap)
        x = run(pl, cyc, ST.constant("2"))
        fx = ST.stop_facts(pl, cyc, x, LOT)
        y = run(pl, setup(fall(D2, time(11, 0), time(12, 0), big))[2], ST.constant("2"))
        fy = ST.stop_facts(pl, setup(fall(D2, time(11, 0), time(12, 0), big))[2], y, LOT)
        ok = (x["exit_ts"] == at(D2, 9, 15) and fx["at_open"] is True and fx["overrun"] > 0.1 and fy["at_open"] is False
              and fx["gross_loss"] == (x["cost_quoted"] - x["credit_quoted"]) * LOT and fx["intended_loss"] == x["credit_quoted"] * LOT
              and abs(fx["overrun"] - float(x["cost_quoted"] / (2 * x["credit_quoted"]) - 1)) < 1e-12)
        return ok, f"gap: stopped at {x['exit_ts'].time()}, overrun {fx['overrun']:.2f}, at open {fx['at_open']}"
    cell("T6", t6)

    def t7():
        pl, _, short_dip = setup(fall(D1, time(11, 0), time(11, 10), mid))          # under the line again at 11:15 (3rd checkpoint after)
        _, _, long_dip = setup(fall(D1, time(11, 0), time(11, 20), mid))            # under the line again at 11:25 (5th)
        rule = ST.early_then("1.25", "2")
        a, b = run(pl, short_dip, rule), run(pl, long_dip, rule)
        fa, fb = ST.stop_facts(pl, short_dip, a, LOT), ST.stop_facts(pl, long_dip, b, LOT)
        legs_ok = fa["sold_leg"] + fa["bought_leg"] == (a["credit_quoted"] - a["cost_quoted"]) * LOT
        ok = (fa["brief"] is True and fb["brief"] is False and fa["checked_after"] == 3 and legs_ok and fa["sold_leg"] < 0 < fa["bought_leg"]
              and 0 < fa["cover"] < 1 and ST.stop_facts(pl, short_dip, run(pl, short_dip, ST.constant("2")), LOT) is None)
        return ok, f"10-minute dip: back under the line {fa['brief']}; 20-minute dip: {fb['brief']}; bought leg covered {fa['cover']:.2f}"
    cell("T7", t7)

    def t8():
        pl, cl, cyc = setup(fall(D2, time(11, 0), time(12, 0), big), drop={(D2, "10:00"): [(setup()[0][0]["strike"], "PE")]})
        cyc[30]["run"] = None
        ok = True
        for legs in (pl, cl):
            stored = json.loads(json.dumps(ST.path_of(legs, cyc, ENTRY), default=str))
            back = ST.cycles_from(legs, stored)
            for rule in (ST.constant("2"), ST.early_then("1.25", "2"), ST.constant(ST.NO_STOP)):
                a, b = run(legs, cyc, rule), run(legs, back, rule)
                ok = ok and all(a[k] == b[k] for k in keys) and len(back) == sum(1 for c in cyc if c["cycle_ts"] >= ENTRY)
        return ok, "stored quotes read back give the same exits and results, puts and calls"
    cell("T8", t8)

    def t10():
        legs = H.spread_legs("2026-09-03", {"short": Dec(100), "long": Dec(90)})

        def cyc(hh, mm, sb, sa, lb, la, d=D1):
            run = None if sb is None else {"expiry": "2026-09-03", "spot": 110, "rows": {(Dec(100), "PE"): {"bid": sb, "ask": sa}, (Dec(90), "PE"): {"bid": lb, "ask": la}}}
            return {"cycle_ts": at(d, hh, mm), "run": run}
        entry = cyc(10, 0, "10.00", "10.10", "4.90", "5.00")                 # quoted credit 5.00, after slippage 4.90
        under = cyc(10, 5, "14.75", "14.85", "4.95", "5.05")                 # price to close 9.90: under 2 x 5.00, over 2 x 4.90
        on = cyc(10, 10, "14.85", "14.95", "4.95", "5.05")                   # 10.00: exactly on the line
        times = (at(D1, 10, 0), at(D1, 10, 30), at(D3, 14, 30), at(D3, 15, 25))
        a = ST.staged_stop(legs, [entry, under, cyc(14, 30, "1.00", "1.10", "0.10", "0.20", D3)], *times, ST.constant("2"), SLIP)
        b = ST.staged_stop(legs, [entry, under, on], *times, ST.constant("2"), SLIP)
        both = ST.staged_stop(legs, [entry, cyc(14, 30, "14.85", "14.95", "4.95", "5.05", D3)], *times, ST.constant("2"), SLIP)
        blank = ST.staged_stop(legs, [entry, cyc(14, 30, None, None, None, None, D3), cyc(14, 35, "1.00", "1.10", "0.10", "0.20", D3)],
                               *times, ST.constant("2"), SLIP)
        late = ST.staged_stop(legs, [entry, cyc(15, 30, "1.00", "1.10", "0.10", "0.20", D3)], *times, ST.constant("2"), SLIP)
        ok = (a["exit_reason"] == "PLANNED_EXIT" and a["credit_quoted"] == Dec("5.00") and a["credit"] == Dec("4.90")
              and b["exit_reason"] == "RISK_EXIT" and b["exit_ts"] == at(D1, 10, 10) and b["cost_quoted"] == Dec("10.00")
              and both["exit_reason"] == "RISK_EXIT" and blank["exit_ts"] == at(D3, 14, 35) and blank["exit_reason"] == "PLANNED_EXIT"
              and late["status"] == "NOT_CLOSABLE")
        return ok, "9.90 against a credit of 5.00 is not a stop, 10.00 is; a stop outranks the planned exit; a blank checkpoint is skipped"
    cell("T10", t10)

    def t9():
        d = ST.drawdown([Dec(5), Dec(-3), Dec(4), Dec(-10), Dec(2), Dec(-1)])
        return d == Dec(-10) and ST.drawdown([Dec(-2), Dec(-3)]) == Dec(-5) and ST.drawdown([Dec(1), Dec(2)]) == 0, f"drawdown {d}"
    cell("T9", t9)

    def e1():
        import run_s1 as R
        saved, R.ST = R.ST, ST
        try:
            pl, cl, cyc = setup(fall(D1, time(11, 0), time(11, 10), mid))
            pos = []
            for method, side, legs in (("DELTA-0.30", "PUT", pl), ("DELTA-0.30", "CALL", cl), ("WALL", "PUT", pl)):
                pos.append({"symbol": "TEST", "week": TC.EXP, "method": method, "side": side, "cohort": 2, "short": legs[0]["strike"],
                            "long": legs[1]["strike"], "width": abs(legs[0]["strike"] - legs[1]["strike"]), "lot": LOT, "exchange": "NSE",
                            "entry_ts": ENTRY, "wall_ok": True, "expiry_day": D3, "path": ST.path_of(legs, cyc, ENTRY)})
            store = json.loads(json.dumps(R.jsonable({"version": "t", "symbol": "TEST", "weeks": 1, "skipped": {}, "positions": pos,
                                                      "rates": [[k[0], k[1], v] for k, v in TC.RATES.items()]})))
            rates = {(i, e): v for i, e, v in store["rates"]}
            evs = [R.evaluate(p, rates) for p in store["positions"]]
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                out = R.report("TEST", store, evs)
            text, led = buf.getvalue(), R.ledger_rows(store, evs)
        finally:
            R.ST = saved
        a = evs[0]["arms"]
        want = K.campaign_rupees(pl, a["S1a"]["entry_quotes"], a["S1a"]["exit_quotes"], LOT, TC.RATES, "NSE", SLIP)
        ok = (all(e["parity"] for e in evs) and a["S1a"]["stage"] == "EARLY" and a["S1b"]["exit_reason"] == "PLANNED_EXIT"
              and a["S0"]["rupees"] == a["HOLD"]["rupees"] and a["S1a"]["rupees"] == want and want < a["HOLD"]["rupees"]
              and out["parity"]["ok"] is False and "3 equal, 0 not equal" in text and len(led) == 12
              and out["tables"]["early:DELTA-0.30:PUT:S1a"] == {"n": 1, "hold_won": 1, "hold_lost": 0}
              and all(k in text for k in ("\n1. ", "\n2. ", "\n3. ", "\n4. ", "\n5. ", "\n6. ")))
        return ok, f"eval from a stored file: S1a stops early at {a['S1a']['rupees']}, HOLD {a['HOLD']['rupees']}; sections 1 to 6 print"
    cell("E1", e1)
    return res


MUTANTS = [
    ("the trigger compares the slipped cost", "        cost = H.close_cost(q)\n        m = multiple", "        cost = H.close_cost(q, Decimal(40))\n        m = multiple", "T1"),
    ("the fill is awarded at the line", "        booked = H.close_cost(q, slip)", "        booked = m * out[\"credit_quoted\"]", "T2"),
    ("the trigger uses the credit after slippage", '        if cost >= m * out["credit_quoted"]:', '        if cost >= m * out["credit"]:', "T10"),
    ("the early multiple also bites after the entry date", "return D(m_early) if t.date() == entry_ts.date() else D(m_late)", "return D(m_early)", "T3"),
    ("the early multiple never bites", "return D(m_early) if t.date() == entry_ts.date() else D(m_late)", "return D(m_late)", "T3"),
    ("the planned exit is tested before the stop", '        if cost >= m * out["credit_quoted"]:\n            reason = "RISK_EXIT"\n        elif t >= exit_at:',
     '        if t >= exit_at:\n            reason = "PLANNED_EXIT"\n        elif cost >= m * out["credit_quoted"]:\n            reason = "RISK_EXIT"\n        elif False:', "T10"),
    ("an unusable checkpoint is filled", "        if q is None:\n            continue\n        cost = H.close_cost(q)",
     "        if q is None:\n            q = out[\"entry_quotes\"]\n        cost = H.close_cost(q)", "T10"),
    ("at-open is true for every stop", '"at_open": bool(same) and same[0]["cycle_ts"] == r["exit_ts"],', '"at_open": bool(same),', "T6"),
    ("the overrun is measured from the credit", '"overrun": float(r["cost_quoted"] / line - 1),', '"overrun": float(r["cost_quoted"] / r["credit_quoted"] - 1),', "T6"),
    ("back-under-the-line looks at the whole session", "if c[\"cycle_ts\"] > r[\"exit_ts\"]][:look]", "if c[\"cycle_ts\"] > r[\"exit_ts\"]]", "T7"),
    ("the bought leg is marked at its ask", 'long_out = next(b for leg, b, a in r["exit_quotes"] if leg["side"] == "LONG")',
     'long_out = next(a for leg, b, a in r["exit_quotes"] if leg["side"] == "LONG")', "T7"),
    ("stored quotes swap bid and ask of the long leg", "s.get(\"bid\"), s.get(\"ask\"), g.get(\"bid\"), g.get(\"ask\"), run.get(\"spot\")])",
     "s.get(\"bid\"), s.get(\"ask\"), g.get(\"ask\"), g.get(\"bid\"), run.get(\"spot\")])", "T8"),
    ("a cycle with no run is dropped from the stored path", "            out.append([c[\"cycle_ts\"].isoformat(), 0, None, None, None, None, None])\n            continue",
     "            continue", "T8"),
    ("the drawdown is the lowest cumulative value", "        worst = min(worst, run - peak)", "        worst = min(worst, run)", "T9"),
]


def main() -> int:
    res = cells()
    for name, ok, note in res:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for name, old, new, cell in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  MUTANT ANCHOR {name}: count {SRC.count(old)}")
            continue
        got = {n: ok for n, ok, _ in cells(SRC.replace(old, new))}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"S1 {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
