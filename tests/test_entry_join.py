#!/usr/bin/env python3
"""ENTRY-1 join: the pure parts, hand-built results. No file, no network.

Rule 0 -- what each cell would catch:
  J1  a policy holds the wrong side, or MERIDIAN holds something at a flat entry
  J2  a total, the sum of losses, the worst week or the count of losing weeks is wrong
  J3  the largest fall is taken in entry order instead of closing order, or is the final loss only
  J4  rupees per lakh-day is not rupees over margin-days in lakhs; a position with no margin is counted as zero margin silently
  J5  a classification file other than the registered one is joined
"""
from __future__ import annotations

import sys
import types
from decimal import Decimal as D
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_entry_join as J  # noqa: E402

SRC = (REPO / "run_entry_join.py").read_text(encoding="utf-8")


def C(week, left, decision, **k):
    return dict({"week": week, "sessions_left": left, "decision": decision, "reason": "", "lean": "", "entry_day": "2026-09-01",
                 "premium_test": "", "gamma_flag": ""}, **k)


def Rz(week, rupees, exit_ts, md=100000, stopped=False):
    return {"week": week, "side": "", "rupees": D(rupees), "exit_ts": exit_ts, "stopped": stopped, "margin_days": None if md is None else D(md)}


RES = {("w1", "3", "PUT"): Rz("w1", -500, 3), ("w1", "3", "CALL"): Rz("w1", 200, 4), ("w2", "3", "PUT"): Rz("w2", 300, 1), ("w2", "3", "CALL"): Rz("w2", -100, 2)}
CLS = [C("w1", 3, "CALL"), C("w2", 3, "FLAT", reason="no lean")]


def cells(mod=None) -> list:
    M = mod or J
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def j1():
        tot = lambda p: M.stats(M.held(p, CLS, RES))["rupees"]
        ok = (tot("MERIDIAN") == 200 and tot("BOTH") == -100 and tot("CALLS") == 100 and tot("PUTS") == -200
              and M.stats(M.held("MERIDIAN", CLS, RES))["n"] == 1 and M.sides_of("MERIDIAN", C("w", 1, "PUT")) == ("PUT",))
        return ok, "MERIDIAN holds its one side or nothing; the blind policies hold theirs at every entry"
    cell("J1", j1)

    def j2():
        s = M.stats(M.held("BOTH", CLS, RES))
        ok = s["losses"] == -600 and s["worst_week"] == -300 and s["weeks_down"] == 1 and s["weeks"] == 2 and s["wins"] == 2 and s["n"] == 4
        return ok, "sum of losses, worst week (-500 + 200), weeks down"
    cell("J2", j2)

    def j3():
        rs = [Rz("a", 400, 1), Rz("a", -300, 2), Rz("a", -200, 3), Rz("a", 600, 4)]
        ok = M.drawdown(rs) == 500 and M.drawdown([rs[1], rs[3], rs[0], rs[2]]) == 500 and M.drawdown([Rz("a", -100, 1), Rz("a", 50, 2)]) == 100
        return ok, "peak to trough in closing order"
    cell("J3", j3)

    def j4():
        s = M.stats([Rz("a", 300, 1, md=150000), Rz("a", 100, 2, md=50000)])
        t = M.stats([Rz("a", 300, 1, md=150000), Rz("a", 100, 2, md=None)])
        ok = s["per_lakh_day"] == 200 and s["lakh_days"] == 2 and t["no_margin"] == 1 and M.stats([Rz("a", 1, 1, md=None)])["per_lakh_day"] is None
        return ok, "rupees over margin-days in lakhs; a missing margin is counted"
    cell("J4", j4)

    def j5():
        src = Path(M.__file__).read_text(encoding="utf-8")
        ok = ("if digest != REGISTERED[symbol]:\n        raise SystemExit" in src and len(M.REGISTERED["NIFTY"]) == 64 and len(M.REGISTERED["SENSEX"]) == 64
              and "classify(" not in src)
        return ok, "only the registered classification is joined; nothing is reclassified here"
    cell("J5", j5)
    return res


MUTANTS = [
    ("MERIDIAN holds a side at a flat entry", '        return () if c["decision"] == "FLAT" else (c["decision"],)', '        return ("PUT",) if c["decision"] == "FLAT" else (c["decision"],)', "J1"),
    ("the blind baseline holds calls only", '"BOTH": ("PUT", "CALL")', '"BOTH": ("CALL",)', "J1"),
    ("the worst week is the worst position", '        weeks[x["week"]] = weeks.get(x["week"], Decimal(0)) + x["rupees"]', '        weeks[x["week"]] = min(weeks.get(x["week"], Decimal(0)), x["rupees"])', "J2"),
    ("the fall is taken in the order given", '    for x in sorted(rs, key=lambda x: x["exit_ts"]):', "    for x in rs:", "J3"),
    ("the fall ignores the peak", "        worst = max(worst, peak - run)", "        worst = max(worst, -run)", "J3"),
    ("per lakh-day divides by rupees of margin", '"per_lakh_day": (tot / (md / LAKH)) if md else None', '"per_lakh_day": (tot / md) if md else None', "J4"),
    ("any classification file is joined", "    if digest != REGISTERED[symbol]:\n        raise SystemExit", "    if False:\n        raise SystemExit", "J5"),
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
        m = types.ModuleType("run_entry_join_under_test")
        f = REPO / "tests" / "_mutant_entry_join.py"
        f.write_text(SRC.replace(old, new), encoding="utf-8")
        m.__file__ = str(f)
        exec(compile(SRC.replace(old, new), "run_entry_join.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        f.unlink()
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"ENTRY-JOIN {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
