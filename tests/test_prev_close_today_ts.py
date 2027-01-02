#!/usr/bin/env python3
"""FX-70 C3 time parse (engine 2 Jan 2027 08:43 IST). Offline: no network, no database, no Telegram.

The database drops trailing zeros from a time's fraction of a second ('...03:35:07.12345+00:00'), and Python 3.10's
fromisoformat takes only 0, 3 or 6 digits. refresh_equity_intraday_last.py gives every row of a load one time, so on
about one day in ten core.prev_close_today.loaded_today refused every close loaded that day: breadth not written all
day, and a false alert. Python 3.11 and later accept the forms, so these cells are red on 677eeb1 only under 3.10;
a green run on 3.11+ proves nothing.

What each cell would catch (CLAUDE.md rule 0):
  T1 a close loaded today, its time carrying a fraction of 0-6 digits, counts as today (7 forms)   -- red on 3.10
  T2 yesterday's close is still refused in every one of those forms                               -- passes on main
  T3 garbage is still refused: None, '', 'not-a-time', an hour of 25, a number                    -- passes on main
  T4 a time with no offset is read as UTC, as before                                              -- passes on main
  M1 build_momentum_features_local._fresh_breadth_rows: a breadth row 20 minutes old whose time has a
     4-digit fraction is treated as absent (the FX-70 15-minute floor); one 5 minutes old is kept  -- red on 3.10
Run: python3 tests/test_prev_close_today_ts.py   (exit 0 PASS, 1 FAIL)
"""
import importlib.util
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
IST = timezone(timedelta(hours=5, minutes=30))
FRACS = ["", ".1", ".12", ".123", ".1234", ".12345", ".123456"]
NOW = datetime(2027, 1, 4, 11, 0, tzinfo=IST)

results = []


def cell(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as e:  # noqa: BLE001 -- a cell reports any failure as its own
        results.append((name, False, f"{type(e).__name__}: {e}"))


def pct():
    spec = importlib.util.spec_from_file_location("pct", REPO / "core" / "prev_close_today.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def t1():
    m = pct()
    got = {f: m.loaded_today(f"2027-01-04T03:35:07{f}+00:00", NOW) for f in FRACS}
    assert all(got.values()), {f or "(none)": v for f, v in got.items()}


def t2():
    m = pct()
    got = {f: m.loaded_today(f"2027-01-03T03:35:07{f}+00:00", NOW) for f in FRACS}
    assert not any(got.values()), {f or "(none)": v for f, v in got.items()}


def t3():
    m = pct()
    bad = [None, "", "not-a-time", "2027-01-04T25:00:00+00:00", 12345]
    got = {repr(b): m.loaded_today(b, NOW) for b in bad}
    assert not any(got.values()), got


def t4():
    m = pct()
    assert m.loaded_today("2027-01-04T03:35:07.123", NOW) and not m.loaded_today("2027-01-03T03:35:07.123", NOW)


def momentum():
    import os
    os.environ.setdefault("SUPABASE_URL", "https://x.invalid")
    os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "test-not-a-key")
    sys.modules["dotenv"] = types.SimpleNamespace(load_dotenv=lambda *a, **k: None)
    sys.modules["postgrest"] = types.ModuleType("postgrest")
    sys.modules["postgrest.exceptions"] = types.SimpleNamespace(APIError=Exception)
    sys.modules["supabase"] = types.SimpleNamespace(create_client=lambda *a, **k: object(), Client=object)
    sys.modules["core.execution_log"] = types.SimpleNamespace(ExecutionLog=object)
    spec = importlib.util.spec_from_file_location("bmf", REPO / "build_momentum_features_local.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def m1():
    m = momentum()
    now = datetime(2027, 1, 4, 5, 30, tzinfo=timezone.utc)
    old = (now - timedelta(minutes=20)).isoformat()[:19] + ".1234+00:00"
    new = (now - timedelta(minutes=5)).isoformat()[:19] + ".1234+00:00"
    import contextlib, io
    with contextlib.redirect_stderr(io.StringIO()):
        stale = m._fresh_breadth_rows([{"ts": old, "breadth_score": 1.0}], now)
        fresh = m._fresh_breadth_rows([{"ts": new, "breadth_score": 1.0}], now)
    assert stale == [] and len(fresh) == 1, (stale, fresh)


for n, f in [("T1", t1), ("T2", t2), ("T3", t3), ("T4", t4), ("M1", m1)]:
    cell(n, f)

bad = [r for r in results if not r[1]]
for n, ok, why in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {n}  {why[:170]}")
print(f"python {sys.version.split()[0]}")
if bad:
    print(f"PREV CLOSE TODAY TS FAIL ({len(bad)})")
    sys.exit(1)
print(f"PREV CLOSE TODAY TS PASS ({len(results)}/{len(results)})")
