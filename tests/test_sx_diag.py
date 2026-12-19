#!/usr/bin/env python3
"""SX-DIAG: the pure parts on the synthetic week of test_s1. No file, no network.

Rule 0 -- what each cell would catch:
  X1  the leg accounting does not close to the booked result; the quote crossing is counted inside the sum
  X2  the best / worst value is not the best / worst booked value at a checkpoint while open, or uses a later checkpoint
  X3  a stop at a session's first checkpoint is not told from one later in a session; the night's loss has the wrong sign
  X4  "offered a profitable exit after the stop" is read from before the stop, or the no-stop result is the stopped one
  X5  a label ignores its frozen line, or thin / undefined evidence is read as "no clear difference"
  X6  the break-even win rate is wrong; a position at exactly zero is counted as a loss
  X7  a lean is judged against the wrong direction
  X8  a label that holds only because of one week is not flagged
  X9  the totals check fails on a rupee of rounding between two recorded sides, or passes when a side is wrong
"""
from __future__ import annotations

import sys
import types
from datetime import time, timedelta
from decimal import Decimal as D
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_sx_diag as X  # noqa: E402

SRC = (REPO / "run_sx_diag.py").read_text(encoding="utf-8")
D1, D2, D3 = T1.D1, T1.D2, T1.D3
RATES = dict(T1.TC.RATES)


def world(spot=None):
    pl, cl, cyc = T1.setup(spot)
    return T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")


def from_then(day, t0, pts):
    """The calm path with `pts` taken off from a time on `day` to the end of the week."""
    return lambda ts: T1.TC.base_spot(ts) - (pts if (ts.date(), ts.time()) >= (day, t0) else 0.0)


def fake(week, rupees, stopped=False, left=2, **k):
    f = {"ok": True, "week": week, "left": left, "side": "PUT", "rupees": D(rupees), "stopped": stopped, "sold": D(rupees), "bought": D(0),
         "credit_r": D(1000), "mid": D(rupees) + 50, "overshoot": 2.1, "profit_exit": False, "after_n": 1, "first_of_session": False, "margin_days": None}
    f.update(k)
    return f


def cells(mod=None) -> list:
    M = mod or X
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))
    big = T1.find(D2, time(11, 0), time(12, 0), 2.2, 3.5)

    def x1():
        ok = True
        for spot in (None, T1.fall(D2, time(11, 0), time(12, 0), big)):
            for p in world(spot):
                f = M.facts(p, RATES)
                ok &= f["ok"] and f["recon"] == 0 and f["crossing"] == f["mid"] - f["sold"] - f["bought"] and f["crossing"] > 0
                ok &= f["sold"] + f["bought"] - f["allowance"] - f["charges"] == f["rupees"] and f["allowance"] == 4 * D("0.05") * f["lot"]
        return ok, "sold + bought - allowance - charges = booked, on calm and stopped positions, puts and calls"
    cell("X1", x1)

    def x2():
        p, _ = world(T1.fall(D2, time(11, 0), time(12, 0), big))
        f = M.facts(p, RATES)
        legs = M.R.legs_of(p)
        cyc = M.ST.cycles_from(legs, p["path"])
        res_ = M.S2.arms_of(p, RATES)["S2a"]
        vals = [M.K.campaign_rupees(legs, res_["entry_quotes"], M.H.leg_quotes(legs, c["run"]), f["lot"], RATES, p["exchange"], M.R.SLIP)
                for c in cyc if res_["entry_ts"] < c["cycle_ts"] <= res_["exit_ts"] and M.H.leg_quotes(legs, c["run"]) is not None]
        calm = M.facts(world()[0], RATES)
        ok = (f["stopped"] and f["mfe"] == max(vals) and f["mae"] == min(vals) and f["mae"] == f["rupees"] and f["given_back"] == max(vals) - f["rupees"]
              and abs(f["mfe_share"] - float(max(vals) / f["credit_r"])) < 1e-12 and calm["mfe"] >= calm["rupees"] and calm["given_back"] >= 0
              and f["min_to_mfe"] + f["min_mfe_to_exit"] == (len([c for c in cyc if res_["entry_ts"] < c["cycle_ts"] <= res_["exit_ts"]])) * 5)
        return ok, "best and worst are the checkpoint values while open; the stop is the worst here"
    cell("X2", x2)

    def x3():
        a = M.facts(world(from_then(D2, time(9, 0), big + 150))[0], RATES)
        b = M.facts(world(T1.fall(D2, time(11, 0), time(12, 0), big))[0], RATES)
        ok = (a["stopped"] and a["first_of_session"] and a["night_rupees"] > 0 and a["profit_before_night"] is not None
              and b["stopped"] and not b["first_of_session"] and b["night_rupees"] is None and a["exit_when"] == "a later day")
        return ok, "a fall before the open stops at the first checkpoint; a mid-session fall does not"
    cell("X3", x3)

    def x4():
        back = M.facts(world(T1.fall(D2, time(11, 0), time(12, 0), big))[0], RATES)
        gone = M.facts(world(from_then(D2, time(11, 0), big + 150))[0], RATES)
        ok = (back["stopped"] and back["profit_exit"] and back["back_to_credit"] and back["hold_rupees"] > back["rupees"] and back["min_to_profit"] > 0
              and gone["stopped"] and not gone["profit_exit"] and gone["hold_rupees"] < 0 and gone["worst_after"] is not None)
        return ok, "a fall that reverses offers a profitable exit after the stop; one that stays does not"
    cell("X4", x4)

    def x5():
        L = M.label
        ok = (L("L1", (60.0, 10, 10), (45.0, 10, 10)) == "differs" and L("L1", (60.0, 10, 10), (46.0, 10, 10)) == "no clear difference"
              and L("L1", (60.0, 7, 7), (10.0, 10, 10)) == "insufficient evidence" and L("L1", (60.0, 9, 13), (10.0, 10, 10)) == "insufficient evidence"
              and L("L1", (None, 0, 0), (10.0, 10, 10)) == "insufficient evidence"
              and L("L4", (3.0, 90, 90), (2.0, 90, 90)) == "differs" and L("L4", (28.0, 90, 90), (20.0, 90, 90)) == "differs"
              and L("L4", (10.0, 90, 90), (8.0, 90, 90)) == "no clear difference" and L("L5a", (2.30, 30, 30), (2.56, 30, 30)) == "differs"
              and L("L5a", (2.30, 30, 30), (2.50, 30, 30)) == "no clear difference" and L("L7", (46.0, 46, 46), (39.0, 46, 46)) == "differs"
              and L("L3", (5.4, 92, 92), (-8.6, 92, 92)) == "differs" and L("L2", (30.0, 35, 35), (49.0, 46, 46)) == "no clear difference")
        return ok, "each frozen line; thin or undefined evidence is 'insufficient evidence'"
    cell("X5", x5)

    def x6():
        e = M.econ([fake("a", 300), fake("a", 100), fake("a", -400), fake("a", 0)])
        ok = e["zero"] == 1 and e["wins"] == 2 and abs(e["win_rate"] - 200 / 3) < 1e-9 and abs(e["breakeven"] - 400 / 600 * 100) < 1e-9 and e["losing_rupees"] == -400
        return ok, "mean win 200, mean loss 400: break-even 66.7 %; the zero is apart"
    cell("X6", x6)

    def x7():
        by = {("w", "2", "PUT"): {"s0": 100.0, "s_hold": 98.0, "dist_pct": 2.0, "ok": True}, ("w", "2", "CALL"): {"s0": 100.0, "s_hold": 98.0, "dist_pct": 4.0, "ok": True}}
        c = {"week": "w", "sessions_left": "2", "lean": "DOWN", "standing": "STANDING", "price_family": "DOWN", "positioning_family": "UP", "participation_family": "NONE"}
        r = M.lean_rows([c], by)[0]
        u = M.lean_rows([dict(c, lean="UP")], by)[0]
        ok = (r["hit"] is True and u["hit"] is False and r["fam"] == {"price_family": True, "positioning_family": False}
              and abs(r["against_share"] - (-2.0 / 4.0)) < 1e-9 and abs(u["against_share"] - (2.0 / 2.0)) < 1e-9)
        return ok, "the index fell 2: a DOWN lean was right; the move toward the lean-aligned strike is signed"
    cell("X7", x7)

    def x8():
        good = [fake(w, 300) for w in "abcd" for _ in range(3)] + [fake(w, -300) for w in "abcd" for _ in range(2)]
        bad = [fake(w, 300) for w in "abc" for _ in range(3)] + [fake(w, -300) for w in "abc" for _ in range(2)] + [fake("z", -300) for _ in range(6)]
        data = {"NIFTY": {"F": good, "leans": [], "cls": []}, "SENSEX": {"F": bad, "leans": [], "cls": []}}
        for d in data.values():
            d["m"] = M.metrics(d["F"], [], [])
        loo = M.leave_one_out(data)
        ch = loo["changes"]["L3"]
        ok = loo["full"]["L3"] == "differs" and ("SENSEX", "z", "no clear difference") in ch and all(w == "z" for s, w, l in ch)
        return ok, "the difference in win-rate gap is all in week z, and leaving z out shows it"
    cell("X8", x8)

    def x9():
        F = [fake("a", "-0.6"), dict(fake("a", "-0.6"), side="CALL")]
        ok = (M.totals_match(F, {"PUT": -1, "CALL": -1}) and not M.totals_match(F, {"PUT": -1, "CALL": -2})
              and not M.totals_match(F, {"PUT": -2, "CALL": 0}))
        return ok, "-0.6 and -0.6 are recorded as -1 and -1 (sum -2) though together they round to -1; a wrong side still fails"
    cell("X9", x9)
    return res


MUTANTS = [
    ("the totals check compares the sum of the sides", "    return all(int(round(ssum(f[\"rupees\"] for f in F if f[\"side\"] == side))) == want for side, want in recorded.items())",
     "    return int(round(ssum(f[\"rupees\"] for f in F))) == sum(recorded.values())", "X9"),
    ("the crossing is taken off inside the reconciliation", '"recon": sold + bought - allowance - ch["total"] - rupees,', '"recon": mid - allowance - ch["total"] - rupees,', "X1"),
    ("the allowance is two ticks", "    allowance = 4 * Decimal(R.SLIP) * lot", "    allowance = 2 * Decimal(R.SLIP) * lot", "X1"),
    ("the best value looks past the exit", "for i, t, q, s in rows if i_in < i <= i_out and q is not None]\n    credit_r", "for i, t, q, s in rows if i_in < i and q is not None]\n    credit_r", "X2"),
    ("every next-day stop is a first-checkpoint stop", "        first = day > entry.date() and not earlier_today", "        first = day > entry.date()", "X3"),
    ("after the stop reads from before it", "                 if i > i_out and q is not None and hold[\"exit_ts\"] is not None and t <= hold[\"exit_ts\"]]", "                 if i > i_in and q is not None and hold[\"exit_ts\"] is not None and t <= hold[\"exit_ts\"]]", "X4"),
    ("thin evidence is not flagged", '        if v is None or (key != "L7" and n < MIN_N) or', '        if v is None or (key != "L7" and n < 0) or', "X5"),
    ("the friction line ignores the absolute gap", 'or gap >= rule[2] else "no clear difference"', 'else "no clear difference"', "X5"),
    ("a zero result is a loss", '    l = [f["rupees"] for f in F if f["rupees"] < 0]', '    l = [f["rupees"] for f in F if f["rupees"] <= 0]', "X6"),
    ("a lean is judged upside down", '            row["hit"] = None if move is None or move == 0 else (move > 0) == (c["lean"] == "UP")', '            row["hit"] = None if move is None or move == 0 else (move > 0) == (c["lean"] == "DOWN")', "X7"),
    ("leave-one-out leaves nothing out", '            m = metrics([f for f in d["F"] if f["week"] != w],', '            m = metrics([f for f in d["F"]],', "X8"),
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
        m = types.ModuleType("run_sx_diag_under_test")
        m.__file__ = str(REPO / "run_sx_diag.py")
        exec(compile(SRC.replace(old, new), "run_sx_diag.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"SX-DIAG {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
