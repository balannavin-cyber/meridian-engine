#!/usr/bin/env python3
"""FOI Stage 1 G2b -- guards for the REAL adapters (services/futoi/live.py, services/futoi/cli.py's
__main__ and --check dispatch, services/futoi/runner.py's real-clock and --rss-cap-mb wiring).

tests/test_futoi_1m.py and tests/futoi/fixtures.json are FROZEN (G1, approved 2b56c54; the one
approved exception, count_today(), is already applied there). This file is new, separate, and
imports shared fakes/helpers from tests.test_futoi_1m rather than duplicating them.

No guard here makes a real network request, a real database connection, a real Dhan call, or opens
any real .env/credential file. Every seam live.py exposes for exactly this purpose (now_fn/sleep_fn
on RealClock, _urlopen on DhanQuoteClient, _run_psql at module scope) is monkeypatched.

  python3 tests/test_futoi_1m_live.py
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import traceback
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests.test_futoi_1m import (  # noqa: E402 -- path insert must come first
    FakeDhanTransport, FakeWriteSink, patched_attr, tmp_out_dir, _write_text, _write_mode,
    _parse_py, _source_constants, load_fixtures,
)
from services.futoi import rows as rows_mod  # noqa: E402


# ------------------------------------------------------------------------------------------- live-entry

def g_live_entry():
    """live-entry: `python3 -m services.futoi.cli live --out <tmp>` as a REAL subprocess. Mutant
    NO-MAIN: deleting the `if __name__ == "__main__":` block. Caught because, with no entry point,
    EVERY invocation exits via Python's own "module imported, nothing executed" path -- always 0 --
    so the two cases below, which must differ (0 vs 2), would both read 0."""
    bad = []
    env_base = {
        "PATH": os.environ.get("PATH", ""),
        # Defensive: if some regression ever tried to read these for real, it fails loudly
        # (FileNotFoundError) rather than silently opening a real credential file.
        "MERDIAN_FUTOI_ENGINE_ENV": "/nonexistent/futoi-live-entry-guard.env",
        "MERDIAN_RO_ENV_FILE": "/nonexistent/futoi-live-entry-guard-ro.env",
    }
    with tmp_out_dir() as out:
        r1 = subprocess.run(
            [sys.executable, "-m", "services.futoi.cli", "live", "--out", out],
            cwd=ROOT, env=dict(env_base), capture_output=True, timeout=30, text=True,
        )
        if r1.returncode != 0:
            bad.append("ENABLED unset: subprocess exited %r, want 0 (stderr %r)" % (
                r1.returncode, r1.stderr[-300:]))

        env2 = dict(env_base)
        env2["MERDIAN_FUTOI_1M_ENABLED"] = "1"
        r2 = subprocess.run(
            [sys.executable, "-m", "services.futoi.cli", "live", "--out", out, "--db-write"],
            cwd=ROOT, env=env2, capture_output=True, timeout=30, text=True,
        )
        if r2.returncode != 2:
            bad.append("ENABLED=1, --db-write, no DSN: subprocess exited %r, want 2 (stderr %r)" % (
                r2.returncode, r2.stderr[-300:]))

    if bad:
        return False, "; ".join(bad)
    return True, "python3 -m services.futoi.cli live distinguishes ENABLED-unset (0) from a real refusal (2)"


# ------------------------------------------------------------------------------------------- live-check-dispatch

class _CountingDhan:
    def __init__(self):
        self.calls = 0

    def call(self, *a, **kw):
        self.calls += 1
        raise RuntimeError("live-check-dispatch: dhan.call() must never be reached by --check")


def g_live_check_dispatch():
    """live-check-dispatch: `live --check` never reaches run_day / makes a Dhan call. Mutant
    CHECK-RUNS-SESSION: removing cli.main's `if args.check:` branch. Caught because, with ENABLED=1
    and no DSN, the fallthrough path computes db_write=False and still calls runner.run_day with an
    unbounded grid (no --max-grid-points) -- dhan.call() would be reached hundreds of times instead
    of zero."""
    from services.futoi import cli

    bad = []
    probe = _CountingDhan()
    real_check_calls = []

    def fake_real_check(out, env):
        real_check_calls.append((out, dict(env)))
        return True, None

    with tmp_out_dir() as out:
        rc = cli.main(
            ["live", "--out", out, "--check"], env={cli.ENABLED_ENV: "1"}, dhan=probe,
            real_check_fn=fake_real_check,
        )
    if probe.calls != 0:
        bad.append("dhan.call() was reached %d time(s) during --check (CHECK-RUNS-SESSION)" % probe.calls)
    if len(real_check_calls) != 1:
        bad.append("real_check_fn was called %d times, want exactly 1" % len(real_check_calls))
    if rc != 0:
        bad.append("rc=%r, want 0 (real_check_fn reported pass)" % rc)

    if bad:
        return False, "; ".join(bad)
    return True, "live --check never reaches run_day / dhan.call(), and dispatches to real_check_fn exactly once"


# ------------------------------------------------------------------------------------------- live-clock

def g_live_clock():
    """live-clock: RealClock.target_for is a pure function of day_iso+grid_point matching
    rows.compute_grid exactly at all 377 points (CLOCK-SECOND-00: targeting :00 instead of :30
    would miss every one), and wait_until's sleep delta is computed from the CURRENT now() to that
    FIXED target, never from a prior sleep (CLOCK-ACCUMULATES: an accumulating implementation would
    compute the next delta relative to where the PREVIOUS wait left off, not from a lag-independent
    absolute target)."""
    from services.futoi import live

    bad = []
    day_iso = "2026-11-28"
    grid = rows_mod.compute_grid(day_iso)
    clock = live.RealClock()

    # compute_grid's own ts is the MINUTE START (second :00, the row's `ts` column); the real call
    # happens GRID_SECOND (30) later, within the same minute. target_for must be exactly that --
    # the minute-start moment plus GRID_SECOND, never the minute start itself (CLOCK-SECOND-00).
    def expected_target(ts_iso):
        return (datetime.fromisoformat(ts_iso) + timedelta(seconds=rows_mod.GRID_SECOND))

    mismatches = []
    for gp, ts_iso in grid:
        got = clock.target_for(day_iso, gp).astimezone(timezone.utc)
        want = expected_target(ts_iso)
        if got != want:
            mismatches.append((gp, got.isoformat(), want.isoformat()))
    if len(grid) != 377:
        bad.append("test setup error: compute_grid returned %d points, want 377" % len(grid))
    if mismatches:
        bad.append("%d of 377 targets were not (minute-start + %ds), e.g. %r (CLOCK-SECOND-00)" % (
            len(mismatches), rows_mod.GRID_SECOND, mismatches[:2]))

    # Idempotent and order-independent: a stateful/accumulating clock would answer differently on
    # repeat or out-of-order queries; a pure function of (day_iso, grid_point) cannot.
    last_gp, last_ts = grid[-1]
    first_gp, first_ts = grid[0]
    if clock.target_for(day_iso, last_gp).astimezone(timezone.utc) != expected_target(last_ts):
        bad.append("querying the LAST grid point first changed its target (CLOCK-ACCUMULATES)")
    if clock.target_for(day_iso, first_gp).astimezone(timezone.utc) != expected_target(first_ts):
        bad.append("re-querying the FIRST grid point after the last changed its target (CLOCK-ACCUMULATES)")

    # wait_until: inject a now() that is already 5s late for the PRIOR grid point, and confirm the
    # delta computed for the NEXT one is (next absolute target - now), not "60s minus the lag".
    sleeps = []
    late_now = clock.target_for(day_iso, "09:15") + timedelta(seconds=5)
    fake_clock = live.RealClock(now_fn=lambda: late_now, sleep_fn=lambda d: sleeps.append(d))
    fake_clock.wait_until(day_iso, "09:16")
    want = (clock.target_for(day_iso, "09:16") - late_now).total_seconds()
    if not sleeps or abs(sleeps[0] - want) > 0.001:
        bad.append("wait_until('09:16') after a 5s lag at 09:15 slept %r, want %r (= next ABSOLUTE "
                    "target minus now, independent of the prior lag) (CLOCK-ACCUMULATES)" % (sleeps, want))

    if bad:
        return False, "; ".join(bad)
    return True, "RealClock.target_for matches all 377 compute_grid points; wait_until's delta is lag-independent"


# ------------------------------------------------------------------------------------------- live-dhan

def g_live_dhan():
    """live-dhan: the credential is re-read on every call (two calls, two reads, a rotated token
    seen on the second -- TOKEN-CACHED), and the token never reaches a raised exception's message
    (TOKEN-IN-ERROR)."""
    from services.futoi import live

    bad = []
    captured = []

    class _FakeResp:
        status = 200

        def read(self):
            return b'{"data": null, "status": "error"}'

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(request, timeout=None):
        captured.append(request)
        return _FakeResp()

    with tmp_out_dir() as d:
        path = os.path.join(d, "engine.env")
        _write_text(path, "DHAN_CLIENT_ID=abc\nDHAN_API_TOKEN=token-one\n")
        client = live.DhanQuoteClient({"MERDIAN_FUTOI_ENGINE_ENV": path})
        client._urlopen = fake_urlopen

        client.call({"NSE_FNO": [1]}, grid_point="09:15", second=30)
        _write_text(path, "DHAN_CLIENT_ID=abc\nDHAN_API_TOKEN=token-two\n")
        client.call({"NSE_FNO": [1]}, grid_point="09:16", second=30)

        if len(captured) != 2:
            bad.append("2 client.call()s produced %d request(s), want 2" % len(captured))
        else:
            tok1 = captured[0].get_header("Access-token")
            tok2 = captured[1].get_header("Access-token")
            if tok1 != "token-one" or tok2 != "token-two" or tok1 == tok2:
                bad.append("tokens seen were %r then %r, want 'token-one' then 'token-two' (TOKEN-CACHED)" % (tok1, tok2))

        def failing_urlopen(request, timeout=None):
            raise OSError("connection refused")
        client._urlopen = failing_urlopen
        try:
            client.call({"NSE_FNO": [1]}, grid_point="09:17", second=30)
            bad.append("call() did not raise on a transport failure")
        except Exception as exc:  # noqa: BLE001
            msg = str(exc)
            if "token-one" in msg or "token-two" in msg:
                bad.append("the token leaked into the raised exception's message: %r (TOKEN-IN-ERROR)" % msg)

    if bad:
        return False, "; ".join(bad)
    return True, "the Dhan credential is re-read per call (rotated token observed), never leaks into a raised exception"


# ------------------------------------------------------------------------------------------- live-sink

def g_live_sink():
    """live-sink: the DSN/password never appears in argv (the real counterpart of PW-IN-ARGV,
    DSN-ON-ARGV), the env carries it instead, and a failing send() classifies stderr via a named
    `.category` attribute rather than swallowing or re-raising raw."""
    from services.futoi import live

    bad = []
    secret = "live-sink-secret-marker-9q3"
    dsn = "postgresql://futoi_w:%s@db.example.invalid:5432/postgres" % secret
    captured = []

    def fake_run_psql_ok(argv, child_env, script_text, timeout=60):
        captured.append((list(argv), dict(child_env)))
        return _FakeProc(0, b"5\n", b"")

    with patched_attr(live, "_run_psql", fake_run_psql_ok):
        sink = live.PsqlSink(dsn, base_env={"PATH": "/bin"})
        sink.send("INSERT INTO public.futures_oi_1m ...", rows=[])
        n = sink.count_today()

    if not captured:
        bad.append("send()/count_today() never invoked _run_psql")
    else:
        argv, child_env = captured[-1]
        if any(secret in str(a) for a in argv):
            bad.append("the DSN password appeared in argv %r (DSN-ON-ARGV)" % argv)
        if not any(secret in str(v) for v in child_env.values()):
            bad.append("the password never reached the child environment -- send() could not have "
                       "authenticated at all (test setup check)")
    if n != 5:
        bad.append("count_today() returned %r, want 5 (parsed from the fake psql stdout)" % n)

    def fake_run_psql_fail(argv, child_env, script_text, timeout=60):
        return _FakeProc(3, b"", b"ERROR:  57014\n")

    with patched_attr(live, "_run_psql", fake_run_psql_fail):
        sink2 = live.PsqlSink(dsn, base_env={"PATH": "/bin"})
        try:
            sink2.send("INSERT ...", rows=[])
            bad.append("send() did not raise on a classified psql failure")
        except Exception as exc:  # noqa: BLE001
            if getattr(exc, "category", None) != "statement_timeout":
                bad.append("send()'s exception carried category=%r, want 'statement_timeout'" % getattr(exc, "category", None))
            if secret in str(exc):
                bad.append("the password leaked into the raised exception's message (DSN-ON-ARGV)")

    if bad:
        return False, "; ".join(bad)
    return True, "the DSN/password never appears in argv, only in the child env; a failing send() is classified"


class _FakeProc:
    def __init__(self, returncode, stdout, stderr):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


# ------------------------------------------------------------------------------------------- live-distinct-ltp

def g_live_distinct_ltp():
    """live-distinct-ltp: PsqlSink.table.distinct_ltp(symbol, expiry_rank) builds a real
    count(DISTINCT ltp) query scoped to that symbol/rank and today's trading_day, parses whatever
    psql prints, and returns THAT -- never a count of values this process itself sent. Mutant
    DISTINCT-LTP-FROM-SENT: the proxy returns len(set(ltp values sent)) instead of querying.
    Caught because changing the FAKE psql's answer between two calls (7, then 3) changes the
    result; a sent-based implementation, having been sent nothing in this guard, would return a
    fixed value (0) regardless of what the fake prints."""
    from services.futoi import live

    bad = []
    dsn = "postgresql://futoi_w:x@db.example.invalid:5432/postgres"
    queries = []

    def fake_run_psql(argv, child_env, script_text, timeout=60):
        queries.append(script_text)
        return _FakeProc(0, b"7\n", b"")

    with patched_attr(live, "_run_psql", fake_run_psql):
        sink = live.PsqlSink(dsn, base_env={"PATH": "/bin"})
        got1 = sink.table.distinct_ltp("NIFTY", 1)

    if got1 != 7:
        bad.append("distinct_ltp returned %r, want 7 (the fake psql's own output)" % got1)
    sql_text = queries[-1] if queries else ""
    if "count(DISTINCT ltp)" not in sql_text:
        bad.append("the query sent to psql is not count(DISTINCT ltp): %r" % sql_text[:200])
    if "'NIFTY'" not in sql_text or "expiry_rank = '1'::smallint" not in sql_text:
        bad.append("the query is not scoped to symbol='NIFTY'/expiry_rank=1: %r" % sql_text[:200])
    if "trading_day" not in sql_text:
        bad.append("the query has no trading_day (today) scoping clause: %r" % sql_text[:200])

    def fake_run_psql_2(argv, child_env, script_text, timeout=60):
        return _FakeProc(0, b"3\n", b"")

    with patched_attr(live, "_run_psql", fake_run_psql_2):
        got2 = sink.table.distinct_ltp("NIFTY", 1)
    if got2 != 3:
        bad.append("a second call (fake psql now answers 3) returned %r -- not re-queried, or "
                   "computed from sent values instead (DISTINCT-LTP-FROM-SENT)" % got2)

    if bad:
        return False, "; ".join(bad)
    return True, "distinct_ltp issues a real count(DISTINCT ltp) query scoped to symbol/rank/today and returns psql's own answer, uncached"


# ------------------------------------------------------------------------------------------- live-scripmaster

def g_live_scripmaster():
    """live-scripmaster: ScripmasterSource.fetch reads rows from psql's own output, never
    contracts.DEFAULT_SCRIPMASTER_ROWS. Mutant FIXTURE-ROWS-LIVE: fetch hardcoded to return the
    fixture regardless of input. Caught because the fake psql output here uses security_ids that
    do not appear anywhere in the fixture."""
    from services.futoi import live, contracts

    bad = []
    fake_nifty = "99999,Test,FUTIDX,FUT,NIFTY,2027-03-25,D,NSE,65.0\n"
    fake_sensex = "88888,Test,FUTIDX,FUTIDX,SENSEX,2027-03-31,D,BSE,20.0\n"

    def fake_run_psql(argv, child_env, script_text, timeout=60):
        body = fake_sensex if "'SENSEX'" in script_text else fake_nifty
        return _FakeProc(0, body.encode(), b"")

    with tmp_out_dir() as d:
        ro_path = os.path.join(d, "ro.env")
        _write_mode(ro_path, "MERDIAN_RO_DSN=postgresql://merdian_ro:x@db.example.invalid:5432/postgres\n", 0o600)
        src = live.ScripmasterSource({"MERDIAN_RO_ENV_FILE": ro_path})
        with patched_attr(live, "_run_psql", fake_run_psql):
            rows = src.fetch("2026-11-28")

    nifty_ids = [r.get("SECURITY_ID") for r in rows.get("NIFTY", [])]
    sensex_ids = [r.get("SECURITY_ID") for r in rows.get("SENSEX", [])]
    if nifty_ids != ["99999"]:
        bad.append("NIFTY rows were %r, want ['99999'] from the fake psql output (FIXTURE-ROWS-LIVE)" % nifty_ids)
    if sensex_ids != ["88888"]:
        bad.append("SENSEX rows were %r, want ['88888'] from the fake psql output (FIXTURE-ROWS-LIVE)" % sensex_ids)
    fixture_ids = {r["SECURITY_ID"] for r in contracts.DEFAULT_SCRIPMASTER_ROWS["NIFTY"]} | {
        r["SECURITY_ID"] for r in contracts.DEFAULT_SCRIPMASTER_ROWS["SENSEX"]}
    if set(nifty_ids + sensex_ids) & fixture_ids:
        bad.append("live scripmaster rows overlapped DEFAULT_SCRIPMASTER_ROWS's security_ids (FIXTURE-ROWS-LIVE)")

    if bad:
        return False, "; ".join(bad)
    return True, "ScripmasterSource.fetch returns rows from psql's own output, never the fixture"


# ------------------------------------------------------------------------------------------- live-rss

def g_live_rss():
    """live-rss: --rss-cap-mb is enforced every grid point via resource.getrusage, before any Dhan
    call that iteration. Mutant RSS-CAP-IGNORED: the check removed. Caught with a cap of 0.001 MB
    (far below any real process's RSS), which must trip on the very first iteration."""
    from services.futoi import runner

    bad = []
    dhan = FakeDhanTransport([{"http_status": 200, "body": None}] * 5)
    with tmp_out_dir() as out:
        rc = runner.run_day("2026-11-28", dhan=dhan, out=out, clock="sim", max_grid_points=5,
                             rss_cap_mb=0.001)
    if rc != 3:
        bad.append("rss_cap_mb=0.001 returned rc=%r, want 3 (RSS-CAP-IGNORED)" % rc)
    if dhan.calls:
        bad.append("%d Dhan call(s) were made even though the cap was already exceeded before the "
                   "first iteration (RSS-CAP-IGNORED)" % len(dhan.calls))

    if bad:
        return False, "; ".join(bad)
    return True, "a cap far below any real RSS trips on the first grid point with zero Dhan calls"


# ------------------------------------------------------------------------------------------- live-no-secrets

_SECRET_VALUE_RE = re.compile(r"(?i)(token|password|access-token)['\"]?\s*[:=]\s*['\"][^'\"]{4,}")


def g_live_no_secrets():
    """live-no-secrets: no string constant in services/futoi/live.py embeds a token/password/
    access-token VALUE (as opposed to the identifier/header NAME, which legitimately appears, e.g.
    "access-token" as a header key or "DHAN_API_TOKEN" as an env var name). Mutant HARDCODED-SECRET:
    a literal credential value written into the source. The regex is proven non-vacuous by running
    it against a planted positive case in-memory (never written to live.py itself)."""
    bad = []
    planted_positive = 'headers={"access-token": "abcd-1234-hardcoded"}'
    if not _SECRET_VALUE_RE.search(planted_positive):
        bad.append("test setup error: the regex does not even catch its own planted positive case")

    live_path = os.path.join(ROOT, "services", "futoi", "live.py")
    tree, _src = _parse_py(live_path)
    hits = []
    for lineno, s in _source_constants(tree):
        if _SECRET_VALUE_RE.search(s):
            hits.append((lineno, s[:80]))
    if hits:
        bad.append("live.py has %d string constant(s) shaped like a hardcoded secret: %r (HARDCODED-SECRET)" % (
            len(hits), hits[:3]))

    if bad:
        return False, "; ".join(bad)
    return True, "no string constant in live.py embeds a token/password/access-token VALUE (regex proven non-vacuous)"


# ------------------------------------------------------------------------------------------- main

GUARDS = [
    ("live-entry", g_live_entry),
    ("live-check-dispatch", g_live_check_dispatch),
    ("live-clock", g_live_clock),
    ("live-dhan", g_live_dhan),
    ("live-sink", g_live_sink),
    ("live-distinct-ltp", g_live_distinct_ltp),
    ("live-scripmaster", g_live_scripmaster),
    ("live-rss", g_live_rss),
    ("live-no-secrets", g_live_no_secrets),
]


def main(argv=None):
    ok_n = 0
    for name, fn in GUARDS:
        try:
            ok, msg = fn()
        except Exception as exc:  # noqa: BLE001 -- a crash is a FAIL with its traceback, never a skip
            ok, msg = False, "%s: %s\n%s" % (type(exc).__name__, exc, traceback.format_exc()[-1200:])
        ok_n += ok
        print("GUARD %-20s %s  %s" % (name, "PASS" if ok else "FAIL", msg))
    print("FUTOI LIVE GUARDS %s (%d/%d)" % ("PASS" if ok_n == len(GUARDS) else "FAIL", ok_n, len(GUARDS)))
    return 0 if ok_n == len(GUARDS) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
