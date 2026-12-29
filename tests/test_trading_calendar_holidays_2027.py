#!/usr/bin/env python3
"""FX-05 (fix lane, FIX1, 2026-12-26): the 2027 holiday list in trading_calendar.json.

Source: NSE circular NSE/FAOP/78112 (22 Dec 2026, equity derivatives; the same ten weekdays in NSE/CMTR/78111) and
BSE notice 20261222-8 (22 Dec 2026, equity and equity derivatives): ten weekday holidays. The nine holidays that
fall on a Saturday or Sunday need no entry (the weekend rule closes them). Muhurat trading on Fri 29 Oct 2027 is
NOT entered, and by ruling no special_sessions row is added for it (engine, 29 Dec 2026: MERIDIAN does not
capture Muhurat; tests/test_trading_calendar_muhurat_2027.py pins the day closed).
Until this change the file held no 2027 date, so 26 Jan 2027 (Republic Day) read as a trading day.

What each cell would catch (Rule 0):
  K1 2027-01-26 reads open                    (the defect itself; red on the old file)
  K2 the 2027 holiday set differs from the ten circular dates (a missing or extra date)
  K3 a neighbour of a holiday reads closed    (Mon 25 Jan, Wed 27 Jan, Thu 28 Oct 2027)
  K4 Sat 6 Mar 2027 (Mahashivratri, a weekend holiday) reads open (weekend rule broken by the edit)
  K5 the 2026 list changed by the edit        (the 2026 test's 16 dates)
Run: python3 tests/test_trading_calendar_holidays_2027.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from trading_calendar import get_session_config_for_date as cfg  # noqa: E402

EXPECTED_2027 = {
    "2027-01-26", "2027-03-10", "2027-03-22", "2027-03-26", "2027-04-14",
    "2027-04-15", "2027-04-19", "2027-05-17", "2027-06-16", "2027-10-29",
}
EXPECTED_2026_COUNT = 16


def main() -> int:
    fails = []
    if cfg("2027-01-26").is_open:
        fails.append("K1 2027-01-26 reads open")
    hol = json.loads((REPO / "trading_calendar.json").read_text())["holidays"]
    held = {h["date"] for h in hol if h["date"].startswith("2027-")}
    if held != EXPECTED_2027:
        fails.append(f"K2 2027 set: missing {sorted(EXPECTED_2027 - held)} extra {sorted(held - EXPECTED_2027)}")
    for d in sorted(EXPECTED_2027):
        if cfg(d).is_open:
            fails.append(f"K2 {d} reads open")
    for d in ("2027-01-25", "2027-01-27", "2027-10-28"):
        if not cfg(d).is_open:
            fails.append(f"K3 {d} reads closed")
    if cfg("2027-03-06").is_open:
        fails.append("K4 2027-03-06 (Saturday) reads open")
    if len({h["date"] for h in hol if h["date"].startswith("2026-")}) != EXPECTED_2026_COUNT:
        fails.append("K5 the 2026 list changed")
    for f in fails:
        print("FAIL", f)
    print("CALENDAR 2027 PASS (5/5)" if not fails else f"CALENDAR 2027 FAIL ({len(fails)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
