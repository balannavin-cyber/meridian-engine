#!/usr/bin/env python3
"""Fix lane FIX1 (FX-04 follow-up): seed_trading_calendar.py must CLOSE an existing open row for a day the calendar
json now reads closed. Today it writes closed days with ignore-duplicates, so a holiday added to the json after its
date was first seeded open stays open in the table (25 Dec 2026 needed a hand UPDATE, FX-04; S60 the same).
Offline: requests.post / requests.patch are recorded, no network; the window is pinned to 20 Jan 2027, so the real
trading_calendar.json gives 26 Jan 2027 (Republic Day) as a closed day inside it.

What each cell catches (CLAUDE.md rule 0):
  S1 a closed day in the window is PATCHed to is_open=false                         -- red on main (no PATCH)
  S2 that PATCH touches only rows that are open AND not a special session (an operator-set special session, e.g.
     Muhurat, is never closed by the seeder), and only the window's closed dates     -- red on main
  S3 the PATCH sets the closed-row fields (is_open false, open/close/eod time null, holiday_name, notes)
                                                                                     -- red on main
  S4 a failing PATCH makes the run exit 1                                            -- red on main
  S5 the open-day upsert is unchanged (merge-duplicates, 26 Jan absent from it, 27 Jan present)
  S6 --dry-run writes nothing
  S7 a failing PATCH does not stop the open-day upsert: the upsert still runs, then the run exits 1 (engine note (a),
     28 Dec: otherwise a lasting PATCH fault would also stop new open days being seeded)  -- red on 5d36c3e
Run: python3 tests/test_seed_trading_calendar_close.py   (exit 0 PASS, 1 FAIL)
"""
import contextlib
import io
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["SUPABASE_URL"] = "https://example.invalid"
os.environ["SUPABASE_SERVICE_ROLE_KEY"] = "test-not-a-key"
import seed_trading_calendar as S  # noqa: E402

S.now_ist = lambda: datetime(2027, 1, 20, 7, 0)


class Resp:
    def __init__(self, code, body):
        self.status_code, self._b = code, body
        self.text = json.dumps(body)

    def json(self):
        return self._b


def run(argv, patch_code=200):
    calls = []

    def post(url, headers=None, data=None, timeout=None):
        calls.append(("POST", url, headers, json.loads(data)))
        return Resp(201, [])

    def patch(url, headers=None, data=None, timeout=None):
        calls.append(("PATCH", url, headers, json.loads(data)))
        return Resp(patch_code, [{"trade_date": "2027-01-26"}] if patch_code == 200 else {"message": "x"})

    S.requests.post, S.requests.patch = post, patch
    sys.argv = ["seed_trading_calendar.py"] + argv
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        rc = S.main()
    return rc, calls, out.getvalue()


fails = []
rc, calls, out = run([])
patches = [c for c in calls if c[0] == "PATCH"]
closed = sorted(r["trade_date"] for c in calls if c[0] == "POST" and "ignore-duplicates" in c[2]["Prefer"] for r in c[3])
if not patches:
    fails.append("S1 no PATCH closes an existing open row for a closed day")
else:
    qs = [parse_qs(urlsplit(c[1]).query) for c in patches]
    dates = sorted(q.get("trade_date", [""])[0].replace("eq.", "") for q in qs)
    if not (all(q.get("is_open") == ["eq.true"] and q.get("is_special_session") == ["not.is.true"] for q in qs)
            and dates == closed and "2027-01-26" in dates and "2027-01-27" not in dates and "2027-01-25" not in dates):
        fails.append("S2 PATCH filter wrong: dates %s (closed %s), first %s" % (dates, closed, qs[0]))
    bad = [c[3] for c in patches if not ({"open_time", "close_time", "final_eod_ltp_time"} <= set(c[3])
           and c[3].get("is_open") is False and c[3].get("open_time") is None
           and c[3].get("close_time") is None and c[3].get("final_eod_ltp_time") is None
           and c[3].get("holiday_name") and c[3].get("notes"))]
    if bad:
        fails.append("S3 PATCH body wrong: %s" % bad[0])
rc4, _, _ = run([], patch_code=500)
if rc4 != 1:
    fails.append("S4 a failing PATCH exits %s, want 1" % rc4)
ups = [c for c in calls if c[0] == "POST" and "merge-duplicates" in c[2]["Prefer"]]
if not (ups and rc == 0 and not any(r["trade_date"] == "2027-01-26" for r in ups[0][3])
        and any(r["trade_date"] == "2027-01-27" for r in ups[0][3])):
    fails.append("S5 open-day upsert changed (rc %s)" % rc)
rc7, calls7, _ = run([], patch_code=500)
up7 = [c for c in calls7 if c[0] == "POST" and "merge-duplicates" in c[2]["Prefer"]]
if not (rc7 == 1 and up7 and any(r["trade_date"] == "2027-01-27" for r in up7[0][3])):
    fails.append("S7 a failing PATCH stopped the open-day upsert (rc %s, upserts %d)" % (rc7, len(up7)))
rcd, callsd, _ = run(["--dry-run"])
if callsd or rcd != 0:
    fails.append("S6 --dry-run wrote: %s" % [c[0] for c in callsd])

for f in fails:
    print("FAIL", f)
print("SEED CLOSE PASS (7/7)" if not fails else "SEED CLOSE FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
