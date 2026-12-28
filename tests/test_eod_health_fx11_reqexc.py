#!/usr/bin/env python3
"""FIX1 FX-11 follow-up (engine, 28 Dec 2026): a read that raises in `requests` is retried and logged like a 5xx.

#184 made `_get` log and retry an HTTP 5xx. A read that never gets a reply -- `requests.get` raising Timeout or
ConnectionError -- went straight out of `_get`: no retry, no seconds, and the caller logged only its own str(e).
Ruled: catch requests.RequestException, retry once, the same log line with the seconds, with a test.
Offline: requests.get is replaced by a script of replies and exceptions; no network, no database.

What each cell would catch (CLAUDE.md rule 0):
  R1 a ReadTimeout then 200: the read succeeds on the second call; exactly one retry line, naming ReadTimeout
     and the seconds, and one "retry ok" line                                                      -- red on main
  R2 a ConnectionError twice: count_rows raises ReadError (not ConnectionError) whose first 50 characters
     name ConnectionError and "x2"; exactly two calls; coverage keeps its present WARN "query error"  -- red on main
  R3 q() and edge_ts() take the same path (a Timeout then 200 succeeds)                              -- red on main
  R4 an exception that is not a requests error (ValueError) is not caught or retried: one call, it propagates
     as itself (main already right; guards the scope of the catch)
Run: python3 tests/test_eod_health_fx11_reqexc.py   (exit 0 PASS, 1 FAIL)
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
rq = m.requests


class R:
    def __init__(self, status, body):
        self.status_code, self._b = status, body

    def json(self):
        return self._b

    @property
    def text(self):
        return str(self._b)


class Fake:
    """Each call pops the next item: a reply is returned, an exception instance is raised."""
    def __init__(self, script):
        self.calls, self.script = 0, list(script)

    def get(self, url, headers=None, params=None, timeout=None):
        self.calls += 1
        item = self.script.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item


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
RT = rq.exceptions.ReadTimeout("HTTPSConnectionPool(host='x', port=443): Read timed out. (read timeout=60)")
CE = rq.exceptions.ConnectionError("Connection aborted.")
fails = []

# R1: a ReadTimeout then 200 -> success; one retry line with the exception name and seconds; one "retry ok"
f1 = Fake([RT, R(200, [{"count": 68000}])])
(r1, v1), out1 = with_fake(f1, m.count_rows, URL, H, "option_chain_snapshots", "ts", LO, HI)
retry = [l for l in out1.splitlines() if "read retry:" in l]
done = [l for l in out1.splitlines() if "read retry ok" in l]
if not (r1 == "ok" and v1 == 68000 and f1.calls == 2 and len(retry) == 1 and len(done) == 1
        and "ReadTimeout" in retry[0] and re.search(r"\d+\.\d+ s", retry[0])):
    fails.append("R1 timeout not retried or not logged: %s %r calls=%d lines=%s" % (r1, v1, f1.calls, out1.splitlines()))

# R2: a ConnectionError twice -> ReadError naming it and x2 in its first 50 chars; coverage keeps WARN query error
f2 = Fake([CE, CE])
(r2, e2), _ = with_fake(f2, m.count_rows, URL, H, "option_chain_snapshots", "ts", LO, HI)
head = str(e2)[:50] if r2 == "raise" else ""
(r2c, v2c), _ = with_fake(Fake([CE, CE]), m.check_gex_symbol_coverage, URL, H, LO, HI)
if not (r2 == "raise" and isinstance(e2, m.ReadError) and "ConnectionError" in head and "x2" in head
        and f2.calls == 2 and r2c == "ok" and v2c[0] == m.WARN and "query error" in v2c[1]):
    fails.append("R2 double failure: %s %r %r calls=%d; coverage %s %s"
                 % (r2, type(e2).__name__, head, f2.calls, r2c, v2c))

# R3: q() and edge_ts() take the same path
(r3, v3), _ = with_fake(Fake([RT, R(200, [{"x": 1}])]), m.q, URL, H, "market_spot_session_markers", {"select": "x"})
(r3b, v3b), _ = with_fake(Fake([CE, R(200, [{"ts": "2026-12-23T10:00:00+00:00"}])]),
                          m.edge_ts, URL, H, "market_spot_snapshots", "ts", LO, HI, "desc")
if not (r3 == "ok" and v3 == [{"x": 1}] and r3b == "ok" and v3b == "2026-12-23T10:00:00+00:00"):
    fails.append("R3 q/edge_ts not retried: %s %s / %s %s" % (r3, v3, r3b, v3b))

# R4: a non-requests exception is neither caught nor retried
f4 = Fake([ValueError("not a requests error"), R(200, [{"count": 1}])])
(r4, e4), _ = with_fake(f4, m.count_rows, URL, H, "option_chain_snapshots", "ts", LO, HI)
if not (r4 == "raise" and type(e4) is ValueError and f4.calls == 1):
    fails.append("R4 a non-requests error was caught or retried: %s %r calls=%d" % (r4, type(e4).__name__, f4.calls))

for x in fails:
    print("FAIL", x)
print("EOD FX-11 REQUEST EXCEPTION PASS (4/4)" if not fails else "EOD FX-11 REQUEST EXCEPTION FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
