#!/usr/bin/env python3
"""Margin view: the join and the margin-days arithmetic. No network.

Rule 0 -- what each cell would catch:
  M1  margin-days do not count both the entry date and the exit date, or count a day outside them
  M2  a day whose margin was not priced is counted as zero instead of being reported
  M3  the campaign name does not match the margin lane's (index-expiry-side-sessions)
  M4  every position in the positions file handed to the margin lane has a history in the Stage 4 table
"""
from __future__ import annotations

import csv
import sys
import types
from datetime import date
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_margin_view as M  # noqa: E402

SRC = (REPO / "run_margin_view.py").read_text(encoding="utf-8")
DAYS = {date(2026, 9, 1): Dec(100), date(2026, 9, 2): Dec(110), date(2026, 9, 3): Dec(150), date(2026, 9, 4): None}


def cells(mod=None) -> list:
    X = mod or M
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def m1():
        a = X.tied_up(DAYS, date(2026, 9, 1), date(2026, 9, 2))
        b = X.tied_up(DAYS, date(2026, 9, 2), date(2026, 9, 3))
        return (a["days"], a["margin_days"], a["open"], a["peak"]) == (2, Dec(210), Dec(100), Dec(110)) and (b["days"], b["margin_days"], b["peak"]) == (2, Dec(260), Dec(150)), "1-2 Sep: 2 days, 210; 2-3 Sep: 2 days, 260"
    cell("M1", m1)

    def m2():
        a = X.tied_up(DAYS, date(2026, 9, 3), date(2026, 9, 4))
        return a["missing"] == 1 and a["margin_days"] == Dec(150) and a["days"] == 2, "a day not priced is reported as missing, not as zero margin"
    cell("M2", m2)

    def m3():
        return X.campaign_id({"symbol": "NIFTY", "week": "2026-09-01", "side": "PUT", "cohort": 4}) == "NIFTY-2026-09-01-PUT-4", "NIFTY-2026-09-01-PUT-4"
    cell("M3", m3)

    def m4():
        hist = X.load_days(str(REPO / "docs/research/margin/stage4/L1_position_days.csv"))
        with open(REPO / "docs/research/s110/life1/replay_positions_life1_2026-12-17.csv", newline="", encoding="utf-8") as fh:
            want = [r["campaign"] for r in csv.DictReader(fh)]
        missing = [c for c in want if c not in hist]
        opens_ok = all(min(hist[c]) is not None for c in want if c in hist)
        return len(want) == 184 and not missing and opens_ok and len(hist) == 184, f"{len(want)} positions handed over, {len(hist)} histories, {len(missing)} missing"
    cell("M4", m4)
    return res


MUTANTS = [
    ("the exit date is not counted", "span = {d: m for d, m in days.items() if entry <= d <= exit_}", "span = {d: m for d, m in days.items() if entry <= d < exit_}", "M1"),
    ("a day not priced is not reported", "missing = [d for d, m in span.items() if m is None]", "missing = []", "M2"),
    ("the campaign name has the sides swapped", "return f\"{p['symbol']}-{p['week']}-{p['side']}-{p['cohort']}\"", "return f\"{p['symbol']}-{p['week']}-{p['cohort']}-{p['side']}\"", "M3"),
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
        m = types.ModuleType("run_margin_view_under_test")
        m.__file__ = str(REPO / "run_margin_view.py")
        exec(compile(SRC.replace(old, new), "run_margin_view.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"MARGIN-VIEW {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
