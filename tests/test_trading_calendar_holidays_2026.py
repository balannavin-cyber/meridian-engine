#!/usr/bin/env python3
"""TD-FIX1-NEW-1 (fix lane, FIX1, 2026-12-23): the 2026 holiday list in trading_calendar.json.

Source: NSE circular NSE/FAOP/71777 (12 Dec 2025), 15 equity-derivative holidays, plus the
15 Jan 2026 holiday (Maharashtra municipal elections) declared later: 16 dates. Until this
change the file held 15 and Christmas (Fri 2026-12-25) was the one missing, so the rule
engine, the seeder and every gate read 25 Dec as a trading day.

What each cell would catch (Rule 0):
  H1 2026-12-25 reads open                   (the defect itself; red on the old file)
  H2 the 2026 holiday set differs from the 16 circular dates (a missing or extra date)
  H3 Thu 24 Dec or Mon 28 Dec reads closed   (a fix that closes the wrong neighbour)
  H4 Sat 26 Dec reads open                   (weekend rule broken by the edit)
Run: python3 tests/test_trading_calendar_holidays_2026.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from trading_calendar import get_session_config_for_date as cfg  # noqa: E402

EXPECTED_2026 = {
    "2026-01-15", "2026-01-26", "2026-03-03", "2026-03-26", "2026-03-31", "2026-04-03",
    "2026-04-14", "2026-05-01", "2026-05-28", "2026-06-26", "2026-09-14", "2026-10-02",
    "2026-10-20", "2026-11-10", "2026-11-24", "2026-12-25",
}


def main() -> int:
    fails = []
    if cfg("2026-12-25").is_open:
        fails.append("H1 2026-12-25 reads open")
    held = {h["date"] for h in json.loads((REPO / "trading_calendar.json").read_text())["holidays"]
            if h["date"].startswith("2026-")}
    if held != EXPECTED_2026:
        fails.append(f"H2 2026 set: missing {sorted(EXPECTED_2026 - held)} extra {sorted(held - EXPECTED_2026)}")
    for d in ("2026-12-24", "2026-12-28"):
        if not cfg(d).is_open:
            fails.append(f"H3 {d} reads closed")
    if cfg("2026-12-26").is_open:
        fails.append("H4 2026-12-26 (Saturday) reads open")
    for f in fails:
        print("FAIL", f)
    print("CALENDAR 2026 PASS (4/4)" if not fails else f"CALENDAR 2026 FAIL ({len(fails)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
