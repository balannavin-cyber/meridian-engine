#!/usr/bin/env python3
"""FIX1, engine 29 Dec 2026: the EOD health check counts option_chain_snapshots in time windows.

On 29 Dec the day's option_chain_snapshots count took 8.44 s, then 7.97 s on the retry, against the API's
8 s statement_timeout, so the check passed by a hair. Ruled: count in smaller time windows and add them up,
each well under the limit; the total and the verdict stay as they are. A failed window fails the check, never
a smaller count. Offline: requests.get is replaced by a fake that answers each count from synthetic rows by
the request's own ts window; no network, no database.

What each cell would catch (CLAUDE.md rule 0):
  W1 the windows for a day cover [lo, hi) with no gap and no overlap: the first starts at lo, the last ends
     at hi, each starts where the one before ended, none is longer than the step (also with a step that
     does not divide the day)                                                                  -- red on main
  W2 the day's chain total, counted through count_day, equals the true count, and no chain request spans
     more than CHAIN_WINDOW_MIN minutes                                                         -- red on main
  W3 the per-symbol chain counts are windowed the same way and each equals its true count       -- red on main
  W4 one window failing twice (HTTP 500, 57014) makes count_day raise ReadError: no smaller count is returned,
     and no window after it is asked for                                                       -- red on main
  W5 scope: another PRIMARY table (market_spot_snapshots) is still counted in one whole-day request
                                                                                                -- red on main
  W6 the PRIMARY loop in main() takes both its total and its per-symbol counts through count_day, inside the
     try whose except prints the table's FAIL line (read from the source with ast)              -- red on main
Run: python3 tests/test_eod_health_chain_windows.py   (exit 0 PASS, 1 FAIL)
"""
import ast
import contextlib
import importlib.util
import io
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "scripts" / "eod_health_check.py"
spec = importlib.util.spec_from_file_location("eod_health_check", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
if hasattr(m, "time"):
    m.time.sleep = lambda s: None
UTC = timezone.utc
LO, HI = "2026-12-28", "2026-12-29"
TO = {"code": "57014", "message": "canceling statement due to statement timeout", "details": None, "hint": None}


def _t(v):
    s = v.split(".", 1)[1] if "." in v[:5] else v
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=UTC)


class R:
    def __init__(self, status, body):
        self.status_code, self._b = status, body

    def json(self):
        return self._b

    @property
    def text(self):
        return str(self._b)


# synthetic chain rows: one stamp per 5 minutes 03:45-10:10 UTC, 700 NIFTY and 600 SENSEX rows per stamp
ROWS = []
t = datetime(2026, 12, 28, 3, 45, 5, tzinfo=UTC)
while t <= datetime(2026, 12, 28, 10, 10, 5, tzinfo=UTC):
    ROWS.append((t, "NIFTY", 700)); ROWS.append((t, "SENSEX", 600)); t += timedelta(minutes=5)
TRUE = {s: sum(n for _, x, n in ROWS if x == s) for s in ("NIFTY", "SENSEX")}


class Fake:
    def __init__(self, fail_window_start=None):
        self.calls = []
        self.fail_at = fail_window_start
        self.failed = 0

    def get(self, url, headers=None, params=None, timeout=None):
        p = list(params.items()) if isinstance(params, dict) else list(params or [])
        table = url.rsplit("/", 1)[1]
        lo = next(_t(v) for k, v in p if k == "ts" and v.startswith("gte."))
        hi = next(_t(v) for k, v in p if k == "ts" and v.startswith("lt."))
        sym = next((v[3:] for k, v in p if k == "symbol"), None)
        self.calls.append((table, lo, hi, sym))
        if self.fail_at is not None and lo == self.fail_at:
            self.failed += 1
            return R(500, TO)
        n = sum(c for ts, s, c in ROWS if lo <= ts < hi and (sym is None or s == sym))
        return R(200, [{"count": n}])


def call(fake, fn, *a):
    m.requests.get = fake.get
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            return ("ok", fn(*a)), out.getvalue()
        except Exception as e:  # noqa: BLE001
            return ("raise", e), out.getvalue()


fails = []
U, H = "https://x", {"apikey": "test"}
have = all(hasattr(m, n) for n in ("count_windows", "count_day", "CHAIN_WINDOW_MIN"))
if not have:
    fails.append("count_windows / count_day / CHAIN_WINDOW_MIN not in scripts/eod_health_check.py")
else:
    step = m.CHAIN_WINDOW_MIN
    # W1
    bad = []
    for st in (step, 7):
        w = m.count_windows(LO, HI, st)
        ws = [(_t(a), _t(b)) for a, b in w]
        ok = (ws and ws[0][0] == datetime(2026, 12, 28, tzinfo=UTC) and ws[-1][1] == datetime(2026, 12, 29, tzinfo=UTC)
              and all(ws[i][1] == ws[i + 1][0] for i in range(len(ws) - 1))
              and all(timedelta(0) < b - a <= timedelta(minutes=st) for a, b in ws))
        if not ok:
            bad.append(st)
    if bad:
        fails.append("W1 windows do not tile the day for step(s) %s" % bad)
    # W2
    f2 = Fake()
    (r2, v2), _ = call(f2, m.count_day, U, H, "option_chain_snapshots", "ts", LO, HI)
    longest = max((hi - lo for _, lo, hi, _ in f2.calls), default=timedelta(0))
    if not (r2 == "ok" and v2 == TRUE["NIFTY"] + TRUE["SENSEX"] and longest <= timedelta(minutes=step) and len(f2.calls) > 1):
        fails.append("W2 total %s %r want %d; longest window %s; requests %d"
                     % (r2, v2, TRUE["NIFTY"] + TRUE["SENSEX"], longest, len(f2.calls)))
    # W3
    f3 = Fake()
    per = {}
    for s in ("NIFTY", "SENSEX"):
        (r3, v3), _ = call(f3, m.count_day, U, H, "option_chain_snapshots", "ts", LO, HI, "symbol", s)
        per[s] = v3 if r3 == "ok" else r3
    longest3 = max((hi - lo for _, lo, hi, _ in f3.calls), default=timedelta(0))
    if not (per == TRUE and longest3 <= timedelta(minutes=step) and all(c[3] in TRUE for c in f3.calls)):
        fails.append("W3 per-symbol %s want %s; longest %s" % (per, TRUE, longest3))
    # W4
    w = m.count_windows(LO, HI, step)
    mid = _t(w[len(w) // 3][0])
    f4 = Fake(fail_window_start=mid)
    (r4, e4), _ = call(f4, m.count_day, U, H, "option_chain_snapshots", "ts", LO, HI)
    after = [c for c in f4.calls if c[1] > mid]
    if not (r4 == "raise" and isinstance(e4, m.ReadError) and f4.failed == 2 and not after):
        fails.append("W4 failed window: %s %r failed=%d windows_after=%d"
                     % (r4, e4 if r4 == "ok" else type(e4).__name__, f4.failed, len(after)))
    # W5
    f5 = Fake()
    (r5, v5), _ = call(f5, m.count_day, U, H, "market_spot_snapshots", "ts", LO, HI)
    if not (r5 == "ok" and len(f5.calls) == 1
            and f5.calls[0][2] - f5.calls[0][1] == timedelta(days=1)):
        fails.append("W5 another table was windowed: %d requests" % len(f5.calls))

# W6 the PRIMARY loop takes its counts through count_day, inside the try that prints the FAIL line
tree = ast.parse(SRC.read_text())
loop = next((n for n in ast.walk(tree) if isinstance(n, ast.For) and isinstance(n.iter, ast.Name)
             and n.iter.id == "PRIMARY"), None)
w6 = False
if loop is not None:
    tries = [n for n in loop.body if isinstance(n, ast.Try)]
    if tries:
        tr = tries[0]
        called = [c.func.id for c in ast.walk(ast.Module(body=tr.body, type_ignores=[]))
                  if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in ("count_rows", "count_day")]
        handler_src = "".join(ast.unparse(h) for h in tr.handlers)
        w6 = called.count("count_day") >= 2 and "count_rows" not in called and "FAIL" in handler_src
if not w6:
    fails.append("W6 the PRIMARY loop does not take both counts through count_day inside its FAIL try")

for x in fails:
    print("FAIL", x)
print("EOD CHAIN WINDOWS PASS (6/6)" if not fails else "EOD CHAIN WINDOWS FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
