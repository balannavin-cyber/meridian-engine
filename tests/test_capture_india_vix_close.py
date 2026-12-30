#!/usr/bin/env python3
"""FX-10 writer: offline test of capture_india_vix_close.py (fake Dhan, fake table, fake calendar, fake ledger).

What each cell would catch (CLAUDE.md rule 0):
  W1  daily --apply with yesterday missing: exactly one insert, payload keys exactly {trade_date, vix_value, source,
      created_at}, source 'dhan_charts_historical_daily', created_at set, on_conflict=trade_date with
      ignore-duplicates (never an update); the ledger expects 1 write and records 1; exit 0
  W2  nothing missing: no insert request at all; exit 0
  W3  a gap of three trading days inside the window: all three inserted in one request
  W4  Dhan 401 with DH-902: exit 1, ledger SUBSCRIPTION_LAPSED, the line names HTTP 401 and DH-902, no credential, no
      insert; a plain 401 is TOKEN_EXPIRED
  W5  Dhan has no candle for yesterday: no row for it, 'VIX CLOSE MISSING <yesterday>', exit 1, ledger DATA_ERROR
  W6  a close outside [1, 150]: refused before any insert, exit 1
  W7  a candle on a closed day (a Sunday session) is listed 'not written, closed day' and not inserted; the run
      still succeeds
  W8  without --apply nothing is inserted (dry run), ledger DRY_RUN
  W9  no VIX value is printed
  W10 the clock: a daily run at 10:00 IST on a weekday and a backfill at 09:00 IST are refused before any call
  W11 a candle dated today is never inserted (the window ends on the previous trading day; the extra `d < today`
      filter is a second guard, so its removal alone is an equivalent mutant)
  W12 backfill --from/--to inserts the missing trading days of that range only, and refuses a range ending today
  W13 Monday 28 Dec's run writes Thu 24 Dec's close (the previous TRADING day; 25 Dec a holiday) and its window
      ends there
  W14 a connection error at Dhan: a printed line naming the error type only, exit 1, the ledger closed (DATA_ERROR),
      no traceback, no insert (engine review 30 Dec: this morning's outage)
  W15 a timeout reading india_vix_history: the same, naming the table
  W16 a null close in Dhan's answer: that day is treated as missing at Dhan, named, not written; no TypeError
Run: python3 tests/test_capture_india_vix_close.py   (exit 0 PASS, 1 FAIL)
"""
import importlib.util
import random
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("vixw", REPO / "capture_india_vix_close.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
IST = ZoneInfo("Asia/Kolkata")
ENV = {"SUPABASE_URL": "https://x", "SUPABASE_SERVICE_ROLE_KEY": "svc-secret",
       "DHAN_API_TOKEN": "tok-secret", "DHAN_CLIENT_ID": "cid-secret"}
HOLIDAYS = {"2026-12-25"}


def is_open(d):
    x = date.fromisoformat(d)
    return x.weekday() < 5 and d not in HOLIDAYS


class Resp:
    def __init__(self, status, body):
        self.status_code, self._b = status, body

    def json(self):
        return self._b


class Log:
    def __init__(self):
        self.expected, self.writes, self.reason, self.code = {}, {}, None, None

    def record_write(self, t, n):
        self.writes[t] = self.writes.get(t, 0) + n

    def exit_with_reason(self, reason, exit_code=0, notes=None, error_message=None):
        self.reason, self.code = reason, exit_code
        return exit_code

    def complete(self, notes=None):
        self.reason, self.code = "SUCCESS", 0
        return 0


class World:
    def __init__(self, dhan, held, dhan_status=200, dhan_body=None):
        self.dhan, self.held = dict(dhan), {d: v for d, v in held.items()}
        self.dhan_status, self.dhan_body = dhan_status, dhan_body
        self.dhan_calls, self.inserts, self.gets = [], [], []

    def post(self, url, json=None, timeout=None, headers=None):
        if "charts/historical" in url:
            self.dhan_calls.append(json)
            if self.dhan_status != 200:
                return Resp(self.dhan_status, self.dhan_body or {})
            lo, hi = date.fromisoformat(json["fromDate"]), date.fromisoformat(json["toDate"])
            ds = sorted(d for d in self.dhan if lo <= d < hi)
            return Resp(200, {"timestamp": [int(datetime(d.year, d.month, d.day, tzinfo=IST).timestamp()) for d in ds],
                              "close": [self.dhan[d] for d in ds]})
        self.inserts.append((url, headers, json))
        out = []
        for row in json:
            d = date.fromisoformat(row["trade_date"])
            if d not in self.held:
                self.held[d] = row["vix_value"]
                out.append(row)
        return Resp(201, out)

    def get(self, url, timeout=None, headers=None, params=None):
        self.gets.append(params)
        p = dict((k, v) for k, v in params if k != "trade_date")
        lo = date.fromisoformat(next(v for k, v in params if k == "trade_date" and v.startswith("gte."))[4:])
        hi = date.fromisoformat(next(v for k, v in params if k == "trade_date" and v.startswith("lte."))[4:])
        return Resp(200, [{"trade_date": str(d)} for d in sorted(self.held) if lo <= d <= hi])


rnd = random.Random(5)


def series(lo, hi):
    out, d = {}, lo
    while d <= hi:
        if is_open(str(d)):
            out[d] = round(rnd.uniform(10.5, 19.5), 4)
        d += timedelta(days=1)
    return out


def go(world, argv, now):
    out, log = [], Log()
    rc = m.main(argv, post=world.post, get=world.get, is_open=is_open, now=now, env=dict(ENV),
                out=out.append, log_factory=lambda: log)
    return rc, "\n".join(out), log


TUE = datetime(2026, 12, 29, 8, 53, tzinfo=IST)        # writes Mon 28 Dec
fails = []
ALL = series(date(2026, 11, 1), date(2026, 12, 31))
before = {d: v for d, v in ALL.items() if d < date(2026, 12, 28)}

# W1
w = World(ALL, before); rc, o, lg = go(w, ["--apply"], TUE)
ok = (rc == 0 and len(w.inserts) == 1 and len(w.inserts[0][2]) == 1)
if ok:
    url, hdr, rows = w.inserts[0]; r = rows[0]
    ok = (set(r) == {"trade_date", "vix_value", "source", "created_at"} and r["trade_date"] == "2026-12-28"
          and r["source"] == "dhan_charts_historical_daily" and r["created_at"]
          and "on_conflict=trade_date" in url and "ignore-duplicates" in hdr.get("Prefer", "")
          and lg.expected == {"india_vix_history": 1} and lg.writes == {"india_vix_history": 1})
if not ok:
    fails.append("W1 daily insert: rc=%s inserts=%s" % (rc, w.inserts[:1]))

# W2
w = World(ALL, {d: v for d, v in ALL.items() if d <= date(2026, 12, 28)}); rc, o, lg = go(w, ["--apply"], TUE)
if not (rc == 0 and not w.inserts):
    fails.append("W2 nothing missing: rc=%s inserts=%d" % (rc, len(w.inserts)))

# W3
gap = [date(2026, 12, 21), date(2026, 12, 22), date(2026, 12, 23)]
w = World(ALL, {d: v for d, v in ALL.items() if d <= date(2026, 12, 28) and d not in gap}); rc, o, lg = go(w, ["--apply"], TUE)
if not (rc == 0 and len(w.inserts) == 1 and sorted(r["trade_date"] for r in w.inserts[0][2]) == [str(d) for d in gap]):
    fails.append("W3 gap fill: rc=%s" % rc)

# W4
w = World(ALL, before, dhan_status=401, dhan_body={"errorType": "Invalid_Authentication", "errorCode": "DH-902"})
rc, o, lg = go(w, ["--apply"], TUE)
w4b = World(ALL, before, dhan_status=401, dhan_body={"errorCode": "DH-901"}); rc2, o2, lg2 = go(w4b, ["--apply"], TUE)
if not (rc == 1 and lg.reason == "SUBSCRIPTION_LAPSED" and "HTTP 401" in o and "DH-902" in o and not w.inserts
        and "secret" not in o and rc2 == 1 and lg2.reason == "TOKEN_EXPIRED"):
    fails.append("W4 Dhan refusal: rc=%s reason=%s / %s out=%r" % (rc, lg.reason, lg2.reason, o[-100:]))

# W5
nodhan = {d: v for d, v in ALL.items() if d != date(2026, 12, 28)}
w = World(nodhan, before); rc, o, lg = go(w, ["--apply"], TUE)
if not (rc == 1 and "VIX CLOSE MISSING 2026-12-28" in o and lg.reason == "DATA_ERROR" and not w.inserts):
    fails.append("W5 missing day: rc=%s reason=%s" % (rc, lg.reason))

# W6
badv = dict(ALL); badv[date(2026, 12, 28)] = 0.5
w = World(badv, before); rc, o, lg = go(w, ["--apply"], TUE)
if not (rc == 1 and not w.inserts and "outside" in o):
    fails.append("W6 out-of-range close: rc=%s inserts=%d" % (rc, len(w.inserts)))

# W7
sun = dict(ALL); sun[date(2026, 12, 27)] = 13.3333
w = World(sun, before); rc, o, lg = go(w, ["--apply"], TUE)
ins = [r["trade_date"] for _, _, rows in w.inserts for r in rows]
if not (rc == 0 and "not written, closed day: 2026-12-27" in o and "2026-12-27" not in ins):
    fails.append("W7 closed-day candle: rc=%s ins=%s" % (rc, ins))

# W8
w = World(ALL, before); rc, o, lg = go(w, [], TUE)
if not (rc == 0 and not w.inserts and lg.reason == "DRY_RUN" and "to insert: 2026-12-28" in o):
    fails.append("W8 dry run: rc=%s inserts=%d reason=%s" % (rc, len(w.inserts), lg.reason))

# W9
w = World(ALL, before); _, o1, _ = go(w, [], TUE); _, o2, _ = go(World(ALL, before), ["--apply"], TUE)
vals = [f"{v:.2f}" for v in ALL.values()]
leak = [v for v in vals if re.search(r"(?<![\d.-])%s" % re.escape(v), o1 + o2)]
if leak:
    fails.append("W9 a value printed: %s" % leak[:3])

# W10
w = World(ALL, before); rc, o, lg = go(w, ["--apply"], datetime(2026, 12, 29, 10, 0, tzinfo=IST))
w2 = World(ALL, before); rc2, o2, lg2 = go(w2, ["--apply", "--from", "2026-12-01", "--to", "2026-12-28"],
                                           datetime(2026, 12, 29, 9, 0, tzinfo=IST))
if not (rc == 2 and rc2 == 2 and not w.dhan_calls and not w2.dhan_calls and lg.reason == "OFF_HOURS"):
    fails.append("W10 clock: rc=%s/%s calls=%d/%d" % (rc, rc2, len(w.dhan_calls), len(w2.dhan_calls)))

# W11
tod = dict(ALL); tod[date(2026, 12, 29)] = 14.1414
w = World(tod, before); rc, o, lg = go(w, ["--apply"], TUE)
ins = [r["trade_date"] for _, _, rows in w.inserts for r in rows]
if not (rc == 0 and "2026-12-29" not in ins):
    fails.append("W11 today's candle inserted: %s" % ins)

# W12
held12 = {d: v for d, v in ALL.items() if d < date(2026, 11, 27)}
w = World(ALL, held12); rc, o, lg = go(w, ["--apply", "--from", "2026-11-27", "--to", "2026-12-28"],
                                       datetime(2026, 12, 29, 17, 0, tzinfo=IST))
ins = sorted(r["trade_date"] for _, _, rows in w.inserts for r in rows)
want = sorted(str(d) for d in ALL if date(2026, 11, 27) <= d <= date(2026, 12, 28))
w12b = World(ALL, held12); rc2, o2, _ = go(w12b, ["--from", "2026-11-27", "--to", "2026-12-29"],
                                         datetime(2026, 12, 29, 17, 0, tzinfo=IST))
if not (rc == 0 and ins == want and rc2 == 1 and not w12b.dhan_calls):
    fails.append("W12 backfill: rc=%s n=%d want=%d / end-today rc=%s" % (rc, len(ins), len(want), rc2))

# W13
MON = datetime(2026, 12, 28, 8, 53, tzinfo=IST)
w = World(ALL, {d: v for d, v in ALL.items() if d < date(2026, 12, 24)}); rc, o, lg = go(w, ["--apply"], MON)
ins = [r["trade_date"] for _, _, rows in w.inserts for r in rows]
if not (rc == 0 and ins == ["2026-12-24"] and "window 2026-12-13..2026-12-24:" in o):
    fails.append("W13 Monday writes the previous trading day: %s" % ins)

# W14 / W15 connection error and timeout
class Boom(World):
    def __init__(self, *a, where="dhan", **k):
        super().__init__(*a, **k); self.where = where

    def post(self, url, json=None, timeout=None, headers=None):
        if self.where == "dhan" and "charts/historical" in url:
            raise ConnectionError("Max retries exceeded with url: https://api.dhan.co/v2/charts/historical (token tok-secret)")
        return super().post(url, json=json, timeout=timeout, headers=headers)

    def get(self, url, timeout=None, headers=None, params=None):
        if self.where == "table":
            raise TimeoutError("read timed out https://x/rest/v1/india_vix_history")
        return super().get(url, timeout=timeout, headers=headers, params=params)


for where, name in (("dhan", "W14"), ("table", "W15")):
    w = Boom(ALL, before, where=where)
    try:
        rc, o, lg = go(w, ["--apply"], TUE)
        crashed = None
    except Exception as e:  # noqa: BLE001
        rc, o, lg, crashed = None, "", Log(), type(e).__name__
    ok = (crashed is None and rc == 1 and lg.reason == "DATA_ERROR" and not w.inserts
          and ("ConnectionError" in o if where == "dhan" else "TimeoutError" in o)
          and ("india_vix_history" in o if where == "table" else "Dhan" in o)
          and "secret" not in o and "http" not in o)
    if not ok:
        fails.append("%s no reply at %s: crashed=%s rc=%s reason=%s out=%r" % (name, where, crashed, rc, lg.reason, o[-120:]))

# W16 a null close
nul = dict(ALL); nul[date(2026, 12, 28)] = None
w = World(nul, before)
try:
    rc, o, lg = go(w, ["--apply"], TUE); crashed = None
except Exception as e:  # noqa: BLE001
    rc, o, crashed = None, "", type(e).__name__
ins = [r["trade_date"] for _, _, rows in w.inserts for r in rows]
if not (crashed is None and rc == 1 and "Dhan null close: 2026-12-28" in o and "VIX CLOSE MISSING 2026-12-28" in o
        and "2026-12-28" not in ins):
    fails.append("W16 null close: crashed=%s rc=%s" % (crashed, rc))

for x in fails:
    print("FAIL", x)
print("VIX CLOSE WRITER PASS (16/16)" if not fails else "VIX CLOSE WRITER FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
