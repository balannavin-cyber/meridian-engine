#!/usr/bin/env python3
"""FIX1 FX-11 part 3 (engine ruling 28 Dec 2026): the EOD health check's own reads.

Cause as read (not proven): API reads run under authenticator's statement_timeout=8s; the GEX coverage check counted
the whole of gex_strike_snapshots every night; failures were logged as str(e)[:60], so the database code (57014 for a
timeout) was never seen. Ruled: (a) log HTTP status, database code and message, and seconds for every failed read;
(b) GEX coverage bounded to the session day, keeping "view lists X but no rows"; (c) one retry on a 5xx, logged even
when the retry succeeds; a read that fails twice keeps its present verdict; (d) no ANALYZE, no windowed chain count.
Offline: requests.get is replaced by a recorder; no network, no database.

What each cell would catch (CLAUDE.md rule 0):
  P1 GEX coverage reads only inside the session day's ts window -- never an unfiltered count      -- red on main
  P2 a third symbol in the day's rows -> FAIL                                                      -- red on main
  P3 a known symbol with no row that day -> WARN "view lists ['SENSEX'] but no rows"; both empty -> WARN, never OK
                                                                                                   -- red on main
  P4 a 500 then 200: the read succeeds; one retry line is printed with HTTP 500, code 57014, the message and the
     seconds, and one line says the retry succeeded (logged even when it succeeds)                                                                                  -- red on main
  P5 a 500 twice: count_rows raises an error whose first 50 characters carry HTTP 500 and 57014 (the table line
     prints str(e)[:50]); coverage returns its present WARN "query error" with the same      -- red on main
  P6 a 400 is not retried (one call) and is reported with its status (main already right; guards the retry rule)
  P7 q() and edge_ts() go through the same retry (a 503 then 200 succeeds)                         -- red on main
Run: python3 tests/test_eod_health_fx11_part3.py   (exit 0 PASS, 1 FAIL)
"""
import contextlib
import importlib.util
import io
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("eod_health_check", REPO / "scripts" / "eod_health_check.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
if hasattr(m, "time"):
    m.time.sleep = lambda s: None

TO = {"code": "57014", "message": "canceling statement due to statement timeout", "details": None, "hint": None}


class R:
    def __init__(self, status, body):
        self.status_code, self._b = status, body

    def json(self):
        return self._b

    @property
    def text(self):
        return str(self._b)

    def raise_for_status(self):
        if self.status_code >= 400:
            raise m.requests.HTTPError("%s Server Error: Internal Server Error for url: https://x" % self.status_code)


class Fake:
    def __init__(self, script=None, day=None, whole=10_000_000):
        self.calls, self.script, self.day, self.whole = [], list(script or []), day or {}, whole

    def get(self, url, headers=None, params=None, timeout=None):
        p = list(params.items()) if isinstance(params, dict) else list(params or [])
        self.calls.append(p)
        if self.script:
            return self.script.pop(0)
        keys = dict((k, v) for k, v in p if k != "ts")
        has_ts = any(k == "ts" for k, _ in p)
        sym = keys.get("symbol")
        if not has_ts:
            n = self.whole if sym is None else self.day.get(sym[3:], 0) + 1_000_000
        elif sym and sym.startswith("not.in."):
            n = self.day.get("?", 0)
        elif sym and sym.startswith("eq."):
            n = self.day.get(sym[3:], 0)
        else:
            n = sum(self.day.values())
        return R(200, [{"count": n}])


def with_fake(fake, fn, *a):
    m.requests.get = fake.get
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            res = ("ok", fn(*a))
        except Exception as e:  # noqa: BLE001
            res = ("raise", e)
    return res, out.getvalue()


URL, H, LO, HI = "https://x", {"apikey": "test"}, "2026-12-23", "2026-12-24"
fails = []


def cov(fake):
    return with_fake(fake, m.check_gex_symbol_coverage, URL, H, LO, HI)


# P1: every coverage read is inside the session day's window
f1 = Fake(day={"NIFTY": 40000, "SENSEX": 45000})
(r1, v1), _ = cov(f1)
windowed = f1.calls and all(("ts", "gte." + LO) in c and ("ts", "lt." + HI) in c for c in f1.calls)
if r1 != "ok" or not windowed or v1[0] != m.OK:
    fails.append("P1 coverage read outside the day window or not OK: %s %s" % (r1, f1.calls[:3]))
# P2: a third symbol that day -> FAIL
(r2, v2), _ = cov(Fake(day={"NIFTY": 40000, "SENSEX": 45000, "?": 7}))
if r2 != "ok" or v2[0] != m.FAIL:
    fails.append("P2 a third symbol does not FAIL: %s %s" % (r2, v2 if r2 == "ok" else v2))
# P3: a known symbol empty that day -> WARN naming it; both empty -> WARN
(r3, v3), _ = cov(Fake(day={"NIFTY": 40000, "SENSEX": 0}))
(r3b, v3b), _ = cov(Fake(day={"NIFTY": 0, "SENSEX": 0}))
if not (r3 == "ok" and v3[0] == m.WARN and "SENSEX" in v3[1] and "no rows" in v3[1]
        and r3b == "ok" and v3b[0] == m.WARN):
    fails.append("P3 empty day not WARN: %s / %s" % (v3 if r3 == "ok" else v3, v3b if r3b == "ok" else v3b))
# P4: 500 then 200 -> success, one retry line with status, code, message, seconds
f4 = Fake(script=[R(500, TO), R(200, [{"count": 68000}])])
(r4, v4), out4 = with_fake(f4, m.count_rows, URL, H, "option_chain_snapshots", "ts", LO, HI)
retry = [l for l in out4.splitlines() if "retry" in l.lower() and "HTTP" in l]
done = [l for l in out4.splitlines() if "retry" in l.lower() and "HTTP" not in l]
if not (r4 == "ok" and v4 == 68000 and len(f4.calls) == 2 and len(retry) == 1 and len(done) == 1 and "500" in retry[0]
        and "57014" in retry[0] and "statement timeout" in retry[0] and re.search(r"\d+\.\d+ ?s", retry[0])):
    fails.append("P4 retry not done or not logged: %s %s calls=%d lines=%s" % (r4, v4, len(f4.calls), retry))
# P5: 500 twice -> count_rows raises with status and code in its first 50 chars; coverage keeps WARN query error
f5 = Fake(script=[R(500, TO), R(500, TO)])
(r5, e5), out5 = with_fake(f5, m.count_rows, URL, H, "option_chain_snapshots", "ts", LO, HI)
head = str(e5)[:50] if r5 == "raise" else ""
f5c = Fake(script=[R(500, TO), R(500, TO)])
(r5c, v5c), _ = cov(f5c)
if not (r5 == "raise" and "500" in head and "57014" in head and len(f5.calls) == 2
        and r5c == "ok" and v5c[0] == m.WARN and "query error" in v5c[1] and "57014" in v5c[1]):
    fails.append("P5 double failure: count_rows %s %r; coverage %s %s" % (r5, head, r5c, v5c if r5c == "ok" else v5c))
# P6: a 400 is not retried
f6 = Fake(script=[R(400, {"code": "42703", "message": "column x does not exist"}), R(200, [{"count": 1}])])
(r6, e6), _ = with_fake(f6, m.count_rows, URL, H, "option_chain_snapshots", "ts", LO, HI)
if not (r6 == "raise" and len(f6.calls) == 1 and "400" in str(e6)[:50]):
    fails.append("P6 a 400 was retried or not reported: %s calls=%d %r" % (r6, len(f6.calls), str(e6)[:60]))
# P7: q() and edge_ts() retry too
f7 = Fake(script=[R(503, TO), R(200, [{"x": 1}])])
(r7, v7), _ = with_fake(f7, m.q, URL, H, "market_spot_session_markers", {"select": "x"})
f7b = Fake(script=[R(503, TO), R(200, [{"ts": "2026-12-23T10:00:00+00:00"}])])
(r7b, v7b), _ = with_fake(f7b, m.edge_ts, URL, H, "market_spot_snapshots", "ts", LO, HI, "desc")
if not (r7 == "ok" and v7 == [{"x": 1}] and r7b == "ok" and v7b == "2026-12-23T10:00:00+00:00"):
    fails.append("P7 q/edge_ts not retried: %s %s / %s %s" % (r7, v7, r7b, v7b))

for x in fails:
    print("FAIL", x)
print("EOD FX-11 PART 3 PASS (7/7)" if not fails else "EOD FX-11 PART 3 FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
