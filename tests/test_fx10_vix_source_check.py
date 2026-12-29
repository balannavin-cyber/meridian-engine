#!/usr/bin/env python3
"""FX-10 step 2: offline test of scripts/fx10_vix_source_check.py (fake Dhan, fake table; no network).

What each cell would catch (CLAUDE.md rule 0):
  V1 every common day under 0.05 -> PASS, exit 0; exactly one Dhan call and one table read
  V2 one day exactly 0.05 off -> FAIL (the bar is strict), and that date is named
  V3 Dhan returns no candle -> FAIL, never a vacuous PASS on no common day
  V4 Dhan lacks a day the table holds -> FAIL, and that date is listed under "stored only"
  V5 nothing printed carries a VIX value (only dates, counts and differences)
  V6 refused Mon-Fri 08:30-15:55 IST, before any call
  V7 Dhan timestamps are read as IST dates (a 00:00 IST candle is 18:30 UTC the day before)
  V8 11 Mar is reported on its own and kept out of the bar (a large 11 Mar difference still PASSes)
  V9 a Dhan refusal prints its HTTP status and code, exits 2, and prints no credential
  V10 a stored WEEKEND date that Dhan lacks (a special session such as Muhurat, Sun 8 Nov 2026) is listed and does
      not FAIL the check; a stored weekday that Dhan lacks still FAILs (V4). The table holds 7 weekend rows (read 29 Dec)
  V11 the request ends on 27 Nov because Dhan leaves the end date out (as in the CAS-close job); a candle Dhan returns
      for a date after 26 Nov is dropped before the "daily candles" count is printed and is never compared (engine, 29 Dec)
Run: python3 tests/test_fx10_vix_source_check.py   (exit 0 PASS, 1 FAIL)
"""
import importlib.util
import os
import random
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fx10", REPO / "scripts" / "fx10_vix_source_check.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
IST = ZoneInfo("Asia/Kolkata")
NOW = datetime(2026, 12, 29, 16, 30, tzinfo=IST)
for k, v in {"SUPABASE_URL": "https://x", "SUPABASE_SERVICE_ROLE_KEY": "svc-key-secret",
             "DHAN_API_TOKEN": "dhan-token-secret", "DHAN_CLIENT_ID": "cid-secret"}.items():
    os.environ[k] = v


def trading_days():
    d, out = date(2026, 3, 11), []
    while d <= date(2026, 11, 26):
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


DAYS = trading_days()
rnd = random.Random(3)
STORED = {d: round(rnd.uniform(10.5, 24.5), 4) for d in DAYS}


class Resp:
    def __init__(self, status, body):
        self.status_code, self._b = status, body

    def json(self):
        return self._b


class Fake:
    def __init__(self, dhan, status=200):
        self.dhan, self.status, self.posts, self.gets = dhan, status, [], []

    def post(self, url, json=None, timeout=None, headers=None):
        self.posts.append(json)
        if self.status != 200:
            return Resp(self.status, {"errorCode": "DH-904", "errorMessage": "rate"})
        ts = [int(datetime(d.year, d.month, d.day, tzinfo=IST).timestamp()) for d in self.dhan]
        return Resp(200, {"timestamp": ts, "close": [self.dhan[d] for d in self.dhan]})

    def get(self, url, timeout=None, headers=None, params=None):
        self.gets.append(params)
        return Resp(200, [{"trade_date": str(d), "vix_value": v} for d, v in sorted(STORED.items())])


def run(fake, now=NOW):
    out = []
    rc = m.main(post=fake.post, get=fake.get, now=now, out=out.append)
    return rc, "\n".join(out)


fails = []
same = {d: v + 0.004 for d, v in STORED.items()}
f1 = Fake(same); rc, o = run(f1)
if not (rc == 0 and o.endswith("PASS") and len(f1.posts) == 1 and len(f1.gets) == 1):
    fails.append("V1 agreeing sources: rc=%s posts=%d gets=%d" % (rc, len(f1.posts), len(f1.gets)))

d2 = dict(same); bad = DAYS[40]; keep = STORED[bad]
STORED[bad], d2[bad] = 0.0, 0.05        # a difference of exactly 0.05 in floating point
rc, o = run(Fake(d2))
STORED[bad] = keep
if not (rc == 1 and o.endswith("FAIL") and str(bad) in o and "days over the bar 1" in o):
    fails.append("V2 a 0.05 difference: rc=%s" % rc)

rc, o = run(Fake({}))
if not (rc == 1 and o.endswith("FAIL")):
    fails.append("V3 no Dhan candle: rc=%s" % rc)

d4 = dict(same); gone = DAYS[100]; del d4[gone]
rc, o = run(Fake(d4))
if not (rc == 1 and "stored only 1" in o and str(gone) in o):
    fails.append("V4 a missing Dhan day: rc=%s" % rc)

rc, o = run(Fake(same))
leaked = [v for v in list(STORED.values()) + list(same.values()) if re.search(r"(?<![\d.])%s" % re.escape(f"{v:.2f}"), o)]
if leaked:
    fails.append("V5 a VIX value was printed: %s" % leaked[:2])

f6 = Fake(same); rc, o = run(f6, now=datetime(2026, 12, 29, 10, 0, tzinfo=IST))
if not (rc == 2 and not f6.posts and not f6.gets):
    fails.append("V6 market hours: rc=%s posts=%d" % (rc, len(f6.posts)))

f7 = Fake(same); rc, o = run(f7)
if not (rc == 0 and "Dhan only 0" in o and "stored only 0" in o):
    fails.append("V7 timestamps not read as IST dates: rc=%s %s" % (rc, o.splitlines()[1] if len(o.splitlines()) > 1 else o))

d8 = dict(same); d8[date(2026, 3, 11)] = STORED[date(2026, 3, 11)] + 0.145
rc, o = run(Fake(d8))
if not (rc == 0 and "11 Mar 2026 (flagged row, not in the bar): difference" in o):
    fails.append("V8 11 Mar inside the bar or not reported: rc=%s" % rc)

rc, o = run(Fake(same, status=429))
if not (rc == 2 and "HTTP 429" in o and "DH-904" in o and not re.search(r"secret", o)):
    fails.append("V9 refusal: rc=%s out=%r" % (rc, o[-120:]))

STORED[date(2026, 11, 8)] = 12.3456                 # a Sunday session row (Muhurat 2026), absent at Dhan
rc, o = run(Fake(same))
if not (rc == 0 and "stored only, weekend: 2026-11-08" in o and "stored only 0" in o):
    fails.append("V10 a stored weekend date failed the check or was not listed: rc=%s" % rc)
del STORED[date(2026, 11, 8)]

d11 = dict(same); d11[date(2026, 11, 27)] = 15.0
n_in = len([d for d in same if date(2026, 3, 11) <= d <= date(2026, 11, 26)])
f11 = Fake(d11); rc, o = run(f11)
if not (rc == 0 and f"Dhan HTTP 200, {n_in} daily candles" in o and "2026-11-27" not in o
        and f11.posts[0]["toDate"] == "2026-11-27"):
    fails.append("V11 a candle after 26 Nov was counted or compared: rc=%s %s" % (rc, o.splitlines()[0] if o else o))

for x in fails:
    print("FAIL", x)
print("FX10 SOURCE CHECK TEST PASS (11/11)" if not fails else "FX10 SOURCE CHECK TEST FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
