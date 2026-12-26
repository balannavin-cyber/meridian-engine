#!/usr/bin/env python3
"""FIX1 (26 Dec): backfill_cycle.proof_rows, offline. Rule 0 -- what each cell would catch:
  F1 the time compared in UTC instead of IST (09:15 IST is 03:45 UTC; a UTC compare keeps nothing before 09:15 UTC)
  F2 the start minute excluded (> instead of >=): the 09:15 row must be compared
  F3 a row one minute before the start kept
  F4 the stride applied before the filter instead of after (it would change which post-start rows are compared)
  F5 a malformed --proof-from accepted (it must refuse, never fall back to "all rows")
  F6 no --proof-from: every row, then the stride, exactly as before the change
Run: python3 tests/test_backfill_proof_from.py   (exit 0 PASS, 1 FAIL)
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import backfill_cycle as bc  # noqa: E402

# 5-minute cycles 08:30 .. 15:45 IST on 2026-12-23, stored as UTC (as gex_cycle_history holds them)
hist = []
for m in range(8 * 60 + 30, 15 * 60 + 50, 5):
    u = m - 330
    hist.append({"ts": f"2026-12-23T{u // 60:02d}:{u % 60:02d}:05+00:00", "ist": f"{m // 60:02d}:{m % 60:02d}"})
fails = []
got = bc.proof_rows(hist, 1, "09:15")
if not got or got[0]["ist"] != "09:15":
    fails.append(f"F1/F2 first row {got[0]['ist'] if got else None}, want 09:15")
if any(h["ist"] < "09:15" for h in got):
    fails.append("F3 a row before 09:15 kept")
if len(got) != len([h for h in hist if h["ist"] >= "09:15"]):
    fails.append(f"F1 kept {len(got)}")
s2 = bc.proof_rows(hist, 2, "09:15")
if [h["ist"] for h in s2] != [h["ist"] for h in got][::2]:
    fails.append("F4 stride not applied after the filter")
for bad in ("9:15", "09.15", "24:00", "", "09:15:00"):
    try:
        bc.proof_rows(hist, 1, bad)
        fails.append(f"F5 accepted {bad!r}")
    except ValueError:
        pass
if bc.proof_rows(hist, 2, None) != hist[::2] or bc.proof_rows(hist, 1, None) != hist:
    fails.append("F6")
for f in fails:
    print("FAIL", f)
print("BACKFILL PROOF-FROM PASS" if not fails else f"BACKFILL PROOF-FROM FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
