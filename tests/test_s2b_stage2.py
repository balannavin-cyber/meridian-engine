#!/usr/bin/env python3
"""S2b discovery stage 2: the nearer strike, the four actions and the readings join, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  B1  the nearer strike is not the second listed strike beyond the sold strike, or lies outside the spread
  B2  an action is valued at the wrong side of a quote, or its cost at the close is left out
  B3  in a gap against the position the actions are not ordered as the arithmetic requires; a later fact is missing
  B4  PREFIX PROPERTY (rule 0a): a fact "at the close" changes when only later data changes
  B5  a reading stored after the close, or on a day with a registered defect, is used
  B6  positions of the two files are joined although they differ
  B7  "near at earlier closes" counts the night itself, or misses an earlier close
  E1  the report does not run end to end
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import types
from datetime import time
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_co1_overlay as CO  # noqa: E402
import run_s1 as R  # noqa: E402
import run_s2b_cases as S1C  # noqa: E402
import run_s2b_stage2 as S  # noqa: E402

SRC = (REPO / "run_s2b_stage2.py").read_text(encoding="utf-8")
TC, D1, D2, D3 = T1.TC, T1.D1, T1.D2, T1.D3
AT_CLOSE = ("iv", "iv_day", "iv_night", "hedge", "hedge_near", "move_2h", "near_before", "roll_cost", "near_cost", "H1", "B_PREV", "read_late")
GAP = T1.fall(D2, time(9, 0), time(15, 40), 400)


def made(M, spot=None, side="PUT", obs=None):
    """(stored position, its stage-2 extra, its nights) in one world."""
    pl, cl, cyc = T1.setup(spot)
    legs = pl if side == "PUT" else cl
    data, _ = TC.world(spot=spot or TC.base_spot)
    entry_run = next(c for c in data[D1] if c["cycle_ts"] == T1.ENTRY)["run"]
    x = M.extra_of(legs, entry_run, T1.ENTRY, list(TC.DAYS), data, CO.Market(TC.EXP, TC.STOP))
    x = json.loads(json.dumps(R.jsonable(x)))
    p = T2.pos(legs, cyc, side=side)
    obs = obs if obs is not None else {d.isoformat(): {"states": {"H1": "POS", "B_PREV": "UP"}, "decision_ts": T1.at(d, 15, 16).isoformat(), "r": 0.4} for d in TC.DAYS}
    ns = [M.enrich(n, p, x, obs) for n in S1C.nights_of(0, p, dict(TC.RATES))[1]]
    return p, x, ns


def cells(mod=None) -> list:
    M = mod or S
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def b1():
        rows = {(Dec(k), t): {} for k in range(19000, 20050, 50) for t in ("PE", "CE")}
        ok = (M.nearer_strike(rows, Dec(19800), Dec(19600), "PE") == Dec(19700) and M.nearer_strike(rows, Dec(19800), Dec(19700), "PE") is None
              and M.nearer_strike(rows, Dec(19500), Dec(19700), "CE") == Dec(19600) and M.nearer_strike(rows, Dec(19050), Dec(19000), "PE") is None)
        return ok, "put: 19800 sold, 19600 bought -> 19700; nothing when the spread is two strikes wide or less; call mirrored"
    cell("B1", b1)

    def b2():
        legs = [{"side": "SHORT", "strike": Dec(100), "opt_type": "PE", "lots": 1}, {"side": "LONG", "strike": Dec(90), "opt_type": "PE", "lots": 1}]
        q0 = [(legs[0], Dec(10), Dec(11)), (legs[1], Dec(3), Dec(4))]
        qt = [(legs[0], Dec(19), Dec(20)), (legs[1], Dec(6), Dec(7))]
        v = M.action_values(q0, (Dec(5), Dec(6)), qt, (Dec(11), Dec(12)), legs, 10, Dec("0.05"))
        # sold leg: 11 -> 20 to buy back = -9. bought leg: bid 3 -> 6 = +3. nearer: bought at 6, sells at 11 = +5.
        ok = v["HOLD"] == Dec(-60) and v["ROLL"] == Dec(-41) and v["ADD"] == Dec("-10.5")
        return ok, f"hold {v['HOLD']}, roll {v['ROLL']}, add {v['ADD']} on a worked example"
    cell("B2", b2)

    def b3():
        _, x, ns = made(M, GAP)
        n = ns[0]
        ok = (x["near"] is not None and n["hold_open"] < 0 and n["roll_open"] > n["hold_open"] and n["add_open"] > n["hold_open"]
              and n["roll_cost"] > 0 and n["near_cost"] > n["roll_cost"] and n["before_expiry"] is False and n["near_before"] == 0
              and n["hedge_near"] > n["hedge"] > 0 and n["mark_ok"])
        return ok, f"gap against a put: hold {float(n['hold_open']):,.0f}, roll {float(n['roll_open']):,.0f}, add {float(n['add_open']):,.0f} at the open"
    cell("B3", b3)

    def b4():
        a = made(M)[2][0]
        b = made(M, GAP)[2][0]
        same = all(a[k] == b[k] for k in AT_CLOSE)
        return same and a["hold_open"] != b["hold_open"], "stage-2 facts at the D1 close are the same whatever D2 does"
    cell("B4", b4)

    def b5():
        late = {D1.isoformat(): {"states": {"H1": "POS"}, "decision_ts": T1.at(D1, 15, 31).isoformat(), "r": 0.4}, D2.isoformat(): {"left_out": [6]}}
        ns = made(M, obs=late)[2]
        ok = ns[0]["H1"] == "LATE" and ns[0]["gamma_r"] is None and ns[1]["H1"] == "LEFT OUT" and made(M)[2][0]["H1"] == "POS"
        return ok, "a reading stored at 15:31 is LATE; a defect day is LEFT OUT; one stored at 15:16 is used"
    cell("B5", b5)

    def b6():
        p, x, _ = made(M)
        y = dict(x, week=p["week"], method=p["method"], side=p["side"], cohort=p["cohort"], short=p["short"], long=p["long"], entry_ts=p["entry_ts"])
        return M.same_position(p, y) and not M.same_position(p, dict(y, long=str(Dec(p["long"]) - 50))), "same strikes and entry join; a different bought strike does not"
    cell("B6", b6)

    def b7():
        ns = made(M, T1.fall(D1, time(14, 0), time(15, 40), 90))[2]
        ok = len(ns) == 2 and ns[0]["dist_short"] < M.NEAR_PCT and ns[0]["near_before"] == 0 and ns[1]["near_before"] == 1
        return ok, f"D1 closes {ns[0]['dist_short']:.2f} % from the sold strike: earlier near closes are 0 on D1 and 1 on D2"
    cell("B7", b7)

    def e1():
        p, x, ns = made(M, GAP)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            out = M.report("TEST", {"positions": [p]}, {"matched": True}, ns)
        t = buf.getvalue()
        return out["ok"] is True and "\n4. " in t and "net gamma sign" in t, "report runs"
    cell("E1", e1)
    return res


MUTANTS = [
    ("the nearer strike is the first beyond the sold strike", "NEARER_STEPS = 2 ", "NEARER_STEPS = 1 ", "B1"),
    ("the roll's cost at the close is left out", 'out["ROLL"] = ((sa0 - sat) + (b2_t - a2_0) - 2 * s) * lot', 'out["ROLL"] = ((sa0 - sat) + b2_t - 2 * s) * lot', "B2"),
    ("the nearer strike is sold at its ask", "a2_0, b2_t, s = q2_0[1], q2_t[0], D(slip)", "a2_0, b2_t, s = q2_0[1], q2_t[1], D(slip)", "B2"),
    ("a late reading is used", 'out[r] = "LEFT OUT" if "left_out" in o else "LATE" if late else', 'out[r] = "LEFT OUT" if "left_out" in o else', "B5"),
    ("today counts as an earlier close", "for e in [e for e in days if entry.date() <= e < d]:", "for e in [e for e in days if entry.date() <= e <= d]:", "B7"),
    ("the actions are valued from the next session's quotes", '    q2_0 = usable(q2.get(night["close_ts"]))\n', '    q2_0 = usable(q2.get(nxt_ts))\n', "B4"),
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
        m = types.ModuleType("run_s2b_stage2_under_test")
        m.__file__ = str(REPO / "run_s2b_stage2.py")
        exec(compile(SRC.replace(old, new), "run_s2b_stage2.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"S2B-STAGE2 {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
