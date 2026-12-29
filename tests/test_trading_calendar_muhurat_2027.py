#!/usr/bin/env python3
"""Muhurat 2027 guard (fix lane, FIX1; engine ruling 29 Dec 2026).

Muhurat trading 2027 falls on Fri 29 Oct 2027, which trading_calendar.json lists as the holiday "Diwali Laxmi
Pujan". trading_calendar.get_session_config_for_date reads the weekend (rule 1), then the holiday (rule 2), then
the special session (rule 3), so that day reads CLOSED even if a special_sessions entry is added for it. Ruled
29 Dec 2026: (a) no code change, the holiday rule stays first: MERIDIAN does not capture Muhurat (ADR-020
Amendment A), and a 29 Oct 2027 read as open would run the day-time chain on a closed market; (b) this guard
test; (c) Amendment A's last sentence corrected by the engine; (d) no special_sessions row for 2027.
The code is already right, so this test is green on main; it is shown red by its mutant (rules 2 and 3 swapped).

What each cell would catch (CLAUDE.md rule 0):
  G1 2027-10-29 reads open on the checked-in file
  G2 2027-10-29 reads open once a special_sessions entry for it is added (the order of rules 2 and 3)
  G3 a weekday special session on a date that is NOT a holiday stops reading open (Amendment A, as corrected)
  G4 a weekend special session reads open (Amendment A: weekend Muhurat not captured)
  G5 the gate's absent-row path (core.trading_calendar_gate._resolve_absent_day) reads 2027-10-29 as open
     with the entry added
  G6 trading_calendar.json carries a special_sessions entry dated 2027 (ruling d)
Mutant: rules 2 and 3 swapped in trading_calendar.py -- must fail G2 and G5.
Run: python3 tests/test_trading_calendar_muhurat_2027.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import copy
import io
import contextlib
import json
import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
SRC = REPO / "trading_calendar.py"
JSON = REPO / "trading_calendar.json"

import trading_calendar as tc_real  # noqa: E402
import core.trading_calendar_gate as gate  # noqa: E402

PLANTED = [
    {"date": "2027-10-29", "name": "Muhurat (planted by the test)", "open_time": "18:00", "close_time": "19:00"},
    {"date": "2027-11-03", "name": "weekday special, not a holiday (planted)", "open_time": "10:00", "close_time": "11:00"},
    {"date": "2027-10-31", "name": "weekend special (planted)", "open_time": "18:00", "close_time": "19:00"},
]


def cells(tc) -> list[str]:
    fails = []
    base = json.loads(JSON.read_text(encoding="utf-8"))
    # G1 the checked-in file
    if tc.get_session_config_for_date("2027-10-29").is_open:
        fails.append("G1 2027-10-29 reads open on the checked-in file")
    planted = copy.deepcopy(base)
    planted["special_sessions"] = list(planted.get("special_sessions", [])) + PLANTED
    real_load = tc._load_calendar_data
    tc._load_calendar_data = lambda: copy.deepcopy(planted)
    saved = sys.modules.get("trading_calendar")
    sys.modules["trading_calendar"] = tc          # the gate imports it by name
    try:
        c2 = tc.get_session_config_for_date("2027-10-29")
        if c2.is_open or c2.special_session:
            fails.append("G2 2027-10-29 with a special_sessions entry reads open=%s special=%s" % (c2.is_open, c2.special_session))
        c3 = tc.get_session_config_for_date("2027-11-03")
        if not (c3.is_open and c3.special_session and c3.open_time.strftime("%H:%M") == "10:00"):
            fails.append("G3 a weekday special session on a non-holiday does not read open with its times")
        if tc.get_session_config_for_date("2027-10-31").is_open:
            fails.append("G4 a weekend special session reads open")
        with contextlib.redirect_stderr(io.StringIO()):
            g5 = gate._resolve_absent_day("2027-10-29")
        if g5 is not False:
            fails.append("G5 the gate's absent-row path reads 2027-10-29 as %r" % g5)
    finally:
        tc._load_calendar_data = real_load
        if saved is not None:
            sys.modules["trading_calendar"] = saved
    # G6 no 2027 special_sessions row in the checked-in file
    rows_2027 = [s for s in base.get("special_sessions", []) if str(s.get("date", "")).startswith("2027")]
    if rows_2027:
        fails.append("G6 trading_calendar.json carries %d special_sessions row(s) for 2027" % len(rows_2027))
    return fails


fails = cells(tc_real)
for f in fails:
    print("FAIL", f)

# Mutant: rules 2 and 3 swapped
src = SRC.read_text(encoding="utf-8")
r2, r3, r4 = (src.index("    # Rule 2: NSE holiday"), src.index("    # Rule 3: Special session"),
              src.index("    # Rule 4: Normal trading day"))
mutated = src[:r2] + src[r3:r4] + src[r2:r3] + src[r4:]
mod = types.ModuleType("trading_calendar")
mod.__file__ = str(SRC)
exec(compile(mutated, str(SRC), "exec"), mod.__dict__)
mf = cells(mod)
caught = any(x.startswith("G2") for x in mf) and any(x.startswith("G5") for x in mf)
print("mutant rules 2 and 3 swapped: %s (%s)" % ("caught" if caught else "NOT caught", "; ".join(x[:2] for x in mf) or "no cell failed"))
if not caught:
    fails.append("mutant rules 2 and 3 swapped not caught by G2 and G5")

print("MUHURAT 2027 GUARD PASS (6/6, mutant caught)" if not fails else "MUHURAT 2027 GUARD FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
