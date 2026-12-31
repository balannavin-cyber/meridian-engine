#!/usr/bin/env python3
"""FIX1 FX-10 2.6 (engine ruling 31 Dec 2026 17:03 IST): the EOD health check's "VIX CLOSE" line.

What it watches: capture_india_vix_close.py not running at all. The writer runs at 08:53 IST Mon-Fri and
writes the official India VIX close of the trading day before; its own check (FX-10 2.2) cannot see a
writer that never starts. The EOD check runs at 06:15 IST (00:45 UTC, --date prev) for session D, before
the writer of that morning (which writes D), so the row that must already be held is the trading day
BEFORE D. "Trading day before" comes from the calendar engine (core.trading_calendar_gate), never from
calendar arithmetic. The line prints dates and counts only, never a close.

Offline: _get is replaced by a recorder; no network, no database.

What each cell would catch (CLAUDE.md rule 0):
  V1 the row of the trading day before D held -> OK, the line is labelled VIX CLOSE and names that day
                                                                                            -- red on main
  V2 that row missing -> WARN naming the day and the newest held date, never OK              -- red on main
  V3 the count is asked for exactly [D-1, D-1 + 1 day) on india_vix_history.trade_date, not for D
                                                                                            -- red on main
  V4 D-1 comes from the calendar: for D = Mon 28 Dec 2026 it is Thu 24 Dec (Fri 25 Dec is a holiday);
     calendar arithmetic would ask for Sun 27 Dec                                            -- red on main
  V5 a read that fails -> WARN "query error", never OK                                       -- red on main
  V6 no request selects anything but trade_date and count (no VIX value read or printed)     -- red on main
  V7 main() runs the check and puts its verdict into the results that set the exit code      -- red on main
Run: python3 tests/test_eod_health_vix_close.py   (exit 0 PASS, 1 FAIL)
"""
import ast
import importlib.util
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "scripts" / "eod_health_check.py"
spec = importlib.util.spec_from_file_location("eod_health_check", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

URL, HDR = "https://x.invalid", {"apikey": "test"}


class R:
    def __init__(self, body):
        self._b = body

    def json(self):
        return self._b


class Fake:
    """Answers count and newest-date reads of india_vix_history from a set of held dates."""

    def __init__(self, held, fail=False):
        self.held, self.fail, self.calls = sorted(held), fail, []

    def __call__(self, url, table, headers, params, timeout=60):
        self.calls.append((table, list(params)))
        if self.fail:
            raise m.requests.ConnectionError("no route to host")
        p = list(params)
        lo = next(v[4:] for k, v in p if k == "trade_date" and v.startswith("gte."))
        hi = next(v[3:] for k, v in p if k == "trade_date" and v.startswith("lt."))
        inside = [d for d in self.held if lo <= d < hi]
        if ("select", "count") in p:
            return R([{"count": len(inside)}])
        return R([{"trade_date": inside[-1]}] if inside else [])


def run(held, sess, fail=False):
    f = Fake(held, fail)
    m._get = f
    fn = getattr(m, "check_vix_close_freshness", None)
    if fn is None:
        raise AssertionError("scripts/eod_health_check.py has no check_vix_close_freshness")
    v, line = fn(URL, HDR, sess)
    return v, line, f


def counted_windows(f):
    out = []
    for table, p in f.calls:
        if ("select", "count") in p:
            lo = next(v[4:] for k, v in p if k == "trade_date" and v.startswith("gte."))
            hi = next(v[3:] for k, v in p if k == "trade_date" and v.startswith("lt."))
            out.append((table, lo, hi))
    return out


results = []


def cell(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as e:  # noqa: BLE001 -- a cell reports any failure as its own
        results.append((name, False, f"{type(e).__name__}: {e}"))


# D = Wed 30 Dec 2026; the trading day before is Tue 29 Dec.
D = date(2026, 12, 30)


def v1():
    v, line, _ = run(["2026-12-28", "2026-12-29"], D)
    assert v == m.OK, (v, line)
    assert "VIX CLOSE" in line and "2026-12-29" in line, line


def v2():
    v, line, _ = run(["2026-12-24", "2026-12-28"], D)
    assert v == m.WARN, (v, line)
    assert "2026-12-29" in line and "2026-12-28" in line, line


def v3():
    _, _, f = run(["2026-12-29"], D)
    assert counted_windows(f) == [("india_vix_history", "2026-12-29", "2026-12-30")], counted_windows(f)


def v4():
    v, line, f = run(["2026-12-24"], date(2026, 12, 28))
    assert counted_windows(f) == [("india_vix_history", "2026-12-24", "2026-12-25")], counted_windows(f)
    assert v == m.OK, (v, line)


def v5():
    v, line, _ = run([], D, fail=True)
    assert v == m.WARN and "query error" in line, (v, line)


def v6():
    _, _, f = run(["2026-12-29"], D)
    for table, p in f.calls:
        sel = [v for k, v in p if k == "select"]
        assert sel and all(s in ("count", "trade_date") for s in sel), (table, p)


def v7():
    tree = ast.parse(SRC.read_text(encoding="utf-8"))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    names = None
    for n in ast.walk(main):
        if (isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)
                and getattr(n.value.func, "id", None) == "check_vix_close_freshness"):
            names = [e.id for e in n.targets[0].elts]
    assert names, "main() does not call check_vix_close_freshness"
    appended = {a.args[0].id for a in ast.walk(main)
                if isinstance(a, ast.Call) and getattr(a.func, "attr", None) == "append"
                and getattr(a.func.value, "id", None) == "results" and isinstance(a.args[0], ast.Name)}
    assert names[0] in appended, f"verdict {names[0]} never appended to results"


for n, f in [("V1", v1), ("V2", v2), ("V3", v3), ("V4", v4), ("V5", v5), ("V6", v6), ("V7", v7)]:
    cell(n, f)

bad = [r for r in results if not r[1]]
for n, ok, why in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {n}  {why}")
if bad:
    print(f"VIX CLOSE LINE FAIL ({len(bad)})")
    sys.exit(1)
print(f"VIX CLOSE LINE PASS ({len(results)}/{len(results)})")
