#!/usr/bin/env python3
"""S110 TD-S110-NEW-1 (operator approval 2026-12-07 16:40 IST): the chain ingest never writes a zero spot.

The functions are taken from ingest_option_chain_local.py's own source (ast), not re-implemented.
No network, no Dhan, no database.

Rule 0 -- what each cell would catch:
  C1 a zero last_price AND a zero spot_price are written as spot (the 2026-12-07 defect)
  C2 a zero last_price is not replaced by a positive spot_price      C3 a good last_price is not used first
  C4 a stale bar (in session) is used                                C5 a failed bar read crashes the ingest
  C6 the 15:29 bar is refused after the cash close (15:35-15:45 cycles would all fail)
  C7 an older day's 15:29 bar is accepted after the close            C8 a zero bar close is used
  C9 nothing at all still returns a spot                             C10 a negative price is used
Mutants M1-M3 each undo one part; a mutant whose named cells all pass means those cells assert nothing.
"""
from __future__ import annotations

import ast
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INGEST = REPO / "ingest_option_chain_local.py"
FUNCS = ("to_float", "positive_or_none", "resolve_spot")
CONSTS = ("SPOT_BAR_MAX_AGE_S", "SPOT_CASH_CLOSE_IST", "SPOT_LAST_BAR_IST", "IST")


def load(src: str) -> types.ModuleType:
    tree = ast.parse(src)
    keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in FUNCS)
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in CONSTS for t in n.targets))]
    mod = types.ModuleType("spot_guard")
    exec("from __future__ import annotations\nfrom datetime import datetime, time as dtime, timezone\n"
         "from typing import Any\nfrom zoneinfo import ZoneInfo\n", mod.__dict__)
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(INGEST), "exec"), mod.__dict__)
    return mod


def utc(y, mo, d, h, mi, s=0):
    return datetime(y, mo, d, h, mi, s, tzinfo=timezone.utc)


# 2026-12-07 15:05:05 IST = 09:35:05 UTC; 15:40:05 IST = 10:10:05 UTC
T_SESSION = utc(2026, 12, 7, 9, 35, 5)
T_AFTER = utc(2026, 12, 7, 10, 10, 5)
BAR_FRESH = (utc(2026, 12, 7, 9, 34), 84150.0)              # 65 s old
BAR_STALE = (utc(2026, 12, 7, 9, 28), 84150.0)              # 425 s old
BAR_1529 = (utc(2026, 12, 7, 9, 59), 84300.0)               # 15:29 IST, 11 min before T_AFTER
BAR_1529_PREV = (utc(2026, 12, 4, 9, 59), 83796.94)
BAR_ZERO = (utc(2026, 12, 7, 9, 34), 0.0)


def boom():
    raise RuntimeError("HTTP 500")


def cells(m):
    calls = []

    def bar(b):
        def f():
            calls.append(1)
            return b
        return f
    r = {}
    r["C1"] = m.resolve_spot({"last_price": 0, "spot_price": 0}, bar(BAR_FRESH), T_SESSION)[:2] == (84150.0, "hist_spot_bars_1m")
    r["C2"] = m.resolve_spot({"last_price": 0.0, "spot_price": 84100.5}, bar(BAR_FRESH), T_SESSION)[:2] == (84100.5, "chain.spot_price")
    calls.clear()
    r["C3"] = (m.resolve_spot({"last_price": 84011.6, "spot_price": 1.0}, bar(BAR_FRESH), T_SESSION)[:2]
               == (84011.6, "chain.last_price") and not calls)
    r["C4"] = m.resolve_spot({"last_price": 0, "spot_price": None}, bar(BAR_STALE), T_SESSION)[0] is None
    r["C5"] = m.resolve_spot({"last_price": 0}, boom, T_SESSION)[:2] == (None, "none")
    r["C6"] = m.resolve_spot({"last_price": 0}, bar(BAR_1529), T_AFTER)[:2] == (84300.0, "hist_spot_bars_1m")
    r["C7"] = m.resolve_spot({"last_price": 0}, bar(BAR_1529_PREV), T_AFTER)[0] is None
    r["C8"] = m.resolve_spot({"last_price": 0}, bar(BAR_ZERO), T_SESSION)[0] is None
    r["C9"] = m.resolve_spot({}, bar(None), T_SESSION)[0] is None
    r["C10"] = m.resolve_spot({"last_price": -5, "spot_price": -1}, bar(None), T_SESSION)[0] is None
    return r


MUTANTS = {
    # M1: the old behaviour, "not None" instead of "> 0"
    "M1": (("return value if (value is not None and value > 0) else None", "return value"), ("C1", "C2", "C8", "C10")),
    # M2: no age limit in session
    "M2": (("fresh = 0 <= age_s <= SPOT_BAR_MAX_AGE_S", "fresh = True"), ("C4", "C7")),
    # M3: closing-bar rule without the same-day test
    "M3": (("and bar_ist.date() == now_ist.date()\n", "\n"), ("C7",)),
}


def main() -> int:
    src = INGEST.read_text()
    base = cells(load(src))
    bad = [k for k, v in base.items() if not v]
    print("cells:", " ".join(f"{k}={'ok' if v else 'FAIL'}" for k, v in base.items()))
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        assert src.count(old) == 1, f"{name}: anchor not unique"
        res = cells(load(src.replace(old, new)))
        hit = [c for c in named if not res[c]]
        print(f"{name}: named {named} failing {hit}")
        caught += bool(hit)
    if bad or caught != len(MUTANTS):
        print(f"SPOT GUARD FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"SPOT GUARD PASS (10/10 cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
