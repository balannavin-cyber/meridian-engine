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
import types
import uuid
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests.test_futoi_1m import (  # noqa: E402 -- path insert must come first
    FakeDhanTransport, FakeWriteSink, patched_attr, tmp_out_dir, _write_text, _write_mode,
    _parse_py, _source_constants, load_fixtures, bits_to_int,
)
from services.futoi import contracts, rows as rows_mod  # noqa: E402
from services.futoi.runner import _read_json as _runner_read_json  # noqa: E402


# ------------------------------------------------------------------------------------------- live-entry

def g_live_entry():
    """live-entry: `python3 -m services.futoi.cli live --out <tmp>` as a REAL subprocess. Mutant
    NO-MAIN: deleting the `if __name__ == "__main__":` block. Caught because, with no entry point,
    EVERY invocation exits via Python's own "module imported, nothing executed" path -- always 0 --
    so the two cases below, which must differ (0 vs 2), would both read 0. The ENABLED-unset case
    ALSO doubles as a G2c item J assertion: MERDIAN_FUTOI_ENGINE_ENV points at a path that does not
    exist, so if __main__ ever read the engine .env before checking ENABLED, this would crash
    (FileNotFoundError) instead of exiting 0."""
    bad = []
    env_base = {
        "PATH": os.environ.get("PATH", ""),
        # Defensive: if some regression ever tried to read these for real, it fails loudly
        # (FileNotFoundError) rather than silently opening a real credential file.
        "MERDIAN_FUTOI_ENGINE_ENV": "/nonexistent/futoi-live-entry-guard.env",
        "MERDIAN_RO_ENV_FILE": "/nonexistent/futoi-live-entry-guard-ro.env",
    }
    # FUTOI_MUTANT_ROOT (tests/futoi_1m_mutants.py only): the per-mutant copy of services/futoi/
    # lives here, not at ROOT -- `-m` puts cwd at sys.path[0], so this is what makes the NO-MAIN
    # mutant visible to a REAL subprocess without a full-tree copy per mutant. Defaults to ROOT so
    # every other invocation (plain `python3 tests/test_futoi_1m_live.py`) is unchanged.
    _run_cwd = os.environ.get("FUTOI_MUTANT_ROOT", ROOT)
    with tmp_out_dir() as out:
        r1 = subprocess.run(
            [sys.executable, "-m", "services.futoi.cli", "live", "--out", out],
            cwd=_run_cwd, env=dict(env_base), capture_output=True, timeout=30, text=True,
        )
        if r1.returncode != 0:
            bad.append("ENABLED unset: subprocess exited %r, want 0 (stderr %r)" % (
                r1.returncode, r1.stderr[-300:]))

        env2 = dict(env_base)
        env2["MERDIAN_FUTOI_1M_ENABLED"] = "1"
        r2 = subprocess.run(
            [sys.executable, "-m", "services.futoi.cli", "live", "--out", out, "--db-write"],
            cwd=_run_cwd, env=env2, capture_output=True, timeout=30, text=True,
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
    rows.compute_grid exactly at all 392 points (CLOCK-SECOND-00: targeting :00 instead of :30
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
    if len(grid) != 392:
        bad.append("test setup error: compute_grid returned %d points, want 392" % len(grid))
    if mismatches:
        bad.append("%d of 392 targets were not (minute-start + %ds), e.g. %r (CLOCK-SECOND-00)" % (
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

    # CLOCK-ACCUMULATES, the real witness: a SINGLE call (above) cannot distinguish "fresh every
    # time" from "relative to where the previous wait left off" -- there is no previous wait for
    # either implementation to diverge from. Make TWO sequential calls on the SAME instance: the
    # first for "09:15" (now() 10s late, so sleep_fn fires), the second for "09:16" with now() set
    # to exactly 1s before ITS OWN target. A correct clock re-derives target_for("09:16") fresh and
    # sleeps ~1.0s; an accumulating one anchors to the FIRST call's target (09:15, 60s before
    # 09:16's) and sleeps ~60s regardless of what now() actually is.
    sleeps2 = []
    now_box = [clock.target_for(day_iso, "09:15") - timedelta(seconds=5)]
    fake_clock2 = live.RealClock(now_fn=lambda: now_box[0], sleep_fn=lambda d: sleeps2.append(d))
    fake_clock2.wait_until(day_iso, "09:15")
    now_box[0] = clock.target_for(day_iso, "09:16") - timedelta(seconds=1)
    fake_clock2.wait_until(day_iso, "09:16")
    if len(sleeps2) != 2 or abs(sleeps2[1] - 1.0) > 0.001:
        bad.append("a SECOND sequential wait_until('09:16'), with now() 1s before its OWN target, "
                   "slept %r, want the second delta ~1.0s computed from the CURRENT now() -- not "
                   "~60s relative to where the FIRST call (for 09:15) left off (CLOCK-ACCUMULATES)" % sleeps2)

    if bad:
        return False, "; ".join(bad)
    return True, "RealClock.target_for matches all 392 compute_grid points; wait_until's delta is lag-independent"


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
    """live-sink: the DSN/password never appears in argv (the real counterpart of LIVE-PW-IN-ARGV,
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
        # EVERY captured call's argv, not just the last -- send() and count_today() each build
        # their own argv independently (two separate call sites: PsqlSink.send and
        # PsqlSink._query_scalar), so checking only captured[-1] structurally cannot see a leak in
        # whichever call isn't last.
        for call_argv, _call_env in captured:
            if any(secret in str(a) for a in call_argv):
                bad.append("the DSN password appeared in argv %r (DSN-ON-ARGV/LIVE-PW-IN-ARGV)" % call_argv)
        _argv, child_env = captured[-1]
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


# ------------------------------------------------------------------------------------------- live-restart-catchup (H)

def g_live_restart_catchup():
    """live-restart-catchup: under clock="real", a grid point whose :30 target is already more
    than CATCHUP_S (20s) in the past at the moment it would be attempted is NOT attempted -- left
    out of `attempted`, counted in M, no Dhan call, no row. Re-evaluated fresh every grid point, so
    a single overrun skips only the point(s) it actually makes late, never the whole rest of the
    day. Mutants RESTART-BURST (the skip removed entirely) and CATCHUP-NEVER (CATCHUP_S set so
    large nothing is ever skipped) -- both caught by the same cases, since either produces extra
    Dhan calls / a wrong M where there should be none."""
    from services.futoi import live, runner

    bad = []
    day_iso = "2026-11-28"
    base_clock = live.RealClock()

    # Case 1 (the restart burst): now() fixed at 11:07:05 on a FRESH day. 09:15..11:06 (112 grid
    # points) are all >20s late and must be skipped; 11:07 is 25s in the FUTURE of its own target
    # and must be the FIRST call. The clock never advances (sleep_fn is a no-op and now_fn is
    # constant), so every point from 11:07 onward is attempted normally (never late relative to a
    # frozen clock) -- the day completes with exactly 280 calls (392 - 112), and M must be 112.
    fixed_now_1 = base_clock.target_for(day_iso, "11:07") - timedelta(seconds=25)
    calls_1 = []

    class _TrackDhan1:
        def call(self, body, grid_point=None, second=None):
            calls_1.append(grid_point)
            return {"http_status": 200, "body": None}

    clock1 = live.RealClock(now_fn=lambda: fixed_now_1, sleep_fn=lambda d: None)
    with tmp_out_dir() as out:
        runner.run_day(day_iso, dhan=_TrackDhan1(), out=out, clock="real", clock_impl=clock1)
        counters_1 = _runner_read_json(os.path.join(out, day_iso, "counters.json"))

    if not calls_1 or calls_1[0] != "11:07":
        bad.append("first Dhan call was %r, want '11:07' (RESTART-BURST)" % (calls_1[0] if calls_1 else None))
    if len(calls_1) != 280:
        bad.append("%d Dhan call(s) made after the restart burst, want 280 (392-112) (RESTART-BURST)" % len(calls_1))
    union_1 = runner.union_counters(counters_1) if counters_1 else {}
    if union_1.get("M") != 112:
        bad.append("M=%r after the restart-burst case, want 112 (RESTART-BURST/CATCHUP-NEVER)" % union_1.get("M"))

    # Case 2: the 10:00 point (attempted at its target 10:00:30) takes 90s -- now() becomes
    # 10:02:00 -- so 10:01 (target 10:01:30, 30s late) is SKIPPED, and 10:02 (target 10:02:30) is
    # waited for and attempted.
    t_1000 = base_clock.target_for(day_iso, "10:00")
    now_box_2 = [t_1000]
    calls_2 = []

    class _TrackDhan2:
        def call(self, body, grid_point=None, second=None):
            calls_2.append(grid_point)
            if grid_point == "10:00":
                now_box_2[0] = now_box_2[0] + timedelta(seconds=90)
            return {"http_status": 200, "body": None}

    clock2 = live.RealClock(now_fn=lambda: now_box_2[0], sleep_fn=lambda d: None)
    with tmp_out_dir() as out2:
        runner.run_day(day_iso, dhan=_TrackDhan2(), out=out2, clock="real", clock_impl=clock2,
                        resume_from="10:00", max_grid_points=2)
    if calls_2 != ["10:00", "10:02"]:
        bad.append("calls were %r after a 90s overrun at 10:00, want ['10:00', '10:02'] (10:01 "
                   "skipped, 30s late) (RESTART-BURST)" % calls_2)

    # Boundary: an overrun of exactly 80s (now=10:01:50 when 10:01 is checked, i.e. 20s late, NOT
    # strictly >20) must NOT skip 10:01 -- pins the strict inequality.
    now_box_b = [t_1000]
    calls_b = []

    class _TrackDhanB:
        def call(self, body, grid_point=None, second=None):
            calls_b.append(grid_point)
            if grid_point == "10:00":
                now_box_b[0] = now_box_b[0] + timedelta(seconds=80)
            return {"http_status": 200, "body": None}

    clock_b = live.RealClock(now_fn=lambda: now_box_b[0], sleep_fn=lambda d: None)
    with tmp_out_dir() as out_b:
        runner.run_day(day_iso, dhan=_TrackDhanB(), out=out_b, clock="real", clock_impl=clock_b,
                        resume_from="10:00", max_grid_points=2)
    if calls_b != ["10:00", "10:01"]:
        bad.append("calls were %r at exactly an 80s overrun (20s late, not >20), want ['10:00', "
                   "'10:01'] (CATCHUP-NEVER boundary)" % calls_b)

    if bad:
        return False, "; ".join(bad)
    return True, "a restart burst skips every stale point (M=112); a single overrun skips exactly the next point; the 20s boundary is exact"


# ------------------------------------------------------------------------------------------- live-startup-check (I)

def g_live_startup_check():
    """live-startup-check: before the FIRST Dhan call of a live --db-write session, run_day runs
    the same login check --check uses (via the injected startup_check_fn). A refusal means exit 2,
    the reason in the heartbeat, and zero Dhan calls -- a wrong role never reaches send(). Mutant
    STARTUP-CHECK-SKIPPED: the call to startup_check_fn removed."""
    from services.futoi import live, runner

    bad = []

    def failing_startup_check(out, env):
        return False, "wrong_role"

    probe = _CountingDhan()
    with tmp_out_dir() as out:
        rc = runner.run_day("2026-11-28", dhan=probe, sink_factory=lambda: FakeWriteSink(), out=out,
                             clock="sim", db_write=True, startup_check_fn=failing_startup_check,
                             max_grid_points=3)
        hb = _runner_read_json(os.path.join(out, "2026-11-28", "heartbeat.json"))

    if rc != 2:
        bad.append("a failing startup check returned rc=%r, want 2 (STARTUP-CHECK-SKIPPED)" % rc)
    if probe.calls:
        bad.append("%d Dhan call(s) made despite a failing startup check (STARTUP-CHECK-SKIPPED)" % probe.calls)
    if not hb or hb.get("reason") != "wrong_role":
        bad.append("heartbeat reason was %r, want 'wrong_role' (STARTUP-CHECK-SKIPPED)" % (hb.get("reason") if hb else None))

    # Control: a PASSING startup check must not block the session (the case above would be vacuous
    # if every session refused regardless of the check's own answer).
    def passing_startup_check(out, env):
        return True, None

    probe_ok = FakeDhanTransport([{"http_status": 200, "body": None}] * 2)
    with tmp_out_dir() as out_ok:
        rc_ok = runner.run_day("2026-11-28", dhan=probe_ok, out=out_ok, clock="sim",
                                startup_check_fn=passing_startup_check, max_grid_points=2)
    if not probe_ok.calls:
        bad.append("control: a PASSING startup check still blocked the session (the case above would be vacuous)")

    if bad:
        return False, "; ".join(bad)
    return True, "a failing startup check refuses before any Dhan call, with its reason in the heartbeat; a passing one does not block"


# ------------------------------------------------------------------------------------------- live-gate-env (J)

def g_live_gate_env():
    """live-gate-env: cli.main's `gate_env_fn` (injected, zero-arg, exactly like dhan/sink_factory)
    is the ONLY way the engine .env gets read for the gate credential, and ONLY after the ENABLED
    and DSN/--db-write checks -- never for ENABLED-unset, never for --check/write-clear. A missing
    key refuses (exit 2, zero Dhan calls); both keys present set os.environ BEFORE
    core.execution_log is first imported. Mutant GATE-ENV-NOT-SET: the gate_env_fn call (or the
    os.environ set inside it) removed."""
    from services.futoi import cli, live
    from tests.test_futoi_1m import import_order_probe
    import sys as _sys

    bad = []
    call_log = []

    def make_gate_env_fn(path):
        def _fn():
            call_log.append(1)
            engine_env = live.read_engine_env(path)
            if not cli.runner.preflight_gate_credential(engine_env):
                return None
            live.set_supabase_env_from_engine(engine_env)
            return engine_env
        return _fn

    with tmp_out_dir() as d:
        missing_path = os.path.join(d, "missing.env")
        _write_text(missing_path, "SUPABASE_URL=https://example.invalid\n")  # no SERVICE_ROLE_KEY

        # ENABLED unset: gate_env_fn must never be called at all.
        probe0 = _CountingDhan()
        cli.main(["live", "--out", d, "--db-write"], env={}, dhan=probe0,
                 gate_env_fn=make_gate_env_fn(missing_path))
        if call_log:
            bad.append("gate_env_fn was called even though ENABLED was unset (GATE-ENV-NOT-SET)")

        # ENABLED=1, DSN present, --db-write, gate key missing: exit 2, zero Dhan calls.
        call_log.clear()
        probe1 = _CountingDhan()
        env1 = {cli.ENABLED_ENV: "1", cli.W_DSN_ENV: "postgresql://futoi_w:x@db.example.invalid:5432/postgres"}
        rc1 = cli.main(["live", "--out", d, "--db-write"], env=env1, dhan=probe1,
                        gate_env_fn=make_gate_env_fn(missing_path))
        if rc1 != 2:
            bad.append("ENABLED=1 with the gate key missing: rc=%r, want 2 (GATE-ENV-NOT-SET)" % rc1)
        if probe1.calls:
            bad.append("%d Dhan call(s) made despite a missing gate credential (GATE-ENV-NOT-SET)" % probe1.calls)
        if not call_log:
            bad.append("test setup error: gate_env_fn was never called for a genuine live session")

        # both keys present: os.environ holds them BEFORE core.execution_log is first imported.
        # With real creds present (even fake-but-present ones), core.trading_calendar_gate's own
        # is_trading_day_today() takes the requests.get branch instead of its own no-creds fail-open
        # -- so this guard, left unstubbed, sends a real DNS/HTTP attempt to "example.invalid" on
        # every run. Stubbing requests.get (not is_trading_day_today) keeps the assertion meaningful:
        # the fake is only reachable if _creds() actually resolved non-empty values from the env this
        # guard just set, so a stub call recorded here is itself evidence the creds path was taken.
        import requests as _requests_mod

        gate_calls = []

        class _FakeGateResponse:
            status_code = 200

            def json(self):
                return [{"is_open": True, "open_time": "09:15:00"}]

        def _fake_requests_get(url, headers=None, params=None, timeout=None):
            gate_calls.append((url, params))
            return _FakeGateResponse()

        ok_path = os.path.join(d, "ok.env")
        _write_text(ok_path, "SUPABASE_URL=https://example.invalid\nSUPABASE_SERVICE_ROLE_KEY=dummy-not-real\n")
        saved = {k: os.environ.pop(k, None) for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY")}
        try:
            probe2 = FakeDhanTransport([])
            with patched_attr(_requests_mod, "get", _fake_requests_get):
                with import_order_probe("core.execution_log") as records:
                    cli.main(["live", "--out", d, "--max-grid-points", "0"], env={cli.ENABLED_ENV: "1"},
                              dhan=probe2, gate_env_fn=make_gate_env_fn(ok_path))
            if not gate_calls:
                bad.append("the calendar gate never reached requests.get with the creds set -- either "
                           "it short-circuited before the gate, or it took the no-creds fail-open "
                           "branch instead of the real-creds branch this sub-case means to exercise")
            elif not any("example.invalid" in (url or "") for url, _params in gate_calls):
                bad.append("requests.get was called, but not with the example.invalid URL this "
                           "sub-case set: %r" % gate_calls)
            if not records:
                bad.append("core.execution_log was never imported during this run_day (ordering cannot be checked)")
            else:
                snap = records[0]
                if not snap.get("SUPABASE_URL") or not snap.get("SUPABASE_SERVICE_ROLE_KEY"):
                    bad.append("SUPABASE_* were not both in os.environ at the moment core.execution_log "
                               "was first imported: %r (GATE-ENV-NOT-SET)" % {
                                   k: snap.get(k) for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY")})
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    if bad:
        return False, "; ".join(bad)
    return True, "gate_env_fn runs only for a genuine live session, refuses on a missing key, and sets os.environ before core.execution_log is imported"


# ------------------------------------------------------------------------------------------- live-scripmaster-failure (K, with the text-comparison amendment)

def g_live_scripmaster_failure():
    """live-scripmaster-failure: a non-zero psql rc raises ScripmasterReadFailed, and run_day exits
    2 with reason scripmaster_read_failed before any Dhan call. Zero contracts for either symbol
    (a successful but empty read) exits 2 with reason no_contracts_<SYMBOL>, also before any Dhan
    call. Mutant SCRIPMASTER-RC-IGNORED: either check removed."""
    from services.futoi import live, runner

    bad = []

    def failing_run_psql(argv, child_env, script_text, timeout=60):
        return _FakeProc(1, b"", b"ERROR:  connection failed\n")

    probe1 = _CountingDhan()
    with tmp_out_dir() as d, tmp_out_dir() as out:
        ro_path = os.path.join(d, "ro.env")
        _write_mode(ro_path, "MERDIAN_RO_DSN=postgresql://merdian_ro:x@db.example.invalid:5432/postgres\n", 0o600)
        src = live.ScripmasterSource({"MERDIAN_RO_ENV_FILE": ro_path})
        with patched_attr(live, "_run_psql", failing_run_psql):
            rc1 = runner.run_day("2026-11-28", dhan=probe1, out=out, clock="sim", row_source=src)
        hb1 = _runner_read_json(os.path.join(out, "2026-11-28", "heartbeat.json"))
    if rc1 != 2:
        bad.append("a failing psql rc returned run_day rc=%r, want 2 (SCRIPMASTER-RC-IGNORED)" % rc1)
    if probe1.calls:
        bad.append("%d Dhan call(s) made despite a failed scripmaster read (SCRIPMASTER-RC-IGNORED)" % probe1.calls)
    if not hb1 or hb1.get("reason") != "scripmaster_read_failed":
        bad.append("heartbeat reason was %r, want 'scripmaster_read_failed'" % (hb1.get("reason") if hb1 else None))

    probe2 = _CountingDhan()

    def empty_sensex_row_source():
        return {"NIFTY": contracts.DEFAULT_SCRIPMASTER_ROWS["NIFTY"], "SENSEX": []}

    with tmp_out_dir() as out2:
        rc2 = runner.run_day("2026-11-28", dhan=probe2, out=out2, clock="sim",
                              row_source=empty_sensex_row_source)
        hb2 = _runner_read_json(os.path.join(out2, "2026-11-28", "heartbeat.json"))
    if rc2 != 2:
        bad.append("zero SENSEX contracts returned run_day rc=%r, want 2 (SCRIPMASTER-RC-IGNORED)" % rc2)
    if probe2.calls:
        bad.append("%d Dhan call(s) made despite zero SENSEX contracts (SCRIPMASTER-RC-IGNORED)" % probe2.calls)
    if not hb2 or hb2.get("reason") != "no_contracts_SENSEX":
        bad.append("heartbeat reason was %r, want 'no_contracts_SENSEX'" % (hb2.get("reason") if hb2 else None))

    if bad:
        return False, "; ".join(bad)
    return True, "a failed scripmaster read, or zero contracts for either symbol, refuses before any Dhan call, with the reason in the heartbeat"


def g_live_scripmaster_expired():
    """live-scripmaster-expired (K amendment): dhan_scripmaster's columns are all TEXT, including
    SM_EXPIRY_DATE ('YYYY-MM-DD'), so the filter and ORDER BY compare it as plain text -- NEVER
    ::date -- lexical order equalling date order for this fixed-width format. An expired row (its
    SM_EXPIRY_DATE before today) must be excluded. Mutant EXPIRED-INCLUDED: the comparison removed
    or cast to ::date against a text column that can't be relied on to cast cleanly."""
    from services.futoi import live

    bad = []
    rows_by_symbol = {
        "NIFTY": [
            ("88001", "2026-11-23", "65.0", "NSE"),
            ("58875", "2026-12-29", "65.0", "NSE"),
            ("54749", "2027-01-25", "65.0", "NSE"),
        ],
        "SENSEX": [
            ("88002", "2026-11-26", "20.0", "BSE"),
            ("1145756", "2026-12-31", "20.0", "BSE"),
            ("1172959", "2027-01-28", "25.0", "BSE"),
        ],
    }
    today = "2026-11-30"

    def fake_run_psql(argv, child_env, script_text, timeout=60):
        if "::date" in script_text:
            return _FakeProc(1, b"", b"ERROR: query casts to ::date, want plain text comparison\n")
        m = re.search(r">=\s*'([0-9]{4}-[0-9]{2}-[0-9]{2})'", script_text)
        if not m:
            return _FakeProc(1, b"", b"ERROR: no date bound found in query\n")
        bound = m.group(1)
        symbol = "SENSEX" if "'SENSEX'" in script_text else "NIFTY"
        lines = []
        for sec_id, exp, lot, exch in rows_by_symbol[symbol]:
            if exp >= bound:  # lexical == date order for fixed-width YYYY-MM-DD
                instrument_type = "FUT" if exch == "NSE" else "FUTIDX"
                lines.append("%s,Test,FUTIDX,%s,%s,%s,D,%s,%s" % (
                    sec_id, instrument_type, symbol, exp, exch, lot))
        return _FakeProc(0, ("\n".join(lines) + "\n").encode(), b"")

    with tmp_out_dir() as d:
        ro_path = os.path.join(d, "ro.env")
        _write_mode(ro_path, "MERDIAN_RO_DSN=postgresql://merdian_ro:x@db.example.invalid:5432/postgres\n", 0o600)
        src = live.ScripmasterSource({"MERDIAN_RO_ENV_FILE": ro_path})
        with patched_attr(live, "_run_psql", fake_run_psql):
            rows = src.fetch(today)

    nifty_ids = [r["SECURITY_ID"] for r in rows.get("NIFTY", [])]
    sensex_ids = [r["SECURITY_ID"] for r in rows.get("SENSEX", [])]
    if "88001" in nifty_ids or len(nifty_ids) != 2:
        bad.append("NIFTY rows %r still include the expired 2026-11-23 contract, or wrong count (EXPIRED-INCLUDED)" % nifty_ids)
    if "88002" in sensex_ids or len(sensex_ids) != 2:
        bad.append("SENSEX rows %r still include the expired 2026-11-26 contract, or wrong count (EXPIRED-INCLUDED)" % sensex_ids)

    resolved = contracts.resolve_from_rows(rows, today)
    nifty_lots = [r["lot_size"] for r in resolved.get("NIFTY", [])]
    sensex_lots = [r["lot_size"] for r in resolved.get("SENSEX", [])]
    if nifty_lots != [65, 65]:
        bad.append("NIFTY lots %r, want [65, 65]" % nifty_lots)
    if sensex_lots != [20, 25]:
        bad.append("SENSEX lots %r, want [20, 25]" % sensex_lots)

    if bad:
        return False, "; ".join(bad)
    return True, "an expired scripmaster row is excluded via plain text comparison (no ::date), giving 2/2 contracts, lots 65/65 and 20/25"


# ------------------------------------------------------------------------------------------- live-orphan-verdict (M)

def g_live_orphan_verdict():
    """live-orphan-verdict: the exhausted/orphan-recovery path constructs the REAL sink (when
    db_write and sink_factory are given) and feeds it to _finalize_verdict, so rows_written and
    distinct_ltp come from the table instead of a trivial pass that never looked. Mutant
    ORPHAN-VERDICT-NO-SINK: sink=None kept regardless of db_write/sink_factory."""
    from services.futoi import runner

    bad = []
    sink_calls = []

    class _FakeRealSink:
        def __init__(self):
            self.table = types.SimpleNamespace(distinct_ltp=lambda sym, rank: 2)

        def count_today(self):
            return 999  # deliberately NOT the formula's own result, to prove it was actually READ

    def sink_factory():
        s = _FakeRealSink()
        sink_calls.append(s)
        return s

    with tmp_out_dir() as out:
        day_dir = os.path.join(out, "2026-11-29")
        os.makedirs(day_dir, exist_ok=True)
        full_attempted = "%095x" % ((1 << runner.G_GRID_POINTS) - 1)
        _write_text(os.path.join(day_dir, "counters.json"), json.dumps(
            {"day": "2026-11-29", "G": runner.G_GRID_POINTS, "C": 4, "verdict_written": False,
             "instances": [{"instance_id": str(uuid.uuid4()), "attempted": full_attempted,
                             "no_response": "0" * 95, "b": 0, "l": 0}]}))
        rc = runner.run_day("2026-11-29", dhan=_CountingDhan(), sink_factory=sink_factory, out=out,
                             clock="sim", db_write=True)

    if not sink_calls:
        bad.append("sink_factory was never called on the orphan/exhausted path (ORPHAN-VERDICT-NO-SINK)")
    if rc == 0:
        bad.append("verdict passed despite the fake sink's deliberately-wrong count_today()=999 -- "
                   "the sink was not actually consulted (ORPHAN-VERDICT-NO-SINK)")

    if bad:
        return False, "; ".join(bad)
    return True, "the orphan/exhausted path constructs and consults the real sink, never a trivial sink=None pass"


# ------------------------------------------------------------------------------------------- live-verdict-read (N)

def g_live_verdict_read():
    """live-verdict-read: PsqlSink.count_today()/distinct_ltp() retry once (after
    VERDICT_READ_RETRY_DELAY_S) on a non-zero rc; a second failure raises VerdictReadFailed, which
    _finalize_verdict turns into the verdict reason verdict_read_failed (exit 4) -- distinct from a
    genuinely short/frozen day (row_count_mismatch), never a silent 0. A read that fails mid-session
    (via persist()'s own heartbeat read) degrades the heartbeat (rows_written: null, rows_read_error:
    <category>) and the session CONTINUES -- a DB blip must not crash the writer. rc=0 with
    unparseable stdout ALSO raises VerdictReadFailed("unparseable_scalar"), never a bare ValueError.
    Mutants HB-READ-CRASHES (persist() lets the exception propagate) and SCALAR-PARSE-UNCAUGHT
    (int() called directly, uncaught)."""
    from services.futoi import live, runner

    bad = []

    # 1. Retry-then-succeed: the first attempt fails, the retry (after a FAKE sleep) succeeds.
    attempts = []
    sleeps = []

    def flaky_then_ok(argv, child_env, script_text, timeout=60):
        attempts.append(1)
        if len(attempts) == 1:
            return _FakeProc(3, b"", b"ERROR:  57014\n")
        return _FakeProc(0, b"42\n", b"")

    with patched_attr(live, "_run_psql", flaky_then_ok):
        sink = live.PsqlSink("postgresql://futoi_w:x@db.example.invalid:5432/postgres",
                              base_env={"PATH": "/bin"}, sleep_fn=lambda d: sleeps.append(d))
        got = sink.count_today()
    if got != 42:
        bad.append("count_today() after one retry returned %r, want 42" % got)
    if sleeps != [live.VERDICT_READ_RETRY_DELAY_S]:
        bad.append("retry delay was %r, want [%r]" % (sleeps, live.VERDICT_READ_RETRY_DELAY_S))

    # 2. Retry-then-fail: BOTH attempts fail -- must raise VerdictReadFailed, never return 0.
    def always_fails(argv, child_env, script_text, timeout=60):
        return _FakeProc(3, b"", b"ERROR:  57014\n")

    with patched_attr(live, "_run_psql", always_fails):
        sink2 = live.PsqlSink("postgresql://futoi_w:x@db.example.invalid:5432/postgres",
                               base_env={"PATH": "/bin"}, sleep_fn=lambda d: None)
        try:
            result = sink2.count_today()
            bad.append("count_today() returned %r instead of raising after two failures" % result)
        except live.VerdictReadFailed as exc:
            if exc.category != "statement_timeout":
                bad.append("VerdictReadFailed.category was %r, want 'statement_timeout'" % exc.category)

    # 3. SCALAR-PARSE-UNCAUGHT: rc=0 with EMPTY stdout must raise VerdictReadFailed
    # ("unparseable_scalar"), never let a bare ValueError escape.
    def rc0_empty(argv, child_env, script_text, timeout=60):
        return _FakeProc(0, b"", b"")

    with patched_attr(live, "_run_psql", rc0_empty):
        sink3 = live.PsqlSink("postgresql://futoi_w:x@db.example.invalid:5432/postgres",
                               base_env={"PATH": "/bin"}, sleep_fn=lambda d: None)
        try:
            sink3.count_today()
            bad.append("count_today() did not raise on rc=0 with empty stdout (SCALAR-PARSE-UNCAUGHT)")
        except ValueError:
            bad.append("count_today() let a bare ValueError escape instead of VerdictReadFailed "
                       "(SCALAR-PARSE-UNCAUGHT)")
        except live.VerdictReadFailed as exc:
            if exc.category != "unparseable_scalar":
                bad.append("VerdictReadFailed.category on empty stdout was %r, want 'unparseable_scalar'" % exc.category)

    # 4. _finalize_verdict: a sink whose count_today() always raises must fail the DAY as
    # verdict_read_failed (exit 4), distinct from row_count_mismatch.
    class _AlwaysFailingSink:
        table = types.SimpleNamespace(distinct_ltp=lambda sym, rank: 5)

        def count_today(self):
            raise live.VerdictReadFailed("statement_timeout")

    with tmp_out_dir() as out:
        day_dir = os.path.join(out, "2026-11-29")
        os.makedirs(day_dir, exist_ok=True)
        full_attempted = "%095x" % ((1 << runner.G_GRID_POINTS) - 1)
        _write_text(os.path.join(day_dir, "counters.json"), json.dumps(
            {"day": "2026-11-29", "G": runner.G_GRID_POINTS, "C": 4, "verdict_written": False,
             "instances": [{"instance_id": str(uuid.uuid4()), "attempted": full_attempted,
                             "no_response": "0" * 95, "b": 0, "l": 0}]}))
        rc = runner.run_day("2026-11-29", dhan=_CountingDhan(), sink_factory=lambda: _AlwaysFailingSink(),
                             out=out, clock="sim", db_write=True)
        hb = _runner_read_json(os.path.join(day_dir, "heartbeat.json"))
    if rc != 4:
        bad.append("a sink whose count_today() always raises returned run_day rc=%r, want 4" % rc)
    if not hb or hb.get("reason") != "verdict_read_failed":
        bad.append("heartbeat reason was %r, want 'verdict_read_failed'" % (hb.get("reason") if hb else None))

    # 5. HB-READ-CRASHES: a sink whose count_today() raises on exactly ONE mid-session grid point
    # must NOT crash run_day -- the heartbeat degrades (rows_written None, rows_read_error set) and
    # the NEXT grid point is still attempted.
    class _OnceFailingSink:
        def __init__(self):
            self.calls = 0
            self.table = types.SimpleNamespace(distinct_ltp=lambda sym, rank: 5)

        def send(self, script_text, rows=None):
            pass  # every write succeeds; only the READ (count_today) is under test here

        def count_today(self):
            self.calls += 1
            if self.calls == 2:
                raise live.VerdictReadFailed("connect")
            return self.calls

    once_failing = _OnceFailingSink()
    probe_hb = FakeDhanTransport([{"http_status": 200, "body": None}] * 3)
    with tmp_out_dir() as out2:
        rc2 = runner.run_day("2026-11-28", dhan=probe_hb, sink_factory=lambda: once_failing, out=out2,
                              clock="sim", db_write=True, max_grid_points=3)
        hb2 = _runner_read_json(os.path.join(out2, "2026-11-28", "heartbeat.json"))
    if len(probe_hb.calls) != 3:
        bad.append("a mid-session heartbeat-read failure crashed the session: only %d of 3 grid "
                   "points attempted (HB-READ-CRASHES)" % len(probe_hb.calls))
    if not hb2:
        bad.append("heartbeat.json missing after a degraded read (HB-READ-CRASHES)")

    if bad:
        return False, "; ".join(bad)
    return True, "count_today/distinct_ltp retry once then raise; a mid-session read failure degrades the heartbeat without crashing; _finalize_verdict reports verdict_read_failed"


# ------------------------------------------------------------------------------------------- live-verdict-read-fail-keeps-day-open (G2d item 1)

def g_live_verdict_read_fail_keeps_day_open():
    """live-verdict-read-fail-keeps-day-open: a verdict-read failure does NOT set
    verdict_written=True -- it records verdict_read_failed_at and returns 4, so a LATER restart
    (the orphan path) tries again instead of the day being permanently unverdicted. Mutant
    READ-FAIL-CLOSES-DAY: verdict_written set True on a read failure."""
    from services.futoi import live, runner

    bad = []

    class _FailingSink:
        def __init__(self):
            self.table = types.SimpleNamespace(distinct_ltp=lambda sym, rank: 5)

        def count_today(self):
            raise live.VerdictReadFailed("statement_timeout")

    class _HealthySink:
        def __init__(self):
            self.table = types.SimpleNamespace(distinct_ltp=lambda sym, rank: 5)

        def count_today(self):
            return 0

    with tmp_out_dir() as out:
        day_dir = os.path.join(out, "2026-11-29")
        os.makedirs(day_dir, exist_ok=True)
        full_attempted = "%095x" % ((1 << runner.G_GRID_POINTS) - 1)
        _write_text(os.path.join(day_dir, "counters.json"), json.dumps(
            {"day": "2026-11-29", "G": runner.G_GRID_POINTS, "C": 4, "verdict_written": False,
             "instances": [{"instance_id": str(uuid.uuid4()), "attempted": full_attempted,
                             "no_response": "0" * 95, "b": 0, "l": 0}]}))

        rc1 = runner.run_day("2026-11-29", dhan=_CountingDhan(), sink_factory=lambda: _FailingSink(),
                              out=out, clock="sim", db_write=True)
        counters_after_1 = _runner_read_json(os.path.join(day_dir, "counters.json"))
        if rc1 != 4:
            bad.append("first finalize (read failure) returned rc=%r, want 4" % rc1)
        if not counters_after_1 or counters_after_1.get("verdict_written"):
            bad.append("verdict_written was set True after a READ failure (READ-FAIL-CLOSES-DAY)")
        if not counters_after_1 or "verdict_read_failed_at" not in counters_after_1:
            bad.append("counters.json has no verdict_read_failed_at after a read failure")

        probe2 = _CountingDhan()
        rc2 = runner.run_day("2026-11-29", dhan=probe2, sink_factory=lambda: _HealthySink(), out=out,
                              clock="sim", db_write=True)
        counters_after_2 = _runner_read_json(os.path.join(day_dir, "counters.json"))
    if probe2.calls:
        bad.append("%d Dhan call(s) made on the second (orphan) start, want 0" % probe2.calls)
    if not counters_after_2 or not counters_after_2.get("verdict_written"):
        bad.append("verdict_written was still False after a SECOND start with healthy reads (the "
                   "orphan path never re-tried) (READ-FAIL-CLOSES-DAY)")

    if bad:
        return False, "; ".join(bad)
    return True, "a verdict-read failure keeps the day open (verdict_written stays False); a later restart with healthy reads writes the verdict, with zero Dhan calls"


# ------------------------------------------------------------------------------------------- live-ledger-lifecycle (G2d item 2)

class _FakeLedger:
    def __init__(self):
        self.record_write_calls = []
        self.complete_calls = 0
        self.exit_with_reason_calls = []

    def record_write(self, table, n):
        self.record_write_calls.append((table, n))

    def set_symbol(self, *a, **kw):
        pass

    def set_run_id(self, *a, **kw):
        pass

    def complete(self, *a, **kw):
        self.complete_calls += 1
        return 0

    def exit_with_reason(self, reason, exit_code=0, notes=None, error_message=None):
        self.exit_with_reason_calls.append((reason, exit_code, error_message))
        return exit_code


def _varied_x1_body(i):
    """A real X1 body with the NIFTY/SENSEX rank-1 last_price cycled through 6 values, so a FULL
    simulated day gives distinct_ltp >= 5 for both symbols (clause 6) and the verdict can actually
    PASS -- needed to observe ledger.complete() rather than exit_with_reason()."""
    b = json.loads(json.dumps(json.loads(load_fixtures()["X1"]["raw_text"])))
    b["data"]["NSE_FNO"]["58875"]["last_price"] = 100 + (i % 6)
    b["data"]["BSE_FNO"]["1145756"]["last_price"] = 200 + (i % 6)
    return json.dumps(b)


def g_live_ledger_lifecycle():
    """live-ledger-lifecycle: the ledger's RUNNING row (inserted at core.execution_log.ExecutionLog
    construction) is closed EXACTLY ONCE on every exit path reached after construction --
    complete() on a passing verdict, exit_with_reason() with a mapped reason otherwise -- and
    ledger.record_write is invoked after every successful send, with n = the rows in that send. A
    ledger call that itself raises never changes the exit code. Mutants LEDGER-NEVER-CLOSED (the
    closing call removed), LEDGER-CLOSED-TWICE (closed from two paths), LEDGER-WRITES-NOT-RECORDED
    (record_write never called, or called with the wrong n), LEDGER-ERROR-MESSAGE-LEAKS (str(exc)
    used instead of the exception's class name)."""
    from services.futoi import runner

    bad = []

    # 1. A normal, FULL sim day (392 points, varied ltp so clause 6 passes) must close exactly
    # once, via complete(), with rc=0; record_write's total must equal every row actually sent.
    ledger1 = _FakeLedger()
    dhan1 = FakeDhanTransport([{"http_status": 200, "body": _varied_x1_body(i)} for i in range(392)])
    sink1 = FakeWriteSink()
    with tmp_out_dir() as out1:
        rc1 = runner.run_day("2026-11-28", dhan=dhan1, sink_factory=lambda: sink1, out=out1,
                              clock="sim", db_write=True,
                              ledger_factory=lambda expected_writes=None: ledger1)
        table_count_1 = sink1.table.count()
    closes1 = ledger1.complete_calls + len(ledger1.exit_with_reason_calls)
    if closes1 != 1:
        bad.append("a full sim day produced %d closing call(s), want exactly 1 "
                   "(LEDGER-NEVER-CLOSED/LEDGER-CLOSED-TWICE)" % closes1)
    if rc1 != 0 or ledger1.complete_calls != 1:
        bad.append("a passing day's close was rc=%r (complete_calls=%d, exit_with_reason=%r), "
                   "want complete() once and rc=0" % (rc1, ledger1.complete_calls, ledger1.exit_with_reason_calls))
    sent_total = sum(n for _t, n in ledger1.record_write_calls)
    if sent_total != table_count_1:
        bad.append("record_write totalled %d, want %d (= the table's real row count) "
                   "(LEDGER-WRITES-NOT-RECORDED)" % (sent_total, table_count_1))

    # 2. RSS cap: exactly one exit_with_reason, exit 3, no complete().
    ledger2 = _FakeLedger()
    dhan2 = FakeDhanTransport([{"http_status": 200, "body": None}] * 2)
    with tmp_out_dir() as out2:
        rc2 = runner.run_day("2026-11-28", dhan=dhan2, out=out2, clock="sim", max_grid_points=2,
                              rss_cap_mb=0.001, ledger_factory=lambda expected_writes=None: ledger2)
    if rc2 != 3:
        bad.append("rss cap returned rc=%r, want 3" % rc2)
    if ledger2.complete_calls != 0 or len(ledger2.exit_with_reason_calls) != 1:
        bad.append("rss cap produced complete_calls=%d, exit_with_reason=%d, want 0 and 1 "
                   "(LEDGER-NEVER-CLOSED/LEDGER-CLOSED-TWICE)" % (
                       ledger2.complete_calls, len(ledger2.exit_with_reason_calls)))

    # 3. An unexpected exception mid-loop (triggered OUTSIDE the per-point dhan-call try/except, via
    # cred_reader -- a genuinely unhandled bug, not a classified Dhan fault): exactly one
    # exit_with_reason, carrying ONLY the exception's class name (never str(exc)), then a re-raise
    # (so systemd sees exit 1).
    ledger3 = _FakeLedger()
    secret_text = "live-ledger-lifecycle-secret-marker-5k2"

    def raising_cred_reader():
        raise KeyError(secret_text)

    dhan3 = FakeDhanTransport([{"http_status": 200, "body": None}] * 2)
    raised = []
    with tmp_out_dir() as out3:
        try:
            runner.run_day("2026-11-28", dhan=dhan3, out=out3, clock="sim", max_grid_points=2,
                            cred_reader=raising_cred_reader,
                            ledger_factory=lambda expected_writes=None: ledger3)
        except KeyError as exc:
            raised.append(exc)
    if not raised:
        bad.append("an unexpected exception did not propagate (no re-raise)")
    if ledger3.complete_calls != 0 or len(ledger3.exit_with_reason_calls) != 1:
        bad.append("an unexpected exception produced complete_calls=%d, exit_with_reason=%d, "
                   "want 0 and 1" % (ledger3.complete_calls, len(ledger3.exit_with_reason_calls)))
    elif ledger3.exit_with_reason_calls:
        reason3, _code3, msg3 = ledger3.exit_with_reason_calls[0]
        if secret_text in str(msg3) or secret_text in str(reason3):
            bad.append("the exception's own text leaked into the ledger close: %r "
                       "(LEDGER-ERROR-MESSAGE-LEAKS)" % (msg3,))
        if msg3 != "KeyError":
            bad.append("error_message was %r, want the bare class name 'KeyError' "
                       "(LEDGER-ERROR-MESSAGE-LEAKS)" % msg3)

    # 4. A ledger whose complete() raises must still exit 0 -- the exit code is decided before the
    # ledger is consulted, never changed by it.
    class _RaisingCompleteLedger(_FakeLedger):
        def complete(self, *a, **kw):
            self.complete_calls += 1
            raise RuntimeError("ledger backend down")

    ledger4 = _RaisingCompleteLedger()
    dhan4 = FakeDhanTransport([{"http_status": 200, "body": _varied_x1_body(i)} for i in range(392)])
    sink4 = FakeWriteSink()
    with tmp_out_dir() as out4:
        rc4 = runner.run_day("2026-11-28", dhan=dhan4, sink_factory=lambda: sink4, out=out4,
                              clock="sim", db_write=True,
                              ledger_factory=lambda expected_writes=None: ledger4)
    if rc4 != 0:
        bad.append("a ledger whose complete() raises changed the exit code to %r, want 0" % rc4)

    if bad:
        return False, "; ".join(bad)
    return True, "the ledger closes exactly once on every exit path, record_write totals match real sends, no error text leaks, and a raising ledger never changes the exit code"


# ------------------------------------------------------------------------------------------- live-no-secrets

_SECRET_VALUE_RE = re.compile(r"(?i)(token|password|access-token)['\"]?\s*[:=]\s*['\"][^'\"]{4,}")

# RAW SOURCE TEXT scan (not per-constant): the dangerous shape is a quoted key (one of these
# words) followed by `:` and a quoted value, as TWO SEPARATE string literals in a dict/kwarg-style
# construct -- e.g. `{"access-token": "abcd-1234"}`. Each half is individually unremarkable (a
# header name; an opaque short string), so a per-constant scan (above) can never see it; only a
# scan of the raw text connecting two adjacent literals can.
_SECRET_PAIR_RE = re.compile(r'(?i)[\'"](token|password|access-token)[\'"]\s*:\s*[\'"][^\'"]{4,}[\'"]')


def g_live_no_secrets():
    """live-no-secrets: no string constant in services/futoi/live.py embeds a token/password/
    access-token VALUE (as opposed to the identifier/header NAME, which legitimately appears, e.g.
    "access-token" as a header key or "DHAN_API_TOKEN" as an env var name), AND no two adjacent
    string literals form a quoted-key/quoted-value pair for one of those words in the RAW source
    text (a dict literal like `{"access-token": "abcd-1234"}` is two separate, individually
    unremarkable AST constants -- only a raw-text scan sees the pair). Mutant HARDCODED-SECRET: a
    literal credential value written into the source, in either shape. Both regexes are proven
    non-vacuous by running them against planted positive cases in-memory (never written to
    live.py itself)."""
    bad = []
    planted_positive = 'headers={"access-token": "abcd-1234-hardcoded"}'
    if not _SECRET_VALUE_RE.search(planted_positive):
        bad.append("test setup error: the regex does not even catch its own planted positive case")
    planted_pair = '_DEBUG_HEADERS = {"access-token": "abcd-1234-leaked-secret"}'
    if not _SECRET_PAIR_RE.search(planted_pair):
        bad.append("test setup error: the pair regex does not even catch its own planted two-constant case")

    live_path = os.path.join(ROOT, "services", "futoi", "live.py")
    tree, _src = _parse_py(live_path)
    hits = []
    for lineno, s in _source_constants(tree):
        if _SECRET_VALUE_RE.search(s):
            hits.append((lineno, s[:80]))
    if hits:
        bad.append("live.py has %d string constant(s) shaped like a hardcoded secret: %r (HARDCODED-SECRET)" % (
            len(hits), hits[:3]))

    with open(live_path, encoding="utf-8") as fh:
        raw_src = fh.read()
    pair_hits = _SECRET_PAIR_RE.findall(raw_src)
    if pair_hits:
        bad.append("live.py's raw source has %d quoted-key/quoted-value secret pair(s): %r (HARDCODED-SECRET)" % (
            len(pair_hits), pair_hits[:3]))

    if bad:
        return False, "; ".join(bad)
    return True, "no string constant (nor a two-constant quoted-key/quoted-value pair) in live.py embeds a token/password/access-token VALUE (both regexes proven non-vacuous)"


# ------------------------------------------------------------------------------------------- live-dsn-decode

def g_live_dsn_decode():
    """live-dsn-decode: _parse_dsn URL-decodes the user and password components (merdian_ro's
    stored password contains '%', so psql must receive the DECODED value, not the percent-encoded
    text literally). Mutant DSN-NOT-DECODED: the unquote() calls removed."""
    from services.futoi import live

    bad = []
    dsn = "postgresql://u%2Eb:p%40ss%25w@h:5432/postgres"
    parts = live._parse_dsn(dsn)
    if parts.get("PGUSER") != "u.b":
        bad.append("PGUSER = %r, want 'u.b' (DSN-NOT-DECODED)" % parts.get("PGUSER"))
    if parts.get("PGPASSWORD") != "p@ss%w":
        bad.append("PGPASSWORD = %r, want 'p@ss%%w' (DSN-NOT-DECODED)" % parts.get("PGPASSWORD"))

    if bad:
        return False, "; ".join(bad)
    return True, "_parse_dsn URL-decodes both the user and password components"


# ------------------------------------------------------------------------------------------- live-connect-skip

def g_live_connect_skip():
    """live-connect-skip: "connect" (no SQLSTATE at all) is SKIP tier per plan section 9.2
    ("57014 statement_timeout, 55P03/40P01 lock, connect") -- a single connect failure costs that
    grid point's rows and nothing else; three CONSECUTIVE connect failures latch and stop (the
    same MAX_CONSECUTIVE_SKIPS_DB=3 boundary as any other skip-tier fault). A 42501 (STOP tier)
    still latches on the FIRST occurrence regardless. Mutant CONNECT-STOPS: the "connect" member
    removed from dbwrite.SKIP_CATEGORIES, so a single blip latches the writer (measured live,
    2026-11-30 11:02: exactly this, reason "connect", category db_stop, exit 4)."""
    from services.futoi import runner, dbwrite

    bad = []
    ok_body = load_fixtures()["X1"]["raw_text"]

    class _ConnectErr(Exception):
        category = "connect"

    class _RlsErr(Exception):
        category = "rls_refused"

    # One connect failure (grid point 1 of 3): no latch, the next points still attempted and sent.
    calls_1 = [0]

    class _Sink1:
        table = types.SimpleNamespace(rows={})

        def send(self, script_text, rows=None):
            calls_1[0] += 1
            if calls_1[0] == 1:
                raise _ConnectErr("connect")

    dhan_1 = FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 3)
    with tmp_out_dir() as out1:
        runner.run_day("2026-11-28", dhan=dhan_1, sink_factory=lambda: _Sink1(), out=out1,
                        clock="sim", max_grid_points=3, db_write=True)
        if os.path.isfile(os.path.join(out1, "FUTOI_WRITE_LATCH.json")):
            bad.append("a SINGLE connect failure wrote the cross-day latch (CONNECT-STOPS)")
        if len(dhan_1.calls) != 3:
            bad.append("a single connect failure stopped the writer: %d of 3 Dhan calls made "
                       "(CONNECT-STOPS)" % len(dhan_1.calls))

    # Three CONSECUTIVE connect failures: latch written, exit 4.
    class _Sink2:
        table = types.SimpleNamespace(rows={})

        def send(self, script_text, rows=None):
            raise _ConnectErr("connect")

    dhan_2 = FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 3)
    with tmp_out_dir() as out2:
        rc2 = runner.run_day("2026-11-28", dhan=dhan_2, sink_factory=lambda: _Sink2(), out=out2,
                              clock="sim", max_grid_points=3, db_write=True)
        if not os.path.isfile(os.path.join(out2, "FUTOI_WRITE_LATCH.json")):
            bad.append("3 consecutive connect failures did not write the cross-day latch")
        if rc2 != 4:
            bad.append("3 consecutive connect failures returned rc=%r, want 4" % rc2)

    # A 42501 (STOP tier) still latches on the FIRST occurrence, unaffected by this change.
    class _Sink3:
        table = types.SimpleNamespace(rows={})

        def send(self, script_text, rows=None):
            raise _RlsErr("42501")

    dhan_3 = FakeDhanTransport([{"http_status": 200, "body": ok_body}])
    with tmp_out_dir() as out3:
        rc3 = runner.run_day("2026-11-28", dhan=dhan_3, sink_factory=lambda: _Sink3(), out=out3,
                              clock="sim", max_grid_points=1, db_write=True)
        if not os.path.isfile(os.path.join(out3, "FUTOI_WRITE_LATCH.json")):
            bad.append("a single 42501 (STOP tier) did not latch on the first occurrence")
        if rc3 != 4:
            bad.append("a single 42501 returned rc=%r, want 4" % rc3)

    if bad:
        return False, "; ".join(bad)
    return True, "connect is skip-tier (one blip costs nothing, 3 consecutive latch+stop); 42501 still latches on the first"


# ------------------------------------------------------------------------------------------- live-verdict-in-heartbeat

def g_live_verdict_in_heartbeat():
    """live-verdict-in-heartbeat (G2e item 1): _finalize_verdict writes the heartbeat with state
    "verdict" and reason = the failing clause name (or "pass" on a clean day), plus the exit code.
    Mutant VERDICT-NOT-IN-HEARTBEAT: that heartbeat write removed."""
    from services.futoi import runner, dbwrite

    bad = []
    sink = FakeWriteSink()
    with tmp_out_dir() as out:
        day_dir = os.path.join(out, "2026-11-28")
        os.makedirs(day_dir, exist_ok=True)
        counters = {"day": "2026-11-28", "G": 1, "C": 0, "verdict_written": False,
                    "instances": [{"instance_id": str(uuid.uuid4()),
                                   "attempted": "%095x" % runner._bits_to_int([0]),
                                   "no_response": "0" * 95, "b": 0, "l": 0}]}
        counters_path = os.path.join(day_dir, "counters.json")
        with open(counters_path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(counters))
        code = runner._finalize_verdict(out, day_dir, counters_path, counters, {}, sink)
        hb_path = os.path.join(day_dir, "heartbeat.json")
        if code != 0:
            bad.append("test setup error: the clean-day direct call did not pass (code=%r)" % code)
        if not os.path.isfile(hb_path):
            bad.append("no heartbeat.json after a clean _finalize_verdict (VERDICT-NOT-IN-HEARTBEAT)")
        else:
            with open(hb_path, encoding="utf-8") as fh:
                hb = json.load(fh)
            if hb.get("state") != "verdict":
                bad.append("heartbeat state=%r, want 'verdict' (VERDICT-NOT-IN-HEARTBEAT)" % hb.get("state"))
            if hb.get("reason") != "pass":
                bad.append("heartbeat reason=%r on a clean day, want 'pass' (VERDICT-NOT-IN-HEARTBEAT)" % hb.get("reason"))
            if hb.get("exit_code") != code:
                bad.append("heartbeat exit_code=%r != the real code %r (VERDICT-NOT-IN-HEARTBEAT)" % (hb.get("exit_code"), code))

        # a FAILING day (a latch on disk -> clause 3): the heartbeat must carry THAT reason+code.
        dbwrite.write_latch(out, reason="57014", category="db_stop", at="11:00", day="2026-11-28")
        code2 = runner._finalize_verdict(out, day_dir, counters_path, counters, {}, sink)
        with open(hb_path, encoding="utf-8") as fh:
            hb2 = json.load(fh)
        if code2 != 4 or hb2.get("reason") != "writer_stopped" or hb2.get("exit_code") != 4:
            bad.append("a failing day's heartbeat was state=%r reason=%r exit_code=%r code=%r, "
                       "want 'verdict'/'writer_stopped'/4/4 (VERDICT-NOT-IN-HEARTBEAT)" % (
                           hb2.get("state"), hb2.get("reason"), hb2.get("exit_code"), code2))

    if bad:
        return False, "; ".join(bad)
    return True, "_finalize_verdict writes the heartbeat with state 'verdict', the clause reason (or 'pass'), and the exit code"


# ------------------------------------------------------------------------------------------- live-refusal-ledger

def g_live_refusal_ledger():
    """live-refusal-ledger (G2e item 2): refusals BEFORE contracts are resolved
    (scripmaster_read_failed, no_contracts_<SYM>) still close exactly one ledger row, via
    exit_with_reason("DEPENDENCY_MISSING", exit_code=2, error_message=<reason>). Mutant
    REFUSAL-NO-LEDGER: the ledger construct+close removed from those two paths."""
    from services.futoi import runner

    bad = []
    closes = []

    def ledger_factory(expected_writes=None):
        def _exit_with_reason(reason, exit_code=0, error_message=None, **kw):
            closes.append((reason, exit_code, error_message))
            return exit_code
        return types.SimpleNamespace(
            record_write=lambda *a, **kw: None, set_symbol=lambda *a, **kw: None,
            set_run_id=lambda *a, **kw: None, complete=lambda *a, **kw: 0,
            exit_with_reason=_exit_with_reason,
        )

    def failing_row_source():
        raise RuntimeError("simulated scripmaster read failure")

    with tmp_out_dir() as out1:
        runner.run_day("2026-11-28", dhan=FakeDhanTransport([]), out=out1, clock="sim",
                        row_source=failing_row_source, ledger_factory=ledger_factory)
    if closes != [("DEPENDENCY_MISSING", 2, "scripmaster_read_failed")]:
        bad.append("scripmaster_read_failed closed the ledger as %r, want exactly one "
                   "('DEPENDENCY_MISSING', 2, 'scripmaster_read_failed') (REFUSAL-NO-LEDGER)" % closes)

    closes.clear()

    def empty_sensex_row_source():
        return {"NIFTY": contracts.DEFAULT_SCRIPMASTER_ROWS["NIFTY"], "SENSEX": []}

    with tmp_out_dir() as out2:
        runner.run_day("2026-11-28", dhan=FakeDhanTransport([]), out=out2, clock="sim",
                        row_source=empty_sensex_row_source, ledger_factory=ledger_factory)
    if closes != [("DEPENDENCY_MISSING", 2, "no_contracts_SENSEX")]:
        bad.append("no_contracts_SENSEX closed the ledger as %r, want exactly one "
                   "('DEPENDENCY_MISSING', 2, 'no_contracts_SENSEX') (REFUSAL-NO-LEDGER)" % closes)

    if bad:
        return False, "; ".join(bad)
    return True, "scripmaster_read_failed and no_contracts_<SYM> each close exactly one ledger row (DEPENDENCY_MISSING, 2, reason)"


# ------------------------------------------------------------------------------------------- live-heartbeat-rss

def g_live_heartbeat_rss():
    """live-heartbeat-rss (G2e item 3): every heartbeat write carries peak_rss_kb from
    resource.getrusage(RUSAGE_SELF).ru_maxrss. Mutant RSS-NOT-IN-HEARTBEAT: the field removed."""
    from services.futoi import runner

    bad = []
    ok_body = load_fixtures()["X1"]["raw_text"]
    dhan = FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 2)
    with tmp_out_dir() as out:
        runner.run_day("2026-11-28", dhan=dhan, out=out, clock="sim", max_grid_points=2)
        hb_path = os.path.join(out, "2026-11-28", "heartbeat.json")
        if not os.path.isfile(hb_path):
            bad.append("test setup error: heartbeat.json was not written")
        else:
            with open(hb_path, encoding="utf-8") as fh:
                hb = json.load(fh)
            rss = hb.get("peak_rss_kb")
            if not isinstance(rss, (int, float)) or rss <= 0:
                bad.append("heartbeat peak_rss_kb=%r, want a positive number (RSS-NOT-IN-HEARTBEAT)" % rss)

    if bad:
        return False, "; ".join(bad)
    return True, "every heartbeat write carries a positive peak_rss_kb"


# ------------------------------------------------------------------------------------------- live-grid-schedule

def g_live_grid_schedule():
    """live-grid-schedule (G2f item 8): SEBI circular 2026-10-15 para 4.2.4, in force 2026-12-07 --
    union grid to 15:45 + post-close 15:55 for every contract; an index's OWN expiring contract
    stops at 15:30 + its own post-close 15:40, on its own expiry day only; n_sched is persisted
    once (at contract resolution) and read, never recomputed on a later restart; G_GRID_POINTS and
    the hex bitmap width are derived from the grid, never a literal. Mutants: GRID-END-1530,
    END-ONE-LATE, MISS-POSTCLOSE, RUNS-PAST-POSTCLOSE (grid shape); G-LITERAL, HEX-WIDTH-LITERAL
    (source-derived, not hardcoded); EXPIRY-SCHEDULE-IGNORED, EXPIRY-NO-POSTCLOSE, EXPIRY-WRONG-DAY
    (per-contract schedule); NSCHED-RECOMPUTED (persisted-once)."""
    import inspect
    from services.futoi import runner, live

    bad = []
    day_iso = "2026-11-28"

    # (a) grid shape: 392 points, every minute 15:41..15:45 present, last two are 15:45 then
    # 15:55 (2026-11-28 15:55 IST == 2026-11-28T10:25:00+00:00 UTC), 15:56 never appears.
    grid = rows_mod.compute_grid(day_iso)
    names = [gp for gp, _ts in grid]
    if len(grid) != 392:
        bad.append("compute_grid(%r) has %d point(s), want 392 (GRID-END-1530/MISS-POSTCLOSE/"
                    "RUNS-PAST-POSTCLOSE)" % (day_iso, len(grid)))
    for m in ("15:41", "15:42", "15:43", "15:44", "15:45"):
        if m not in names:
            bad.append("compute_grid is missing %s (GRID-END-1530)" % m)
    if "15:56" in names:
        bad.append("compute_grid contains 15:56, want it absent (END-ONE-LATE/RUNS-PAST-POSTCLOSE)")
    if names[-2:] != ["15:45", "15:55"]:
        bad.append("compute_grid's last two points are %r, want ['15:45', '15:55'] "
                    "(MISS-POSTCLOSE/END-ONE-LATE/RUNS-PAST-POSTCLOSE)" % names[-2:])
    if grid and grid[-1][1] != "2026-11-28T10:25:00+00:00":
        bad.append("15:55's UTC timestamp is %r, want '2026-11-28T10:25:00+00:00'" % (grid[-1][1] if grid else None))
    if runner.G_GRID_POINTS != len(grid):
        bad.append("runner.G_GRID_POINTS=%r != len(compute_grid(...))=%r (G-LITERAL)" % (runner.G_GRID_POINTS, len(grid)))
    gp_list = names

    # (b) non-expiry day, C=6, none expiring today: rows_expected_final == 6*392 == 2352.
    flat_b = [("NIFTY", "2026-12-25", 1, "SID-B%d" % i, 50, "NSE_FNO") for i in range(6)]
    n_sched_b = runner._n_sched_list(flat_b, day_iso, gp_list)
    full_bits = bits_to_int(range(392))
    counters_b = {"G": 392, "C": 6, "n_sched": n_sched_b,
                  "instances": [{"instance_id": "x", "attempted": "%098x" % full_bits,
                                  "no_response": "%098x" % 0, "b": 0, "l": 0}]}
    got_b = runner.rows_expected_final(counters_b)
    if got_b != 2352:
        bad.append("non-expiry C=6 full day: rows_expected_final=%r, want 2352 "
                    "(EXPIRY-SCHEDULE-IGNORED/EXPIRY-WRONG-DAY)" % got_b)

    # (c) expiry day, 1 of 6 contracts expiring today: 377 + 5*392 = 2337; the expiring contract's
    # own rows land ONLY at points <=15:30 or ==15:40.
    flat_c = [("NIFTY", "2026-12-25", 1, "SID-C%d" % i, 50, "NSE_FNO") for i in range(5)]
    flat_c.append(("NIFTY", day_iso, 1, "SID-EXP", 65, "NSE_FNO"))
    n_sched_c = runner._n_sched_list(flat_c, day_iso, gp_list)
    counters_c = {"G": 392, "C": 6, "n_sched": n_sched_c,
                  "instances": [{"instance_id": "x", "attempted": "%098x" % full_bits,
                                  "no_response": "%098x" % 0, "b": 0, "l": 0}]}
    got_c = runner.rows_expected_final(counters_c)
    hand_c = 377 + 5 * 392  # = 2337: the 5 non-expiring contracts run the full 392-point grid;
    # the 1 expiring contract is scheduled at 377 of those same points (<=15:30 plus 15:40).
    if got_c != hand_c or hand_c != 2337:
        bad.append("expiry-day 1-of-6: rows_expected_final=%r, want %r==2337 (EXPIRY-SCHEDULE-"
                    "IGNORED/EXPIRY-NO-POSTCLOSE/EXPIRY-WRONG-DAY)" % (got_c, hand_c))
    if any(c[3] == "SID-EXP" for c in runner._scheduled_flat(flat_c, day_iso, "15:35")):
        bad.append("the expiring contract is scheduled at 15:35, after its own 15:30 cutoff "
                    "(EXPIRY-NO-POSTCLOSE/EXPIRY-SCHEDULE-IGNORED)")
    if not any(c[3] == "SID-EXP" for c in runner._scheduled_flat(flat_c, day_iso, "15:40")):
        bad.append("the expiring contract is NOT scheduled at its own 15:40 post-close (EXPIRY-NO-POSTCLOSE)")
    if not any(c[3] == "SID-EXP" for c in runner._scheduled_flat(flat_c, day_iso, "15:30")):
        bad.append("the expiring contract is NOT scheduled at 15:30 (EXPIRY-SCHEDULE-IGNORED)")

    # (d) an old counters file (G=377, no n_sched key) verdicts EXACTLY as the pre-G2f formula:
    # hand (Rule 0) -- attempted = all 377 bits set so M=0; no_response = bits {1,2,3} so
    # S_dhan=3; B=2, L=1, C=4: (377 - 3 - 0) * 4 - 2 - 1 = 374*4 - 3 = 1496 - 3 = 1493.
    attempted_old = bits_to_int(range(377))
    no_resp_old = bits_to_int([1, 2, 3])
    counters_old = {"G": 377, "C": 4,
                    "instances": [{"instance_id": "x", "attempted": "%095x" % attempted_old,
                                    "no_response": "%095x" % no_resp_old, "b": 2, "l": 1}]}
    got_old = runner.rows_expected_final(counters_old)
    if got_old != 1493:
        bad.append("old-format (G=377, no n_sched) counters: rows_expected_final=%r, want 1493 "
                   "(the G2f rewrite must reduce to the pre-G2f formula on an old file)" % got_old)

    # (e) NSCHED-RECOMPUTED: run_day persists n_sched ONCE, at first contract resolution; a
    # restart that resolves a DIFFERENT contract set (same day) must NOT overwrite it. Run 1
    # resolves 1 NIFTY contract expiring TODAY + 1 SENSEX contract not expiring (n_sched mixes
    # 1s and 2s); a restart (row_source swapped to the 4-contract, none-expiring default) must
    # still read back the run-1 n_sched, not a fresh uniform-4 list.
    def row_source_1():
        return {
            "NIFTY": [{"EXCH_ID": "NSE", "INSTRUMENT": "FUTIDX", "INSTRUMENT_TYPE": "FUT",
                       "LOT_SIZE": "65.0", "SECURITY_ID": "90001", "SM_EXPIRY_DATE": day_iso}],
            "SENSEX": [{"EXCH_ID": "BSE", "INSTRUMENT": "FUTIDX", "INSTRUMENT_TYPE": "FUTIDX",
                        "LOT_SIZE": "20.0", "SECURITY_ID": "90002", "SM_EXPIRY_DATE": "2026-12-31"}],
        }

    ok_body = load_fixtures()["X1"]["raw_text"]
    with tmp_out_dir() as out_e:
        runner.run_day(day_iso, dhan=FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 2),
                        out=out_e, clock="sim", max_grid_points=2, row_source=row_source_1)
        counters_after_1 = _runner_read_json(os.path.join(out_e, day_iso, "counters.json"))
        n_sched_1 = counters_after_1.get("n_sched") if counters_after_1 else None
        if not n_sched_1 or len(set(n_sched_1)) < 2:
            bad.append("test setup error: run 1's n_sched=%r, want a mix of 1s and 2s" % n_sched_1)

        def row_source_2():
            return contracts.DEFAULT_SCRIPMASTER_ROWS

        runner.run_day(day_iso, dhan=FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 2),
                        out=out_e, clock="sim", resume_from="09:17", max_grid_points=2,
                        row_source=row_source_2)
        counters_after_2 = _runner_read_json(os.path.join(out_e, day_iso, "counters.json"))
        n_sched_2 = counters_after_2.get("n_sched") if counters_after_2 else None
        if n_sched_2 != n_sched_1:
            bad.append("n_sched changed from %r to %r after a restart resolved a DIFFERENT "
                       "contract set (NSCHED-RECOMPUTED)" % (n_sched_1, n_sched_2))

    # (f) G_GRID_POINTS and the hex bitmap width are both derived from the grid in SOURCE, never
    # a literal -- a behavioral check cannot distinguish a literal that happens to equal the
    # derived value from the real derivation, so this is a source-text assertion.
    src = inspect.getsource(runner)
    if 'G_GRID_POINTS = len(rows_mod.compute_grid("2026-01-01"))\n' not in src:
        bad.append("G_GRID_POINTS is not assigned from len(rows_mod.compute_grid(...)) in source (G-LITERAL)")
    if '    w = _hex_width(g)\n' not in src:
        bad.append("_persist_instance's hex width is not computed via _hex_width(g) in source (HEX-WIDTH-LITERAL)")

    if bad:
        return False, "; ".join(bad)
    return True, ("392-point union grid to 15:45+15:55; expiry-day schedule 377/392-correct; "
                  "old counters files verdict unchanged; n_sched persisted once across a restart; "
                  "G_GRID_POINTS and hex width are both source-derived, never literal")


# ------------------------------------------------------------------------------------------- verdict-hb-expected

def g_verdict_hb_expected():
    """verdict-hb-expected (R5-B item 8): the FINAL "verdict" heartbeat carries
    rows_expected_so_far -- the same rows_expected_final(counters) the verdict was computed
    against -- instead of the None every other field's writer never passes. The expected figure is
    STATED here before it is measured (rule 0): the fixture scripmaster resolves 4 contracts, none
    of them expiring on 2026-11-29, over a 392-point grid, so rows_expected_final is 4 x 392 =
    1568; on a clean day with no sink _finalize_verdict's rows_written is that same number, so the
    heartbeat's two row figures must agree. Mutant VERDICT-HB-EXPECTED-NONE: the argument dropped
    again, so the field reads None while every other verdict field is correct."""
    from services.futoi import runner

    bad = []
    want = 4 * 392  # stated belief: 4 resolved contracts x 392 grid points, none expiring that day
    day_iso = "2026-11-29"
    with tmp_out_dir() as out:
        day_dir = os.path.join(out, day_iso)
        os.makedirs(day_dir, exist_ok=True)
        width = runner._hex_width(runner.G_GRID_POINTS)
        full_attempted = "%0*x" % (width, (1 << runner.G_GRID_POINTS) - 1)
        _write_text(os.path.join(day_dir, "counters.json"), json.dumps(
            {"day": day_iso, "G": runner.G_GRID_POINTS, "C": 4, "verdict_written": False,
             "instances": [{"instance_id": str(uuid.uuid4()), "attempted": full_attempted,
                             "no_response": "%0*x" % (width, 0), "b": 0, "l": 0}]}))
        # Every grid point is already attempted, so this is the orphan/exhausted path: no Dhan call
        # (_CountingDhan raises if one is made), no sink (db_write defaults to False), straight to
        # _finalize_verdict.
        rc = runner.run_day(day_iso, dhan=_CountingDhan(), out=out, clock="sim")
        counters_after = _runner_read_json(os.path.join(day_dir, "counters.json")) or {}
        hb = _runner_read_json(os.path.join(day_dir, "heartbeat.json")) or {}

    if rc != 0:
        bad.append("test setup error: the clean-day orphan verdict returned rc=%r, want 0" % rc)
    if hb.get("state") != "verdict" or hb.get("reason") != "pass":
        bad.append("test setup error: heartbeat state=%r reason=%r, want 'verdict'/'pass'"
                   % (hb.get("state"), hb.get("reason")))
    expected = runner.rows_expected_final(counters_after)
    if expected != want:
        bad.append("test setup error: rows_expected_final(counters)=%r, want the stated %d "
                   "(4 contracts x 392 grid points)" % (expected, want))
    got = hb.get("rows_expected_so_far")
    if got != expected:
        bad.append("verdict heartbeat rows_expected_so_far=%r, want %r == rows_expected_final("
                   "counters) (VERDICT-HB-EXPECTED-NONE)" % (got, expected))
    if got != hb.get("rows_written"):
        bad.append("verdict heartbeat rows_expected_so_far=%r != rows_written=%r on a clean day "
                   "(VERDICT-HB-EXPECTED-NONE)" % (got, hb.get("rows_written")))

    if bad:
        return False, "; ".join(bad)
    return True, ("the verdict heartbeat carries rows_expected_so_far == rows_expected_final("
                  "counters) == rows_written == %d" % want)


# ------------------------------------------------------------------------------------------- verdict-hb-no-response

def g_verdict_hb_no_response():
    """verdict-hb-no-response (MR-FOI5 engine ruling 3, 2026-12-25): the FINAL "verdict" heartbeat
    names the grid points Dhan did not answer -- no_response_n is their count and no_response_ist
    their IST clock times in grid order. Stated before measuring (rule 0): with every point
    attempted and no-response bits planted at grid indices 0, 120 and 391, the times are 09:15
    (index 0), 11:15 (09:15 + 120 minutes) and 15:55 (the post-close point, the last index), the
    count is 3, the day still passes (3 <= MAX_DHAN_SKIPPED_GRID_POINTS), and rows_expected is
    4 x (392 - 3) = 1556. A clean day (no bits) must read 0 and []. What would make it fail: the
    count back at the old literal 0 (VERDICT-HB-NR-COUNT-ZERO), the times not passed
    (VERDICT-HB-NR-TIMES-DROPPED), or bit i named as grid point i+1 (VERDICT-HB-NR-TIMES-OFF-BY-ONE)."""
    from services.futoi import runner

    bad = []
    planted = (0, 120, 391)
    want_times = ["09:15", "11:15", "15:55"]
    want_expected = 4 * (392 - 3)
    day_iso = "2026-11-29"
    width = runner._hex_width(runner.G_GRID_POINTS)
    full_attempted = "%0*x" % (width, (1 << runner.G_GRID_POINTS) - 1)
    nr_bits = 0
    for i in planted:
        nr_bits |= 1 << i

    def run(no_response_hex):
        with tmp_out_dir() as out:
            day_dir = os.path.join(out, day_iso)
            os.makedirs(day_dir, exist_ok=True)
            _write_text(os.path.join(day_dir, "counters.json"), json.dumps(
                {"day": day_iso, "G": runner.G_GRID_POINTS, "C": 4, "verdict_written": False,
                 "instances": [{"instance_id": str(uuid.uuid4()), "attempted": full_attempted,
                                 "no_response": no_response_hex, "b": 0, "l": 0}]}))
            rc = runner.run_day(day_iso, dhan=_CountingDhan(), out=out, clock="sim")
            hb = _runner_read_json(os.path.join(day_dir, "heartbeat.json")) or {}
        return rc, hb

    rc, hb = run("%0*x" % (width, nr_bits))
    if rc != 0 or hb.get("state") != "verdict" or hb.get("reason") != "pass":
        bad.append("test setup error: planted day rc=%r state=%r reason=%r, want 0/'verdict'/'pass'"
                   % (rc, hb.get("state"), hb.get("reason")))
    if hb.get("rows_expected_so_far") != want_expected:
        bad.append("test setup error: rows_expected_so_far=%r, want the stated %d"
                   % (hb.get("rows_expected_so_far"), want_expected))
    if hb.get("no_response_n") != len(planted):
        bad.append("verdict heartbeat no_response_n=%r, want %d (VERDICT-HB-NR-COUNT-ZERO)"
                   % (hb.get("no_response_n"), len(planted)))
    if hb.get("no_response_ist") != want_times:
        bad.append("verdict heartbeat no_response_ist=%r, want %r (VERDICT-HB-NR-TIMES-DROPPED / "
                   "-OFF-BY-ONE)" % (hb.get("no_response_ist"), want_times))

    rc0, hb0 = run("%0*x" % (width, 0))
    if rc0 != 0 or hb0.get("reason") != "pass":
        bad.append("test setup error: clean day rc=%r reason=%r" % (rc0, hb0.get("reason")))
    if hb0.get("no_response_n") != 0 or hb0.get("no_response_ist") != []:
        bad.append("clean day: no_response_n=%r no_response_ist=%r, want 0 and []"
                   % (hb0.get("no_response_n"), hb0.get("no_response_ist")))

    # Engine review of PR #120 (26 Dec 2026): counters with no "day" give no stand-in grid. Stated
    # before measuring: the same three planted bits with the "day" key absent read as (3, []) --
    # the count kept, the times empty. Fails on VERDICT-HB-NR-FALLBACK-DATE (times named from a
    # made-up date) and VERDICT-HB-NR-NO-DAY-COUNT-ZERO (the count dropped with the times).
    no_day = runner.no_response_points(
        {"G": runner.G_GRID_POINTS, "C": 4,
         "instances": [{"instance_id": "x", "attempted": full_attempted,
                        "no_response": "%0*x" % (width, nr_bits), "b": 0, "l": 0}]})
    if no_day != (len(planted), []):
        bad.append("counters without a day: no_response_points=%r, want (%d, [])"
                   % (no_day, len(planted)))

    if bad:
        return False, "; ".join(bad)
    return True, ("verdict heartbeat names the planted no-response points: n=3, %r; clean day 0, []; "
                  "no day (3, [])" % want_times)


# ------------------------------------------------------------------------------------------- verdict-hb-failure-class / quote-retry

def g_verdict_hb_failure_class():
    """verdict-hb-failure-class (engine ruling, 2 Jan 2027, item 3a and 3b): for every grid point
    whose FIRST quote call fails, the writer records the failure class -- the classifier's class
    plus the HTTP status, or the exception's class name; never the body, the token or a header --
    waits RETRY_WAIT_S and calls ONCE more within the same minute, and records whether the retry
    answered. A retried point that answers is written as normal (not a no-response point); one that
    fails again is a no-response point as before.

    Stated before measuring (rule 0), real clock (now = each point's own :30 target, so 60 s
    remain before the next one), whole day:
      10:00 -> first call HTTP 429, retry 200 -> written; retried_ok [{10:00, dhan_throttle:429}]
      11:00 -> both calls raise "dhan request failed: TimeoutError" -> no-response
      12:00 -> both calls HTTP 503 -> no-response
      every other point -> 200 on the first call, no retry
    so 392 + 3 = 395 calls; no_response_n 2; no_response_ist ["11:00", "12:00"];
    no_response_detail [{11:00, dhan_timeout:TimeoutError, dhan_timeout:TimeoutError},
                        {12:00, dhan_5xx:503, dhan_5xx:503}]; reason "pass".
    What would make it fail: no retry (392 calls, and 10:00 a no-response point:
    QUOTE-RETRY-NEVER); the class not recorded (FAILURE-CLASS-DROPPED); the retry's own
    class recorded as the first (FAILURE-CLASS-FROM-RETRY); the body leaking into the record.
    Control, sim clock, same plan: 392 calls, no retry, no_response_ist ["10:00", "11:00",
    "12:00"], each with its first class and retry "off" (the class is recorded on either clock)."""
    from services.futoi import live, runner

    bad = []
    day_iso = "2026-11-28"
    calls = []
    plan = {"10:00": [(429, None), (200, None)],
            "11:00": ["timeout", "timeout"],
            "12:00": [(503, '{"secret_body": "DO-NOT-RECORD"}'), (503, '{"secret_body": "DO-NOT-RECORD"}')]}
    seen = {}

    base_clock = live.RealClock()
    now_box = [None]

    class _PlanDhan:
        def call(self, body, grid_point=None, second=None):
            calls.append(grid_point)
            now_box[0] = base_clock.target_for(day_iso, grid_point)
            n = seen.get(grid_point, 0)
            seen[grid_point] = n + 1
            step = plan.get(grid_point, [(200, None)] * 2)[min(n, 1)]
            if step == "timeout":
                raise RuntimeError("dhan request failed: TimeoutError")
            return {"http_status": step[0], "body": step[1]}

    now_box[0] = base_clock.target_for(day_iso, "09:15")
    clock = live.RealClock(now_fn=lambda: now_box[0], sleep_fn=lambda d: None)
    with tmp_out_dir() as out:
        rc = runner.run_day(day_iso, dhan=_PlanDhan(), out=out, clock="real", clock_impl=clock)
        hb = _runner_read_json(os.path.join(out, day_iso, "heartbeat.json")) or {}
        raw = open(os.path.join(out, day_iso, "heartbeat.json"), encoding="utf-8").read()

    if rc != 0 or hb.get("state") != "verdict" or hb.get("reason") != "pass":
        bad.append("test setup error: rc=%r state=%r reason=%r, want 0/'verdict'/'pass'"
                   % (rc, hb.get("state"), hb.get("reason")))
    if len(calls) != 395:
        bad.append("%d Dhan calls, want 395 = 392 + one retry at each of 10:00, 11:00, 12:00 "
                   "(QUOTE-RETRY-NEVER)" % len(calls))
    if hb.get("no_response_n") != 2 or hb.get("no_response_ist") != ["11:00", "12:00"]:
        bad.append("no_response_n=%r no_response_ist=%r, want 2 and ['11:00', '12:00'] (a retry that "
                   "answered must not count as no-response)" % (hb.get("no_response_n"), hb.get("no_response_ist")))
    want_detail = [{"ist": "11:00", "first": "dhan_timeout:TimeoutError", "retry": "dhan_timeout:TimeoutError"},
                   {"ist": "12:00", "first": "dhan_5xx:503", "retry": "dhan_5xx:503"}]
    if hb.get("no_response_detail") != want_detail:
        bad.append("no_response_detail=%r, want %r (FAILURE-CLASS-DROPPED / -FROM-RETRY)"
                   % (hb.get("no_response_detail"), want_detail))
    want_ok = [{"ist": "10:00", "first": "dhan_throttle:429"}]
    if hb.get("retried_ok") != want_ok:
        bad.append("retried_ok=%r, want %r" % (hb.get("retried_ok"), want_ok))
    if "DO-NOT-RECORD" in raw or "secret_body" in raw:
        bad.append("the response body reached the heartbeat (BODY-IN-RECORD)")

    # Control: the sim clock records the class but does not retry.
    calls.clear()
    seen.clear()
    with tmp_out_dir() as out_s:
        runner.run_day(day_iso, dhan=_PlanDhan(), out=out_s, clock="sim")
        hb_s = _runner_read_json(os.path.join(out_s, day_iso, "heartbeat.json")) or {}
    want_sim = [{"ist": "10:00", "first": "dhan_throttle:429", "retry": "off"},
                {"ist": "11:00", "first": "dhan_timeout:TimeoutError", "retry": "off"},
                {"ist": "12:00", "first": "dhan_5xx:503", "retry": "off"}]
    if len(calls) != 392 or hb_s.get("no_response_detail") != want_sim:
        bad.append("sim control: %d calls, detail %r; want 392 and %r"
                   % (len(calls), hb_s.get("no_response_detail"), want_sim))

    if bad:
        return False, "; ".join(bad)
    return True, ("395 calls; 10:00 rescued by its retry; 11:00 and 12:00 recorded with both classes; "
                  "no body in the record; sim control records the class with retry off")


def g_quote_retry_timing():
    """quote-retry-timing (engine ruling, 2 Jan 2027, item 3b: "a retry must never make the next
    minute late"). Under clock="real" a retry is started only if, at its worst -- RETRY_WAIT_S of
    waiting plus a full RETRY_CALL_BUDGET_S call -- it still ends at least RETRY_MIN_LEFT_S before the
    NEXT grid point's :30 target, i.e. only if at least 5 + 10 + 20 = 35 s remain. Otherwise the
    point is recorded with retry "not_tried_late" and no second call is made.

    Stated before measuring: (a) the 10:00 call fails at once (now = 10:00:30, 60 s left) -> one
    retry, and the clock is asked to pause exactly 5 s; (b) the 10:00 call fails after 26 s
    (now = 10:00:56, 34 s left) -> no retry, "not_tried_late", no pause; (c) the boundary, 25 s
    (35 s left) -> retry. Also a parity pin: RETRY_CALL_BUDGET_S equals live.DHAN_TIMEOUT_S, the
    urlopen timeout the budget stands for. What would make it fail: the time check removed
    (RETRY-IGNORES-NEXT-MINUTE), the pause skipped or of another length, or the budget drifting
    from the real timeout."""
    from services.futoi import live, runner

    bad = []
    day_iso = "2026-11-28"
    if runner.RETRY_CALL_BUDGET_S != live.DHAN_TIMEOUT_S:
        bad.append("RETRY_CALL_BUDGET_S=%r but live.DHAN_TIMEOUT_S=%r -- the budget must be the real "
                   "call timeout" % (runner.RETRY_CALL_BUDGET_S, live.DHAN_TIMEOUT_S))
    base = live.RealClock()
    t_1000 = base.target_for(day_iso, "10:00")

    def run_case(delay_s):
        now_box = [t_1000]
        calls, sleeps = [], []

        class _D:
            def call(self, body, grid_point=None, second=None):
                calls.append(grid_point)
                if grid_point == "10:00" and calls.count("10:00") == 1:
                    now_box[0] = now_box[0] + timedelta(seconds=delay_s)
                    return {"http_status": 503, "body": None}
                return {"http_status": 200, "body": None}

        clock = live.RealClock(now_fn=lambda: now_box[0], sleep_fn=lambda d: sleeps.append(d))
        with tmp_out_dir() as out:
            runner.run_day(day_iso, dhan=_D(), out=out, clock="real", clock_impl=clock,
                            resume_from="10:00", max_grid_points=1)
            hb = _runner_read_json(os.path.join(out, day_iso, "heartbeat.json")) or {}
        return calls, sleeps, hb

    calls_a, sleeps_a, hb_a = run_case(0)
    if calls_a != ["10:00", "10:00"]:
        bad.append("(a) 60 s left: calls %r, want a retry ['10:00', '10:00']" % calls_a)
    if sleeps_a.count(5) != 1:
        bad.append("(a) the clock paused %r, want exactly one 5 s pause" % sleeps_a)
    calls_b, sleeps_b, hb_b = run_case(26)
    if calls_b != ["10:00"]:
        bad.append("(b) 34 s left: calls %r, want no retry (RETRY-IGNORES-NEXT-MINUTE)" % calls_b)
    if 5 in sleeps_b:
        bad.append("(b) the clock paused 5 s although no retry was due: %r" % sleeps_b)
    if (hb_b.get("retried_ok") or []) or not any(
            d.get("retry") == "not_tried_late" for d in (hb_b.get("no_response_detail") or [])):
        bad.append("(b) heartbeat detail %r / %r, want 10:00 with retry 'not_tried_late'"
                   % (hb_b.get("no_response_detail"), hb_b.get("retried_ok")))
    calls_c, _s, _h = run_case(25)
    if calls_c != ["10:00", "10:00"]:
        bad.append("(c) exactly 35 s left: calls %r, want a retry (boundary is >=)" % calls_c)

    if bad:
        return False, "; ".join(bad)
    return True, "retry at 60 s and at exactly 35 s left, with one 5 s pause; none at 34 s; budget = real timeout"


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
    ("live-restart-catchup", g_live_restart_catchup),
    ("live-startup-check", g_live_startup_check),
    ("live-gate-env", g_live_gate_env),
    ("live-scripmaster-failure", g_live_scripmaster_failure),
    ("live-scripmaster-expired", g_live_scripmaster_expired),
    ("live-orphan-verdict", g_live_orphan_verdict),
    ("live-verdict-read", g_live_verdict_read),
    ("live-verdict-read-fail-keeps-day-open", g_live_verdict_read_fail_keeps_day_open),
    ("live-ledger-lifecycle", g_live_ledger_lifecycle),
    ("live-no-secrets", g_live_no_secrets),
    ("live-dsn-decode", g_live_dsn_decode),
    ("live-connect-skip", g_live_connect_skip),
    ("live-verdict-in-heartbeat", g_live_verdict_in_heartbeat),
    ("live-refusal-ledger", g_live_refusal_ledger),
    ("live-heartbeat-rss", g_live_heartbeat_rss),
    ("live-grid-schedule", g_live_grid_schedule),
    ("verdict-hb-expected", g_verdict_hb_expected),
    ("verdict-hb-no-response", g_verdict_hb_no_response),
    ("verdict-hb-failure-class", g_verdict_hb_failure_class),
    ("quote-retry-timing", g_quote_retry_timing),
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
