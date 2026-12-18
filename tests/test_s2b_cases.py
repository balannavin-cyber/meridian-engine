#!/usr/bin/env python3
"""S2b discovery: the nights table, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  N1  a night is counted on expiry day, or the close is read after 15:25, or sessions left is miscounted
  N2  a stop at the next session's first checkpoint is not named so; the gap has the wrong sign; a night is
      counted after the position has closed
  N3  PREFIX PROPERTY (rule 0a): a fact "at the close" changes when only later data changes
  N4  "close now" is not the spread closed at that checkpoint after costs; the difference is inverted; the two
      legs do not add up to the net
  N5  a blank 15:25 quote is filled instead of the last usable checkpoint before it
  E1  the report does not run end to end, or claims parity with a record it does not have
"""
from __future__ import annotations

import contextlib
import io
import sys
import types
from datetime import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_s1 as R  # noqa: E402
import run_s2b_cases as S  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402

SRC = (REPO / "run_s2b_cases.py").read_text(encoding="utf-8")
D1, D2, D3 = T1.D1, T1.D2, T1.D3
AT_CLOSE = ("close_ts", "credit", "cost", "ratio", "net", "sold_leg", "bought_leg", "cover", "to_earn", "at_risk", "dist_short",
            "dist_long", "day_move", "since_entry", "close_now", "left")


def cells(mod=None) -> list:
    M = mod or S
    rates = dict(T1.TC.RATES)
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def n1():
        pl, cl, cyc = T1.setup()
        _, ns = M.nights_of(0, T2.pos(pl, cyc), rates)
        _, nc = M.nights_of(1, T2.pos(cl, cyc, side="CALL"), rates)
        ok = ([x["day"] for x in ns] == [D1, D2] and [x["left"] for x in ns] == [2, 1] and all(x["close_ts"].time() == time(15, 25) for x in ns)
              and all(x["outcome"] == "HELD, WON" for x in ns) and len(nc) == 2 and all(x["overrun"] is None for x in ns))
        return ok, f"{len(ns)} nights, closes at {[x['close_ts'].time().isoformat()[:5] for x in ns]}, sessions left {[x['left'] for x in ns]}"
    cell("N1", n1)

    def n2():
        pl, cl, cyc = T1.setup(T1.fall(D2, time(9, 0), time(15, 40), 400))
        _, ns = M.nights_of(0, T2.pos(pl, cyc), rates)
        _, nc = M.nights_of(1, T2.pos(cl, cyc, side="CALL"), rates)
        x = ns[0]
        ok = (len(ns) == 1 and x["day"] == D1 and x["outcome"] == "STOP AT NEXT OPEN" and x["open_ts"] == T1.at(D2, 9, 15) and x["gap"] > 0
              and x["overrun"] is not None and x["overrun"] > 0 and x["open_ratio"] >= 2 and x["diff"] > 0 and nc[0]["gap"] < 0)
        return ok, f"put night {x['day']}: {x['outcome']}, gap {x['gap']:+.2f} %, overrun {x['overrun']:+.0%}; the call sees the same gap as {nc[0]['gap']:+.2f} %"
    cell("N2", n2)

    def n3():
        pl, _, calm = T1.setup()
        _, _, gap = T1.setup(T1.fall(D2, time(9, 0), time(15, 40), 400))
        a = M.nights_of(0, T2.pos(pl, calm), rates)[1][0]
        b = M.nights_of(0, T2.pos(pl, gap), rates)[1][0]
        same = all(a[k] == b[k] for k in AT_CLOSE)
        return same and a["outcome"] != b["outcome"] and a["carried"] != b["carried"], "facts at the D1 close are the same whatever D2 does; the outcome differs"
    cell("N3", n3)

    def n4():
        pl, _, cyc = T1.setup()
        p = T2.pos(pl, cyc)
        a, ns = M.nights_of(0, p, rates)
        x = ns[0]
        legs = R.legs_of(p)
        q = H.leg_quotes(legs, next(c for c in cyc if c["cycle_ts"] == T1.at(D1, 15, 25))["run"])
        want = K.campaign_rupees(legs, a["S2a"]["entry_quotes"], q, T1.LOT, rates, "NSE", R.SLIP)
        ok = (x["close_now"] == want and x["diff"] == want - a["S2a"]["rupees"] and x["sold_leg"] + x["bought_leg"] == x["net"]
              and x["to_earn"] + x["at_risk"] == p_width(p) * T1.LOT)
        return ok, f"close now {float(want):,.0f}; legs add to the net; to earn + at risk = the width"
    cell("N4", n4)

    def n5():
        pl, _, _ = T1.setup()
        _, _, cyc = T1.setup(drop={(D1, "15:25"): [(pl[0]["strike"], "PE")]})
        x = M.nights_of(0, T2.pos(pl, cyc), rates)[1][0]
        return x["close_ts"] == T1.at(D1, 15, 20), f"blank 15:25: the close is read at {x['close_ts'].time().isoformat()[:5]}"
    cell("N5", n5)

    def e1():
        pl, cl, cyc = T1.setup(T1.fall(D2, time(9, 0), time(15, 40), 400))
        store = {"weeks": 1, "positions": [T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL"), T2.pos(pl, cyc, method="WALL")]}
        arms, nights = [], []
        for n, p in enumerate(store["positions"]):
            a, ns = M.nights_of(n, p, rates)
            arms.append(a)
            nights.extend(ns)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            out = M.report("TEST", store, arms, nights)
        text = buf.getvalue()
        return out["ok"] is False and "\n5. " in text and "STOP AT NEXT OPEN".lower() in text.lower(), "report runs; parity with a record it does not have is NOT EQUAL"
    cell("E1", e1)
    return res


def p_width(p):
    from decimal import Decimal
    return Decimal(str(p["width"]))


MUTANTS = [
    ("the close is read at the session's last checkpoint", "CLOSE_UNTIL = (15, 25)", "CLOSE_UNTIL = (15, 40)", "N1"),
    ("a night is counted on the day the position closed", 'or res["exit_ts"].date() <= d:', 'or res["exit_ts"].date() < d:', "N1"),
    ("the gap has the wrong sign", '"gap": float(-sign * (spot1 / spot - 1) * 100)', '"gap": float(sign * (spot1 / spot - 1) * 100)', "N2"),
    ("a stop at the open is named a later stop", 'kind = ("STOP AT NEXT OPEN" if res["exit_ts"] == c1["cycle_ts"] else', 'kind = ("STOP AT NEXT OPEN" if res["exit_ts"] == c0["cycle_ts"] else', "N2"),
    ("the difference is carried less close-now", '"diff": now - res["rupees"]})', '"diff": res["rupees"] - now})', "N4"),
    ("the close reads the next session's quotes", "        c0, q0 = usable[-1]\n", "        c0, q0 = nxt[0]\n", "N3"),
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
        m = types.ModuleType("run_s2b_cases_under_test")
        m.__file__ = str(REPO / "run_s2b_cases.py")
        exec(compile(SRC.replace(old, new), "run_s2b_cases.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"S2B-CASES {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
