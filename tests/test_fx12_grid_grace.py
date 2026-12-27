#!/usr/bin/env python3
"""FIX1 FX-12 redesign (engine ruling, 27 Dec 2026): an intraday product with data_contracts.grid_grace_s is judged
by its rows' own time against its grid, not by the age of its newest row at the checker's cycle mark.

The rule under test: grid points run from session_start_ist (NULL = 09:15) every cadence_min to the last point at or
before session_end_ist (NULL = the session close of the date). A grid point T is due once T + grid_grace_s has
passed. One grid point may be absent (a minute the broker did not answer is not MISSING), so the newest row must be
at or after the grid point BEFORE the latest due one. Until that point exists the product reads CLOSED.
Ruled values: futures_oi_1m cadence 1, start 09:15, grace 120 s; tape_live_cycle/label/wall cadence 5, start 09:20,
end 15:30, grace 180 s. Offline, pure: own_status only, no database.

What each cell catches (CLAUDE.md rule 0):
  G1 futures at the 09:15 cycle with only yesterday's row: not MISSING        -- red on main (reads MISSING)
  G2 the 14 Dec shape: 09:15 absent, rows from 09:16, judged at 09:20: OK
  G3 one minute absent mid-session (newest = the due point minus one): OK
  G4 absent due grid minutes at the head (engine ruling 27 Dec ~08:40: do not tighten the alarm):
     G4a 2 absent: DEGRADED (ADR-031 D2: partial, usable with a flag)       -- red on 16f3a32 (reads MISSING)
     G4b 4 absent: DEGRADED                                                 -- red on 16f3a32 (reads MISSING)
     G4c 5 absent: MISSING (absent minutes >= freshness_sla_min 5, the old five-minute rule)
     G4d tape: 2 absent points = 10 min >= its SLA 10: MISSING (no DEGRADED band for tape; G9b too)
  G5 futures at 09:30 with no row today (dead feed): MISSING; G5b at 09:20, its first judged cycle, too
  G6 tape at the 09:25 cycle with only yesterday's row: not MISSING            -- red on main (reads MISSING)
  G7 tape at 09:30 with the 09:25 row: OK; with only yesterday's row: MISSING
  G8 tape at the 15:40 and 15:45 cycles with its last row 15:30: OK (main already right, via session_end_ist;
     G8b catches a grid that runs past session_end_ist)
  G9 boundary: newest exactly at (due - cadence) is OK, one cadence earlier is MISSING
                                                                 -- G9a red on main (10.2 min > SLA 10)
 G10 a contract without grid_grace_s is judged exactly as before (old freshness: newest 30 min old -> MISSING)
Run: python3 tests/test_fx12_grid_grace.py   (exit 0 PASS, 1 FAIL)
"""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_contracts_shadow as m  # noqa: E402

IST = ZoneInfo("Asia/Kolkata")
FUT = {"product": "futures_oi_1m:NIFTY", "cadence_min": 1, "freshness_sla_min": 5,
       "expected_per_cycle": {"rows": [1, 3]}, "movement_cols": [], "session_start_ist": None,
       "session_end_ist": None, "grid_grace_s": 120}
TAPE = {"product": "tape_live_wall:NIFTY", "cadence_min": 5, "freshness_sla_min": 10,
        "expected_per_cycle": {"rows": [1, 1]}, "movement_cols": [], "session_start_ist": "09:20:00",
        "session_end_ist": "15:30:00", "grid_grace_s": 180}
DAY = (2026, 12, 16)   # an ordinary trading day after the 15:45 close took effect


def t(hh, mm, ss=0, day=DAY):
    return datetime(*day, hh, mm, ss, tzinfo=IST).astimezone(timezone.utc)


YDAY = t(15, 55, day=(2026, 12, 15))


def st(c, newest, as_of, rows=1):
    return m.own_status(c, newest, [{}] * rows, {}, as_of, True, None)[0]


fails = []


def want(cell, got, ok):
    if not ok(got):
        fails.append("%s got %s" % (cell, got))


want("G1", st(FUT, YDAY, t(9, 15, 20)), lambda s: s != "MISSING")
want("G2", st(FUT, t(9, 19), t(9, 20, 10)), lambda s: s == "OK")
want("G3", st(FUT, t(10, 57), t(11, 0, 10)), lambda s: s == "OK")          # due 10:58, newest 10:57
want("G4a", st(FUT, t(10, 56), t(11, 0, 10)), lambda s: s == "DEGRADED")   # 10:57 and 10:58 absent
want("G4b", st(FUT, t(10, 54), t(11, 0, 10)), lambda s: s == "DEGRADED")   # 10:55 to 10:58 absent
want("G4c", st(FUT, t(10, 53), t(11, 0, 10)), lambda s: s == "MISSING")    # 10:54 to 10:58 absent
want("G4d", st(TAPE, t(10, 45), t(11, 0, 10)), lambda s: s == "MISSING")   # 10:50 and 10:55 absent
want("G5", st(FUT, YDAY, t(9, 30, 10)), lambda s: s == "MISSING")
want("G5b", st(FUT, YDAY, t(9, 20, 10)), lambda s: s == "MISSING")
want("G6", st(TAPE, YDAY, t(9, 25, 10)), lambda s: s != "MISSING")
want("G7a", st(TAPE, t(9, 25), t(9, 30, 10)), lambda s: s == "OK")
want("G7b", st(TAPE, YDAY, t(9, 30, 10)), lambda s: s == "MISSING")
want("G8", st(TAPE, t(15, 30), t(15, 40, 10)), lambda s: s == "OK")
want("G8b", st(TAPE, t(15, 30), t(15, 45, 10)), lambda s: s == "OK")      # the last cycle: no point after 15:30 is due
want("G9a", st(TAPE, t(10, 50), t(11, 0, 10)), lambda s: s == "OK")        # due 10:55, newest 10:50
want("G9b", st(TAPE, t(10, 45), t(11, 0, 10)), lambda s: s == "MISSING")
old = {k: v for k, v in FUT.items() if k != "grid_grace_s"}
want("G10", st(old, t(10, 30), t(11, 0, 10)), lambda s: s == "MISSING")

for f in fails:
    print("FAIL", f)
print("FX-12 GRID GRACE PASS (17/17)" if not fails else "FX-12 GRID GRACE FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
