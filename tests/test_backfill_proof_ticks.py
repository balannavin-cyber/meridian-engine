#!/usr/bin/env python3
"""FIX1 (26 Dec; engine's condition on the 23 Dec rebuild): backfill_cycle.proof_rows(skip_low_ticks=True) leaves
out the rows the writer stamped with one spot tick or none, decided per row from the stored session_gate_ticks,
never by a clock. Offline. Rule 0 -- what each cell would catch:
  T1 the 23 Dec NIFTY pattern (08:30-09:10 ticks 0, 09:15 ticks 1, 09:20 on >= 6): exactly 10 rows out, 09:20 first
  T2 the boundary: a 2-tick row is kept (catches < 2 written as <= 2, or <= 1 written as < 1)
  T3 a low-tick row in mid-session is left out too (catches a clock cut "from the first row above one tick")
  T4 a row with no stored tick count refuses (catches NULL read as 0 or as kept)
  T5 the switch off: the selection is exactly what it was before this change
  T6 the stride applies after the tick filter
Run: python3 tests/test_backfill_proof_ticks.py   (exit 0 PASS, 1 FAIL)
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import backfill_cycle as bc  # noqa: E402


def day(ticks_at):
    out = []
    for m in range(8 * 60 + 30, 15 * 60 + 50, 5):
        u = m - 330
        out.append({"ts": f"2026-12-23T{u // 60:02d}:{u % 60:02d}:05+00:00", "ist": f"{m // 60:02d}:{m % 60:02d}",
                    "session_gate_ticks": ticks_at(m)})
    return out


nifty = day(lambda m: 0 if m < 9 * 60 + 15 else (1 if m == 9 * 60 + 15 else 6 + (m - 9 * 60 - 20)))
fails = []
kept = bc.proof_rows(nifty, 1, None, True)
if len(nifty) - len(kept) != 10 or kept[0]["ist"] != "09:20":
    fails.append(f"T1 left out {len(nifty) - len(kept)}, first kept {kept[0]['ist'] if kept else None}")
two = day(lambda m: 2 if m == 9 * 60 + 15 else (0 if m < 9 * 60 + 15 else 9))
if "09:15" not in [h["ist"] for h in bc.proof_rows(two, 1, None, True)]:
    fails.append("T2 a 2-tick row was left out")
mid = day(lambda m: 1 if m == 12 * 60 else 9)
got = [h["ist"] for h in bc.proof_rows(mid, 1, None, True)]
if "12:00" in got or len(got) != len(mid) - 1:
    fails.append("T3 a mid-session 1-tick row was kept")
nul = day(lambda m: None if m == 10 * 60 else 9)
try:
    bc.proof_rows(nul, 1, None, True)
    fails.append("T4 a row with no tick count was accepted")
except ValueError:
    pass
if bc.proof_rows(nifty, 2, "09:20", False) != bc.proof_rows(nifty, 2, "09:20") or \
        bc.proof_rows(nul, 1, None, False) != nul:
    fails.append("T5 the switch off changed the selection")
if [h["ist"] for h in bc.proof_rows(nifty, 2, None, True)] != [h["ist"] for h in kept][::2]:
    fails.append("T6 stride not applied after the tick filter")
for f in fails:
    print("FAIL", f)
print("BACKFILL PROOF-TICKS PASS" if not fails else f"BACKFILL PROOF-TICKS FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
