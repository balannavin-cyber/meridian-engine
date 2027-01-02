#!/usr/bin/env python3
"""FX-70 (FIX1; engine ruling 2 Jan 2027 05:13 IST): a late Kite login repairs itself.

On Fri 1 Jan 2027 the Kite login came at 11:24 IST. refresh_equity_intraday_last.py had failed at 09:05 and ran again
only at 13:23:25 by hand, so breadth from 11:25 was measured against the closes loaded on 31 Dec. Ruled (C1-C3):
  C1 refresh_equity_intraday_last.py --if-needed runs the refresh only when today has no SUCCESS for it;
  C2 the Kite reminder goes on every 15 minutes, 08:00-15:15 and 15:25, until the token works;
  C3 a previous close counts only if it was loaded today (IST): the breadth writer writes nothing and alerts once a
     day when it has none, WCB drops such closes, and build_momentum_features_local.py treats a breadth row older
     than 15 minutes as absent (the limit build_market_state_snapshot_local.py already has).
C1 and C3 go live together.

Offline: supabase, dotenv, kiteconnect, postgrest and the ledger are replaced before import; no network, no database,
no Telegram. Every clock is fixed.

What each cell would catch (CLAUDE.md rule 0):
  F1 no SUCCESS today at 11:30 IST -> the refresh runs (Kite called, rows upserted)                  -- red on main
  F2 a SUCCESS today -> exit 0, no Kite call, no ledger row                                          -- red on main
  F3 only failed runs today -> the refresh runs                                                      -- red on main
  F4 the ledger read fails -> exit 1, no Kite call                                                   -- red on main
  F5 not a trading day -> exit 0, no Kite call                                                       -- red on main
  F6 16:00 IST (outside 09:10-15:25) -> exit 0, no Kite call                                         -- red on main
  F7 the ledger is asked for this script, today's IST date and SUCCESS                               -- red on main
  F8 without --if-needed the refresh runs whatever the ledger says (the 09:05 line is unchanged)      -- red on main
  L1 the reminder schedule runs every 15 minutes from 08:00 to 15:15, and 15:25                      -- red on main
  L2 a dead token at 11:00 sends one reminder, which is not the 08:45 "LAST" wording                 -- red on main
  L3 a working token at 11:00 sends nothing                                                          -- passes on main
  L4 at 15:40 nothing is sent, not even for a dead token                                             -- red on main
  B1 every close from yesterday, 11:00 IST: nothing written, SKIPPED_NO_INPUT, one alert             -- red on main
  B2 a second such run the same day: no second alert                                                 -- red on main
  B3 every close from today: written as before                                                       -- passes on main
  B4 some closes from today, some older: only today's are counted                                    -- red on main
  B5 at 09:02 IST with yesterday's closes: nothing written and no alert (the 09:05 load has not run) -- red on main
  B6 "today" is the IST date: 23:59:59 IST the day before is not today, 00:00:00 IST is               -- red on main
  W1 WCB drops a close loaded yesterday and keeps one loaded today                                   -- red on main
  M1 momentum: breadth rows older than 15 minutes give no breadth change                             -- red on main
  M2 momentum: two fresh rows give the change as before                                              -- passes on main
Engine review of #228, 2 Jan 2027 05:55 IST (F9, L5, L7 red on b41d871; F10, L6, L8 pass there as guards):
  F9  --if-needed at 15:25:30 IST still runs (cron starts seconds after the minute; minute-level window)
  F10 --if-needed at 15:26:00 IST does not run
  L5  a dead token at 15:25:02 IST sends the last reminder
  L6  at 15:26:00 IST nothing is sent
  L7  at 11:00 IST, a working token and an earlier check with no stamp: nothing is sent (from the 09:30 summary on,
      kite_remind speaks only about the token)
  L8  at 09:00 IST in the same case the missing check is reported as before (at 08:15 no other check is due yet,
      so the earliest time this case exists is 08:28; 09:00 is used)
Run: python3 tests/test_fx70_late_login.py   (exit 0 PASS, 1 FAIL)
"""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
UTC = timezone.utc
IST = timezone(timedelta(hours=5, minutes=30))

for k, v in {"SUPABASE_URL": "https://x.invalid", "SUPABASE_SERVICE_ROLE_KEY": "test-not-a-key",
             "ZERODHA_API_KEY": "test-key", "ZERODHA_ACCESS_TOKEN": "test-token"}.items():
    os.environ[k] = v
sys.modules["dotenv"] = types.SimpleNamespace(load_dotenv=lambda *a, **k: None)
sys.modules["postgrest"] = types.ModuleType("postgrest")
sys.modules["postgrest.exceptions"] = types.SimpleNamespace(APIError=Exception)


# ---------------------------------------------------------------------------------------------- fakes
class Q:
    def __init__(self, db, table):
        self.db, self.table, self.op, self.payload, self.filters, self.rng = db, table, "select", None, [], None

    def select(self, *a, **k):
        return self

    def eq(self, col, val):
        self.filters.append((col, "eq", val))
        return self

    def gt(self, col, val):
        self.filters.append((col, "gt", val))
        return self

    def order(self, *a, **k):
        return self

    def limit(self, *a, **k):
        return self

    def range(self, a, b):
        self.rng = (a, b)
        return self

    def upsert(self, payload, **k):
        self.op, self.payload = "upsert", payload
        return self

    def insert(self, payload, **k):
        self.op, self.payload = "insert", payload
        return self

    def execute(self):
        self.db.queries.append((self.table, self.op, list(self.filters)))
        if self.op != "select":
            self.db.writes.append((self.table, self.op, self.payload))
            return types.SimpleNamespace(data=[])
        if self.table in self.db.fail:
            raise ConnectionError("no route to host")
        rows = list(self.db.rows.get(self.table, []))
        if self.rng and self.rng[0] > 0:
            rows = []
        return types.SimpleNamespace(data=rows)


class DB:
    def __init__(self, rows=None, fail=()):
        self.rows, self.fail, self.writes, self.queries = dict(rows or {}), set(fail), [], []

    def table(self, name):
        return Q(self, name)


class Ledger:
    made = []

    def __init__(self, *a, **k):
        self.ends = []
        Ledger.made.append(self)

    def record_write(self, *a):
        pass

    def complete(self, notes=None):
        self.ends.append("SUCCESS")
        return 0

    def exit_with_reason(self, reason, exit_code=0, **k):
        self.ends.append(reason)
        return exit_code


sys.modules["core.execution_log"] = types.SimpleNamespace(ExecutionLog=Ledger)
CURRENT_DB = {"db": DB()}
sys.modules["supabase"] = types.SimpleNamespace(create_client=lambda *a, **k: CURRENT_DB["db"], Client=object)


class Kite:
    calls = []

    def __init__(self, api_key=None):
        pass

    def set_access_token(self, t):
        pass

    def ohlc(self, chunk):
        Kite.calls.append(len(chunk))
        return {s: {"ohlc": {"close": 100.0}} for s in chunk}


sys.modules["kiteconnect"] = types.SimpleNamespace(KiteConnect=Kite)


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*a, **k)


results = []


def cell(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as e:  # noqa: BLE001 -- a cell reports any failure as its own
        results.append((name, False, f"{type(e).__name__}: {e}"))


# ---------------------------------------------------------------------------------------------- C1
MEMBERS = [{"symbol": f"S{i:04d}", "exchange": "NSE"} for i in range(1200)]
FRI_1130 = datetime(2027, 1, 1, 11, 30, tzinfo=IST)


def refresh(argv, ledger_rows=(), fail=(), now=FRI_1130, trading=True):
    Kite.calls, Ledger.made = [], []
    db = DB({"breadth_universe_members": MEMBERS, "script_execution_log": list(ledger_rows)}, fail)
    CURRENT_DB["db"] = db
    m = load("refresh_eil", "refresh_equity_intraday_last.py")
    code = quiet(m.main, argv, sb=db, kite=Kite(), xlog_factory=Ledger,
                 is_trading_day=lambda d: trading, now=now)
    return code, db


def upserted(db):
    return [w for w in db.writes if w[0] == "equity_intraday_last"]


def f1():
    code, db = refresh(["--if-needed"])
    assert code == 0 and Kite.calls and upserted(db), (code, Kite.calls, db.writes[:1])


def f2():
    code, db = refresh(["--if-needed"], ledger_rows=[{"id": 7}])
    assert code == 0 and Kite.calls == [] and Ledger.made == [] and db.writes == [], (code, Kite.calls, Ledger.made)


def f3():
    # the fake ledger answers the SUCCESS query with no rows: failures today do not count
    code, db = refresh(["--if-needed"], ledger_rows=[])
    assert Kite.calls and upserted(db), (Kite.calls, db.writes[:1])


def f4():
    code, db = refresh(["--if-needed"], fail=["script_execution_log"])
    assert code == 1 and Kite.calls == [] and db.writes == [], (code, Kite.calls)


def f5():
    code, db = refresh(["--if-needed"], trading=False)
    assert code == 0 and Kite.calls == [], (code, Kite.calls)


def f6():
    code, db = refresh(["--if-needed"], now=datetime(2027, 1, 1, 16, 0, tzinfo=IST))
    assert code == 0 and Kite.calls == [], (code, Kite.calls)


def f7():
    code, db = refresh(["--if-needed"])
    q = [f for t, op, f in db.queries if t == "script_execution_log"]
    assert q and set(q[0]) >= {("script_name", "eq", "refresh_equity_intraday_last.py"),
                               ("trade_date", "eq", "2027-01-01"), ("exit_reason", "eq", "SUCCESS")}, q


def f8():
    code, db = refresh([], ledger_rows=[{"id": 7}])
    assert Kite.calls and upserted(db), (Kite.calls, db.writes[:1])


# ---------------------------------------------------------------------------------------------- C2
MR_SRC = (REPO / "morning_readiness.py").read_text()


def mr():
    return load("mr_fx70", "morning_readiness.py")


class Store:
    def __init__(self):
        self.s = {"dhan": {"status": "PASS"}, "retail_adopt": {"status": "SKIP"},
                  "retail_verify": {"status": "SKIP"}, "tape_live": {"status": "PASS"},
                  "first_cycle": {"status": "PASS"}, "summary": {"status": "PASS"}, "kite_remind": {"status": "FAIL"}}

    def read(self, day, check):
        return self.s.get(check)

    def write(self, day, check, status, reasons, now):
        self.s[check] = {"status": status}


def remind(m, hh, mm, reasons, ss=0, drop=()):
    sent = []
    st = Store()
    for k in drop:
        st.s.pop(k, None)
    rc = quiet(m.run, "kite_remind", datetime(2027, 1, 1, hh, mm, ss, tzinfo=m.IST), is_trading_day=lambda d: True,
               send=lambda text, level: sent.append(text) or True, probe=lambda: list(reasons),
               read=st.read, write=st.write, live=lambda: True)
    return rc, sent


def l1():
    m = mr()
    got = [t.strftime("%H:%M") for t in m.SCHEDULE["kite_remind"]]
    want = [f"{h:02d}:{q:02d}" for h in range(8, 16) for q in (0, 15, 30, 45) if (h, q) <= (15, 15)] + ["15:25"]
    assert got == want, got


def l2():
    rc, sent = remind(mr(), 11, 0, ["kite: profile() failed"])
    assert rc == 1 and len(sent) == 1 and "LAST" not in sent[0] and "11:00" in sent[0], sent


def l3():
    rc, sent = remind(mr(), 11, 0, [])
    assert rc == 0 and sent == [], sent


def l4():
    rc, sent = remind(mr(), 15, 40, ["kite: profile() failed"])
    assert rc == 0 and sent == [], sent


def f9():
    code, db = refresh(["--if-needed"], now=datetime(2027, 1, 1, 15, 25, 30, tzinfo=IST))
    assert Kite.calls and upserted(db), (code, Kite.calls)


def f10():
    code, db = refresh(["--if-needed"], now=datetime(2027, 1, 1, 15, 26, 0, tzinfo=IST))
    assert code == 0 and Kite.calls == [], (code, Kite.calls)


def l5():
    rc, sent = remind(mr(), 15, 25, ["kite: profile() failed"], ss=2)
    assert rc == 1 and len(sent) == 1, (rc, sent)


def l6():
    rc, sent = remind(mr(), 15, 26, ["kite: profile() failed"])
    assert rc == 0 and sent == [], (rc, sent)


def l7():
    rc, sent = remind(mr(), 11, 0, [], drop=("dhan",))
    assert rc == 0 and sent == [], (rc, sent)


def l8():
    rc, sent = remind(mr(), 9, 0, [], drop=("dhan",))
    assert len(sent) == 1 and "dhan did not run" in sent[0], (rc, sent)


# ---------------------------------------------------------------------------------------------- C3, breadth
def ticks(n):
    return [{"sym": f"S{i:04d}", "last_price": 101.0, "ts": "x"} for i in range(n)]


def closes(n, ts, start=0):
    return [{"ticker": f"NSE:S{i:04d}", "last_price": 100.0, "ts": ts} for i in range(start, start + n)]


YDAY = "2026-12-31T03:35:07+00:00"      # loaded 31 Dec 09:05 IST
TODAY = "2027-01-01T07:53:25+00:00"     # loaded 1 Jan 13:23:25 IST


def breadth(close_rows, now_ist, stamp_dir=None):
    db = DB({"v_market_ticks_eq_latest": ticks(100), "equity_intraday_last": close_rows})
    CURRENT_DB["db"] = db
    Ledger.made = []
    m = load("ibft", "ingest_breadth_from_ticks.py")
    m._trading_day = lambda: True
    m._now_utc = lambda: now_ist.astimezone(UTC)
    alerts = []
    sd = Path(stamp_dir or tempfile.mkdtemp())
    if hasattr(m, "_alert_once_impl"):
        m.alert_stale_closes_once = (lambda script, detail, now, _sd=sd:
                                     m._alert_once_impl(script, detail, now, stamp_dir=_sd,
                                                        run=lambda *a, **k: alerts.append(a)))
    code = quiet(m.main)
    return code, db, alerts, sd


def written(db):
    return [w for w in db.writes if w[0] in ("breadth_intraday_history", "market_breadth_intraday")]


AT_1100 = datetime(2027, 1, 1, 11, 0, tzinfo=IST)


def b1():
    code, db, alerts, _ = breadth(closes(100, YDAY), AT_1100)
    assert written(db) == [], written(db)[:1]
    assert code == 0 and Ledger.made[0].ends == ["SKIPPED_NO_INPUT"] and len(alerts) == 1, (code, Ledger.made[0].ends, alerts)


def b2():
    _, _, alerts1, sd = breadth(closes(100, YDAY), AT_1100)
    _, db, alerts2, _ = breadth(closes(100, YDAY), AT_1100 + timedelta(minutes=1), stamp_dir=sd)
    assert len(alerts1) == 1 and alerts2 == [] and written(db) == [], (alerts1, alerts2)


def b3():
    code, db, alerts, _ = breadth(closes(100, TODAY), datetime(2027, 1, 1, 13, 40, tzinfo=IST))
    hist = [w for w in written(db) if w[0] == "breadth_intraday_history"]
    assert hist and hist[0][2]["advances"] == 100 and alerts == [], (hist[:1], alerts)


def b4():
    rows = closes(60, TODAY) + closes(40, YDAY, start=60)
    code, db, alerts, _ = breadth(rows, datetime(2027, 1, 1, 13, 40, tzinfo=IST))
    hist = [w for w in written(db) if w[0] == "breadth_intraday_history"]
    assert hist and hist[0][2]["advances"] == 60, hist[:1]


def b5():
    code, db, alerts, _ = breadth(closes(100, YDAY), datetime(2027, 1, 1, 9, 2, tzinfo=IST))
    assert written(db) == [] and alerts == [], (written(db)[:1], alerts)


def b6():
    m = load("ibft", "ingest_breadth_from_ticks.py")
    now = datetime(2027, 1, 2, 10, 0, tzinfo=IST)
    f = getattr(m, "loaded_today", None)
    assert f is not None, "no loaded_today"
    assert not f("2027-01-01T18:29:59+00:00", now) and f("2027-01-01T18:30:00+00:00", now)


# ---------------------------------------------------------------------------------------------- C3, WCB
def w1():
    sys.modules["core.db"] = sys.modules.get("core.db") or types.SimpleNamespace()
    m = load("wcb_fx70", "build_wcb_snapshot_local.py")
    now = datetime(2027, 1, 1, 7, 0, tzinfo=UTC)          # 12:30 IST
    m._now_utc = lambda: now
    m.fetch_latest_intraday_prices = lambda sb, t: [
        {"ticker": "AAA", "last_price": 100.0, "ts": "2026-12-31T03:35:07+00:00"},
        {"ticker": "BBB", "last_price": 200.0, "ts": "2027-01-01T03:35:07+00:00"}]
    got = m.fetch_prev_close_map(None, ["AAA", "BBB"])
    assert got == {"BBB": 200.0}, got


# ---------------------------------------------------------------------------------------------- C3, momentum
def momentum(rows, now):
    m = load("bmf_fx70", "build_momentum_features_local.py")
    m.get_latest_breadth_rows = lambda limit=2: rows
    m.now_utc = lambda: now
    return m.compute_breadth_deltas()


NOW_M = datetime(2027, 1, 1, 5, 0, tzinfo=UTC)


def m1():
    rows = [{"ts": (NOW_M - timedelta(minutes=20)).isoformat(), "breadth_score": 10.0, "advances": 50, "declines": 40},
            {"ts": (NOW_M - timedelta(minutes=21)).isoformat(), "breadth_score": 8.0, "advances": 48, "declines": 42}]
    assert momentum(rows, NOW_M) == (None, None), momentum(rows, NOW_M)


def m2():
    rows = [{"ts": (NOW_M - timedelta(minutes=1)).isoformat(), "breadth_score": 10.0, "advances": 50, "declines": 40},
            {"ts": (NOW_M - timedelta(minutes=2)).isoformat(), "breadth_score": 8.0, "advances": 48, "declines": 42}]
    assert momentum(rows, NOW_M) == (2.0, 4), momentum(rows, NOW_M)


for n, f in [("F1", f1), ("F2", f2), ("F3", f3), ("F4", f4), ("F5", f5), ("F6", f6), ("F7", f7), ("F8", f8),
             ("F9", f9), ("F10", f10),
             ("L1", l1), ("L2", l2), ("L3", l3), ("L4", l4), ("L5", l5), ("L6", l6), ("L7", l7), ("L8", l8),
             ("B1", b1), ("B2", b2), ("B3", b3), ("B4", b4), ("B5", b5), ("B6", b6),
             ("W1", w1), ("M1", m1), ("M2", m2)]:
    cell(n, f)

bad = [r for r in results if not r[1]]
for n, ok, why in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {n}  {why[:170]}")
if bad:
    print(f"FX-70 LATE LOGIN FAIL ({len(bad)})")
    sys.exit(1)
print(f"FX-70 LATE LOGIN PASS ({len(results)}/{len(results)})")
