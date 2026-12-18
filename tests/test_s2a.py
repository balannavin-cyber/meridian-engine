#!/usr/bin/env python3
"""S2a: the earlier planned close on expiry day, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  A1  the planned close is not the first checkpoint at or after 13:30 on expiry day (wrong time or wrong day)
  A2  a stop before 13:30 is changed by the earlier close
  A3  a stop S0 takes after 13:30 is not replaced by the 13:30 close; the difference is mis-named
  A4  a blank 13:30 checkpoint is filled instead of the next usable one
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
from datetime import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import run_s1 as R  # noqa: E402
import run_s2a as S  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402

SRC = (REPO / "run_s2a.py").read_text(encoding="utf-8")
D1, D2, D3 = T1.D1, T1.D2, T1.D3


def pos(legs, cyc, method="DELTA-0.30", side="PUT"):
    p = {"symbol": "TEST", "week": T1.TC.EXP, "method": method, "side": side, "cohort": 2, "short": legs[0]["strike"], "long": legs[1]["strike"],
         "width": abs(legs[0]["strike"] - legs[1]["strike"]), "lot": T1.LOT, "exchange": "NSE", "entry_ts": T1.ENTRY, "wall_ok": True,
         "expiry_day": D3, "path": ST.path_of(legs, cyc, T1.ENTRY)}
    return json.loads(json.dumps(R.jsonable(p)))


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

    def a1():
        pl, cl, cyc = T1.setup()
        a = M.arms_of(pos(pl, cyc), rates)
        c = M.arms_of(pos(cl, cyc, side="CALL"), rates)
        ok = (a["S0"]["exit_ts"] == T1.at(D3, 14, 30) and a["S2a"]["exit_ts"] == T1.at(D3, 13, 30) and a["S2a"]["exit_reason"] == "PLANNED_EXIT"
              and c["S2a"]["exit_ts"] == T1.at(D3, 13, 30) and M.kind(a) == "EARLIER_EXIT")
        return ok, f"S0 closes {a['S0']['exit_ts'].time()}, S2a closes {a['S2a']['exit_ts'].time()} on expiry day"
    cell("A1", a1)

    def a2():
        big = T1.find(D2, time(11, 0), time(12, 0), 2.2, 3.5)
        pl, _, cyc = T1.setup(T1.fall(D2, time(11, 0), time(12, 0), big))
        a = M.arms_of(pos(pl, cyc), rates)
        ok = (a["S0"]["exit_reason"] == "RISK_EXIT" and a["S2a"]["exit_ts"] == a["S0"]["exit_ts"] and a["S2a"]["rupees"] == a["S0"]["rupees"]
              and M.kind(a) == "SAME")
        return ok, "a stop on the day before expiry is the same in both arms"
    cell("A2", a2)

    def a3():
        pl, _, cyc = T1.setup(T1.fall(D3, time(13, 45), time(14, 10), 400))
        a = M.arms_of(pos(pl, cyc), rates)
        ok = (a["S0"]["exit_reason"] == "RISK_EXIT" and a["S0"]["exit_ts"] == T1.at(D3, 13, 45) and a["S2a"]["exit_reason"] == "PLANNED_EXIT"
              and a["S2a"]["exit_ts"] == T1.at(D3, 13, 30) and M.kind(a) == "STOP_AVOIDED" and a["S2a"]["rupees"] > a["S0"]["rupees"])
        return ok, f"S0 stopped at {a['S0']['exit_ts'].time()}; S2a had already closed at 13:30"
    cell("A3", a3)

    def a4():
        pl, _, _ = T1.setup()
        _, _, cyc = T1.setup(drop={(D3, "13:30"): [(pl[0]["strike"], "PE")]})
        a = M.arms_of(pos(pl, cyc), rates)
        return a["S2a"]["exit_ts"] == T1.at(D3, 13, 35), f"blank 13:30: closed at {a['S2a']['exit_ts'].time()}"
    cell("A4", a4)

    def e1():
        pl, cl, cyc = T1.setup(T1.fall(D3, time(13, 45), time(14, 10), 400))
        store = {"weeks": 1, "positions": [pos(pl, cyc), pos(cl, cyc, side="CALL"), pos(pl, cyc, method="WALL")]}
        arms = [M.arms_of(p, rates) for p in store["positions"]]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            out = M.report("TEST", store, arms)
        text = buf.getvalue()
        return out["ok"] is False and "differs between the arms: 0; arms differing before 13:30: 0" in text and "\n4. " in text, "report runs; parity with a record it does not have is NOT EQUAL"
    cell("E1", e1)
    return res


MUTANTS = [
    ("the earlier close is at 14:00", 'EXITS = {"S0": (14, 30), "S2a": (13, 30)}', 'EXITS = {"S0": (14, 30), "S2a": (14, 0)}', "A1"),
    ("the earlier close also loosens the stop", 'at(xd, hm), at(xd, R.LAST_EXIT), ST.constant("2"), R.SLIP)', 'at(xd, hm), at(xd, R.LAST_EXIT), ST.constant("2" if name == "S0" else "9"), R.SLIP)', "A2"),
    ("an avoided stop is named an earlier exit", 'return "STOP_AVOIDED" if s0["exit_reason"] == "RISK_EXIT" else "EARLIER_EXIT"', 'return "EARLIER_EXIT"', "A3"),
    ("the planned close is on the entry date", "at(entry.date(), R.ENTRY_UNTIL), at(xd, hm),", "at(entry.date(), R.ENTRY_UNTIL), at(entry.date(), hm),", "A1"),
]


def main() -> int:
    import importlib
    import types
    res = cells()
    for name, ok, note in res:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for name, old, new, cell in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  MUTANT ANCHOR {name}: count {SRC.count(old)}")
            continue
        m = types.ModuleType("run_s2a_under_test")
        m.__file__ = str(REPO / "run_s2a.py")
        exec(compile(SRC.replace(old, new), "run_s2a.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"S2A {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
