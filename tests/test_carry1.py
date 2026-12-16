#!/usr/bin/env python3
"""CARRY-1: the mark ledger, the readings, the outcomes and the result rules, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  K1  the gross liability is taken at the wrong side of the quote
  K2  PREFIX PROPERTY (rule 0a): data after a decision changes a reading or a flag formed at it
  K3  a step ends at the wrong time, or its three parts do not sum to it
  K4  the campaign does not reconcile, or costs are counted more than once at entry and once at exit
  K5  RQ is built from 5-minute changes, or its arithmetic is wrong
  K6  a flag does not come from the fixed cut handed in; the 12-month cut is not the top third's smallest value
  K7  a missing quote is filled in from a later cycle or treated as a result
  K8  a zero or negative stress loss gives a ratio
  K9  puts and calls are pooled where they must be apart; the two indices share a cut
  K10 steps are counted as independent instead of being averaged within the week
  K11 a result word is given that the weeks or the adverse shares do not support
  K12 a policy exits at the wrong decision or the wrong time
  E1  the runner's two reports do not run end to end on a built week, or the campaign does not reconcile there
"""
from __future__ import annotations

import importlib
import math
import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402

SRC = (REPO / "merdian_compute" / "situations" / "carry.py").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))
D1, D2, D3 = date(2026, 9, 1), date(2026, 9, 2), date(2026, 9, 3)
DAYS, EXP = [D1, D2, D3], "2026-09-03"
STOP = datetime(2026, 9, 3, 15, 30, tzinfo=IST)
STRIKES = [Dec(k) for k in range(19000, 21050, 50)]
RATES = {("BROKERAGE_PER_ORDER", "ALL"): Dec("20")}
CUTS = {"carry": {"rq": 1.0, "move": 0.002}, "morning": {"rq": 1.0, "move": 0.002}}
SLIP, LOT = Dec("0.05"), 75


def load(src: str):
    importlib.import_module("merdian_compute.situations")
    m = types.ModuleType("merdian_compute.situations.carry_under_test")
    m.__package__ = "merdian_compute.situations"
    exec(compile(src, "carry.py", "exec"), m.__dict__)
    return m


def base_spot(ts: datetime) -> float:
    k = (ts.hour * 60 + ts.minute) // 5
    return 20000.0 + 12.0 * math.sin(k / 4.0) + 3.0 * ts.day


def chain(spot: float, T: float, sigma: float = 0.15) -> dict:
    rows = {}
    for k in STRIKES:
        for typ, f in (("PE", L.black_put), ("CE", L.black_call)):
            p = f(spot, float(k), T, sigma)
            bid = max(p - 0.05, 0.05)                      # a far strike keeps a one-tick quote, as listed options do
            rows[(k, typ)] = {"bid": f"{bid:.4f}", "ask": f"{bid + 0.10:.4f}"}
    return rows


def world(spot=base_spot, drop=None, no_run=()) -> tuple:
    """(data, spot_pts). drop: {(day, 'HH:MM'): [(strike, typ), ...]} quotes removed; no_run: cycles with no run."""
    data, pts = {}, []
    for d in DAYS:
        cyc, t = [], datetime(d.year, d.month, d.day, 9, 15, tzinfo=IST)
        while t.time() <= time(15, 40):
            s = spot(t)
            pts.append((t, s))
            run = {"run_id": t.isoformat(), "run_ts": t, "expiry": EXP, "spot": Dec(f"{s:.2f}"),
                   "rows": chain(s, L.years_to(t, STOP) or 1e-6)}
            for key in (drop or {}).get((d, t.strftime("%H:%M")), []):
                run["rows"].pop(key, None)
            cyc.append({"cycle_ts": t, "run": None if (d, t.strftime("%H:%M")) in no_run else run})
            t += timedelta(minutes=5)
        data[d] = cyc
    return data, pts


def ft(run):
    fwd = L.forward(run["rows"], run["spot"])
    return (fwd["forward"] if fwd else None, L.years_to(run["run_ts"], STOP))


def positions(K, data, pts, cuts=CUTS, symbol="NIFTY") -> dict:
    cyc = K.mark_at(data[D1], datetime(2026, 9, 1, 10, 0, tzinfo=IST))
    run = cyc["run"]
    F, T = ft(run)
    deltas = L.put_deltas(run["rows"], F, T, run["spot"])
    k = L.select_by_delta(deltas, 0.30)
    puts = sorted(s for s, typ in run["rows"] if typ == "PE")
    pp = H.pick_put_spread(puts, run["spot"], k, K.WIDTH, strict=False)
    cp = C.pick_call_spread(run["rows"], run["spot"], F, T, 0.30, K.WIDTH)
    atm = K.atm_table(DAYS, data, ft)
    meta = {"symbol": symbol, "week": EXP, "left": 2, "lot": LOT, "rates": RATES, "exchange": "NSE"}
    return {"PUT": K.build_position("PUT", H.spread_legs(EXP, pp), pp, cyc, DAYS, data, ft, pts, atm, cuts, meta),
            "CALL": K.build_position("CALL", C.call_legs(EXP, cp), cp, cyc, DAYS, data, ft, pts, atm, cuts, meta)}


def quote(data, d, hhmm, strike, typ):
    c = next(x for x in data[d] if x["cycle_ts"].strftime("%H:%M") == hhmm)
    return Dec(c["run"]["rows"][(strike, typ)]["bid"]), Dec(c["run"]["rows"][(strike, typ)]["ask"])


def rows_of(week, flagged_vals, unflagged_vals, side="PUT", adverse=()):
    out = []
    for flag, vals in ((True, flagged_vals), (False, unflagged_vals)):
        for i, v in enumerate(vals):
            out.append({"week": week, "side": side, "flags": {"RQ": flag}, "dL_w": v, "adverse": (flag, i) in adverse})
    return out


def cells(src=None) -> list:
    K = load(src or SRC)
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:  # a mutant may crash; that is a caught cell
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))
    data, pts = world()
    P = positions(K, data, pts)

    def k1():
        p = P["PUT"]
        s = p["steps"][0]
        sb, sa = quote(data, D1, "14:15", p["short"], "PE")
        lb, la = quote(data, D1, "14:15", p["long"], "PE")
        c = P["CALL"]
        csb, csa = quote(data, D1, "14:15", c["short"], "CE")
        clb, cla = quote(data, D1, "14:15", c["long"], "CE")
        return (s["L"] == sa - lb and c["steps"][0]["L"] == csa - clb and p["short"] > p["long"] and c["short"] < c["long"]), \
            f"put L {s['L']} want {sa - lb}; call L {c['steps'][0]['L']} want {csa - clb}"
    cell("K1", k1)

    def k2():
        def later(ts):
            return base_spot(ts) + (150.0 if (ts.date(), ts.time()) > (D1, time(14, 15)) else 0.0)
        d2_, p2_ = world(spot=later)
        Q = positions(K, d2_, p2_)
        keys = ("L", "rq", "move", "atm_vol", "em_vol", "flags", "ratio", "L_over_W")
        a, b = P["PUT"]["steps"][0], Q["PUT"]["steps"][0]
        same = all(a[k] == b[k] for k in keys) and a["risk"] == b["risk"]
        return same and a["end"]["L"] != b["end"]["L"], f"readings at the first decision unchanged by later data: {same}"
    cell("K2", k2)

    def k3():
        p = P["PUT"]
        s = p["steps"][0]
        o = K.step_outcome(p, s, LOT, RATES, "NSE", SLIP)
        sb, sa = quote(data, D2, "14:15", p["short"], "PE")
        lb, la = quote(data, D2, "14:15", p["long"], "PE")
        parts = o["parts"]["rest"] + o["parts"]["gap"] + o["parts"]["next"]
        ok = (s["end"]["L"] == sa - lb and s["end"]["ts"] == datetime(2026, 9, 2, 14, 15, tzinfo=IST)
              and abs(parts - o["dL_w"]) < 1e-12 and s["close"]["ts"] == datetime(2026, 9, 1, 15, 30, tzinfo=IST)
              and s["open"]["ts"] == datetime(2026, 9, 2, 9, 20, tzinfo=IST) and len(p["steps"]) == 2
              and p["steps"][1]["end"]["ts"] == datetime(2026, 9, 3, 14, 15, tzinfo=IST))
        return ok, f"parts sum {parts:.6f} step {o['dL_w']:.6f}; close {s['close']['ts'].time()} open {s['open']['ts'].time()}"
    cell("K3", k3)

    def k4():
        p = P["PUT"]
        outs = [K.step_outcome(p, s, LOT, RATES, "NSE", SLIP) for s in p["steps"]]
        r = K.reconcile(p, outs)
        ex = p["exits"]["14:30"]
        got = K.campaign_rupees(p["legs"], p["q_open"], ex["q"], LOT, RATES, "NSE", SLIP)
        want = (p["credit"] - ex["L"] - 4 * SLIP) * LOT - 4 * Dec("20")
        hold = K.policy_result(p, "HOLD", outs, LOT, RATES, "NSE", SLIP)
        k0 = K.exec_cost(p["steps"][0]["q"], LOT, RATES, "NSE", SLIP)
        ok = (r["sum_of_segments"] == r["credit_minus_exit"] and got == want and hold["rupees"] == want
              and k0 == 2 * SLIP * LOT + 2 * Dec("20") and outs[0]["dP"] == outs[0]["dL"] * LOT + outs[0]["K0"] - outs[0]["K1"])
        return ok, f"segments {r['sum_of_segments']} vs {r['credit_minus_exit']}; campaign {got} want {want}"
    cell("K4", k4)

    def k5():
        # a 5-minute zig-zag that returns to the same level on every quarter-hour: quarter-hour changes see none of it
        def zig(ts):
            return 20000.0 + (25.0 if ts.minute % 15 == 5 else 0.0) + (40.0 if (ts.hour, ts.minute) >= (13, 30) else 0.0)
        dz, pz = world(spot=zig)
        s = positions(K, dz, pz)["PUT"]["steps"][0]
        want = 40.0 ** 2 / (20040.0 ** 2 * s["atm_vol"] ** 2 * 120 / 525600)
        marks = K.quarter_marks(datetime(2026, 9, 3, 10, 0, tzinfo=IST), D2)
        ok = (abs(s["rq"] - want) < 1e-9 and abs(s["move"] - 40.0 / 20040.0) < 1e-12 and len(marks) == 9
              and marks[0] == datetime(2026, 9, 2, 14, 0, tzinfo=IST) and marks[5] == datetime(2026, 9, 2, 15, 15, tzinfo=IST)
              and marks[6] == datetime(2026, 9, 3, 9, 30, tzinfo=IST))
        return ok, f"RQ {s['rq']:.4f} want {want:.4f}; morning window starts {marks[0].time()}"
    cell("K5", k5)

    def k6():
        lo = positions(K, data, pts, {"carry": {"rq": 0.0, "move": 0.0}, "morning": {"rq": 0.0, "move": 0.0}})["PUT"]["steps"]
        hi = positions(K, data, pts, {"carry": {"rq": 1e9, "move": 1e9}, "morning": {"rq": 1e9, "move": 1e9}})["PUT"]["steps"]
        runs = []
        for sym, base in (("NIFTY", 0.0), ("SENSEX", 500.0)):
            for n in range(12):
                d = date(2025, 4, 1) + timedelta(days=n)
                for q in range(24):
                    hh, mm = divmod(9 * 60 + 30 + 15 * q, 60)
                    step_ = (n + 1) * (1.0 if sym == "NIFTY" else 3.0)
                    runs.append({"symbol": sym, "day": d.isoformat(), "tname": f"{hh:02d}:{mm:02d}", "valid": "1",
                                 "S": str(20000.0 + base + (step_ if q % 2 else 0.0)), "sigma_atm": "0.15", "dte_sess": "2"})
        cuts = K.cuts_from_runs(runs)
        n_rq = sorted(8 * (k + 1) ** 2 / ((20000.0 + (k + 1) * 0) ** 2 * 0.15 ** 2 * 120 / 525600) for k in range(12))
        want = n_rq[12 - 12 // 3]
        got = cuts["NIFTY"]["carry"]["rq"]
        ok = (all(s["flags"]["RQ"] is True and s["flags"]["MOVE"] is True for s in lo)
              and all(s["flags"]["RQ"] is False and s["flags"]["MOVE"] is False for s in hi)
              and got["n"] == 12 and abs(got["upper_cut"] / want - 1) < 1e-3
              and cuts["SENSEX"]["carry"]["rq"]["upper_cut"] > 5 * got["upper_cut"] and cuts["NIFTY"]["morning"]["rq"]["n"] == 0)
        return ok, f"12-month cut {got['upper_cut']:.4f} want about {want:.4f}; SENSEX {cuts['SENSEX']['carry']['rq']['upper_cut']:.2f}"
    cell("K6", k6)

    def k7():
        short = P["PUT"]["short"]
        dm, pm = world(drop={(D1, "14:15"): [(short, "PE")]})
        p = positions(K, dm, pm)["PUT"]
        s = p["steps"][0]
        o = K.step_outcome(p, s, LOT, RATES, "NSE", SLIP)
        dn, pn = world(no_run={(D1, "14:15")})
        s2 = positions(K, dn, pn)["PUT"]["steps"][0]
        ok = (s["L"] is None and s["why"] == "NO_USABLE_QUOTE" and o["dL"] is None and o["adverse"] is None
              and s["flags"]["RQ"] is not None and s2["ts"] == datetime(2026, 9, 1, 14, 20, tzinfo=IST) and s2["L"] is not None)
        return ok, f"unusable quote -> L {s['L']} ({s['why']}); no run at 14:15 -> mark at {s2['ts'].time()}"
    cell("K7", k7)

    def k8():
        run = data[D2][60]["run"]
        F, T = ft(run)
        n = K.risk(P["PUT"]["legs"], run, F, T)
        ok = (K.positive(0.0) is None and K.positive(-3.0) is None and K.positive(None) is None and K.positive(2.5) == 2.5
              and n["stress"] > 0 and n["stress"] == K.positive(n["stress"]) and n["gamma"] > 0 and n["vega"] > 0
              and n["stress_spot_25"] > n["stress_spot_1"] > 0)
        return ok, f"zero and negative stress undefined; ordinary spread stress {n['stress']:.2f}"
    cell("K8", k8)

    def k9():
        rows = rows_of("w1", [0.1], [0.2], "PUT") + rows_of("w1", [0.3], [0.4], "CALL")
        ok = (len(K.select(rows, "PUT")) == 2 and len(K.select(rows, "CALL")) == 2 and len(K.select(rows, "POOLED")) == 4
              and all(r["side"] == "PUT" for r in K.select(rows, "PUT")))
        return ok, "sides kept apart"
    cell("K9", k9)

    def k10():
        rows = []
        for w in range(7):
            rows += rows_of(f"w{w}", [-0.30] * 10, [0.05], adverse={(True, 0)})
        r = K.separation(rows, "RQ")
        return (r["weeks"] == 7 and r["need"] == 7 and r["positive"] == 7 and r["steps_flagged"] == 70
                and abs(r["mean_diff"] - 0.35) < 1e-12), f"weeks {r['weeks']} need {r['need']} positive {r['positive']}"
    cell("K10", k10)

    def k11():
        yes = [x for w in range(8) for x in rows_of(f"w{w}", [-0.2, -0.1], [0.1, 0.2], adverse={(True, 0)})]
        no_adv = [x for w in range(8) for x in rows_of(f"w{w}", [-0.2, -0.1], [0.1, 0.2], adverse={(False, 0)})]
        mixed = [x for w in range(8) for x in rows_of(f"w{w}", [0.1 if w % 2 else -0.1], [0.0], adverse={(True, 0)})]
        few = [x for w in range(6) for x in rows_of(f"w{w}", [-0.2], [0.1], adverse={(True, 0)})]
        got = [K.separation(g, "RQ")["word"] for g in (yes, no_adv, mixed, few)]
        return got == ["SEPARATES", "NOT SHOWN", "NOT SHOWN", "INADEQUATE"], f"{got}"
    cell("K11", k11)

    def k12():
        p = dict(P["PUT"])
        p["steps"] = [dict(s) for s in p["steps"]]
        p["steps"][0]["flags"] = dict(p["steps"][0]["flags"], RQ=False, MOVE=False)
        p["steps"][1]["flags"] = dict(p["steps"][1]["flags"], RQ=True, MOVE=False)
        outs = [K.step_outcome(p, s, LOT, RATES, "NSE", SLIP) for s in p["steps"]]
        ex_rq, i_rq = K.policy_exit(p, "CLOSE-ON-RQ")
        ex_mv, i_mv = K.policy_exit(p, "CLOSE-ON-MOVE")
        ex_h, i_h = K.policy_exit(p, "HOLD")
        q = dict(p)
        q["credit"] = p["steps"][0]["L"] * 2 + 1          # first decision: liability under half the credit -> harvest there
        ex_m, i_m = K.policy_exit(q, "CHECKPOINT-MECHANICAL")
        res = K.policy_result(p, "CLOSE-ON-RQ", outs, LOT, RATES, "NSE", SLIP)
        ok = (i_rq == 1 and ex_rq["ts"] == p["steps"][1]["ts"] and i_mv is None and i_h is None
              and ex_h["ts"] == datetime(2026, 9, 3, 14, 30, tzinfo=IST) and ex_mv["ts"] == ex_h["ts"]
              and i_m == 0 and res["days_released"] == 1)
        return ok, f"close-on-RQ at step {i_rq}; hold exits {ex_h['ts'].time()}; mechanical at step {i_m}"
    cell("K12", k12)

    def e1():
        import contextlib
        import io
        import run_carry1 as R
        saved, R.K = R.K, K
        try:
            ps = list(P.values())
            raw = {"carry": {k: {"n": 10, "median": 0.5, "lower_cut": 0.2, "upper_cut": 1.0} for k in ("rq", "move")}}
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                s0 = R.stage0_report("NIFTY", ps, {}, 1, raw)
                s1 = R.stage1_report("NIFTY", ps, s0["comparability"]["rq"]["level_shift"])
            text = buf.getvalue()
        finally:
            R.K = saved
        hold = s1["s83"]["POOLED:HOLD"]
        ok = (s1["reconcile_bad"] == 0 and hold["n"] == 2 and hold["unknown"] == 0 and s0["marks"]["decision"] == 4
              and s1["s81"]["POOLED:RQ"]["word"] == "INADEQUATE" and "8.4 The last hour" in text
              and "No outcome is computed" in text and s1["s84"]["POOLED:14:15>15:15"]["n"] == 2)
        return ok, f"runner reports end to end; reconcile failures {s1['reconcile_bad']}; HOLD positions {hold['n']}"
    cell("E1", e1)
    return res


MUTANTS = [
    ("the liability is taken at the wrong side of the quote", '"L": H.close_cost(q), "q": q}', '"L": H.open_credit(q), "q": q}', "K1"),
    ("spot marks are read after the decision", "out, cur = [t], t\n", "out, cur = [t + timedelta(minutes=30)], t + timedelta(minutes=30)\n", "K2"),
    ("a step ends the next morning, not at 14:15", "end = gross(legs, mark_at(data[nxt], at(nxt, CARRY_AT)))",
     "end = gross(legs, mark_at(data[nxt], at(nxt, MORNING_AT)))", "K3"),
    ("the opening observation is taken from the same day", "open=opening_obs(data[nxt], legs), end=end))", "open=opening_obs(data[d], legs), end=end))", "K3"),
    ("the overnight part is signed the wrong way, so the three parts do not sum", '"gap": float((s["close"]["L"] - s["open"]["L"]) / W)',
     '"gap": float((s["open"]["L"] - s["close"]["L"]) / W)', "K3"),
    ("charges are counted twice", '    return points * lot - H.charges(H.position_orders(legs, q_open, q_close, slip), rates, lot, exchange)["total"]',
     '    return points * lot - 2 * H.charges(H.position_orders(legs, q_open, q_close, slip), rates, lot, exchange)["total"]', "K4"),
    ("RQ is built from 5-minute changes", "cur = cur - timedelta(minutes=15)", "cur = cur - timedelta(minutes=5)", "K5"),
    ("the RQ flag ignores the fixed cut", 'x["rq"] >= cut["rq"],', 'x["rq"] >= 0.5,', "K6"),
    ("the upper-third cut is the median", "return v[len(v) - len(v) // 3] if len(v) >= 3 else None", "return v[len(v) // 2] if len(v) >= 3 else None", "K6"),
    ("the two indices share one cut", 'by.setdefault(r["symbol"], {})[(date.fromisoformat(r["day"]), r["tname"])] = rec',
     'by.setdefault("ALL", {})[(date.fromisoformat(r["day"]), r["tname"])] = rec', "K6"),
    ("a missing quote is searched for in a later cycle", "        if c[\"run\"] is not None:\n            return c\n    return None\n\n\ndef gross",
     "        if c[\"run\"] is not None and c[\"cycle_ts\"] > t:\n            return c\n    return None\n\n\ndef gross", "K7"),
    ("a non-positive stress loss is kept", "    return x if x is not None and x > 0 else None", "    return x", "K8"),
    ("puts and calls are pooled", 'return list(rows) if side == "POOLED" else [r for r in rows if r["side"] == side]', "return list(rows)", "K9"),
    ("steps are counted as independent", 'weeks.setdefault(r["week"], {True: [], False: []})', 'weeks.setdefault(id(r), {True: [], False: []})', "K10"),
    ("the adverse-share condition is dropped", "elif pos >= k and a_f is not None and a_u is not None and a_f > a_u:", "elif pos >= k:", "K11"),
    ("the weekly line is ignored", "elif pos >= k and a_f is not None", "elif pos >= 0 and a_f is not None", "K11"),
    ("the planned exit is 15:15", '    return pos["exits"]["14:30"], None', '    return pos["exits"]["15:15"], None', "K12"),
    ("a close-on rule exits on an unflagged decision", "hit = s[\"flags\"].get(key) is True", "hit = s[\"flags\"].get(key) is not None", "K12"),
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
    ok = all(r[1] for r in res) and caught == len(MUTANTS)
    print(f"CARRY1 {'PASS' if ok else 'FAIL'} ({sum(r[1] for r in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
