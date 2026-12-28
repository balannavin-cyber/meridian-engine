#!/usr/bin/env python3
"""TD-S110-NEW-15 (fix lane, 28 Dec 2026): the feed preflight's failure alert must tell the operator the current fix.
The old text sent him to refresh_kite_token.py on MALPHA, a path retired 28 Dec 2026 11:26 IST. Reads the script's
own text only (bin/wsfeed_preflight.sh); nothing runs, no .env is read.

  T1 the alert names no retired path (no "MALPHA", no "refresh_kite_token")      -- red on main
  T2 the alert says to log in to Kite again (the callback places the token)      -- red on main
  T3 the alert says no restart is needed and that the feed retries (engine 28 Dec: merdian-wsfeed-retry.timer runs
     bin/wsfeed_retry.sh every 5 min, 09:15-15:25 IST, and each start re-reads .env)  -- red on d08a8c9
  T5 the alert says to press Confirm, and names the tape recorder (a login after 08:45 IST ends its session) and the
     order-flow lane                                                                   -- red on d08a8c9
  T4 the alert still goes through bin/wsfeed_alert.sh with the 30-minute dedupe and "PREFLIGHT FAILED"
Run: python3 tests/test_wsfeed_preflight_text.py   (exit 0 PASS, 1 FAIL)
"""
import re
import sys
from pathlib import Path

src = (Path(__file__).resolve().parents[1] / "bin" / "wsfeed_preflight.sh").read_text(encoding="utf-8")
lines = [l for l in src.splitlines() if "wsfeed_alert.sh" in l and not l.lstrip().startswith("#")]
alert = lines[0] if len(lines) == 1 else ""
fails = []
if not alert:
    fails.append("T0 expected exactly one alert line, found %d" % len(lines))
if re.search(r"MALPHA|refresh_kite_token", alert):
    fails.append("T1 the alert names a retired path")
if "log in to Kite again" not in alert or "callback places the token" not in alert:
    fails.append("T2 the alert does not say: log in to Kite again (the callback places the token)")
if "no restart needed" not in alert or "retries every 5 min" not in alert or "restart the feed" in alert:
    fails.append("T3 the alert does not say the feed retries with no restart needed")
if "Confirm" not in alert or "tape recorder" not in alert or "order-flow lane" not in alert:
    fails.append("T5 the alert does not say to press Confirm and name the tape recorder / order-flow lane")
if not ("WSFEED_DEDUPE_S=1800" in alert and "PREFLIGHT FAILED" in alert):
    fails.append("T4 the alert lost its dedupe or its PREFLIGHT FAILED marker")
for f in fails:
    print("FAIL", f)
print("WSFEED PREFLIGHT TEXT PASS (5/5)" if not fails else "WSFEED PREFLIGHT TEXT FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
