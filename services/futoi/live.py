"""The REAL adapters (plan sections 3.2, 6, 8.1, 9, 10). Every class here is constructed and wired
ONLY by services.futoi.cli's `__main__` block for a live session -- no guard, fake or test anywhere
imports this module's network/subprocess/credential-reading paths for real; tests/test_futoi_1m_live.py
injects fakes for urllib.request, subprocess and time at the exact seams this module defines
(RealClock's now_fn/sleep_fn, DhanQuoteClient's _urlopen, PsqlSink/ScripmasterSource's _run_psql).
Nothing here is reached when MERDIAN_FUTOI_1M_ENABLED != "1" -- services/futoi/cli.py's __main__
constructs all of this lazily, after that check, never before it.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import time as _time_mod
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from services.futoi import contracts, creds, dbwrite, quote_source
from services.futoi import rows as rows_mod

_IST = ZoneInfo("Asia/Kolkata")
DHAN_QUOTE_URL = "https://api.dhan.co/v2/marketfeed/quote"
DHAN_TIMEOUT_S = 10
VERDICT_READ_RETRY_DELAY_S = 5


# ------------------------------------------------------------------------------------------- clock

class RealClock:
    """Sleeps until second :30 of each grid point's minute, IST. The target for each grid point is
    computed FRESH from day_iso+grid_point every time (never accumulated from a prior sleep), so a
    late or oversleeping wait cannot drift the NEXT target -- the same property
    rows.compute_grid already has as a pure function of day_iso (CLOCK-ACCUMULATES). now_fn/sleep_fn
    are injectable so a guard can drive this without ever actually waiting."""

    def __init__(self, now_fn=None, sleep_fn=None):
        self._now = now_fn or (lambda: datetime.now(timezone.utc))
        self._sleep = sleep_fn or _time_mod.sleep

    def target_for(self, day_iso, grid_point):
        hh, mm = grid_point.split(":")
        base = datetime.strptime(day_iso, "%Y-%m-%d").replace(
            hour=int(hh), minute=int(mm), second=rows_mod.GRID_SECOND, tzinfo=_IST)
        return base.astimezone(timezone.utc)

    def wait_until(self, day_iso, grid_point):
        target = self.target_for(day_iso, grid_point)
        delta = (target - self._now()).total_seconds()
        if delta > 0:
            self._sleep(delta)

    def pause(self, seconds):
        """The quote retry's wait (engine ruling, 2 Jan 2027): the same injectable sleep as
        wait_until, so a guard drives it without waiting."""
        if seconds > 0:
            self._sleep(seconds)

    def seconds_late(self, day_iso, grid_point):
        """now() minus this grid point's own :30 target, in seconds. Positive means the target has
        already passed; negative means it is still in the future."""
        return (self._now() - self.target_for(day_iso, grid_point)).total_seconds()

    def past_last_grid(self, day_iso):
        """True once now() is already past the LAST grid point's :30 target for `day_iso` (G2f:
        rows_mod.POST_CLOSE_POINT, 15:55 -- derived from the grid itself, never a literal, so this
        tracks SESSION_END/POST_CLOSE_POINT without restating the same values) -- the orphan path (plan section
        10.1): the caller refuses to START a fresh session and goes straight to the
        grid-exhausted / verdict branch instead."""
        last_gp, _ts = rows_mod.compute_grid(day_iso)[-1]
        return self._now() > self.target_for(day_iso, last_gp)


# ------------------------------------------------------------------------------------------- Dhan

class DhanQuoteClient:
    """POST https://api.dhan.co/v2/marketfeed/quote. Re-reads the credential from the engine .env
    on EVERY invocation (plan section 6.5 -- the token is re-minted daily and a 6.5-hour session
    must not hold a stale one); never caches, never logs, never puts the token in an exception
    message. stdlib urllib only. `_urlopen` is the one seam a guard patches."""

    def __init__(self, env):
        self._env = dict(env or {})

    def _urlopen(self, request):
        return urllib.request.urlopen(request, timeout=DHAN_TIMEOUT_S)

    def call(self, body, grid_point=None, second=None):
        path = creds.resolve_engine_env_path(self._env)
        client_id, token = creds.read_dhan_credential(path)
        data = json.dumps(body).encode("utf-8")
        request = urllib.request.Request(
            DHAN_QUOTE_URL, data=data, method="POST",
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "access-token": token,
                "client-id": client_id or "",
            },
        )
        try:
            with self._urlopen(request) as resp:
                return {"http_status": resp.status, "body": resp.read().decode("utf-8", "replace")}
        except urllib.error.HTTPError as exc:
            body_text = None
            try:
                body_text = exc.read().decode("utf-8", "replace")
            except Exception:  # noqa: BLE001 -- best-effort body read only
                pass
            return {"http_status": exc.code, "body": body_text}
        except Exception as exc:  # noqa: BLE001
            # Never str(exc): a URLError wrapping a connection failure does not embed our headers,
            # but nothing here is worth trusting to stay that way across every possible exception
            # type a socket layer can raise. Only the exception's class name crosses this boundary.
            raise RuntimeError("dhan request failed: %s" % type(exc).__name__) from None


# ------------------------------------------------------------------------------------------- psql plumbing shared by PsqlSink / ScripmasterSource

_DSN_RE = re.compile(
    r"^postgres(?:ql)?://(?P<user>[^:@/]+)(?::(?P<password>[^@/]*))?@(?P<host>[^:/]+)"
    r"(?::(?P<port>\d+))?/(?P<database>[^?]+)(?:\?(?P<query>.*))?$"
)


def _parse_dsn(dsn):
    m = _DSN_RE.match(dsn)
    if not m:
        raise ValueError("unparseable DSN")
    parts = {
        "PGUSER": urllib.parse.unquote(m.group("user")),
        "PGPASSWORD": urllib.parse.unquote(m.group("password") or ""),
        "PGHOST": m.group("host"),
        "PGPORT": m.group("port") or "5432",
        "PGDATABASE": m.group("database"),
    }
    query = m.group("query") or ""
    if "sslmode=" in query:
        mm = re.search(r"sslmode=([^&]+)", query)
        if mm:
            parts["PGSSLMODE"] = mm.group(1)
    return parts


def _run_psql(argv, child_env, script_text, timeout=60):
    """The one seam tests/test_futoi_1m_live.py patches for live-sink. Real subprocess.run with the
    script on stdin -- never the DSN on argv (dbwrite.write_argv/w_env already guarantee that;
    this function only runs what they built)."""
    return subprocess.run(
        argv, input=script_text.encode("utf-8"), capture_output=True, env=child_env, timeout=timeout,
    )


class VerdictReadFailed(Exception):
    """Raised by PsqlSink.count_today() / ._TodayTableProxy.distinct_ltp() when BOTH the original
    read and its one retry fail, OR when a successful (rc=0) read's stdout cannot be parsed as an
    integer -- an empty or garbled scalar is exactly as unusable as a non-zero rc, and must not
    read as a silent 0 either. Carries `.category` (plan section 9.2's classification, or the
    literal string "unparseable_scalar" for a parse failure) so the caller
    (runner._finalize_verdict) can record WHY, never silently substitute 0."""

    def __init__(self, category):
        super().__init__(category)
        self.category = category


def _parse_scalar_int(text):
    """int(text.strip()), with ANY failure (empty string, garbled output) raising
    VerdictReadFailed("unparseable_scalar") rather than a bare ValueError escaping to a caller that
    does not know to catch it (plan section 10.1: a read that cannot be interpreted is a read
    failure, not a 0)."""
    try:
        return int(text.strip())
    except (ValueError, AttributeError):
        raise VerdictReadFailed("unparseable_scalar") from None


class _TodayTableProxy:
    """Compatibility shim for runner.py's EXISTING sink.table.distinct_ltp(symbol, expiry_rank)
    read -- the real sink has no in-memory table, only this one query. (The parallel
    sink.table.count() read was migrated to sink.count_today() in this same change; distinct_ltp
    was not named in the G2b findings and is left as-is here, scoped by the same day.)"""

    def __init__(self, sink):
        self._sink = sink

    def distinct_ltp(self, symbol, expiry_rank):
        sql = (
            "SELECT count(DISTINCT ltp) FROM public.futures_oi_1m "
            "WHERE symbol = %s AND expiry_rank = %s "
            "AND trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date;"
        ) % (dbwrite.lit(symbol, "text"), dbwrite.lit(expiry_rank, "smallint"))
        rc, out, err = self._sink._query_scalar(sql)
        return _parse_scalar_int(out)


class PsqlSink:
    """The write path: one psql invocation per grid point, script on stdin, DSN never on argv
    (plan section 8.1). `dsn` is popped from the environment by cli.py before this is constructed;
    nothing here reads it from anywhere else. `sleep_fn` (default time.sleep) is the one retry-delay
    seam a guard patches to avoid a real 5 s wait."""

    def __init__(self, dsn, base_env=None, sleep_fn=None):
        self._parts = _parse_dsn(dsn)
        self._base_env = dict(base_env or os.environ)
        self._sleep = sleep_fn or _time_mod.sleep
        self.table = _TodayTableProxy(self)

    def send(self, script_text, rows=None):
        argv = dbwrite.write_argv(self._parts)
        child_env = dbwrite.w_env(self._base_env, self._parts)
        proc = _run_psql(argv, child_env, script_text)
        if proc.returncode != 0:
            category = dbwrite.classify_sqlstate(proc.returncode, proc.stderr)
            err = RuntimeError(category)
            err.category = category
            raise err

    def _query_scalar(self, sql):
        """Runs ONE read-only query, as futoi_w, through -t --csv (mode="check") so stdout is the
        bare value with no header/footer/row-count noise to parse around. BEGIN READ ONLY /
        ROLLBACK bracket it so a scalar read can never write, and -q keeps those two statements
        silent, leaving the SELECT's own output as the only thing on stdout.

        Retries ONCE, after VERDICT_READ_RETRY_DELAY_S, on a non-zero rc; a second failure raises
        VerdictReadFailed -- the verdict is a judgement about the table's real state, and a read
        that failed twice must be reported as "could not be read," never silently folded into "the
        table says 0" (which would be indistinguishable from a genuinely short/frozen day)."""
        argv = dbwrite.write_argv(self._parts, mode="check")
        child_env = dbwrite.w_env(self._base_env, self._parts)
        script = "\\set ON_ERROR_STOP 1\n\\set VERBOSITY sqlstate\nBEGIN READ ONLY;\n%s\nROLLBACK;\n" % sql
        proc = _run_psql(argv, child_env, script)
        if proc.returncode == 0:
            return proc.returncode, proc.stdout.decode("utf-8", "replace"), proc.stderr
        self._sleep(VERDICT_READ_RETRY_DELAY_S)
        proc2 = _run_psql(argv, child_env, script)
        if proc2.returncode == 0:
            return proc2.returncode, proc2.stdout.decode("utf-8", "replace"), proc2.stderr
        raise VerdictReadFailed(dbwrite.classify_sqlstate(proc2.returncode, proc2.stderr))

    def count_today(self):
        """SELECT count(*) for today's trading_day, as futoi_w (plan section 10.1: rows_written
        comes from the table, with no WHERE clause needed beyond what the futoi_w_select RLS
        policy already scopes to today -- this issues no WHERE itself, matching that policy)."""
        _rc, out, _err = self._query_scalar("SELECT count(*) FROM public.futures_oi_1m;")
        return _parse_scalar_int(out)


# ------------------------------------------------------------------------------------------- scripmaster (merdian_ro)

DEFAULT_RO_ENV_FILE = os.path.expanduser("~/.merdian_ro_env")


class ScripmasterReadFailed(Exception):
    """Raised by ScripmasterSource.fetch on a non-zero psql return code (a connection failure, a
    bad query, a permissions problem) -- distinct from a successful query that returns zero rows,
    which is a `no_contracts_<SYMBOL>` runner.py decision, not a read failure."""


class ScripmasterSource:
    """Reads public.dhan_scripmaster as merdian_ro, via psql, using MERDIAN_RO_DSN from
    contracts.read_ro_credential($MERDIAN_RO_ENV_FILE or ~/.merdian_ro_env) -- the same mode-gated
    read path bin/roq.sh uses (plan section 6.2). Returns rows in resolve_from_rows's own input
    shape, for both symbols, never the fixture DEFAULT_SCRIPMASTER_ROWS.

    Every dhan_scripmaster column is TEXT, including SM_EXPIRY_DATE (measured: 'YYYY-MM-DD', e.g.
    NIFTY 2026-11-23/2026-12-29/2027-01-25, SENSEX 2026-11-26/2026-12-31/2027-01-28) -- the filter
    and ORDER BY compare it as plain text, NEVER cast to ::date (lexical order equals date order for
    this fixed-width ISO format, and casting a text column that might hold something unparseable
    would turn a resolver query into a runtime error instead of a comparison)."""

    def __init__(self, env=None):
        self._env = dict(env or {})

    def _ro_dsn(self):
        path = self._env.get("MERDIAN_RO_ENV_FILE", DEFAULT_RO_ENV_FILE)
        text = contracts.read_ro_credential(path)
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("MERDIAN_RO_DSN="):
                return line.split("=", 1)[1]
        raise RuntimeError("MERDIAN_RO_DSN not found in the ro credential file")

    def fetch(self, today_iso):
        dsn = self._ro_dsn()
        parts = _parse_dsn(dsn)
        argv = dbwrite.write_argv(parts, mode="check")
        child_env = dbwrite.w_env(os.environ, parts)
        out = {}
        for symbol in ("NIFTY", "SENSEX"):
            script = (
                "\\set ON_ERROR_STOP 1\n\\set VERBOSITY sqlstate\n"
                "SELECT " + ", ".join('"%s"' % c for c in contracts.SELECT_COLUMNS) + " "
                "FROM public.dhan_scripmaster WHERE \"UNDERLYING_SYMBOL\" = "
                + dbwrite.lit(symbol, "text")
                + " AND \"INSTRUMENT\" = 'FUTIDX' AND \"SM_EXPIRY_DATE\" >= "
                + dbwrite.lit(today_iso, "text") + " ORDER BY \"SM_EXPIRY_DATE\" ASC;\n"
            )
            proc = _run_psql(argv, child_env, script)
            if proc.returncode != 0:
                raise ScripmasterReadFailed(dbwrite.classify_sqlstate(proc.returncode, proc.stderr))
            out[symbol] = _parse_scripmaster_csv(proc.stdout.decode("utf-8", "replace"))
        return out

    def __call__(self):
        today_iso = datetime.now(_IST).date().isoformat()
        return self.fetch(today_iso)


def _parse_scripmaster_csv(text):
    import csv
    import io
    rows = []
    reader = csv.reader(io.StringIO(text))
    for row in reader:
        if len(row) != len(contracts.SELECT_COLUMNS):
            continue
        rows.append(dict(zip(contracts.SELECT_COLUMNS, row)))
    return rows


# ------------------------------------------------------------------------------------------- ledger / env-before-import

def set_supabase_env_from_engine(env):
    """Set SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY into os.environ FROM the engine .env, BEFORE
    core.execution_log / core.trading_calendar_gate are imported (plan section 6.6, Q-OP-10).
    `env` is the already-parsed engine-env dict; this function only copies the two keys across."""
    for key in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):
        if env.get(key):
            os.environ[key] = env[key]


def read_engine_env(path):
    """The same KEY=VALUE parser creds.py uses, exposed here so cli.py can read SUPABASE_* from
    the engine .env without creds.py needing to know about Supabase at all (creds.py is the Dhan
    credential reader only, plan section 6.5)."""
    return creds._parse_env_file(path)  # noqa: SLF001 -- same package, one parser, one source


def build_ledger_factory(env):
    def _factory(expected_writes=None):
        from core.execution_log import ExecutionLog
        return ExecutionLog(
            script_name="capture_futures_oi_1m",
            product_relation="futures_oi_1m",
            expected_writes=expected_writes,
        )
    return _factory


def build_cred_reader(env):
    path = creds.resolve_engine_env_path(env)
    return lambda: creds.read_dhan_credential(path)


# ------------------------------------------------------------------------------------------- --check / startup check

def _real_check_via_dsn(dsn):
    """Shared by real_check (reads the DSN from `env`, for `--check`) and build_startup_check_fn
    (closes over a DSN snapshot taken before cli.main pops it, for the at-session-start check)."""
    if not dsn:
        return False, "no_dsn"
    parts = _parse_dsn(dsn)
    argv = dbwrite.write_argv(parts, mode="check")
    child_env = dbwrite.w_env(os.environ, parts)
    script = "\\set ON_ERROR_STOP 1\n\\set VERBOSITY sqlstate\n" + dbwrite.CHECK_SQL
    proc = _run_psql(argv, child_env, script)
    if proc.returncode != 0:
        return False, dbwrite.classify_sqlstate(proc.returncode, proc.stderr)
    parsed = dbwrite.parse_check(proc.stdout.decode("utf-8", "replace"))
    today = datetime.now(_IST).date().isoformat()
    reason = dbwrite.startup_verdict(parsed, "merdian_ro", today, today, False)
    if reason:
        return False, reason
    return True, None


def real_check(out, env):
    """The real startup verification behind `futoi live --check` (plan section 8.2): login as
    futoi_w, run dbwrite.CHECK_SQL, parse it, and run dbwrite.startup_verdict against today. Writes
    nothing, sends no Dhan request. Returns (passed: bool, reason: str | None)."""
    return _real_check_via_dsn(env.get("FUTOI_W_DSN"))


def build_startup_check_fn(dsn_snapshot):
    """Returns a (out, env) -> (passed, reason) callable for run_day's startup_check_fn, using a
    DSN captured BEFORE cli.main pops FUTOI_W_DSN from the real environment -- the same snapshot
    sink_factory's closure uses, and for the same reason: by the time run_day calls this, the
    popped key is already gone from `env`."""
    def _fn(out, env):
        return _real_check_via_dsn(dsn_snapshot)
    return _fn
