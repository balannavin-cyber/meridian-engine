#!/usr/bin/env python3
"""FX-01 (fix lane, FIX1): the recorder's calendar gate. Design: FIX1 checking pass section 2.
Offline: reuses the T0 fakes (FakeKite counts its calls, ManualClock, FakeS3) from tests/test_tape_t0.py.

  python3 tests/test_tape_fx01_calendar_gate.py [--root DIR]

What each cell would catch (CLAUDE.md rule 0); expected values are written from the calendar, not from a run:
  C1 Fri 2026-12-25 08:50 (Christmas, NSE/FAOP/71777): exit 0, CALENDAR_CLOSED, ZERO Kite calls -- red on the tree
     before FX-01 (it calls profile())
  C2 Sat 2026-12-26 11:50 (a boot start on a weekend): the same as C1
  C3 Mon 2026-11-02 08:50 (an ordinary session): records as before -- profile() is called, no CALENDAR_CLOSED
  C4 Sun 2026-11-08 Muhurat, listed in special_sessions.json: not refused (the rule engine alone reads a weekend
     as closed; the special session must override it)
  C5 a holiday with the calendar file missing: fail OPEN -- records (profile called) and logs CALENDAR_GATE_FAIL_OPEN
  C6 a holiday, 08:10 start: the early-exit path is unchanged (EARLY_EXIT, zero Kite calls)
  C7 a holiday, 16:05 start: the stop path, zero Kite calls
  C8 Tue 2027-01-26 08:50 (Republic Day, NSE/FAOP/78112): CALENDAR_CLOSED, zero Kite calls -- the shipped json is
     meridian-engine main's (bc359fb or later), not the stale S60 copy (engine condition, 26 Dec)
  C9 a weekday exchange holiday that is ALSO listed in special_sessions.json records (a special session overrides
     a computed closure on any closed day, not only a weekend)
  C10 a closed day is never silent: C1's log line and heartbeat name "holiday: Christmas"; C2's name "weekend"
  C11 every heartbeat (here an ordinary day) carries the shipped calendar's sha256[:12] and its last holiday date,
      computed in this test from the file itself, so a stale copy is visible daily
Last line: "TAPE FX-01 PASS (11/11)" or "TAPE FX-01 FAIL ...". Exit 0 / 1.
"""
import argparse
import importlib
import importlib.util
import json
import os
import shutil
import sys

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARGS = ap.parse_args()
ROOT = os.path.abspath(ARGS.root)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "tape_t1a"))


def _load_t0():
    saved = sys.argv
    sys.argv = ["test_tape_t0.py", "--root", ROOT]
    try:
        spec = importlib.util.spec_from_file_location("tape_t0_tests", os.path.join(ROOT, "tests", "test_tape_t0.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.argv = saved


T0 = _load_t0()
from services.tape_runner import config  # noqa: E402
import trading_calendar as TC  # noqa: E402

CAL = [{"date": "2026-11-08", "open": "14:20", "close": "15:40", "label": "Muhurat F&O per NSE/FAOP/76940"},
       {"date": "2026-12-25", "open": "14:20", "close": "15:40", "label": "test-only special on a weekday holiday"}]
CAL_PATH = os.path.join(T0.tmpdir(), "special.json")
with open(CAL_PATH, "w", encoding="utf-8") as fh:
    json.dump(CAL, fh)
REAL_CAL_FILE = TC.CALENDAR_FILE


NO_SPECIAL = os.path.join(T0.tmpdir(), "no_special.json")
with open(NO_SPECIAL, "w", encoding="utf-8") as fh:
    json.dump([CAL[0]], fh)


LAST = {}


def run(day, hms, cal_file=None, special=None):
    from services.tape_runner.recorder import Recorder
    config.SPECIAL_SESSIONS_PATH = special or NO_SPECIAL
    TC.CALENDAR_FILE = cal_file or REAL_CAL_FILE
    clock = T0.ManualClock(T0.ist_ns(day, hms))
    kite = T0.FakeKite()
    lines = []
    rec = Recorder(kite, lambda: T0.FakeTicker(), T0.FakeS3(), clock, root=T0.tmpdir(), bucket="test-bucket",
                   threaded=False, secrets=("SECRETKEY",), log=lines.append)
    code = rec.step(clock.now_ns())
    TC.CALENDAR_FILE = REAL_CAL_FILE
    LAST["hb"] = json.load(open(rec.heartbeat_path)) if os.path.exists(rec.heartbeat_path) else None
    if LAST["hb"] is None:
        rec._heartbeat(clock.now_ns())
        LAST["hb"] = json.load(open(rec.heartbeat_path))
    return code, rec.state, list(kite.calls), lines


def has(lines, s):
    return any(s in ln for ln in lines)


cells = []
code, st, calls, lines = run("2026-12-25", "08:50:00")
c10a = has(lines, "CALENDAR_CLOSED 2026-12-25 holiday: Christmas") and \
    LAST["hb"].get("calendar", {}).get("calendar_reason") == "holiday: Christmas"
cells.append(("C1", code == 0 and st == "CALENDAR_CLOSED" and calls == [], "code=%s state=%s kite=%s" % (code, st, calls)))
code, st, calls, lines = run("2026-12-26", "11:50:00")
c10b = has(lines, "CALENDAR_CLOSED 2026-12-26 weekend") and LAST["hb"].get("calendar", {}).get("calendar_reason") == "weekend"
cells.append(("C2", code == 0 and st == "CALENDAR_CLOSED" and calls == [], "code=%s state=%s kite=%s" % (code, st, calls)))
code, st, calls, lines = run("2026-11-02", "08:50:00")
import hashlib  # noqa: E402
_raw = open(REAL_CAL_FILE, "rb").read()
_want = (hashlib.sha256(_raw).hexdigest()[:12], max(h["date"] for h in json.loads(_raw)["holidays"]))
_hbc = LAST["hb"].get("calendar", {})
c11 = (_hbc.get("calendar_sha"), _hbc.get("calendar_last_holiday")) == _want
c11_info = "hb=%s want=%s" % ((_hbc.get("calendar_sha"), _hbc.get("calendar_last_holiday")), _want)
cells.append(("C3", "profile" in calls and st != "CALENDAR_CLOSED" and not has(lines, "CALENDAR_"),
              "state=%s kite=%s" % (st, calls)))
code, st, calls, lines = run("2026-11-08", "13:56:00")
cells.append(("C4", "profile" in calls and st != "CALENDAR_CLOSED", "state=%s kite=%s" % (st, calls)))
missing = os.path.join(T0.tmpdir(), "no_such_calendar.json")
from pathlib import Path  # noqa: E402
code, st, calls, lines = run("2026-12-25", "08:50:00", cal_file=Path(missing))
cells.append(("C5", "profile" in calls and st != "CALENDAR_CLOSED" and has(lines, "CALENDAR_GATE_FAIL_OPEN"),
              "state=%s kite=%s fail_open_logged=%s" % (st, calls, has(lines, "CALENDAR_GATE_FAIL_OPEN"))))
code, st, calls, lines = run("2026-12-25", "08:10:00")
cells.append(("C6", code == 0 and st == "EARLY_EXIT" and calls == [], "code=%s state=%s kite=%s" % (code, st, calls)))
code, st, calls, lines = run("2026-12-25", "16:05:00")
cells.append(("C7", calls == [] and st != "CALENDAR_CLOSED", "code=%s state=%s kite=%s" % (code, st, calls)))
code, st, calls, lines = run("2027-01-26", "08:50:00")
cells.append(("C8", code == 0 and st == "CALENDAR_CLOSED" and calls == [], "code=%s state=%s kite=%s" % (code, st, calls)))
code, st, calls, lines = run("2026-12-25", "13:56:00", special=CAL_PATH)
cells.append(("C9", "profile" in calls and st != "CALENDAR_CLOSED", "state=%s kite=%s" % (st, calls)))

cells.append(("C10", c10a and c10b, "christmas=%s weekend=%s" % (c10a, c10b)))
cells.append(("C11", c11, c11_info))
for d in T0.TMP:
    shutil.rmtree(d, ignore_errors=True)
ok = sum(1 for c in cells if c[1])
for name, good, info in cells:
    print("%s %s  %s" % ("ok" if good else "XX", name, info))
print("TAPE FX-01 %s (%d/%d)" % ("PASS" if ok == len(cells) else "FAIL", ok, len(cells)))
sys.exit(0 if ok == len(cells) else 1)
