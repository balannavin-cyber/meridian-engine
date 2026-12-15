#!/usr/bin/env python3
"""S110_OI_GUARD (operator go-ahead 2026-12-15 17:14 IST): the chain ingest never stores a reply whose open
interest is the previous day's.

The functions are taken from ingest_option_chain_local.py's own source (ast), not re-implemented.
No network, no Dhan, no database.

Rule 0 -- what each cell would catch:
  O1  a reply with every traded leg at oi = previous_oi is accepted (the 16-19 Nov 2026 defect)
  O2  a good reply at the highest share ever measured on a good run (0.444) is refused
  O3  the limit is not inclusive: 0.70 passes, or 0.69 is refused
  O4  untraded legs (which always sit at the previous close) are counted and make a good reply look stale
  O5  the 09:15 reply, which has not yet moved off the previous close, is refused
  O6  a thin reply (fewer than 20 traded legs) is judged at all
  O7  a traded leg with no oi and no previous_oi is counted as "equal"
  O8  a stale first reply followed by a good one is refused, or is accepted without a second fetch
  O9  a reply that stays stale is fetched without limit, or is accepted
  O10 a good reply costs a second vendor call
  O11 the ingest writes before it asks: the refusal must come before the insert, for the front expiry and each extra
Mutants each undo one part; a mutant whose named cells all pass means those cells assert nothing.
"""
from __future__ import annotations

import ast
import contextlib
import io
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INGEST = REPO / "ingest_option_chain_local.py"
FUNCS = ("to_float", "oi_stale_share", "oi_guard", "rows_with_fresh_oi")
CONSTS = ("OI_STALE_SHARE", "OI_STALE_MIN_TRADED", "OI_STALE_FROM_IST", "OI_STALE_REFETCHES",
          "OI_STALE_REFETCH_WAIT_S", "IST")


def load(src: str) -> types.ModuleType:
    tree = ast.parse(src)
    keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in FUNCS)
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in CONSTS for t in n.targets))]
    mod = types.ModuleType("oi_guard")
    exec("from __future__ import annotations\nfrom datetime import datetime, time as dtime, timezone\n"
         "from typing import Any\nfrom zoneinfo import ZoneInfo\n", mod.__dict__)
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(INGEST), "exec"), mod.__dict__)
    return mod


def utc(h, mi, s=0):
    return datetime(2026, 11, 16, h, mi, s, tzinfo=timezone.utc)


T_1000 = utc(4, 30, 6)      # 10:00:06 IST
T_0920 = utc(3, 50, 6)      # 09:20:06 IST
T_0915 = utc(3, 45, 7)      # 09:15:07 IST


def leg(volume, oi, prev):
    return {"strike": 82000, "option_type": "PE", "raw": {"volume": volume, "oi": oi, "previous_oi": prev}}


def reply(same: int, moved: int, untraded: int = 0) -> list:
    """`same` traded legs at the previous close, `moved` traded legs off it, `untraded` legs with no volume."""
    return ([leg(500, 1000, 1000) for _ in range(same)] + [leg(500, 1200, 1000) for _ in range(moved)]
            + [leg(0, 700, 700) for _ in range(untraded)])


def cells(m) -> dict:
    with contextlib.redirect_stdout(io.StringIO()):
        return _cells(m)


def _cells(m) -> dict:
    c = {}
    c["O1"] = m.oi_guard(reply(467, 21), T_1000)[0] is True
    c["O2"] = m.oi_guard(reply(444, 556), T_1000)[0] is False
    c["O3"] = m.oi_guard(reply(70, 30), T_1000)[0] is True and m.oi_guard(reply(69, 31), T_1000)[0] is False
    c["O4"] = (m.oi_guard(reply(0, 30, untraded=400), T_1000)[0] is False
               and m.oi_stale_share(reply(0, 30, untraded=400)) == (0.0, 30, 0))
    c["O5"] = (m.oi_guard(reply(480, 8), T_0915) == (False, "not checked: before 09:20 IST")
               and m.oi_guard(reply(480, 8), T_0920)[0] is True)
    c["O6"] = (m.oi_guard(reply(19, 0), T_1000)[0] is False and m.oi_stale_share(reply(19, 0))[0] is None
               and m.oi_guard(reply(20, 0), T_1000)[0] is True)
    c["O7"] = m.oi_stale_share([leg(500, None, None) for _ in range(25)]) == (0.0, 25, 0)

    def drive(replies):
        calls, slept, it = [], [], iter(replies[1:])

        def refetch():
            calls.append(1)
            return next(it)

        rows, stale, _ = m.rows_with_fresh_oi(replies[0], refetch, lambda: T_1000, slept.append, "SENSEX 2026-11-19")
        return rows, stale, len(calls), slept

    good, bad = reply(40, 460), reply(467, 21)
    rows, stale, n, slept = drive([bad, good])
    c["O8"] = rows is good and stale is False and n == 1 and slept == [4.0]
    rows, stale, n, slept = drive([bad, bad, bad, good, good])
    c["O9"] = stale is True and n == 2 and slept == [4.0, 4.0]
    rows, stale, n, slept = drive([good, good, good])
    c["O10"] = rows is good and stale is False and n == 0 and slept == []
    return c


def structure(src: str) -> bool:
    """O11: both call sites exist, and each refusal stands before its insert."""
    i_front = src.find("S110_OI_GUARD: stale open interest for {symbol} {expiry_date}")
    i_ins = src.find('lambda: sb.insert("option_chain_snapshots", rows)')
    i_extra = src.find('error=f"S110_OI_GUARD: stale open interest ({_x_detail})")')
    i_ins_x = src.find('lambda r=_rows: sb.insert("option_chain_snapshots", r)')
    # a refetch is one plain call: the retry ladder stays on the three original call sites only (the cycle budget)
    if src.count("retry_predicate=dhan_retry_predicate(),") != 3:
        return False
    return (src.count("rows_with_fresh_oi(") == 3 and 0 < i_front < i_ins and 0 < i_extra < i_ins_x
            and src.count("if _oi_stale or not rows:") == 1 and src.count("if _x_stale or not _rows:") == 1)


MUTANTS = {
    "M1 the limit is exclusive": (("return share >= OI_STALE_SHARE, (", "return share > OI_STALE_SHARE, ("), ["O3"]),
    "M2 untraded legs are counted": (("        if vol is None or vol <= 0:\n            continue\n", ""), ["O4"]),
    "M3 the 09:20 gate is dropped": (("    if now_utc.astimezone(IST).time() < OI_STALE_FROM_IST:\n        return False, \"not checked: before 09:20 IST\"\n", ""), ["O5"]),
    "M4 a thin reply is judged": (("    if traded < OI_STALE_MIN_TRADED:\n        return None, traded, same\n", ""), ["O6"]),
    "M5 missing figures count as equal": (("        if oi is not None and prev is not None and oi == prev:", "        if oi == prev:"), ["O7"]),
    "M6 no refetch": (("    while stale and n < OI_STALE_REFETCHES:", "    while stale and n < 0:"), ["O8"]),
    "M7 refetch without limit": (("    while stale and n < OI_STALE_REFETCHES:", "    while stale and n < 99:"), ["O9"]),
    "M8 always refetch once": (("    stale, detail = oi_guard(rows, now())\n    n = 0\n", "    stale, detail = True, ''\n    n = 0\n"), ["O10"]),
    "M9 the limit is 0.40": (("OI_STALE_SHARE = 0.70", "OI_STALE_SHARE = 0.40"), ["O2"]),
    "M10 the limit is 0.99": (("OI_STALE_SHARE = 0.70", "OI_STALE_SHARE = 0.99"), ["O1"]),
    "M11 the front refusal is removed": (("    if _oi_stale or not rows:", "    if False:"), ["O11"]),
    "M13 a refetch climbs the retry ladder": (("        _again = dhan.get_option_chain(\n", "        _again = retry_call(lambda: 0, retry_predicate=dhan_retry_predicate(),\n) or dhan.get_option_chain(\n"), ["O11"]),
    "M12 the extra-expiry refusal is removed": (("                if _x_stale or not _rows:", "                if False:"), ["O11"]),
}


def run(src: str) -> dict:
    c = cells(load(src))
    c["O11"] = structure(src)
    return c


def main() -> int:
    src = INGEST.read_text(encoding="utf-8")
    base = run(src)
    bad = sorted(k for k, v in base.items() if not v)
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        if src.count(old) != 1:
            print(f"  ANCHOR {name}: found {src.count(old)} times"); continue
        try:
            got = run(src.replace(old, new))
            failed = sorted(k for k, v in got.items() if not v)
        except Exception as e:  # a crash is not a named catch
            failed = [f"crash:{type(e).__name__}"]
        ok = any(k in failed for k in named)
        caught += ok
        print(f"  {'caught' if ok else 'NOT CAUGHT'}: {name} -> {failed}")
    if bad or caught != len(MUTANTS):
        print(f"OI GUARD FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"OI GUARD PASS ({len(base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
