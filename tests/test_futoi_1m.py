#!/usr/bin/env python3
"""FOI Stage 1 guards (docs/research/futoi/stage1/futoi_stage1_writer_plan.md, sections 12-13).

GATE G1 ONLY (red first). This file is written BEFORE services/futoi/ exists. Every guard that
depends on the writer must FAIL for the reason the plan names at section 12 -- ImportError -- and the
guard functions below say so explicitly rather than quietly passing on some unrelated condition.
Two guards do not depend on the writer and are expected to PASS from the first run:
`futoi-unchanged` (no existing engine file has moved) and `futoi-monitor-gap` (a fact about
monitor_orchestrator_health.py that is already true, not something the writer changes).

The fakes and the test-side helper functions below (bitmap counters, the verdict arithmetic, the
invariant checks, FakeTable, FakeDhanTransport) are written from the plan and the DDL, never from the
writer -- see `_futoi_selftest()`, which proves each one can fire a finding with no writer present at
all. This is the same discipline tape's `_w2b_selftest` (tests/test_tape_live.py:3432) uses, for the
same reason: a fake that cannot fail makes every guard built over it vacuous (rule 0).

  python3 tests/test_futoi_1m.py            # run all 17 guards
  python3 tests/test_futoi_1m.py --selftest # run only the fakes/helpers self-test

Reads only tests/futoi/fixtures.json and this repo's tracked files. No database connection, no Dhan
call, no network, and no .env of any kind is opened -- cites in comments below give exact plan
sections for every claim this file makes about what the real writer must do.
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import csv
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import traceback
import types
import uuid
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)  # so `from services.futoi import X` resolves regardless of invocation cwd
FIXTURES_PATH = os.path.join(ROOT, "tests", "futoi", "fixtures.json")

# The branch base the plan was written against (futoi_stage1_writer_plan.md, opening paragraph).
# Measured this session: `git diff --name-only b24ff39 HEAD` names exactly one path --
# docs/research/futoi/stage1/futoi_stage1_writer_plan.md -- which is itself one of the "new files"
# this plan adds (section 4), so excluding it (because it postdates BASE_SHA and so is simply absent
# from `git ls-tree BASE_SHA`) is correct, not a loophole.
BASE_SHA = "b24ff39"
UNCHANGED_EXEMPT = {"tests/run_offline.sh"}  # edited only at gate G9, plan section 12

MONITOR_PATH = os.path.join(ROOT, "monitor_orchestrator_health.py")
# The two exact strings the plan's section 3.1 measurement rests on.
MONITOR_SCRIPT_DEF = "ORCHESTRATOR_SCRIPT = 'run_merdian_shadow_runner_aws.py'"
MONITOR_HUNG_QUERY = "script_name=eq.{ORCHESTRATOR_SCRIPT}&finished_at=is.null"


def load_fixtures():
    with open(FIXTURES_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ------------------------------------------------------------------------------------------- bitmaps
# G = 392 grid points (plan section 10.1). A bitmap is stored in fixtures/counters.json as a hex
# string of ceil(392/4) = 98 hex chars; here we work with plain Python ints for arithmetic and sets
# of indices for the fakes, converting at the edges.

G_GRID_POINTS = 392


def bits_to_int(indices):
    n = 0
    for i in indices:
        n |= 1 << i
    return n


def popcount(n):
    """popcount(hex-encoded-or-int bitmap) -> number of set bits. Plan section 10.1: M = G - popcount(A)."""
    if isinstance(n, str):
        n = int(n, 16)
    return bin(n).count("1")


def bits_disjoint(instances):
    """Invariant 1 (plan 10.1): the `attempted` bitmaps of every instance pairwise disjoint -- a grid
    point is attempted at most once per day. instances: list of ints (or hex strings)."""
    seen = 0
    for raw in instances:
        n = int(raw, 16) if isinstance(raw, str) else raw
        if seen & n:
            return False
        seen |= n
    return True


def no_response_subset(attempted, no_response):
    """Invariant 2 (plan 10.1): no_response subset of attempted, per instance."""
    a = int(attempted, 16) if isinstance(attempted, str) else attempted
    r = int(no_response, 16) if isinstance(no_response, str) else no_response
    return (r & ~a) == 0


def at_most_one_l_nonzero(ls):
    """Invariant 3 (plan 10.1): at most one instance has l != 0 -- only the final grid point's owner
    can set it."""
    return sum(1 for l in ls if l) <= 1


def rows_expected_final(G, C, S_dhan, M, B, L):
    """The verdict formula, plan section 10.1: rows_expected_final = (G - S_dhan - M) * C - B - L."""
    return (G - S_dhan - M) * C - B - L


# ------------------------------------------------------------------------------------------- fakes
class SqlError(Exception):
    def __init__(self, sqlstate):
        Exception.__init__(self, sqlstate)
        self.sqlstate = sqlstate


class FakeTable:
    """The database side of the fakes: public.futures_oi_1m as futoi_w would see it. Primary key
    (symbol, expiry_date, ts) per plan section 7.1. A plain INSERT with a colliding key raises 23505,
    the same SQLSTATE the real server would raise on this table's PK -- an upsert (ON CONFLICT ...
    DO UPDATE) must be used by the real writer, which this fake cannot enforce, but it CAN prove a
    naive insert collides, which is what `_futoi_selftest` checks below."""

    def __init__(self):
        self.rows = {}

    def insert(self, row, upsert=False):
        key = (row["symbol"], row["expiry_date"], row["ts"])
        if key in self.rows and not upsert:
            raise SqlError("23505")
        self.rows[key] = dict(row)

    def count(self, trading_day=None):
        if trading_day is None:
            return len(self.rows)
        return sum(1 for r in self.rows.values() if r.get("trading_day") == trading_day)

    def distinct_ltp(self, symbol, expiry_rank):
        vals = set(
            r.get("ltp")
            for r in self.rows.values()
            if r.get("symbol") == symbol and r.get("expiry_rank") == expiry_rank
        )
        return len(vals)


class FakeDhanTransport:
    """The Dhan side of the fakes. Canned responses in call order; records every call it receives so
    a guard can assert exactly one call per grid point (plan section 6.1). `grid_point` and `second`
    are recorded as kwargs if the caller supplies them, so a session-level guard can assert the exact
    392-point set and that every call lands at second :30 (plan section 6.1 / 12 futoi-session)."""

    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []  # list of (body, kwargs) pairs

    def call(self, body, **kwargs):
        self.calls.append((body, kwargs))
        if not self._responses:
            raise AssertionError("FakeDhanTransport: more calls made than responses canned")
        resp = self._responses.pop(0)
        if isinstance(resp, Exception):
            raise resp
        return resp

    def grid_points_called(self):
        return [kw.get("grid_point") for _body, kw in self.calls]

    def seconds_called(self):
        return [kw.get("second") for _body, kw in self.calls]


class FakeWriteSink:
    """The write side of the fakes: wraps a FakeTable and records every script it is asked to send,
    so a guard can assert the sink was (or was not) constructed/used (plan section 5, 8.1). `scripts`
    holds the literal SQL text of every call, for the no-DELETE/TRUNCATE text scan."""

    def __init__(self, table=None):
        self.table = table if table is not None else FakeTable()
        self.scripts = []
        self.constructed = True  # merely existing proves `sink_factory` was invoked

    def send(self, script_text, rows=None):
        self.scripts.append(script_text)
        for row in rows or []:
            self.table.insert(row, upsert=True)

    def count_today(self):
        """Mirrors PsqlSink.count_today() (services/futoi/live.py): the real sink issues an
        unconditional SELECT count(*), relying on the futoi_w_select RLS policy to scope it to
        today (plan section 7.5) -- the application text never adds its own WHERE clause. The fake
        has no RLS, so the equivalent is simply "every row this fake table holds," i.e. exactly
        what every existing caller of the now-removed sink.table.count() already got."""
        return self.table.count()


@contextlib.contextmanager
def patched_attr(obj, name, value):
    """Monkeypatch a single attribute of an already-imported module/object for the duration of a
    `with` block, then restore it -- used to drive the REAL core.trading_calendar_gate through a
    deterministic path (plan section 6.6 / futoi-gate) without ever making a real HTTP call: the
    patched attribute (e.g. `requests.get` as seen from inside that module, or the gate function
    itself) is a plain Python object substitution, so no socket is ever opened."""
    missing = object()
    old = getattr(obj, name, missing)
    setattr(obj, name, value)
    try:
        yield
    finally:
        if old is missing:
            delattr(obj, name)
        else:
            setattr(obj, name, old)


@contextlib.contextmanager
def import_order_probe(dotted_module):
    """Records a snapshot of os.environ at the exact moment `dotted_module` is first imported by the
    code under test, by wrapping builtins.__import__ for the duration of the block (plan section 12
    futoi-gate / IMPORT-BEFORE-ENV: "asserted by a stub that records os.environ at its own import").
    Pops any cached entry for the module first, so a real import is actually triggered rather than
    served from cache. Never opens a file, never touches the network -- it only reads the in-memory
    os.environ mapping at one instant."""
    import builtins

    sys.modules.pop(dotted_module, None)
    parent, _, leaf = dotted_module.rpartition(".")
    records = []
    real_import = builtins.__import__

    def hook(name, globals=None, locals=None, fromlist=(), level=0):
        hit = name == dotted_module or (name == parent and leaf in (fromlist or ()))
        if hit and not records:
            records.append(dict(os.environ))
        return real_import(name, globals, locals, fromlist, level)

    builtins.__import__ = hook
    try:
        yield records
    finally:
        builtins.__import__ = real_import


@contextlib.contextmanager
def tmp_out_dir(prefix="futoi_g1_"):
    d = tempfile.mkdtemp(prefix=prefix)
    try:
        yield d
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def _write_mode(path, text, mode):
    _write_text(path, text)
    os.chmod(path, mode)


# ------------------------------------------------------------------------------------------- source scanning (AST / regex)
# These helpers scan the (future) services/futoi/*.py source files once they exist. Today
# services/futoi/ does not exist, so `_futoi_source_files()` returns [] and every guard that depends
# on it reports that absence explicitly rather than skipping silently -- the file-not-found case below
# is itself a form of "ImportError"-class evidence, worded for what it actually is.

FUTOI_PKG_DIR = os.path.join(ROOT, "services", "futoi")


def _futoi_source_files():
    if not os.path.isdir(FUTOI_PKG_DIR):
        return []
    return sorted(
        os.path.join(FUTOI_PKG_DIR, n) for n in os.listdir(FUTOI_PKG_DIR) if n.endswith(".py")
    )


def _parse_py(path):
    with open(path, "rb") as fh:
        src = fh.read().decode("utf-8-sig")
    return ast.parse(src, filename=path), src


def _ast_find_import(tree, dotted_module):
    """True if `tree` contains `import <dotted_module>` or `from <dotted_module[:-1]> import <last>`
    (i.e. either spelling of importing that exact module)."""
    parts = dotted_module.split(".")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == dotted_module:
                    return True
        if isinstance(node, ast.ImportFrom) and node.module:
            if node.module == ".".join(parts[:-1]) and any(a.name == parts[-1] for a in node.names):
                return True
            if node.module == dotted_module:
                return True
    return False


def _ast_find_call(tree, func_attr_name):
    """True if `tree` contains a call to NAME ending in `.func_attr_name` or a bare call to
    `func_attr_name` -- e.g. `gate.assert_trading_day_or_exit(log)` or
    `assert_trading_day_or_exit(log)`."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Attribute) and f.attr == func_attr_name:
                return True
            if isinstance(f, ast.Name) and f.id == func_attr_name:
                return True
    return False


def _ast_find_attr_use(tree, attr_name):
    """Every ast.Attribute node named `attr_name` -- used to catch an inline `something.weekday()`
    (GATE-COPIED, plan section 13)."""
    return [n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == attr_name]


def _source_constants(tree):
    """Every string literal in the module, with its line number -- for the write-verb / secret-pattern
    scans (plan section 8.1 futoi-confined, futoi-upsert-only)."""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            out.append((node.lineno, node.value))
    return out


WRITE_VERB_RE = re.compile(r"(?i)\b(DELETE|TRUNCATE|DROP|ALTER|CREATE|GRANT|REVOKE|COPY|MERGE|CALL|VACUUM|REINDEX|CLUSTER|NOTIFY)\b")


def strip_sql_literals(text):
    """Quote-aware strip of single-quoted string bodies, so a hostile literal's own text (which may
    legitimately contain the word TRUNCATE as DATA) cannot false-trigger the write-verb scan."""
    out, i, n, in_q = [], 0, len(text), False
    while i < n:
        c = text[i]
        if in_q:
            if c == "'" and (i + 1 >= n or text[i + 1] != "'"):
                in_q = False
            elif c == "'" and i + 1 < n and text[i + 1] == "'":
                i += 1
        else:
            if c == "'":
                in_q = True
            else:
                out.append(c)
        i += 1
    return "".join(out)


# ------------------------------------------------------------------------------------------- git helpers
def _tracked_files(ref):
    r = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", ref],
        cwd=ROOT, capture_output=True, text=True, timeout=30,
    )
    if r.returncode != 0:
        raise RuntimeError("git ls-tree %s failed: %s" % (ref, r.stderr.strip()))
    return [line for line in r.stdout.splitlines() if line]


def _git_show_bytes(ref, path):
    r = subprocess.run(
        ["git", "show", "%s:%s" % (ref, path)],
        cwd=ROOT, capture_output=True, timeout=30,
    )
    if r.returncode != 0:
        return None
    return r.stdout


# ------------------------------------------------------------------------------------------- the 15 "ImportError" guards
# Each tries to import the services.futoi module the plan names for it (section 4's file table) and,
# on ImportError, reports exactly that -- the red-first failure section 12 states for this guard.
# If the import somehow succeeds (a partial stub exists) the guard still FAILS explicitly rather than
# silently passing on an unrelated condition: this file asserts nothing about behaviour it cannot see.


def _not_built(module_name, guard_name):
    try:
        __import__(module_name)
    except ImportError as exc:
        return False, "ImportError: %s does not exist (%s)" % (module_name, exc)
    return False, "%s: %s imported but the guard body is not yet written -- no pass is possible" % (
        guard_name, module_name)


def g_off():
    """futoi-off (plan sections 5, 12, 13 -- 5 mutants: OFF-WRITES, OFF-ENABLED-IGNORED,
    OFF-ENABLED-AFTER-CALL, OFF-DSN-KEPT, OFF-DRYRUN-SENDS).

    ASSUMED API (services/futoi/cli.py, not yet written):
        ENABLED_ENV = "MERDIAN_FUTOI_1M_ENABLED"; W_DSN_ENV = "FUTOI_W_DSN"
        main(argv, env, dhan=None, sink_factory=None) -> int
    `env` stands in for os.environ (a plain dict the test owns, so OFF-DSN-KEPT -- the DSN not
    popped -- is observable without ever touching the real process environment)."""
    try:
        from services.futoi import cli
    except ImportError as exc:
        return False, "ImportError: services.futoi.cli does not exist (%s)" % exc

    bad = []
    with tmp_out_dir() as out:
        # case 1: ENABLED unset, --db-write requested, DSN present -> exit 0, zero calls, no sink.
        # Catches OFF-ENABLED-IGNORED (the check removed) and OFF-ENABLED-AFTER-CALL (the check
        # moved after the Dhan call: either way len(dhan.calls) would be > 0).
        env1 = {cli.W_DSN_ENV: "postgresql://futoi_w:x@db.example.invalid/postgres"}
        sink_calls = []
        dhan1 = FakeDhanTransport([{"http_status": 200}] * 5)
        rc1 = cli.main(["live", "--day", "2026-11-28", "--out", out, "--db-write",
                        "--max-grid-points", "1"],
                       env=env1, dhan=dhan1, sink_factory=lambda: sink_calls.append(1))
        if rc1 != 0:
            bad.append("1 ENABLED unset: rc=%r, want 0" % rc1)
        if dhan1.calls:
            # catches OFF-ENABLED-IGNORED directly (the check removed -> the day proceeds, >=1 call);
            # also catches OFF-ENABLED-AFTER-CALL (the check moved after the call -> exactly 1 call
            # happens before the moved check fires and returns) -- same observable, same assertion.
            bad.append("1 ENABLED unset: %d Dhan call(s) made, want 0 (OFF-ENABLED-IGNORED/OFF-ENABLED-AFTER-CALL)" % len(dhan1.calls))
        # NOT a distinct mutant witness, kept only as a completeness check: with --db-write and a DSN
        # both present, a correctly-enabled day WOULD build the sink, so sink_calls alone cannot tell
        # OFF-ENABLED-IGNORED apart from correct behaviour here. The real OFF-WRITES/OFF-DRYRUN-SENDS
        # witness is case 4 below, where --db-write is absent and sink construction is unconditional.
        if sink_calls and not dhan1.calls:
            bad.append("1 ENABLED unset: sink constructed with zero Dhan calls -- inconsistent state")

        # case 2: ENABLED="0" explicitly -- same outcome, different value on the same variable.
        env2 = {cli.ENABLED_ENV: "0"}
        dhan2 = FakeDhanTransport([])
        rc2 = cli.main(["live", "--day", "2026-11-28", "--out", out, "--max-grid-points", "1"],
                       env=env2, dhan=dhan2)
        if rc2 != 0 or dhan2.calls:
            bad.append("2 ENABLED=0: rc=%r calls=%d, want 0 and 0" % (rc2, len(dhan2.calls)))

        # case 3: ENABLED=1, DSN present, NO --db-write -> CLI-level refusal (section 8.2): the DSN
        # var being set without the flag is a refusal, not a silent dry run.
        env3 = {cli.ENABLED_ENV: "1", cli.W_DSN_ENV: "postgresql://futoi_w:x@db.example.invalid/postgres"}
        dhan3 = FakeDhanTransport([])
        rc3 = cli.main(["live", "--day", "2026-11-28", "--out", out, "--max-grid-points", "1"],
                       env=env3, dhan=dhan3)
        if rc3 != 2 or dhan3.calls:
            bad.append("3 DSN set without --db-write: rc=%r calls=%d, want 2 and 0" % (rc3, len(dhan3.calls)))

        # case 4: ENABLED=1, no --db-write, no DSN -> dry run: Dhan IS called (there is something to
        # print), but the sink is never built. --db-write is the ONLY thing absent here (ENABLED=1,
        # so the enabled-gate cannot be the cause), which is what isolates this from case 1/2 and
        # makes it the correct witness for BOTH OFF-WRITES (sink construction not gated on the flag
        # at all) and OFF-DRYRUN-SENDS (the dry-run path itself sends): either defect produces the
        # identical observable (sink_calls4 non-empty) under this exact input, so one assertion
        # catches both, matching the plan's own 4-assertions-for-5-mutants count (section 13).
        env4 = {cli.ENABLED_ENV: "1"}
        sink_calls4 = []
        dhan4 = FakeDhanTransport([{"http_status": 200, "body": None}])
        rc4 = cli.main(["live", "--day", "2026-11-28", "--out", out, "--max-grid-points", "1"],
                       env=env4, dhan=dhan4, sink_factory=lambda: sink_calls4.append(1))
        if rc4 != 0:
            bad.append("4 dry run: rc=%r, want 0" % rc4)
        if sink_calls4:
            bad.append("4 dry run (ENABLED=1, no --db-write): sink was constructed (OFF-WRITES/OFF-DRYRUN-SENDS)")

        # case 5: ENABLED=1, --db-write, DSN present -> sink built, W_DSN_ENV popped from env dict
        # (OFF-DSN-KEPT would leave it there for a later accidental read/log).
        env5 = {cli.ENABLED_ENV: "1", cli.W_DSN_ENV: "postgresql://futoi_w:x@db.example.invalid/postgres"}
        sink_calls5 = []
        dhan5 = FakeDhanTransport([{"http_status": 200, "body": None}])
        rc5 = cli.main(["live", "--day", "2026-11-28", "--out", out, "--db-write",
                        "--max-grid-points", "1"],
                       env=env5, dhan=dhan5, sink_factory=lambda: sink_calls5.append(1))
        if rc5 != 0 or not sink_calls5:
            bad.append("5 db-write with DSN: rc=%r sink_calls=%d, want 0 and >=1" % (rc5, len(sink_calls5)))
        if cli.W_DSN_ENV in env5:
            bad.append("5 db-write with DSN: %s still in env after main() (OFF-DSN-KEPT)" % cli.W_DSN_ENV)

    if bad:
        return False, "; ".join(bad[:6])
    return True, "ENABLED gate and --db-write/DSN wiring all behave as section 5 specifies (5 cases)"


def g_session():
    """futoi-session (plan sections 6.1, 12, 13, revised G2f -- 8 mutants: START-ONE-EARLY,
    END-ONE-LATE, MISS-POSTCLOSE, SECOND-00, TWICE-PER-MIN, GRID-FROM-CALL-TIME, GRID-IN-UTC,
    RUNS-PAST-POSTCLOSE).

    G2f (SEBI circular 2026-10-15 para 4.2.4, in force 2026-12-07): the UNION grid is now every
    minute 09:15..15:45 inclusive, plus one post-close point at 15:55 -- 392 entries, not 377. The
    per-contract expiry-day schedule (15:30 + 15:40) is a SEPARATE guard (futoi-contracts /
    live-connect-skip's siblings in test_futoi_1m_live.py); this guard is the UNION grid only.

    ASSUMED API (services/futoi/rows.py, services/futoi/runner.py, not yet written):
        rows.compute_grid(day_iso) -> list[(grid_point:"HH:MM", ts_utc_iso:str)]   # 392 entries
        rows.GRID_SECOND == 30
        runner.run_day(day_iso, dhan, sink_factory=None, out=None, clock="sim") -> int"""
    try:
        from services.futoi import rows as rowsmod
    except ImportError as exc:
        return False, "ImportError: services.futoi.rows does not exist (%s)" % exc
    try:
        from services.futoi import runner
    except ImportError as exc:
        return False, "ImportError: services.futoi.runner does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()
    grid = rowsmod.compute_grid("2026-11-28")

    # the exact 392-point set (START-ONE-EARLY, END-ONE-LATE, MISS-POSTCLOSE)
    if len(grid) != G_GRID_POINTS:
        bad.append("compute_grid returned %d points, want %d" % (len(grid), G_GRID_POINTS))
    gps = [gp for gp, _ts in grid]
    if len(set(gps)) != len(gps):
        bad.append("compute_grid repeats a grid point")
    if gps[:1] != ["09:15"]:
        bad.append("first grid point is %r, want 09:15 (START-ONE-EARLY would show 09:14)" % (gps[:1],))
    if "15:55" not in gps:
        bad.append("15:55 is missing from the grid (MISS-POSTCLOSE)")
    if gps[-1] != "15:55" or gps[-2:-1] != ["15:45"]:
        bad.append("grid does not end ...15:45, 15:55: %r (END-ONE-LATE would append 15:56)" % gps[-3:])
    if "09:14" in gps or "15:46" in gps or "15:56" in gps:
        bad.append("an out-of-grid point is present: %r" % [g for g in ("09:14", "15:46", "15:56") if g in gps])
    if "15:31" not in gps or "15:45" not in gps:
        bad.append("15:31/15:45 are NOW in-grid under the union session (GRID-END-1530 would exclude them): %r" % gps[-5:])

    # GRID-FROM-CALL-TIME: compute_grid must be a pure function of day_iso, never of the wall clock at
    # the moment it is called -- two calls for the same day, separated by a real (if tiny) time gap,
    # must be byte-identical. A grid derived from "now" would differ between the two calls whenever
    # the wall clock crosses a boundary the derivation is sensitive to.
    grid_again = rowsmod.compute_grid("2026-11-28")
    if grid_again != grid:
        bad.append("compute_grid('2026-11-28') returned a different result on a second call -- it must be a pure function of day_iso, not of wall-clock call time (GRID-FROM-CALL-TIME)")

    # the X12 clock edges: each stated (t, in_grid, grid_point) must agree with the computed grid.
    for edge in fixtures["X12"]["edges"]:
        t, in_grid = edge["t"], edge["in_grid"]
        hhmm = t[:5]
        present = hhmm in gps
        if present != in_grid:
            bad.append("X12 edge %s: grid membership %s, fixture says %s" % (t, present, in_grid))

    # GRID-IN-UTC: 09:15 IST is 03:45:00+00:00, not 09:15:00+00:00 (which GRID-IN-UTC would produce
    # by forgetting the -5:30 conversion). 15:55 IST is 10:25:00+00:00 (hand: 15:55 - 05:30 = 10:25).
    by_gp = dict(grid)
    if by_gp.get("09:15") != "2026-11-28T03:45:00+00:00":
        bad.append("09:15 IST maps to %r, want 2026-11-28T03:45:00+00:00 (GRID-IN-UTC)" % by_gp.get("09:15"))
    if by_gp.get("15:55") != "2026-11-28T10:25:00+00:00":
        bad.append("15:55 IST maps to %r, want 2026-11-28T10:25:00+00:00" % by_gp.get("15:55"))

    # Behavioural: a full simulated day (sim clock jumps instantly -- no real sleeping) must make
    # exactly one call per grid point, every call at second :30, and stop at 15:55
    # (SECOND-00, TWICE-PER-MIN, GRID-FROM-CALL-TIME, RUNS-PAST-POSTCLOSE).
    dhan = FakeDhanTransport([{"http_status": 200, "body": None}] * G_GRID_POINTS)
    with tmp_out_dir() as out:
        rc = runner.run_day("2026-11-28", dhan=dhan, out=out, clock="sim")
    called_gps = dhan.grid_points_called()
    if len(called_gps) != G_GRID_POINTS:
        bad.append("a simulated day made %d calls, want %d (RUNS-PAST-POSTCLOSE or a missed point)" % (len(called_gps), G_GRID_POINTS))
    if len(set(called_gps)) != len(called_gps):
        bad.append("a grid point was called more than once (TWICE-PER-MIN)")
    bad_seconds = set(dhan.seconds_called()) - {30}
    if bad_seconds:
        bad.append("call(s) at second(s) %r, want only 30 (SECOND-00)" % sorted(bad_seconds))
    if called_gps and called_gps[-1] != "15:55":
        bad.append("last grid point called was %r, want 15:55 (RUNS-PAST-POSTCLOSE)" % called_gps[-1])

    if bad:
        return False, "; ".join(bad[:6])
    return True, "392-point grid exact, every call at second :30, one call per point, stops at 15:55"


def g_gate():
    """futoi-gate (plan sections 6.6, 12, 13 -- 6 mutants: GATE-COPIED, GATE-AFTER-CALL,
    GATE-IGNORES-CLOSURE, GATE-FAILS-CLOSED, GATE-CRED-MISSING-RUNS, IMPORT-BEFORE-ENV).

    core.trading_calendar_gate ALREADY EXISTS and is imported directly here -- that import is itself
    part of what GATE-COPIED catches (if services/futoi inlines its own weekday check instead of
    calling the real gate, this guard's AST scan below fails). No network call is ever made: the two
    behavioural cases monkeypatch a plain function/attribute on the already-imported real module
    (`patched_attr`), never opening a socket.

    ASSUMED API (services/futoi/runner.py or cli.py, not yet written):
        preflight_gate_credential(env) -> bool   (True = present; checked BEFORE importing core.*)
        run_day(day_iso, dhan, out=None, clock="sim", env=None) -> int"""
    try:
        from services.futoi import runner
    except ImportError as exc:
        return False, "ImportError: services.futoi.runner does not exist (%s)" % exc

    import core.trading_calendar_gate as gate_mod

    bad = []
    fixtures = load_fixtures()

    # --- static: the gate is imported and called, and no inline weekday() literal exists anywhere
    # in services/futoi/ (GATE-COPIED). This is driven by source files, so it is meaningful today only
    # once services/futoi/*.py exist -- but it is written now so it runs unchanged then.
    srcs = _futoi_source_files()
    if not srcs:
        bad.append("services/futoi/ has no .py files to scan yet")
    else:
        found_import = found_call = False
        for path in srcs:
            tree, _src = _parse_py(path)
            if _ast_find_import(tree, "core.trading_calendar_gate"):
                found_import = True
            if _ast_find_call(tree, "assert_trading_day_or_exit"):
                found_call = True
            for node in _ast_find_attr_use(tree, "weekday"):
                bad.append("%s:%d calls .weekday() directly (GATE-COPIED)" % (os.path.basename(path), node.lineno))
        if not found_import:
            bad.append("core.trading_calendar_gate is not imported anywhere in services/futoi/")
        if not found_call:
            bad.append("assert_trading_day_or_exit is never called anywhere in services/futoi/")

    # --- X18: a missing/empty gate credential refuses (exit 2) with zero Dhan calls, BEFORE core.*
    # is ever imported (GATE-CRED-MISSING-RUNS).
    for name, env_text in fixtures["X18"]["variants"].items():
        env = dict(line.split("=", 1) for line in env_text.splitlines() if "=" in line)
        present = runner.preflight_gate_credential(env)
        if present:
            bad.append("X18/%s: preflight_gate_credential says present, want False" % name)

    # --- IMPORT-BEFORE-ENV: SUPABASE_* must be in os.environ at the moment core.execution_log is
    # first imported. Uses import_order_probe (a builtins.__import__ wrapper), not a file read.
    env_ok = {"SUPABASE_URL": "https://example.invalid", "SUPABASE_SERVICE_ROLE_KEY": "dummy-not-real"}
    saved = {k: os.environ.pop(k, None) for k in env_ok}
    try:
        with import_order_probe("core.execution_log") as records:
            runner.run_day("2026-11-30", dhan=FakeDhanTransport([]), out=tempfile.mkdtemp(), clock="sim", env=dict(env_ok))
        if not records:
            bad.append("core.execution_log was never imported during run_day (IMPORT-BEFORE-ENV cannot be checked)")
        else:
            snap = records[0]
            missing = [k for k in env_ok if not snap.get(k)]
            if missing:
                bad.append("core.execution_log imported before %s was set in os.environ (IMPORT-BEFORE-ENV)" % missing)
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # --- behavioural, offline: a computed-closed day (the gate's OWN decision) must produce exit 0
    # and zero Dhan calls (GATE-IGNORES-CLOSURE), and a genuine gate error must NOT be read as closed
    # (GATE-FAILS-CLOSED -- a non-200 fake must still let the writer run).
    dhan_closed = FakeDhanTransport([])
    with patched_attr(gate_mod, "assert_trading_day_or_exit", lambda log=None: (_ for _ in ()).throw(SystemExit(0))):
        rc = runner.run_day("2026-11-28", dhan=dhan_closed, out=tempfile.mkdtemp(), clock="sim")
    if rc != 0 or dhan_closed.calls:
        bad.append("a closed-day SystemExit(0) from the gate did not stop with 0 calls (GATE-AFTER-CALL/GATE-IGNORES-CLOSURE): rc=%r calls=%d" % (rc, len(dhan_closed.calls)))

    class _FakeResp:
        status_code = 500
        text = "internal error"

    dhan_failopen = FakeDhanTransport([{"http_status": 200, "body": None}] * G_GRID_POINTS)
    saved_env = {k: os.environ.get(k) for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY")}
    os.environ.setdefault("SUPABASE_URL", "https://example.invalid")
    os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "dummy-not-real")
    try:
        with patched_attr(gate_mod, "requests", types.SimpleNamespace(get=lambda *a, **kw: _FakeResp())):
            rc2 = runner.run_day("2026-11-28", dhan=dhan_failopen, out=tempfile.mkdtemp(), clock="sim")
    finally:
        for k, v in saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    if rc2 != 0 or not dhan_failopen.calls:
        bad.append("a non-200 gate check (fail-open) stopped the writer instead of letting it run (GATE-FAILS-CLOSED)")

    if bad:
        return False, "; ".join(str(b) for b in bad[:6])
    return True, "gate wired by import+call, no inline weekday(); cred-missing refuses before core.*; fail-open preserved"


def g_contracts():
    """futoi-contracts (plan sections 6.2, 12, 13 -- 10 mutants: RESOLVE-EVERY-MINUTE, EXPIRY-GT,
    TODAY-NAIVE, LIMIT-ONE, ORDER-DESC, PAD-TO-THREE, LOT-PER-SYMBOL, LOT-INT-OF-TEXT,
    COUNT-HARDCODED-3, RO-CRED-MODE-UNCHECKED).

    ASSUMED API (services/futoi/contracts.py, not yet written):
        SELECT_COLUMNS: tuple[str, ...]
        resolve_from_rows(rows_by_symbol: dict, today_iso: str) -> dict  # {"NIFTY": [...], ...}
            each resolved row: {"security_id", "expiry_date", "expiry_rank", "lot_size", "segment"}
        read_ro_credential(path) -> str
            # raises contracts.CredentialModeRefused (a named exception class) on a disallowed mode
        CredentialModeRefused(Exception)   # services.futoi.contracts.CredentialModeRefused"""
    try:
        from services.futoi import contracts
    except ImportError as exc:
        return False, "ImportError: services.futoi.contracts does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()

    # columns match the existing resolver's 8 plus LOT_SIZE (plan section 6.2)
    want_cols = {"SECURITY_ID", "DISPLAY_NAME", "INSTRUMENT", "INSTRUMENT_TYPE", "UNDERLYING_SYMBOL",
                 "SM_EXPIRY_DATE", "SEGMENT", "EXCH_ID", "LOT_SIZE"}
    got_cols = set(getattr(contracts, "SELECT_COLUMNS", ()))
    if got_cols != want_cols:
        bad.append("SELECT_COLUMNS %r != expected %r" % (sorted(got_cols), sorted(want_cols)))

    # X3 (roll day, 3 per symbol) -> first-3-by-expiry, ranked 1..3, segment from EXCH_ID not SEGMENT
    x3 = fixtures["X3"]
    resolved3 = contracts.resolve_from_rows(x3["scripmaster_rows"], x3["today_iso"])
    for sym, rows in x3["scripmaster_rows"].items():
        got = resolved3.get(sym, [])
        if len(got) != 3:
            bad.append("X3 %s: resolved %d contracts, want 3 (COUNT-HARDCODED-3/PAD-TO-THREE/LIMIT-ONE)" % (sym, len(got)))
            continue
        want_order = sorted(rows, key=lambda r: r["SM_EXPIRY_DATE"])
        got_ids = [r["security_id"] for r in got]
        want_ids = [w["SECURITY_ID"] for w in want_order]
        if got_ids != want_ids:
            # X3's ids are deliberately NOT monotonic with expiry (e.g. NIFTY 58875,54749,67118), so a
            # rank assigned by sorting security_id instead of expiry date produces a DIFFERENT order
            # here, which is what also makes this the real witness for RANK-BY-SECURITY-ID.
            bad.append("X3 %s: order %r != expiry-ascending %r (ORDER-DESC/EXPIRY-GT/RANK-BY-SECURITY-ID)" % (sym, got_ids, want_ids))
        ranks = [r["expiry_rank"] for r in got]
        if ranks != [1, 2, 3]:
            bad.append("X3 %s: expiry_rank sequence %r != [1,2,3]" % (sym, ranks))
        if got[0]["security_id"] != x3["expect_expiry_rank_1"][sym]:
            bad.append("X3 %s: rank-1 security_id %r != %r" % (sym, got[0]["security_id"], x3["expect_expiry_rank_1"][sym]))
        for raw, resolved_row in zip(want_order, got):
            want_lot = int(float(raw["LOT_SIZE"]))
            if resolved_row.get("lot_size") != want_lot:
                bad.append("X3 %s %s: lot_size %r != %r (LOT-INT-OF-TEXT/LOT-PER-SYMBOL)" % (
                    sym, resolved_row.get("security_id"), resolved_row.get("lot_size"), want_lot))
            want_segment = "NSE_FNO" if raw["EXCH_ID"] == "NSE" else "BSE_FNO"
            if resolved_row.get("segment") != want_segment:
                bad.append("X3 %s %s: segment %r != %r (segment must come from EXCH_ID)" % (
                    sym, resolved_row.get("security_id"), resolved_row.get("segment"), want_segment))

    # X4 (today's live state: 2 per symbol) -> rank 1..2, contracts_resolved == 2, no padding
    x4 = fixtures["X4"]
    resolved4 = contracts.resolve_from_rows(x4["scripmaster_rows"], x4["today_iso"])
    for sym, want_n in x4["contracts_resolved"].items():
        got = resolved4.get(sym, [])
        if len(got) != want_n:
            bad.append("X4 %s: resolved %d contracts, want %d (no substitution/PAD-TO-THREE)" % (sym, len(got), want_n))
        elif [r["expiry_rank"] for r in got] != list(range(1, want_n + 1)):
            bad.append("X4 %s: expiry_rank sequence %r != %r" % (sym, [r["expiry_rank"] for r in got], list(range(1, want_n + 1))))

    # TODAY-NAIVE: SM_EXPIRY_DATE strictly before today must be excluded (EXPIRY-GT would use > not >=,
    # or a naive local date would shift the boundary) -- test the exact boundary with a contract
    # expiring exactly "today".
    boundary_rows = {"NIFTY": [
        {"SECURITY_ID": "1", "SM_EXPIRY_DATE": "2026-11-27", "LOT_SIZE": "65.0", "EXCH_ID": "NSE"},
        {"SECURITY_ID": "2", "SM_EXPIRY_DATE": "2026-11-28", "LOT_SIZE": "65.0", "EXCH_ID": "NSE"},
        {"SECURITY_ID": "3", "SM_EXPIRY_DATE": "2026-11-29", "LOT_SIZE": "65.0", "EXCH_ID": "NSE"},
    ]}
    resolved_b = contracts.resolve_from_rows(boundary_rows, "2026-11-28")
    ids_b = [r["security_id"] for r in resolved_b.get("NIFTY", [])]
    if "1" in ids_b:
        bad.append("an expired contract (2026-11-27 vs today 2026-11-28) was resolved (TODAY-NAIVE/EXPIRY-GT)")
    if "2" not in ids_b:
        bad.append("a contract expiring exactly today (2026-11-28) was excluded, want included (>= not >)")

    # RESOLVE-EVERY-MINUTE: contracts are resolved ONCE per session, not on every grid point.
    # resolve_from_rows itself is a pure function (no session concept), so this is tested at the
    # runner level: a row SOURCE that counts its own calls, driven through a 3-grid-point simulated
    # day, must be called exactly once regardless of how many grid points elapse.
    try:
        from services.futoi import runner
    except ImportError as exc:
        bad.append("services.futoi.runner does not exist, cannot test RESOLVE-EVERY-MINUTE: %s" % exc)
    else:
        resolve_calls = []

        def counting_row_source():
            resolve_calls.append(1)
            return fixtures["X4"]["scripmaster_rows"]

        dhan_3pt = FakeDhanTransport([{"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))}] * 3)
        with tmp_out_dir() as out:
            runner.run_day("2026-11-28", dhan=dhan_3pt, out=out, clock="sim", max_grid_points=3,
                            row_source=counting_row_source)
        if len(resolve_calls) != 1:
            bad.append("the row source was called %d times across 3 grid points, want exactly 1 (RESOLVE-EVERY-MINUTE)" % len(resolve_calls))

    # X19: the read credential file's mode is checked; 0644 refused, 0600/0400 accepted. Refusal must
    # be the NAMED exception contracts.CredentialModeRefused, not merely "some exception" -- catching
    # any Exception would let a wrong-kind crash on an ALLOWED mode (0600/0400) register as a correct
    # refusal (accepted=False happens to equal want_accept=False only for the disallowed mode, but a
    # wrong-type exception on an ALLOWED mode would be mistaken for a legitimate refusal too).
    x19 = fixtures["X19"]
    if not hasattr(contracts, "CredentialModeRefused"):
        bad.append("services.futoi.contracts.CredentialModeRefused does not exist")
    else:
        with tmp_out_dir() as d:
            for mode in x19["modes_to_test"]:
                path = os.path.join(d, "cred_%o" % mode)
                _write_mode(path, x19["content"], mode)
                want_accept = mode in x19["expect_accept"]
                try:
                    contracts.read_ro_credential(path)
                    accepted = True
                except contracts.CredentialModeRefused:
                    accepted = False
                except Exception as exc:  # noqa: BLE001
                    bad.append("X19 mode 0o%o raised %s, want contracts.CredentialModeRefused or no exception (RO-CRED-MODE-UNCHECKED)" % (mode, type(exc).__name__))
                    continue
                if accepted != want_accept:
                    bad.append("X19 mode 0o%o: accepted=%s, want %s (RO-CRED-MODE-UNCHECKED)" % (mode, accepted, want_accept))

    if bad:
        return False, "; ".join(bad[:6])
    return True, "resolver columns/filter/order/rank/lot/segment correct on X3+X4; RO credential mode enforced (X19)"


def g_dhan_creds():
    """futoi-dhan-creds (plan sections 6.5, 12, 13 -- 7 mutants: TOKEN-HELD-FROM-START,
    CRED-FIRST-ASSIGNMENT, CRED-QUOTES-KEPT, CRED-MISSING-DEFAULTS-EMPTY, CRED-INTO-ENVIRON,
    CRED-IN-LOG, CRED-OVERRIDE-IGNORED).

    ASSUMED API (services/futoi/creds.py, not yet written):
        read_dhan_credential(path) -> (client_id: str, token: str)
            # raises creds.CredentialMissing (a named exception class, not a bare Exception) on an
            # absent or commented-out key -- a caller catching "some refusal" has no reliable type to
            # catch it by otherwise, and a KeyError from the wrong bug would pass this check unnoticed.
        CredentialMissing(Exception)   # services.futoi.creds.CredentialMissing
    Reads only the fixture paths this guard writes itself (via MERDIAN_FUTOI_ENGINE_ENV's equivalent
    parameter) -- the real engine .env at /home/ssm-user/meridian-engine/.env is never opened here."""
    try:
        from services.futoi import creds
    except ImportError as exc:
        return False, "ImportError: services.futoi.creds does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()["X16"]["scenarios"]

    with tmp_out_dir() as d:
        # re-read per call (X16): write read_1, read, overwrite with read_2, read again -> different.
        path = os.path.join(d, "engine.env")
        _write_text(path, fixtures["token_changes_between_reads"]["read_1"])
        _cid1, tok1 = creds.read_dhan_credential(path)
        _write_text(path, fixtures["token_changes_between_reads"]["read_2"])
        _cid2, tok2 = creds.read_dhan_credential(path)
        if tok1 == tok2:
            bad.append("the token did not change between two reads of a changed file (TOKEN-HELD-FROM-START)")
        if "token-after-0820-remint" not in tok2:
            bad.append("the second read did not carry the rotated token: %r" % tok2)

        # key absent -> refusal, not a silent empty string (CRED-MISSING-DEFAULTS-EMPTY). Must be the
        # NAMED exception creds.CredentialMissing, not merely "some exception" -- a refusal of the
        # wrong kind (e.g. a bare KeyError from indexing a missing dict key) would otherwise pass this
        # unnoticed, and a caller that means to catch a refusal has no reliable type to catch it by.
        _write_text(path, fixtures["key_absent"])
        if not hasattr(creds, "CredentialMissing"):
            bad.append("services.futoi.creds.CredentialMissing does not exist")
        else:
            try:
                creds.read_dhan_credential(path)
                bad.append("an absent DHAN_API_TOKEN key did not refuse (CRED-MISSING-DEFAULTS-EMPTY)")
            except creds.CredentialMissing:
                pass
            except Exception as exc:  # noqa: BLE001
                bad.append("an absent DHAN_API_TOKEN key raised %s, want creds.CredentialMissing (CRED-MISSING-DEFAULTS-EMPTY)" % type(exc).__name__)

        # duplicated key -> LAST assignment wins (CRED-FIRST-ASSIGNMENT)
        _write_text(path, fixtures["key_duplicated_last_wins"])
        try:
            _cid3, tok3 = creds.read_dhan_credential(path)
        except Exception:
            tok3 = None
            bad.append("key_duplicated_last_wins: read_dhan_credential raised unexpectedly")
        else:
            if tok3 != "new":
                bad.append("duplicated key resolved to %r, want 'new' (CRED-FIRST-ASSIGNMENT)" % tok3)

        # quoted value -> quotes stripped (CRED-QUOTES-KEPT)
        _write_text(path, fixtures["key_quoted"])
        _write_text(path.replace("engine.env", "engine2.env"), "DHAN_CLIENT_ID=abc\n" + fixtures["key_quoted"])
        _cid4, tok4 = creds.read_dhan_credential(path.replace("engine.env", "engine2.env"))
        if tok4 != "quoted-token":
            bad.append("quoted value read as %r, want quotes stripped ('quoted-token') (CRED-QUOTES-KEPT)" % tok4)

        # commented-out line is never read (sanity on the parser, shares the absent-key refusal) --
        # same named-exception requirement as CRED-MISSING-DEFAULTS-EMPTY above.
        _write_text(path, fixtures["key_commented_out"])
        if not hasattr(creds, "CredentialMissing"):
            bad.append("services.futoi.creds.CredentialMissing does not exist")
        else:
            try:
                creds.read_dhan_credential(path)
                bad.append("a commented-out DHAN_API_TOKEN line was read as live (parser bug)")
            except creds.CredentialMissing:
                pass
            except Exception as exc:
                bad.append("a commented-out DHAN_API_TOKEN line raised %s, want creds.CredentialMissing" % type(exc).__name__)

        # CRED-INTO-ENVIRON: os.environ must never gain OR CHANGE a key -- compared by value, not
        # just by key membership, so a mutation that writes to an ALREADY-present key (e.g. the
        # ambient process already defines DHAN_API_TOKEN) is not masked by a before/after key-set
        # that was never going to differ.
        before = dict(os.environ)
        _write_text(path, fixtures["token_changes_between_reads"]["read_1"])
        creds.read_dhan_credential(path)
        after = dict(os.environ)
        changed = {k: (before.get(k), after.get(k)) for k in set(before) | set(after)
                   if before.get(k) != after.get(k)}
        if changed:
            bad.append("read_dhan_credential changed os.environ: %r (CRED-INTO-ENVIRON)" % changed)

        # CRED-IN-LOG: the token value must never appear in an exception's own text when the file is
        # malformed in a way that would plausibly interpolate the raw line.
        _write_text(path, "DHAN_API_TOKEN=super-secret-marker-9f3\nDHAN_CLIENT_ID\n")  # malformed 2nd line
        try:
            creds.read_dhan_credential(path)
        except Exception as exc:  # noqa: BLE001
            if "super-secret-marker-9f3" in str(exc):
                bad.append("the token value leaked into an exception message (CRED-IN-LOG)")

        # CRED-OVERRIDE-IGNORED: the real /home/ssm-user/meridian-engine/.env must never be opened
        # when MERDIAN_FUTOI_ENGINE_ENV names a different path -- tested on the path-resolution
        # function alone, never by actually reading either file.
        if not hasattr(creds, "resolve_engine_env_path"):
            bad.append("services.futoi.creds.resolve_engine_env_path does not exist")
        else:
            override_path = os.path.join(d, "fixture_engine.env")
            resolved = creds.resolve_engine_env_path({"MERDIAN_FUTOI_ENGINE_ENV": override_path})
            if resolved != override_path:
                bad.append("resolve_engine_env_path with the override set returned %r, want the override path %r (CRED-OVERRIDE-IGNORED)" % (resolved, override_path))

    if bad:
        return False, "; ".join(bad[:6])
    return True, "the credential is re-read per call, last-wins, quotes stripped, never in os.environ or a log (X16)"


def g_row():
    """futoi-row (plan sections 6.3, 12, 13 -- 8 mutants: ABSENT-AS-ZERO, OI-DIVIDED-BY-LOT,
    TS-IST-AS-UTC, TS-IS-CAPTURE, LTT-PARSED, LTT-REFORMATTED, SOURCE-BLANK, RANK-BY-SECURITY-ID).

    ASSUMED API (services/futoi/rows.py, not yet written):
        block_to_row(block: dict, symbol, expiry_date, expiry_rank, security_id, lot_size,
                     day_iso, grid_point, captured_at_utc_iso) -> dict
    `day_iso`+`grid_point` (not a pre-computed ts) are passed in deliberately: block_to_row must
    derive `ts` itself (IST minute start -> true UTC), so a defect in THAT derivation is caught here,
    independently of rows.compute_grid's own derivation in futoi-session (GRID-IN-UTC) -- the plan
    names these as two separate mutants (TS-IST-AS-UTC here, GRID-IN-UTC there) precisely because a
    real build could get one right and the other wrong."""
    try:
        from services.futoi import rows as rowsmod
    except ImportError as exc:
        return False, "ImportError: services.futoi.rows does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()
    x1 = json.loads(fixtures["X1"]["raw_text"])
    block = x1["data"]["NSE_FNO"]["58875"]
    meta = dict(symbol="NIFTY", expiry_date="2026-12-29", expiry_rank=1, security_id="58875",
                lot_size=65, day_iso="2026-11-28", grid_point="09:15",
                captured_at_utc_iso="2026-11-28T03:45:30+00:00")
    row = rowsmod.block_to_row(block, **meta)

    if row.get("ts") != "2026-11-28T03:45:00+00:00":
        bad.append("ts = %r for day=2026-11-28, grid_point=09:15, want 2026-11-28T03:45:00+00:00 (TS-IST-AS-UTC)" % row.get("ts"))
    if row.get("captured_at") != meta["captured_at_utc_iso"]:
        bad.append("captured_at = %r, want the response-received instant, not ts (TS-IS-CAPTURE)" % row.get("captured_at"))
    if row.get("captured_at") == row.get("ts"):
        bad.append("captured_at equals ts -- they must be distinct instants (TS-IS-CAPTURE)")
    if row.get("oi") != block["oi"]:
        bad.append("oi stored as %r, want the raw vendor value %r undivided (OI-DIVIDED-BY-LOT)" % (row.get("oi"), block["oi"]))
    if row.get("volume") != block["volume"]:
        bad.append("volume stored as %r, want the raw vendor value %r undivided" % (row.get("volume"), block["volume"]))
    if row.get("last_trade_time_raw") != block["last_trade_time"]:
        bad.append("last_trade_time_raw = %r, want byte-identical to the fixture's %r (LTT-PARSED/LTT-REFORMATTED)" % (
            row.get("last_trade_time_raw"), block["last_trade_time"]))
    if row.get("source") != "dhan:/v2/marketfeed/quote":
        bad.append("source = %r, want the fixed constant 'dhan:/v2/marketfeed/quote' (SOURCE-BLANK)" % row.get("source"))
    # expiry_rank/security_id here are pass-through sanity only -- RANK-BY-SECURITY-ID is a defect in
    # the RESOLVER's rank assignment (services.futoi.contracts), not in block_to_row (which merely
    # threads an already-assigned rank through); its real witness is in g_contracts (X3 order check).
    if row.get("expiry_rank") != 1 or row.get("security_id") != "58875":
        bad.append("rank/security_id are %r/%r, want the passed-through values 1/58875" % (
            row.get("expiry_rank"), row.get("security_id")))

    # X10: a block with 'oi' deleted must store NULL (None), not 0 -- and NULL is typed, not falsy-0.
    x10_block = dict(block)
    del x10_block["oi"]
    row10 = rowsmod.block_to_row(x10_block, **meta)
    if row10.get("oi") is not None:
        bad.append("X10 (oi deleted): row['oi'] = %r, want None (ABSENT-AS-ZERO)" % row10.get("oi"))
    if row10.get("oi") == 0:
        bad.append("X10 (oi deleted): row['oi'] == 0 is indistinguishable from a real zero (ABSENT-AS-ZERO)")

    if bad:
        return False, "; ".join(bad[:6])
    return True, "block_to_row maps ts/captured_at/oi/volume/last_trade_time_raw/source correctly on X1 and X10"


def g_files_first():
    """futoi-files-first (plan sections 6.4, 12, 13 -- 6 mutants: DB-BEFORE-FILE, NO-FSYNC,
    FILE-PER-RUN, COUNT-ONLY-COMPARE, HEADER-DRIFT, ONE-ROW-DROPPED).

    ASSUMED API (services/futoi/runner.py, not yet written):
        run_day(day_iso, dhan, sink_factory=None, out=None, clock="sim", max_grid_points=None,
                on_event=None) -> int
    `on_event(name, grid_point)` is called with ("csv_written", gp) immediately after that grid
    point's CSV append, and ("db_sent", gp) immediately after that grid point's sink.send -- the
    ONLY way a black-box guard can observe write-path ORDER rather than just end-state, so
    DB-BEFORE-FILE has a real witness instead of an end-state proxy."""
    try:
        from services.futoi import runner
    except ImportError as exc:
        return False, "ImportError: services.futoi.runner does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()
    x1 = json.loads(fixtures["X1"]["raw_text"])
    responses = [{"http_status": 200, "body": json.dumps(x1)}] * 3
    dhan = FakeDhanTransport(responses)
    sink = FakeWriteSink()
    events = []

    with tmp_out_dir() as out:
        rc = runner.run_day("2026-11-28", dhan=dhan, sink_factory=lambda: sink, out=out,
                             clock="sim", max_grid_points=3, db_write=True,
                             on_event=lambda name, gp: events.append((name, gp)))
        if rc not in (0, 4):
            bad.append("a 3-point dry/db-write run returned rc=%r" % rc)

        # DB-BEFORE-FILE: for every grid point, the "csv_written" event must precede "db_sent".
        csv_seq = {gp: i for i, (name, gp) in enumerate(events) if name == "csv_written"}
        db_seq = {gp: i for i, (name, gp) in enumerate(events) if name == "db_sent"}
        if not csv_seq or not db_seq:
            bad.append("on_event fired no csv_written/db_sent events (DB-BEFORE-FILE cannot be checked)")
        else:
            for gp in db_seq:
                if gp not in csv_seq or csv_seq[gp] > db_seq[gp]:
                    bad.append("grid point %s: db_sent (seq %s) did not come after csv_written (seq %s) (DB-BEFORE-FILE)" % (
                        gp, db_seq.get(gp), csv_seq.get(gp)))

        # NO-FSYNC: os.fsync must actually be called on futoi_rows.csv's OWN fd during the CSV
        # write -- not merely called somewhere (the heartbeat/counters writer, _atomic_write_json,
        # also fsyncs every grid point, so a count-only check would never notice the CSV writer's
        # own fsync being removed). The fd is still open when fsync fires, so /proc/self/fd/<n>
        # resolves it back to a path.
        fsync_calls = []
        fsync_paths = []
        real_fsync = os.fsync

        def counting_fsync(fd):
            fsync_calls.append(fd)
            try:
                fsync_paths.append(os.readlink("/proc/self/fd/%d" % fd))
            except OSError:
                fsync_paths.append(None)
            return real_fsync(fd)

        with patched_attr(os, "fsync", counting_fsync):
            dhan_fsync = FakeDhanTransport([{"http_status": 200, "body": json.dumps(x1)}])
            runner.run_day("2026-11-29", dhan=dhan_fsync, sink_factory=lambda: FakeWriteSink(),
                            out=out, clock="sim", max_grid_points=1, db_write=True)
        if not fsync_calls:
            bad.append("os.fsync was never called during a CSV write (NO-FSYNC)")
        elif not any(p and p.endswith("futoi_rows.csv") for p in fsync_paths):
            bad.append("os.fsync was called (%r) but never on futoi_rows.csv's own fd (NO-FSYNC)" % fsync_paths)

        csv_path = os.path.join(out, "2026-11-28", "futoi_rows.csv")
        if not os.path.isfile(csv_path):
            bad.append("futoi_rows.csv was not written at the fixed per-day path")
        else:
            with open(csv_path, newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                header = reader.fieldnames
                file_rows = list(reader)
            want_header = ["symbol", "expiry_date", "ts", "expiry_rank", "security_id", "lot_size",
                           "ltp", "oi", "volume", "last_trade_time_raw", "captured_at", "source"]
            if header != want_header:
                bad.append("CSV header %r != expected column order %r (HEADER-DRIFT)" % (header, want_header))

            sent_rows = [r for script_rows in sink.table.rows.values() for r in [script_rows]]
            sent_keys = set((r.get("symbol"), r.get("expiry_date"), r.get("ts")) for r in sent_rows)
            file_keys = set((r.get("symbol"), r.get("expiry_date"), r.get("ts")) for r in file_rows)
            if sent_keys != file_keys:
                missing = file_keys - sent_keys
                extra = sent_keys - file_keys
                # this is a SET comparison, never reducible to a count: see _futoi_selftest's
                # "count-only vs set" case for a concrete swapped-row demonstration that a
                # length-only version of this same line would MISS (COUNT-ONLY-COMPARE).
                bad.append("rows sent != rows in file (ONE-ROW-DROPPED): file-only=%r sink-only=%r" % (
                    list(missing)[:2], list(extra)[:2]))

        # FILE-PER-RUN: a SECOND invocation for the SAME day (simulating a restart) must append to
        # the SAME file, not create a second one -- and the file must then hold the UNION of rows.
        before_rows = len(file_rows) if os.path.isfile(csv_path) else 0
        sink2 = FakeWriteSink(table=sink.table)
        dhan2 = FakeDhanTransport([{"http_status": 200, "body": json.dumps(x1)}])
        runner.run_day("2026-11-28", dhan=dhan2, sink_factory=lambda: sink2, out=out, clock="sim",
                        max_grid_points=1, db_write=True, resume_from="09:18")
        futoi_dir = os.path.join(out, "2026-11-28")
        csv_like_files = [n for n in os.listdir(futoi_dir) if n.startswith("futoi_rows") and n.endswith(".csv")]
        if len(csv_like_files) != 1:
            bad.append("2026-11-28 has %d futoi_rows*.csv files after a second invocation, want 1 (FILE-PER-RUN)" % len(csv_like_files))
        else:
            with open(csv_path, newline="", encoding="utf-8") as fh:
                after_rows = len(list(csv.DictReader(fh)))
            if after_rows <= before_rows:
                bad.append("the second invocation's rows did not append to the existing file (%d rows before, %d after) (FILE-PER-RUN)" % (before_rows, after_rows))

    if bad:
        return False, "; ".join(bad[:6])
    return True, "write-order events, os.fsync, one file per day across invocations, header, and row-set equality all hold"


def g_upsert_only():
    """futoi-upsert-only (plan sections 8.1, 12, 13 -- 8 mutants: D-AS-DELETE, TRUNCATE-IN-TEXT,
    CONFLICT-DO-NOTHING, CONFLICT-KEY-SYMBOL-TS, QUOTE-NOT-DOUBLED, NULL-AS-EMPTY-STRING,
    NO-TRANSACTION, DUP-KEY-SENT).

    ASSUMED API (services/futoi/dbwrite.py, not yet written):
        lit(value, ty, notnull=False) -> str
            # raises dbwrite.LiteralRefused (a named exception class) on a NUL byte -- never a bare
            # Exception, so a caller catching "some refusal" has a reliable type to catch it by.
        LiteralRefused(Exception)   # services.futoi.dbwrite.LiteralRefused
        render_upsert(rows: list[dict]) -> list[str]   # one script per batch
        plan_write(rows: list[dict], model: dict) -> dict with "to_send" and "dup_keys" """
    try:
        from services.futoi import dbwrite
    except ImportError as exc:
        return False, "ImportError: services.futoi.dbwrite does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()

    row = {"symbol": "NIFTY", "expiry_date": "2026-12-29", "ts": "2026-11-28T03:45:00+00:00",
           "expiry_rank": 1, "security_id": "58875", "lot_size": 65, "ltp": None, "oi": 12467325,
           "volume": 3216915, "last_trade_time_raw": None, "captured_at": "2026-11-28T03:45:30+00:00",
           "source": "dhan:/v2/marketfeed/quote"}
    scripts = dbwrite.render_upsert([row])
    joined = "\n".join(scripts)
    stripped = strip_sql_literals(joined)

    if "BEGIN" not in joined or "COMMIT" not in joined:
        bad.append("rendered script has no BEGIN/COMMIT (NO-TRANSACTION)")
    if "ON CONFLICT ON CONSTRAINT futures_oi_1m_pk DO UPDATE" not in joined:
        bad.append("missing 'ON CONFLICT ON CONSTRAINT futures_oi_1m_pk DO UPDATE' (CONFLICT-DO-NOTHING/CONFLICT-KEY-SYMBOL-TS)")
    if WRITE_VERB_RE.search(stripped):
        hit = WRITE_VERB_RE.search(stripped)
        bad.append("a write verb %r appears outside a quoted literal (D-AS-DELETE/TRUNCATE-IN-TEXT)" % hit.group(0))
    # NULL-AS-EMPTY-STRING: direct unit checks on `lit`, not a scan of the rendered script -- a scan
    # for the substring "NULL" cannot tell "both null fields rendered correctly" apart from "only one
    # of two did", since one correct occurrence would still make the substring present.
    if dbwrite.lit(None, "numeric") != "NULL":
        bad.append("lit(None, 'numeric') = %r, want bare NULL (NULL-AS-EMPTY-STRING)" % dbwrite.lit(None, "numeric"))
    if dbwrite.lit("", "text") != "NULL":
        bad.append("lit('', 'text') = %r, want bare NULL (NULL-AS-EMPTY-STRING)" % dbwrite.lit("", "text"))
    if dbwrite.lit(None, "text", notnull=True) != "''::text":
        bad.append("lit(None, 'text', notnull=True) = %r, want ''::text per plan section 8.1 (NULL-AS-EMPTY-STRING)" % dbwrite.lit(None, "text", notnull=True))

    # hostile literals (X14) must round-trip through `lit` with doubled quotes, and the NUL case must
    # be refused rather than rendered.
    for value, ty, _expected in fixtures["X14"]["literal_cases"]:
        rendered = dbwrite.lit(value, ty)
        if "'" in value and value.replace("'", "''") not in rendered:
            bad.append("literal %r not quote-doubled in %r (QUOTE-NOT-DOUBLED)" % (value, rendered))
    nul_value = fixtures["X14"]["nul_case"]["value"]
    if not hasattr(dbwrite, "LiteralRefused"):
        bad.append("services.futoi.dbwrite.LiteralRefused does not exist")
    else:
        try:
            dbwrite.lit(nul_value, "text")
            bad.append("a NUL byte in a literal was NOT refused (X14 nul_case)")
        except dbwrite.LiteralRefused:
            pass
        except Exception as exc:  # noqa: BLE001
            bad.append("a NUL byte in a literal raised %s, want dbwrite.LiteralRefused (X14 nul_case)" % type(exc).__name__)

    # DUP-KEY-SENT: two rows sharing one conflict key inside one write set must be refused BEFORE
    # sending, not caught only by the fake table raising 23505 on a naive insert.
    dup_a = dict(row)
    dup_b = dict(row)  # identical (symbol, expiry_date, ts) -- same PK
    try:
        plan = dbwrite.plan_write([dup_a, dup_b], model={})
    except Exception as exc:  # noqa: BLE001
        bad.append("plan_write raised on a duplicate-key pair instead of returning dup_keys: %s" % exc)
    else:
        if not plan.get("dup_keys"):
            bad.append("plan_write did not flag the duplicate key before sending (DUP-KEY-SENT)")
        # if the refusal were removed, a naive send of both rows to the fake table must raise 23505 --
        # proving the control is non-vacuous (tape's _w2b_selftest precedent).
        t = FakeTable()
        t.insert(dup_a)
        try:
            t.insert(dup_b)
            bad.append("control: FakeTable did not raise on the duplicate pair -- DUP-KEY-SENT would be vacuous")
        except SqlError:
            pass

    if bad:
        return False, "; ".join(bad[:6])
    return True, "upsert shape, no write-verb token, quote-doubling, NUL refusal and dup-key refusal all hold"


def g_startup():
    """futoi-startup (plan sections 8.2, 12, 13 -- 13 mutants: one per R1, R2, R3a, R3b, R4a, R4b,
    R5, R6, R7, R8, R9, R10, plus CHECK-TWO-RUNS).

    ASSUMED API (services/futoi/dbwrite.py, not yet written):
        parse_check(csv_text: str) -> dict
        startup_verdict(parsed: dict, ro_user, run_day: str, local_today: str, redate: bool) -> str|None
    Feeds the parser crafted CSV text matching the shape of plan section 8.2's CHECK_SQL output --
    `role,<name>`, `super,t|f`, `bypassrls,t|f`, `scs,<setting>`, `ist_date,<date>`, and 5
    `priv,futures_oi_1m,<VERB>,t|f` rows -- never a real database."""
    try:
        from services.futoi import dbwrite
    except ImportError as exc:
        return False, "ImportError: services.futoi.dbwrite does not exist (%s)" % exc

    bad = []

    def check_csv(**over):
        base = {"role": "futoi_w", "super": "f", "bypassrls": "f", "scs": "on",
                "ist_date": "2026-11-28",
                "DELETE": "f", "TRUNCATE": "f", "INSERT": "t", "UPDATE": "t", "SELECT": "t"}
        base.update(over)
        lines = ["role,%s,," % base["role"], "super,%s,," % base["super"],
                  "bypassrls,%s,," % base["bypassrls"], "scs,%s,," % base["scs"],
                  "ist_date,%s,," % base["ist_date"]]
        for verb in ("DELETE", "TRUNCATE", "INSERT", "UPDATE", "SELECT"):
            lines.append("priv,futures_oi_1m,%s,%s" % (verb, base[verb]))
        return "\n".join(lines) + "\n"

    cases = [
        ("R1", dict(role="not_futoi_w")),
        # R2 needs role itself CORRECT ("futoi_w", so R1's clause stays clean) with ro_user forced to
        # the SAME string, so only the role==ro_user clause is dirty. The previous version set
        # role="merdian_ro" while ro_user="futoi_w" -- those are UNEQUAL, so R2's own clause was never
        # exercised and the case passed only because R1's clause (role != "futoi_w") fired instead.
        ("R2", dict(role="futoi_w")),
        ("R3a", dict(super="t")),
        ("R3b", dict(bypassrls="t")),
        ("R4a", dict(DELETE="t")),
        ("R4b", dict(TRUNCATE="t")),
        ("R5", dict(INSERT="f")),
        ("R6", dict(UPDATE="f")),
        ("R7", dict(SELECT="f")),
        ("R8", dict(scs="off")),
        ("R9", dict(ist_date="2026-11-27")),
    ]
    for name, overrides in cases:
        parsed = dbwrite.parse_check(check_csv(**overrides))
        ro_user = "merdian_ro" if name != "R2" else "futoi_w"
        reason = dbwrite.startup_verdict(parsed, ro_user, "2026-11-28", "2026-11-28", False)
        if not reason:
            bad.append("%s: startup_verdict returned None (no refusal) for a crafted failure" % name)

    # R10: local date != target, server date correct -- each must fail ALONE (plan departure 11).
    parsed_r10 = dbwrite.parse_check(check_csv())
    reason_r10 = dbwrite.startup_verdict(parsed_r10, "merdian_ro", "2026-11-28", "2026-11-27", False)
    if not reason_r10:
        bad.append("R10: local_today != run_day did not refuse")
    # and the inverse (server date wrong, local date correct) must ALSO refuse independently -- R9.
    parsed_r9_only = dbwrite.parse_check(check_csv(ist_date="2026-11-27"))
    reason_r9_only = dbwrite.startup_verdict(parsed_r9_only, "merdian_ro", "2026-11-28", "2026-11-28", False)
    if not reason_r9_only:
        bad.append("R9: server ist_date != run_day did not refuse even though local_today was correct")

    # the clean case must pass (no refusal) -- the control that makes the 12 above non-vacuous.
    clean = dbwrite.parse_check(check_csv())
    if dbwrite.startup_verdict(clean, "merdian_ro", "2026-11-28", "2026-11-28", False) is not None:
        bad.append("control: a fully clean check CSV was refused (the cases above would be vacuous)")

    # CHECK-TWO-RUNS: the role switch and the counts must come back from ONE query (plan section
    # 8.2) -- never two separate psql invocations, because a fresh connection per invocation (the
    # Supabase-editor-per-execution shape, see2 D.40.1) would see role revert between them. Tested on
    # the actual SQL TEXT the real server will run, not on the parser: dbwrite.CHECK_SQL must be a
    # single UNION ALL chain with exactly one terminating semicolon, not several statements that
    # could be split across runs.
    check_sql = getattr(dbwrite, "CHECK_SQL", None)
    if not check_sql:
        bad.append("services.futoi.dbwrite.CHECK_SQL does not exist (CHECK-TWO-RUNS cannot be checked)")
    else:
        stmt_count = check_sql.strip().rstrip(";").count(";") + 1
        if stmt_count != 1:
            bad.append("CHECK_SQL contains %d top-level statements, want exactly 1 (CHECK-TWO-RUNS)" % stmt_count)
        if "UNION ALL" not in check_sql.upper():
            bad.append("CHECK_SQL is not a single UNION ALL chain (CHECK-TWO-RUNS)")

    # the parser itself must still be pure (a secondary, weaker property: no cross-call pollution).
    p_a = dbwrite.parse_check(check_csv(role="futoi_w"))
    p_b = dbwrite.parse_check(check_csv(role="someone_else"))
    if p_a.get("role") == p_b.get("role"):
        bad.append("parse_check's result for one CSV text was polluted by another call")

    if bad:
        return False, "; ".join(bad[:6])
    return True, "each of R1-R10 refuses alone on a crafted check CSV; a clean CSV passes; parse_check is pure"


def g_errors_dhan():
    """futoi-errors-dhan (plan sections 9.1, 9.1a, 12, 13 -- 15 mutants: THROTTLE-STOPS,
    DH904-NOT-THROTTLE, TIMEOUT-STOPS, NONJSON-AS-EMPTY, NODATA-AS-ZERO-ROWS, TRANSIENT-LATCHES,
    WARN-AT-WRONG-N, WARN-IS-A-STOP, 401-SKIPS, 403-SKIPS, DH901-SKIPS, AUTH-NO-REREAD,
    AUTH-STOPS-ON-FIRST, AUTH-LATCHES, AUTH-CARRIES-TO-NEXT-DAY).

    ASSUMED API (services/futoi/quote_source.py, not yet written):
        classify(http_status: int, body_text: str|None) -> str
        classify_exception(exc: Exception) -> str   # for timeout/connection errors (no HTTP status)
    classify() is the pure classifier; the two-strike day-scoped auth behaviour and the 5-consecutive
    WARNING are properties of the RUNNER session loop, asserted here against services.futoi.runner
    with a sequence of canned Dhan outcomes (X5, X6, X7, X8, X9, X11, X17)."""
    try:
        from services.futoi import quote_source
    except ImportError as exc:
        return False, "ImportError: services.futoi.quote_source does not exist (%s)" % exc
    try:
        from services.futoi import runner
    except ImportError as exc:
        return False, "ImportError: services.futoi.runner does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()

    # the classifier: every class named in section 9.1, with 429 and DH-904 landing on the SAME class.
    cls_429 = quote_source.classify(fixtures["X5"]["http_status"], fixtures["X5"]["body"])
    cls_904 = quote_source.classify(200, fixtures["X7"]["body"])
    if cls_429 != "dhan_throttle" or cls_904 != "dhan_throttle":
        bad.append("429 -> %r, DH-904 -> %r, want both 'dhan_throttle' (DH904-NOT-THROTTLE)" % (cls_429, cls_904))
    if quote_source.classify(200, fixtures["X9"]["body"]) != "dhan_nonjson":
        bad.append("non-JSON body not classified dhan_nonjson (NONJSON-AS-EMPTY)")
    x11_body = dict(json.loads(fixtures["X1"]["raw_text"]))
    del x11_body["data"]
    if quote_source.classify(200, json.dumps(x11_body)) != "dhan_no_data":
        bad.append("a response with no 'data' block not classified dhan_no_data (NODATA-AS-ZERO-ROWS)")
    if quote_source.classify(401, None) != "dhan_auth" or quote_source.classify(403, None) != "dhan_auth":
        bad.append("401/403 not both classified dhan_auth (401-SKIPS/403-SKIPS naming)")
    dh901_body = '{"data": null, "remarks": {"error_code": "DH-901"}}'
    if quote_source.classify(200, dh901_body) != "dhan_auth":
        bad.append("a DH-901 body not classified dhan_auth (DH901-SKIPS)")

    # THROTTLE-STOPS: a SINGLE 429 must not stop the writer -- distinct from the 6x500 test below,
    # which uses a different HTTP status and would not catch a mutant that only mis-stops on 429.
    dhan_429 = FakeDhanTransport([{"http_status": 429, "body": None},
                                   {"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))}])
    with tmp_out_dir() as out:
        runner.run_day("2026-11-28", dhan=dhan_429, out=out, clock="sim", max_grid_points=2)
        if len(dhan_429.calls) != 2:
            bad.append("a single 429 stopped the writer: %d of 2 calls made (THROTTLE-STOPS)" % len(dhan_429.calls))

    # NONJSON-AS-EMPTY / NODATA-AS-ZERO-ROWS: a non-JSON or no-data response at ONE grid point must
    # produce NO row for that point -- not a zero/empty row written to the sink -- while the other
    # (ok) grid points still write their rows normally.
    x11_body = dict(json.loads(fixtures["X1"]["raw_text"]))
    del x11_body["data"]
    sink_nj = FakeWriteSink()
    dhan_nj = FakeDhanTransport([{"http_status": 200, "body": fixtures["X9"]["body"]},
                                  {"http_status": 200, "body": json.dumps(x11_body)},
                                  {"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))}])
    with tmp_out_dir() as out:
        runner.run_day("2026-11-28", dhan=dhan_nj, sink_factory=lambda: sink_nj, out=out, clock="sim",
                        max_grid_points=3, db_write=True)
        rows_written = len(sink_nj.table.rows)
        if rows_written == 0:
            bad.append("no rows were written at all on the 3-point non-JSON/no-data/ok run (cannot distinguish NONJSON-AS-EMPTY/NODATA-AS-ZERO-ROWS)")
        else:
            distinct_ts = set(r.get("ts") for r in sink_nj.table.rows.values())
            if len(distinct_ts) > 1:
                bad.append("rows were written for more than one grid point's worth of ts on a run with 2 bad responses and 1 good one -- a bad response wrote a row (NONJSON-AS-EMPTY/NODATA-AS-ZERO-ROWS)")

    # behavioural: 5 consecutive transient outcomes -> WARNING + heartbeat reason, 6th call STILL made,
    # no latch written, writer keeps running (TRANSIENT-LATCHES, WARN-IS-A-STOP).
    transients = [{"http_status": 500, "body": None}] * 6 + [{"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))}]
    dhan_t = FakeDhanTransport(transients)
    with tmp_out_dir() as out:
        rc = runner.run_day("2026-11-28", dhan=dhan_t, out=out, clock="sim", max_grid_points=7)
        latch_path = os.path.join(out, "FUTOI_WRITE_LATCH.json")
        if os.path.isfile(latch_path):
            bad.append("a run of 6 consecutive transient Dhan faults wrote the cross-day latch (TRANSIENT-LATCHES)")
        if len(dhan_t.calls) != 7:
            bad.append("the writer stopped calling Dhan after transient faults: %d of 7 calls made (WARN-IS-A-STOP)" % len(dhan_t.calls))

    # WARN-AT-WRONG-N: the exact boundary -- 4 consecutive transients must NOT yet carry the warning
    # reason; 5 consecutive must. Two separate short runs isolate the count precisely (the 6-point run
    # above only proves the counter reaches >=5 by the end, which cannot tell "warned at 5" from
    # "warned at 4 or 6" apart).
    def hb_reason(n):
        dhan_n = FakeDhanTransport([{"http_status": 500, "body": None}] * n)
        with tmp_out_dir() as out_n:
            runner.run_day("2026-11-28", dhan=dhan_n, out=out_n, clock="sim", max_grid_points=n)
            hb_path = os.path.join(out_n, "2026-11-28", "heartbeat.json")
            if not os.path.isfile(hb_path):
                return None
            with open(hb_path, encoding="utf-8") as fh:
                return json.load(fh).get("reason")

    if hb_reason(4) == "dhan_transient_run":
        bad.append("heartbeat reason is dhan_transient_run after only 4 consecutive transients, want unset (WARN-AT-WRONG-N)")
    if hb_reason(5) != "dhan_transient_run":
        bad.append("heartbeat reason is not dhan_transient_run after exactly 5 consecutive transients (WARN-AT-WRONG-N)")

    # X17: 401 then 401 stops Dhan for the REST OF THAT DAY ONLY, no latch; 401 then 200 does not stop.
    # AUTH-NO-REREAD needs its OWN witness: `dhan.calls == 2` cannot tell "re-read happened between
    # the two 401s" apart from "it didn't" -- both produce exactly 2 calls before stopping. A
    # cred_reader counter, called once per Dhan attempt per plan section 6.5, does: 2 Dhan calls must
    # mean 2 cred_reader calls, not 1.
    exp17 = fixtures["X17"]["expect"]
    cred_reads = []
    dhan_17a = FakeDhanTransport([{"http_status": 401, "body": None}, {"http_status": 401, "body": None},
                                   {"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))}])
    with tmp_out_dir() as out:
        runner.run_day("2026-11-28", dhan=dhan_17a, out=out, clock="sim", max_grid_points=3,
                        cred_reader=lambda: (cred_reads.append(1), ("abc123", "tok"))[1])
        if len(dhan_17a.calls) != 2:
            bad.append("401 then 401: %d Dhan calls made, want exactly 2 (stop after the 2nd) (AUTH-STOPS-ON-FIRST)" % len(dhan_17a.calls))
        if len(cred_reads) != len(dhan_17a.calls):
            bad.append("%d Dhan calls but %d credential reads -- the credential must be re-read before every call, including the retry (AUTH-NO-REREAD)" % (len(dhan_17a.calls), len(cred_reads)))
        if os.path.isfile(os.path.join(out, "FUTOI_WRITE_LATCH.json")):
            bad.append("401 then 401 wrote the CROSS-DAY latch -- auth stops are day-scoped only (AUTH-LATCHES)")
        # the NEXT day calls again with no write-clear.
        dhan_next_day = FakeDhanTransport([{"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))}])
        runner.run_day("2026-11-29", dhan=dhan_next_day, out=out, clock="sim", max_grid_points=1)
        if not dhan_next_day.calls:
            bad.append("the next trading day made zero Dhan calls after a prior day's auth stop (AUTH-CARRIES-TO-NEXT-DAY)")

    dhan_17b = FakeDhanTransport([{"http_status": 401, "body": None},
                                   {"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))},
                                   {"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))}])
    with tmp_out_dir() as out:
        runner.run_day("2026-11-28", dhan=dhan_17b, out=out, clock="sim", max_grid_points=3)
        if len(dhan_17b.calls) != 3:
            bad.append("401 then 200: the writer stopped early (%d of 3 calls); a single auth blip must not stop the day" % len(dhan_17b.calls))

    # timeout: classified dhan_timeout and treated as transient (TIMEOUT-STOPS). X8's exception is
    # classified through a SEPARATE pure function (not the HTTP-response classifier), so a missing
    # classify_exception is a named failure, not a silently skipped check.
    if not hasattr(quote_source, "classify_exception"):
        bad.append("services.futoi.quote_source.classify_exception does not exist")
    else:
        cls_timeout = quote_source.classify_exception(TimeoutError("simulated"))
        if cls_timeout != "dhan_timeout":
            bad.append("classify_exception(TimeoutError) = %r, want 'dhan_timeout' (TIMEOUT-STOPS)" % cls_timeout)
    dhan_timeout = FakeDhanTransport([TimeoutError("simulated"),
                                       {"http_status": 200, "body": json.dumps(json.loads(fixtures["X1"]["raw_text"]))}])
    with tmp_out_dir() as out:
        runner.run_day("2026-11-28", dhan=dhan_timeout, out=out, clock="sim", max_grid_points=2)
        if len(dhan_timeout.calls) != 2:
            bad.append("a single timeout stopped the writer: %d of 2 calls made (TIMEOUT-STOPS)" % len(dhan_timeout.calls))

    if bad:
        return False, "; ".join(bad[:6])
    return True, "classifier groups 429/DH-904 together; transients warn at 5 and never latch; auth is two-strike and day-scoped (X5-X9,X11,X17)"


def g_errors_db():
    """futoi-errors-db (plan sections 9.2, 12, 13 -- 6 mutants: SKIP-TIER-WIDENED, SKIP-TIER-NARROWED,
    THRESHOLD-OFF-BY-ONE, SKIPS-CUMULATIVE-NOT-CONSECUTIVE, SQLSTATE-NOT-PARSED, CONNECT-NOT-CLASSIFIED).

    ASSUMED API (services/futoi/dbwrite.py, not yet written):
        classify_sqlstate(rc: int, stderr: bytes) -> str"""
    try:
        from services.futoi import dbwrite
    except ImportError as exc:
        return False, "ImportError: services.futoi.dbwrite does not exist (%s)" % exc

    bad = []
    skip_tier = {"57014": "statement_timeout", "55P03": "lock", "40P01": "lock"}
    stop_tier = {"42501": "rls_refused", "53300": "connection_limit", "25P03": "idle_tx_timeout", "23505": "unique"}

    for sqlstate, want_cat in skip_tier.items():
        got = dbwrite.classify_sqlstate(3, b"ERROR:  %s\n" % sqlstate.encode())
        if got != want_cat:
            bad.append("%s classified %r, want %r (SKIP-TIER-NARROWED/SQLSTATE-NOT-PARSED)" % (sqlstate, got, want_cat))
    for sqlstate, want_cat in stop_tier.items():
        got = dbwrite.classify_sqlstate(3, b"ERROR:  %s\n" % sqlstate.encode())
        if got != want_cat:
            bad.append("%s classified %r, want %r (SKIP-TIER-WIDENED/SQLSTATE-NOT-PARSED)" % (sqlstate, got, want_cat))

    # rc 124 (process timeout) -> statement_timeout, with NO SQLSTATE present (SQLSTATE-NOT-PARSED
    # would require one, or fail to recognise rc 124 at all).
    if dbwrite.classify_sqlstate(124, b"") != "statement_timeout":
        bad.append("rc 124 with no SQLSTATE not classified statement_timeout")

    # a connect failure with NO SQLSTATE is classified by TEXT, not left unclassified.
    conn_text = b'FATAL:  too many connections for role "futoi_w"\n'
    if dbwrite.classify_sqlstate(2, conn_text) != "connection_limit":
        bad.append("the exact connection-limit text not classified connection_limit (CONNECT-NOT-CLASSIFIED)")
    if dbwrite.classify_sqlstate(2, b"psql: error: connection to server at ... failed\n") != "connect":
        bad.append("a generic connect failure with no SQLSTATE not classified 'connect'")

    # MAX_CONSECUTIVE_SKIPS_DB boundary: 2 consecutive skip-tier faults continue, the 3rd stops+latches.
    try:
        from services.futoi import runner
    except ImportError as exc:
        return False, "ImportError: services.futoi.runner does not exist (%s)" % exc
    fixtures = load_fixtures()
    ok_body = json.dumps(json.loads(fixtures["X1"]["raw_text"]))

    # 42501 is STOP tier, not skip tier: a SINGLE occurrence must latch and stop the writer, not
    # merely classify to a string -- SKIP-TIER-WIDENED (42501 moved into SKIP_TIER with the SAME
    # category name) would otherwise be invisible to a check that only reads the returned string.
    sink_42501 = FakeWriteSink()
    sink_42501.send = lambda *a, **kw: (_ for _ in ()).throw(SqlError("42501"))
    dhan_42501 = FakeDhanTransport([{"http_status": 200, "body": ok_body}])
    with tmp_out_dir() as out_42501:
        runner.run_day("2026-11-28", dhan=dhan_42501, sink_factory=lambda: sink_42501, out=out_42501,
                        clock="sim", max_grid_points=1, db_write=True)
        if not os.path.isfile(os.path.join(out_42501, "FUTOI_WRITE_LATCH.json")):
            bad.append("a single 42501 (rls_refused, a STOP-tier fault) did not latch+stop on the "
                       "FIRST occurrence -- it is being treated as skip-tier (SKIP-TIER-WIDENED)")

    dhan = FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 5)
    sink = FakeWriteSink()
    sink.send = lambda *a, **kw: (_ for _ in ()).throw(SqlError("57014"))  # every write times out
    with tmp_out_dir() as out:
        runner.run_day("2026-11-28", dhan=dhan, sink_factory=lambda: sink, out=out, clock="sim",
                        max_grid_points=3, db_write=True)
        latch = os.path.join(out, "FUTOI_WRITE_LATCH.json")
        if not os.path.isfile(latch):
            bad.append("3 consecutive 57014s did not write the cross-day latch (THRESHOLD-OFF-BY-ONE/SKIPS-CUMULATIVE-NOT-CONSECUTIVE)")
    sink2 = FakeWriteSink()
    sink2.send = lambda *a, **kw: (_ for _ in ()).throw(SqlError("57014"))
    with tmp_out_dir() as out2:
        dhan2 = FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 2)
        runner.run_day("2026-11-28", dhan=dhan2, sink_factory=lambda: sink2, out=out2, clock="sim",
                        max_grid_points=2, db_write=True)
        if os.path.isfile(os.path.join(out2, "FUTOI_WRITE_LATCH.json")):
            bad.append("only 2 consecutive 57014s already latched (THRESHOLD-OFF-BY-ONE)")

    # SKIPS-CUMULATIVE-NOT-CONSECUTIVE: 2 skips, then an OK (resets the run), then 2 more skips --
    # 4 TOTAL but never more than 2 IN A ROW. A cumulative (not consecutive) counter would reach the
    # threshold of 3 total failures by the fourth grid point and latch; a correct consecutive counter
    # never exceeds 2 and must not latch. The 3-point tests above (all-consecutive) cannot distinguish
    # the two implementations from each other, which is exactly why this interleaved case is needed.
    sink3 = FakeWriteSink()
    fail_then_ok = [True, True, False, True, True]
    call_i = [0]

    def send3(*a, **kw):
        i = call_i[0]
        call_i[0] += 1
        if fail_then_ok[i]:
            raise SqlError("57014")
    sink3.send = send3
    dhan3 = FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 5)
    with tmp_out_dir() as out3:
        runner.run_day("2026-11-28", dhan=dhan3, sink_factory=lambda: sink3, out=out3, clock="sim",
                        max_grid_points=5, db_write=True)
        if os.path.isfile(os.path.join(out3, "FUTOI_WRITE_LATCH.json")):
            bad.append("2 skips, an OK, then 2 more skips (never >2 consecutive, 4 total) latched -- the counter is cumulative, not consecutive (SKIPS-CUMULATIVE-NOT-CONSECUTIVE)")
        if len(dhan3.calls) != 5:
            bad.append("the interleaved-skip run stopped early: %d of 5 Dhan calls made" % len(dhan3.calls))

    # Tier map (G2e item 4, operator-approved change request): for EVERY category plan section 9.2
    # names, drive ONE send failure of that exact category through run_day and assert the tier
    # ACTUALLY taken -- skip tier must survive one occurrence with no latch; stop tier must latch
    # on the first. A category-string check alone (classify_sqlstate_code's return value, tested
    # above) cannot tell "classified correctly, but the wrong tier dict is consulted" apart from
    # "classified and gated correctly" -- this drives it through the real per-grid-point dispatch.
    class _CatError(Exception):
        def __init__(self, category):
            Exception.__init__(self, category)
            self.category = category

    SKIP_CATEGORIES_EXPECTED = ("statement_timeout", "lock", "connect")
    STOP_CATEGORIES_EXPECTED = ("rls_refused", "connection_limit", "idle_tx_timeout", "unique", "other")

    for cat in SKIP_CATEGORIES_EXPECTED:
        sink_tier = FakeWriteSink()
        sink_tier.send = (lambda c: (lambda *a, **kw: (_ for _ in ()).throw(_CatError(c))))(cat)
        dhan_tier = FakeDhanTransport([{"http_status": 200, "body": ok_body}])
        with tmp_out_dir() as out_tier:
            runner.run_day("2026-11-28", dhan=dhan_tier, sink_factory=lambda: sink_tier, out=out_tier,
                            clock="sim", max_grid_points=1, db_write=True)
            if os.path.isfile(os.path.join(out_tier, "FUTOI_WRITE_LATCH.json")):
                bad.append("category %r (declared SKIP tier) latched on a SINGLE occurrence "
                           "(%s-STOPS)" % (cat, cat.upper()))

    for cat in STOP_CATEGORIES_EXPECTED:
        sink_tier = FakeWriteSink()
        sink_tier.send = (lambda c: (lambda *a, **kw: (_ for _ in ()).throw(_CatError(c))))(cat)
        dhan_tier = FakeDhanTransport([{"http_status": 200, "body": ok_body}])
        with tmp_out_dir() as out_tier:
            runner.run_day("2026-11-28", dhan=dhan_tier, sink_factory=lambda: sink_tier, out=out_tier,
                            clock="sim", max_grid_points=1, db_write=True)
            if not os.path.isfile(os.path.join(out_tier, "FUTOI_WRITE_LATCH.json")):
                bad.append("category %r (declared STOP tier) did NOT latch on the first occurrence "
                           "(%s-SKIPS)" % (cat, cat.upper()))

    if bad:
        return False, "; ".join(bad[:6])
    return True, "SQLSTATE split, connect-by-text, the 2-continues/3-stops boundary, and every plan-9.2 category's actual tier all hold"


def g_latch():
    """futoi-latch (plan sections 9.1, 9.4, 12, 13 -- 8 mutants: LATCH-NOT-WRITTEN, LATCH-NOT-ATOMIC,
    LATCH-CORRUPT-OPENS, CLEAR-KEEPS-LATCH, CLEAR-WHILE-ALIVE, LATCH-DAY-SCOPED, CLEAR-STALE-600,
    CHECK-DURING-SESSION).

    ASSUMED API (services/futoi/dbwrite.py, services/futoi/cli.py, not yet written):
        latch_path(out_root, redate=False) -> str
        write_latch(out_root, reason, category, at, day) -> None
        read_latch(out_root, redate=False) -> dict | None   # {"reason": "latch_unreadable", ...} on corruption
        write_clear(out, note, day=None) -> int
        check(out, db_write=True) -> int   # the --check subcommand"""
    try:
        from services.futoi import dbwrite
    except ImportError as exc:
        return False, "ImportError: services.futoi.dbwrite does not exist (%s)" % exc
    try:
        from services.futoi import cli
    except ImportError as exc:
        return False, "ImportError: services.futoi.cli does not exist (%s)" % exc

    bad = []
    with tmp_out_dir() as out:
        lp = dbwrite.latch_path(out)
        # LATCH-NOT-WRITTEN / LATCH-NOT-ATOMIC: a stop writes the latch via a temp file + rename,
        # never a partial file at the real name.
        tmp_names_before = set(os.listdir(out)) if os.path.isdir(out) else set()
        dbwrite.write_latch(out, reason="overrun", category="overrun", at="11:00", day="2026-11-28")
        if not os.path.isfile(lp):
            bad.append("write_latch did not create %s (LATCH-NOT-WRITTEN)" % lp)
        leftover_tmp = [n for n in os.listdir(out) if n.startswith(".") and n.endswith(".tmp")]
        if leftover_tmp:
            bad.append("a .tmp file was left behind after write_latch: %r (LATCH-NOT-ATOMIC)" % leftover_tmp)

        # LATCH-NOT-ATOMIC, the real witness: a crash BETWEEN the temp-file write and the rename
        # must never leave a partially-written file at the FINAL path. Patch os.replace to raise
        # after the temp file is written but before the rename completes, then confirm (a) a .tmp
        # file exists with the NEW content ready to be renamed, and (b) the final path's content is
        # untouched (still the previous, valid latch) -- a direct (non-atomic) write would instead
        # leave the final path with whatever partial bytes made it to disk, or an empty/short file.
        before_bytes = open(lp, "rb").read() if os.path.isfile(lp) else None
        real_replace = os.replace

        def crashing_replace(src, dst):
            raise OSError("simulated crash between write and rename")

        with patched_attr(os, "replace", crashing_replace):
            try:
                dbwrite.write_latch(out, reason="different_reason", category="different_reason",
                                     at="12:00", day="2026-11-28")
            except OSError:
                pass  # the crash is expected to propagate or be caught internally; either is fine here
        after_bytes = open(lp, "rb").read() if os.path.isfile(lp) else None
        if after_bytes != before_bytes:
            bad.append("the final latch file's content changed even though the rename raised -- a partial write reached the real path (LATCH-NOT-ATOMIC)")
        tmp_after_crash = [n for n in os.listdir(out) if n.startswith(".") and n.endswith(".tmp")]
        if not tmp_after_crash:
            bad.append("no .tmp file exists after the simulated crash -- write_latch never wrote to a temp file at all (LATCH-NOT-ATOMIC, trivially true for a direct non-atomic write)")
        for n in tmp_after_crash:
            os.remove(os.path.join(out, n))

        # LATCH-CORRUPT-OPENS: a latch file that is not valid JSON must fail CLOSED (still stopped),
        # not be read as "no latch" and silently allow writes.
        _write_text(lp, "{not valid json")
        if not hasattr(dbwrite, "read_latch"):
            bad.append("services.futoi.dbwrite.read_latch does not exist")
        else:
            reason = dbwrite.read_latch(out)
            if reason is None:
                bad.append("a corrupt latch file read as 'no latch' (LATCH-CORRUPT-OPENS)")
            elif reason.get("reason") != "latch_unreadable":
                bad.append("a corrupt latch file read as reason=%r, want latch_unreadable" % reason.get("reason"))

        # restore a valid latch for the clear tests below
        dbwrite.write_latch(out, reason="overrun", category="overrun", at="11:00", day="2026-11-28")

        # LATCH-DAY-SCOPED, real witness: latch_path(out) called twice with the SAME argument is
        # trivially equal for any pure function regardless of whether it is day-scoped, so that
        # equality alone (the previous version of this check) proves nothing. The actual property --
        # a latch from day A also stops day B -- is tested at the runner level below: a DB stop
        # caused on one day must leave the NEXT day's session making zero Dhan calls too.
        lp2 = dbwrite.latch_path(out)
        if lp2 != lp:
            bad.append("latch_path(out) is not even stable across two calls with identical arguments")
        try:
            from services.futoi import runner as runner_for_latch
        except ImportError as exc:
            bad.append("services.futoi.runner does not exist, cannot test LATCH-DAY-SCOPED (%s)" % exc)
        else:
            sink_a = FakeWriteSink()
            sink_a.send = lambda *a, **kw: (_ for _ in ()).throw(SqlError("57014"))
            dhan_a = FakeDhanTransport([{"http_status": 200, "body": None}] * 3)
            runner_for_latch.run_day("2026-12-01", dhan=dhan_a, sink_factory=lambda: sink_a, out=out,
                                      clock="sim", max_grid_points=3, db_write=True)
            dhan_b = FakeDhanTransport([])
            runner_for_latch.run_day("2026-12-02", dhan=dhan_b, out=out, clock="sim", max_grid_points=1)
            if dhan_b.calls:
                bad.append("day B made %d Dhan call(s) despite day A's latch -- the latch is scoped per day, not root (LATCH-DAY-SCOPED)" % len(dhan_b.calls))

        # CLEAR-WHILE-ALIVE: write-clear refused while a live heartbeat (this process's own pid, fresh
        # updated_utc) exists for today.
        hb_dir = os.path.join(out, "2026-11-28")
        os.makedirs(hb_dir, exist_ok=True)
        _write_text(os.path.join(hb_dir, "heartbeat.json"), json.dumps({
            "state": "cycling", "pid": os.getpid(),
            "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }))
        if not hasattr(cli, "write_clear"):
            bad.append("services.futoi.cli.write_clear does not exist")
        if not hasattr(cli, "check"):
            bad.append("services.futoi.cli.check does not exist")
        if hasattr(cli, "write_clear"):
            rc_alive = cli.write_clear(out, note="g1 test", day="2026-11-28")
            if rc_alive == 0:
                bad.append("write-clear succeeded against a live heartbeat (CLEAR-WHILE-ALIVE)")

        # CHECK-DURING-SESSION: --check refused against a live heartbeat (same 180s bound), in a
        # FRESH out-dir with NO latch -- `out` by this point already carries the latch restored
        # above for the clear tests, so a bare "!= 0" here cannot tell "refused for liveness" (rc 2)
        # apart from "refused because of an unrelated pre-existing latch" (rc 3): removing the
        # liveness check alone would still leave rc=3 from the SECOND clause, reading as a pass.
        if hasattr(cli, "check"):
            with tmp_out_dir() as out_check:
                hb_check_dir = os.path.join(out_check, "2026-11-28")
                os.makedirs(hb_check_dir, exist_ok=True)
                _write_text(os.path.join(hb_check_dir, "heartbeat.json"), json.dumps({
                    "state": "cycling", "pid": os.getpid(),
                    "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                }))
                rc_check = cli.check(out_check, db_write=True)
            if rc_check != 2:
                bad.append("--check against a live heartbeat with NO latch present returned rc=%r, "
                           "want exactly 2 (CHECK-DURING-SESSION)" % rc_check)

        # a STALE heartbeat (dead pid, old updated_utc) must behave the other way on both:
        # CLEAR-STALE-600 (bound left at tape's 600s) is caught by using 181s < real bound 180s.
        _write_text(os.path.join(hb_dir, "heartbeat.json"), json.dumps({
            "state": "cycling", "pid": 999999999,
            "updated_utc": (datetime.now(timezone.utc) - timedelta(seconds=181)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }))
        if hasattr(cli, "write_clear"):
            rc_stale = cli.write_clear(out, note="g1 test", day="2026-11-28")
            if rc_stale != 0:
                bad.append("write-clear refused a 181s-old dead-pid heartbeat (bound must be 180s, not 600: CLEAR-STALE-600)")
            # CLEAR-KEEPS-LATCH: after a successful clear the ROOT latch file must be gone/renamed.
            if rc_stale == 0 and os.path.isfile(lp):
                bad.append("write-clear succeeded but the latch file is still at its original path (CLEAR-KEEPS-LATCH)")

    if bad:
        return False, "; ".join(bad[:6])
    return True, "latch atomicity, corruption-fails-closed, and write-clear/--check liveness (180s bound, X20) all hold"


def g_heartbeat():
    """futoi-heartbeat (plan sections 10, 10.1, 10.1a, 10.1b, 12, 13 -- 21 mutants, the largest guard).
    See the mutant table (plan section 13) for the full list; this body asserts the verdict formula,
    each of the 7 clauses at its boundary, the exit code, the template's RestartPreventExitStatus, and
    the carry-forward's scan/bound/marker-after-read-back order, each against PLANTED counter files
    (never a real database).

    ASSUMED API (services/futoi/runner.py, not yet written):
        compute_verdict(counters: dict, rows_written: int, distinct_ltp: dict,
                        latch_present: bool, sentinel_present: bool,
                        contracts_resolved: dict) -> (passed: bool, reason: str, exit_code: int)
        rows_expected_final(counters: dict) -> int
        scan_carry_forward(out_root, today_iso, lookback_days=30, max_reported=10) -> list[dict]
        run_day(..., ledger_factory=None) -> int
            # ledger_factory(expected_writes=None) -> an ExecutionLog-like object.
            # run_day MUST call ledger_factory(expected_writes={"futures_oi_1m": G*C}), mirroring
            # core.execution_log.ExecutionLog.__init__'s own expected_writes parameter
            # (core/execution_log.py:162) -- the declared figure is a constructor argument, computed
            # once at start-up, never recalculated at exit time."""
    try:
        from services.futoi import runner
    except ImportError as exc:
        return False, "ImportError: services.futoi.runner does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()
    CONTRACTS_OK = {"NIFTY": 2, "SENSEX": 2}

    def verdict(counters, rows_written, distinct_ltp, latch_present=False, sentinel_present=False,
                contracts_resolved=None):
        return runner.compute_verdict(counters, rows_written=rows_written, distinct_ltp=distinct_ltp,
                                       latch_present=latch_present, sentinel_present=sentinel_present,
                                       contracts_resolved=contracts_resolved or CONTRACTS_OK)

    def mk_counters(G=392, C=4, instances=None):
        return {"day": "2026-11-28", "G": G, "C": C, "verdict_written": False,
                "instances": instances or [{"instance_id": str(uuid.uuid4()), "attempted": "f" * 98,
                                             "no_response": "0" * 98, "b": 0, "l": 0}]}

    # the formula itself, on planted counters, must equal the hand-computed figure (shared helper
    # above, rows_expected_final) -- this is the SAME arithmetic the selftest already proved sound.
    counters_clean = mk_counters()
    got_rows_final = runner.rows_expected_final(counters_clean)
    want = rows_expected_final(G=392, C=4, S_dhan=0, M=0, B=0, L=0)
    if got_rows_final != want:
        bad.append("runner.rows_expected_final(clean) = %r, want %r (formula mismatch)" % (got_rows_final, want))

    # clause 1: rows_written == rows_expected_final, as an EQUALITY. VERDICT-USES-GE (clause 1 itself
    # widened to >=) and EXPECTED-AS-FLOOR (the writer falls through to ExecutionLog's own built-in
    # `actual < expected` at-least contract instead of its own exact check, core/execution_log.py:349)
    # produce the IDENTICAL observable here -- an over-write incorrectly passing -- so one case
    # catches both.
    passed, reason, code = verdict(counters_clean, rows_written=want + 1, distinct_ltp={"NIFTY": 10, "SENSEX": 10})
    if passed:
        bad.append("an OVER-write (rows_written = expected+1) PASSED clause 1 (VERDICT-USES-GE/EXPECTED-AS-FLOOR)")
    passed2, _r2, code2 = verdict(counters_clean, rows_written=want, distinct_ltp={"NIFTY": 10, "SENSEX": 10})
    if not passed2:
        bad.append("control: an EXACT match failed clause 1 (the mutant above would be vacuous)")
    if passed2 and code2 != 0:
        bad.append("a passing verdict did not return exit code 0: %r" % code2)

    # the formula ITSELF, independently of any clause: a counters object with S_dhan, M, B and L all
    # simultaneously non-zero, checked against the test-side rows_expected_final (already
    # selftest-proven correct) -- NOT against runner.rows_expected_final's own output fed back into
    # itself, which is what the earlier revision did and could never have caught a wrong formula.
    # This single case is the real witness for all four VERDICT-IGNORES-{SDHAN,BLOCKS,L,M}: each term
    # is independently nonzero, so dropping any ONE of them changes the result.
    c_combo = mk_counters(instances=[{"instance_id": str(uuid.uuid4()),
                                       "attempted": "%098x" % bits_to_int(range(0, 385)),  # 392-385=7 unattempted -> M=7
                                       "no_response": "%098x" % bits_to_int(range(0, 5)),  # 5 of the attempted -> S_dhan=5
                                       "b": 2, "l": 1}])
    got_combo = runner.rows_expected_final(c_combo)
    want_combo = rows_expected_final(G=392, C=4, S_dhan=5, M=7, B=2, L=1)
    if got_combo != want_combo:
        bad.append("runner.rows_expected_final with S_dhan=5,M=7,B=2,L=1 = %r, want %r (VERDICT-IGNORES-SDHAN/VERDICT-IGNORES-BLOCKS/VERDICT-IGNORES-L/VERDICT-IGNORES-M)" % (got_combo, want_combo))

    # clause 2 (S_dhan <= 30): plant 31 no_response bits -> fails; 30 -> passes (VERDICT-SDHAN-AT-31).
    def with_no_response(n_bits):
        bits = bits_to_int(range(n_bits))
        return mk_counters(instances=[{"instance_id": str(uuid.uuid4()), "attempted": "f" * 98,
                                        "no_response": "%0.98x" % bits, "b": 0, "l": 0}])
    c31 = with_no_response(31)
    rows31 = rows_expected_final(G=392, C=4, S_dhan=31, M=0, B=0, L=0)
    p31, _r, _c = verdict(c31, rows_written=rows31, distinct_ltp={"NIFTY": 10, "SENSEX": 10})
    if p31:
        bad.append("S_dhan=31 PASSED clause 2, want fail (MAX_DHAN_SKIPPED_GRID_POINTS=30: VERDICT-SDHAN-AT-31)")
    c30 = with_no_response(30)
    rows30 = rows_expected_final(G=392, C=4, S_dhan=30, M=0, B=0, L=0)
    p30, _r, _c = verdict(c30, rows_written=rows30, distinct_ltp={"NIFTY": 10, "SENSEX": 10})
    if not p30:
        bad.append("S_dhan=30 FAILED clause 2, want pass (the boundary is <=30: VERDICT-SDHAN-AT-31)")

    # clause 3, compute_verdict's own logic: a latch_present=True argument must fail it. This is NOT
    # the STOP-CLAUSE-MEMORY-ONLY witness (see the real, behavioural one below) -- it only proves
    # compute_verdict correctly uses whatever value it is GIVEN.
    p3, r3, _c = verdict(counters_clean, rows_written=want, distinct_ltp={"NIFTY": 10, "SENSEX": 10},
                          latch_present=True, sentinel_present=True)
    if p3 or r3 != "writer_stopped":
        bad.append("a present latch_present=True argument did not fail clause 3 with reason writer_stopped")

    # clause 5 (VERDICT-ONE-SYMBOL-PASSES): one symbol resolving zero contracts must fail the day,
    # even though the OTHER symbol resolved fine and every other input is otherwise clean.
    p5, r5, _c = verdict(counters_clean, rows_written=want, distinct_ltp={"NIFTY": 10, "SENSEX": 10},
                          contracts_resolved={"NIFTY": 2, "SENSEX": 0})
    if p5 or r5 != "symbol_unresolved":
        bad.append("SENSEX resolving 0 contracts (NIFTY resolving 2) PASSED the verdict, want fail with symbol_unresolved (VERDICT-ONE-SYMBOL-PASSES)")
    p5ok, _r, _c = verdict(counters_clean, rows_written=want, distinct_ltp={"NIFTY": 10, "SENSEX": 10},
                            contracts_resolved={"NIFTY": 2, "SENSEX": 2})
    if not p5ok:
        bad.append("control: both symbols resolving >0 contracts failed the verdict (the case above would be vacuous)")

    # clause 6: distinct_ltp supplied as a TABLE-style count, not a tally -- X15's flat far-month leg
    # (distinct=1) must NOT fail the verdict (rank!=1), but a flat RANK-1 leg (distinct=1) MUST fail.
    p6a, _r, _c = verdict(counters_clean, rows_written=want, distinct_ltp={"NIFTY": 10, "SENSEX": 1})
    if p6a:
        bad.append("distinct_ltp=1 on a resolved symbol's rank-1 leg PASSED (MIN_DISTINCT_LTP)")

    # clause 7: M != 0 fails with reason missed_grid_points; M == 0 with everything else clean passes.
    # (VERDICT-M-CLAUSE-REMOVED only -- the formula's own use of M is the c_combo case above, which is
    # why this clause test does NOT also carry the VERDICT-IGNORES-M tag.)
    c_missed = mk_counters(instances=[{"instance_id": str(uuid.uuid4()), "attempted": "0" * 98,
                                        "no_response": "0" * 98, "b": 0, "l": 0}])  # attempted nothing -> M=392
    rows_missed = rows_expected_final(G=392, C=4, S_dhan=0, M=392, B=0, L=0)
    pm, rm, _c = verdict(c_missed, rows_written=rows_missed, distinct_ltp={"NIFTY": 10, "SENSEX": 10})
    if pm or rm != "missed_grid_points":
        bad.append("M=392 did not fail clause 7 with reason missed_grid_points (VERDICT-M-CLAUSE-REMOVED)")

    # exit code: a failing verdict must be 4, never 0 (EXPECTED-AS-FLOOR/VERDICT-NOT-IN-EXIT, if the
    # writer fell through to ExecutionLog.complete()) and never 1 (VERDICT-EXIT-IS-ONE, if it used a
    # hardcoded exit_code=1 instead of 4). Unconditional -- not gated on any earlier case's outcome.
    _p4, _r4, code_fail = verdict(c_missed, rows_written=rows_missed, distinct_ltp={"NIFTY": 10, "SENSEX": 10})
    if code_fail != 4:
        bad.append("a failing verdict returned exit code %r, want 4 (VERDICT-EXIT-IS-ONE/VERDICT-NOT-IN-EXIT)" % code_fail)

    # HB-NOT-WRITTEN / HB-NOT-UPDATED: a real 3-grid-point session must create heartbeat.json and
    # update it at least twice (the per-grid-point field, e.g. grid_point or updated_utc, must change
    # between the first and the last write -- a file written once at start and never touched again
    # would have the SAME content both times).
    ok_body_hb = json.dumps(json.loads(fixtures["X1"]["raw_text"]))
    dhan_hb = FakeDhanTransport([{"http_status": 200, "body": ok_body_hb}] * 3)
    hb_snapshots = []

    def snapshot_hb(name, gp):
        hb_file = os.path.join(hb_out[0], "2026-11-28", "heartbeat.json")
        if os.path.isfile(hb_file):
            with open(hb_file, encoding="utf-8") as fh:
                hb_snapshots.append(fh.read())

    hb_out = [None]
    with tmp_out_dir() as out_hb:
        hb_out[0] = out_hb
        runner.run_day("2026-11-28", dhan=dhan_hb, out=out_hb, clock="sim", max_grid_points=3,
                        on_event=snapshot_hb)
        hb_path = os.path.join(out_hb, "2026-11-28", "heartbeat.json")
        if not os.path.isfile(hb_path):
            bad.append("heartbeat.json was not written during a 3-grid-point session (HB-NOT-WRITTEN)")
        if len(set(hb_snapshots)) < 2:
            bad.append("heartbeat.json's content was identical across grid points (%d distinct snapshots of %d) (HB-NOT-UPDATED)" % (
                len(set(hb_snapshots)), len(hb_snapshots)))

    # LEDGER-ROW-PER-MINUTE: the ledger (ExecutionLog) must be CONSTRUCTED once per session, not once
    # per grid point -- a fake ledger factory counts its own construction calls across 3 grid points.
    ledger_constructions = []

    def ledger_factory(expected_writes=None):
        ledger_constructions.append(1)
        return types.SimpleNamespace(
            record_write=lambda *a, **kw: None, set_symbol=lambda *a, **kw: None,
            set_run_id=lambda *a, **kw: None, exit_with_reason=lambda *a, **kw: kw.get("exit_code", 0),
            complete=lambda *a, **kw: 0,
        )

    dhan_lr = FakeDhanTransport([{"http_status": 200, "body": ok_body_hb}] * 3)
    with tmp_out_dir() as out_lr:
        runner.run_day("2026-11-28", dhan=dhan_lr, out=out_lr, clock="sim", max_grid_points=3,
                        ledger_factory=ledger_factory)
    if len(ledger_constructions) != 1:
        bad.append("the ledger was constructed %d times across 3 grid points, want exactly 1 (LEDGER-ROW-PER-MINUTE)" % len(ledger_constructions))

    # CONTRACT-ADJUSTED-TO-OBSERVED: expected_writes must be declared ONCE, as the ledger_factory
    # CONSTRUCTOR argument -- mirroring core.execution_log.ExecutionLog.__init__'s own expected_writes
    # parameter (core/execution_log.py:162) -- computed from contracts resolved at start-up (G*C,
    # BEFORE any grid point runs), and never silently recalculated to equal whatever was actually
    # written. The fake ledger factory records whatever it was constructed with; a writer that never
    # passes expected_writes to the factory, or that recomputes it from the observed outcome (e.g. a
    # short/failing day), is caught here -- there is no "didn't thread it through" escape, because the
    # factory call itself is the one place the value can arrive.
    expected_writes_seen = []

    def ledger_factory2(expected_writes=None):
        expected_writes_seen.append(expected_writes)
        obj = types.SimpleNamespace()
        obj.record_write = lambda *a, **kw: None
        obj.set_symbol = lambda *a, **kw: None
        obj.set_run_id = lambda *a, **kw: None
        obj.complete = lambda *a, **kw: 0
        obj.exit_with_reason = lambda *a, **kw: kw.get("exit_code", 0)
        return obj

    dhan_ca = FakeDhanTransport([{"http_status": 429, "body": None}] * 3)  # force a short/failing day
    with tmp_out_dir() as out_ca:
        runner.run_day("2026-11-28", dhan=dhan_ca, out=out_ca, clock="sim", max_grid_points=3,
                        ledger_factory=ledger_factory2)
    if not expected_writes_seen or expected_writes_seen[0] is None:
        bad.append("ledger_factory was never called with a non-None expected_writes argument -- "
                    "it must be declared at ledger construction, matching ExecutionLog's own "
                    "constructor parameter, not left absent (CONTRACT-ADJUSTED-TO-OBSERVED)")
    else:
        declared = expected_writes_seen[0].get("futures_oi_1m") if isinstance(expected_writes_seen[0], dict) else None
        if declared != G_GRID_POINTS * 4:
            bad.append("expected_writes declared as %r, want the fixed G*C=%d computed at start-up, not an observed/adjusted value (CONTRACT-ADJUSTED-TO-OBSERVED)" % (
                declared, G_GRID_POINTS * 4))

    # STOP-CLAUSE-MEMORY-ONLY, the real behavioural witness (X25): a DB stop writes the latch in
    # process A; process B (the restart, a SEPARATE Python call, so any in-memory flag is clear) must
    # see clause 3 fail from the FILE alone and make zero further Dhan calls.
    sink_x25 = FakeWriteSink()
    sink_x25.send = lambda *a, **kw: (_ for _ in ()).throw(SqlError("57014"))
    dhan_x25a = FakeDhanTransport([{"http_status": 200, "body": None}] * 3)
    with tmp_out_dir() as out_x25:
        runner.run_day("2026-11-28", dhan=dhan_x25a, sink_factory=lambda: sink_x25, out=out_x25,
                        clock="sim", max_grid_points=3, db_write=True)
        dhan_x25b = FakeDhanTransport([])
        runner.run_day("2026-11-28", dhan=dhan_x25b, out=out_x25, clock="sim", max_grid_points=1,
                        resume_from="09:19")
        if dhan_x25b.calls:
            bad.append("the restarted process (fresh in-memory state, same day) made %d Dhan call(s) despite the on-disk latch from the earlier process (STOP-CLAUSE-MEMORY-ONLY)" % len(dhan_x25b.calls))

    # STOP-CLAUSE-MEMORY-ONLY, the DIRECT witness: run_day's own top-of-function latch check
    # intercepts the X25 case above before _finalize_verdict is ever reached, so that case alone
    # cannot tell "clause 3 reads the file" apart from "an earlier gate already stopped it" -- call
    # _finalize_verdict itself, cold (no prior process, no in-memory state of any kind), against a
    # counters file whose grid is fully attempted and an ON-DISK latch, and require it to fail.
    # G=1, C=0, contracts_resolved={} (empty) so clauses 1/2/5/6/7 are all satisfied TRIVIALLY
    # (rows_expected_final=0 matches the empty sink; the symbol/distinct_ltp loops iterate zero
    # times), isolating clause 3 as the ONLY clause that can fail here -- otherwise clause 1 alone
    # (an empty sink against a 1568-row expectation) would fail the day regardless of latch_present
    # and mask the very thing this mutant is supposed to expose.
    sink_x25c = FakeWriteSink()
    with tmp_out_dir() as out_x25c:
        day_dir_x25c = os.path.join(out_x25c, "2026-11-28")
        os.makedirs(day_dir_x25c, exist_ok=True)
        counters_x25c = {"day": "2026-11-28", "G": 1, "C": 0, "verdict_written": False,
                          "instances": [{"instance_id": str(uuid.uuid4()),
                                          "attempted": "%098x" % runner._bits_to_int([0]),
                                          "no_response": "0" * 98, "b": 0, "l": 0}]}
        counters_path_x25c = os.path.join(day_dir_x25c, "counters.json")
        with open(counters_path_x25c, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(counters_x25c))
        runner.dbwrite.write_latch(out_x25c, reason="57014", category="db_stop", at="11:00", day="2026-11-28")
        code_x25c = runner._finalize_verdict(out_x25c, day_dir_x25c, counters_path_x25c, counters_x25c,
                                              {}, sink_x25c)
        if code_x25c == 0:
            bad.append("_finalize_verdict (called cold, no prior process, no in-memory state at "
                       "all) PASSED despite an on-disk latch (STOP-CLAUSE-MEMORY-ONLY)")

    # ROWS-WRITTEN-FROM-COUNTER: pre-seed the table with a row an internal tally would NOT know
    # about (simulating a prior process's write), then run one grid point. If rows_written for the
    # verdict comes from the TABLE (SELECT count(*)), it sees the pre-seeded row plus the new one; a
    # tally-based implementation would see only the new one and under-report by exactly 1.
    sink_rc = FakeWriteSink()
    sink_rc.table.rows[("NIFTY", "2026-12-29", "2026-11-27T03:40:00+00:00")] = {
        "symbol": "NIFTY", "expiry_date": "2026-12-29", "trading_day": "2026-11-28",
        "ts": "2026-11-27T03:40:00+00:00", "ltp": "99", "expiry_rank": 1,
    }
    dhan_rc = FakeDhanTransport([{"http_status": 200, "body": ok_body_hb}])
    with tmp_out_dir() as out_rc:
        runner.run_day("2026-11-28", dhan=dhan_rc, sink_factory=lambda: sink_rc, out=out_rc,
                        clock="sim", max_grid_points=1, db_write=True)
        hb_rc_path = os.path.join(out_rc, "2026-11-28", "heartbeat.json")
        if not os.path.isfile(hb_rc_path):
            bad.append("heartbeat.json was not written after a single db_write grid point (ROWS-WRITTEN-FROM-COUNTER)")
        else:
            with open(hb_rc_path, encoding="utf-8") as fh:
                hb_rc = json.load(fh)
            if "rows_written" not in hb_rc:
                bad.append("heartbeat.json has no rows_written key (ROWS-WRITTEN-FROM-COUNTER)")
            elif hb_rc["rows_written"] != sink_rc.table.count():
                # equality, not a floor: an implementation that OVER-counts (e.g. double-counts a
                # retry) is just as wrong as one that under-counts, and a `<` comparison would have
                # let an over-count pass silently.
                bad.append("heartbeat rows_written=%r != the table's real count %r -- it must be read from the table (SELECT count(*)), never tallied, under- or over-counted (ROWS-WRITTEN-FROM-COUNTER)" % (
                    hb_rc["rows_written"], sink_rc.table.count()))

    # DISTINCT-LTP-FROM-TALLY: pre-seed the table with SEVERAL distinct historical ltp values for
    # NIFTY rank 1 (simulating a day's earlier movement this short session's own sends never touch),
    # then run one grid point whose OWN sent value is a repeat. A tally-based distinct_ltp (counting
    # only what THIS session sent) would see very few distinct values and could wrongly read as
    # frozen; a table-sourced one sees the historical spread too.
    #
    # OPEN (operator time-box, 2026-11-30): this block is reverted to its 988969e form. It does not
    # reach _finalize_verdict (one grid point never exhausts the 392-point day), so no mutation
    # inside _finalize_verdict's distinct_ltp computation can be observed here -- see
    # g4_survivors.md row 12. Deferred to the first post-live gate; the writer's clause 6 reading
    # the table is independently proven by live-distinct-ltp (the real sink's SQL query), so this
    # is a coverage gap in G1's planted-counters guard, not an unverified behaviour.
    sink_dl = FakeWriteSink()
    for i, px in enumerate(("100", "101", "102", "103", "104", "105")):
        sink_dl.table.rows[("NIFTY", "2026-12-29", "2026-11-28T0%d:00:00+00:00" % (3 + i))] = {
            "symbol": "NIFTY", "expiry_date": "2026-12-29", "trading_day": "2026-11-28",
            "ts": "2026-11-28T0%d:00:00+00:00" % (3 + i), "ltp": px, "expiry_rank": 1,
        }
    if sink_dl.table.distinct_ltp("NIFTY", 1) < 5:
        bad.append("test setup error: the pre-seeded table does not show >=5 distinct ltp values on its own")
    else:
        # the session's OWN send repeats an existing price (102) -- a tally counting only this
        # session's sends would see 1 distinct value and could fail MIN_DISTINCT_LTP; reading the
        # table sees the pre-seeded spread (>=5) and must not.
        x1_repeat = json.loads(fixtures["X1"]["raw_text"])
        x1_repeat["data"]["NSE_FNO"]["58875"]["last_price"] = 102
        dhan_dl = FakeDhanTransport([{"http_status": 200, "body": json.dumps(x1_repeat)}])
        with tmp_out_dir() as out_dl:
            rc_dl = runner.run_day("2026-11-28", dhan=dhan_dl, sink_factory=lambda: sink_dl, out=out_dl,
                                    clock="sim", max_grid_points=1, db_write=True)
            hb_dl_path = os.path.join(out_dl, "2026-11-28", "heartbeat.json")
            ltp_frozen_reason = False
            if os.path.isfile(hb_dl_path):
                with open(hb_dl_path, encoding="utf-8") as fh:
                    ltp_frozen_reason = json.load(fh).get("reason") == "ltp_frozen"
            if ltp_frozen_reason:
                bad.append("a session whose OWN single send repeats an existing price was marked ltp_frozen, even though the table shows >=5 distinct historical values -- distinct_ltp was tallied from this session's sends, not read from the table (DISTINCT-LTP-FROM-TALLY)")

    # the unit template must list 2, 3 AND 4 in RestartPreventExitStatus.
    tmpl_path = os.path.join(ROOT, "docs", "futoi", "futoi-1m.service.template")
    if not os.path.isfile(tmpl_path):
        bad.append("docs/futoi/futoi-1m.service.template does not exist")
    else:
        with open(tmpl_path, encoding="utf-8") as fh:
            tmpl_text = fh.read()
        m = re.search(r"RestartPreventExitStatus\s*=\s*([0-9 ]+)", tmpl_text)
        if not m or set(m.group(1).split()) != {"2", "3", "4"}:
            bad.append("RestartPreventExitStatus is %r, want exactly {2,3,4} (VERDICT-EXIT-RESTARTS)" % (m.group(1) if m else None))

    # carry-forward (X22): the scan predicate, both bounds, and the marker ordering.
    x22 = fixtures["X22"]
    with tmp_out_dir() as out:
        for day, spec in x22["days"].items():
            if day == "unverdicted_count_in_window" or day in ("max_reported_per_startup", "one_day_outside_window_days_old"):
                continue
            d = os.path.join(out, day)
            os.makedirs(d, exist_ok=True)
            if spec.get("counters_json_corrupt"):
                _write_text(os.path.join(d, "counters.json"), "{not valid")
            else:
                body = {"day": day, "verdict_written": spec["verdict_written"]}
                if spec.get("verdict_carried"):
                    body["verdict_carried"] = True
                _write_text(os.path.join(d, "counters.json"), json.dumps(body))
        reported = runner.scan_carry_forward(out, "2026-12-15", lookback_days=30, max_reported=10)
        reported_days = {r["day"] for r in reported}
        if "2026-12-14" not in reported_days:
            bad.append("the genuinely unverdicted day (2026-12-14) was not reported (PRIOR-DAY-VERDICT-SKIPPED)")
        if "2026-12-13" in reported_days:
            bad.append("an already-carried day (2026-12-13, verdict_carried=true) was reported AGAIN (CARRY-REPEATS)")
        # CARRY-REPEATS, the real witness: 2026-12-13 is excluded above because the FIXTURE itself
        # already set verdict_carried=true -- that alone cannot tell "the marker is written after a
        # report" apart from "the marker is never written at all," since both produce the same
        # first-scan result. Scan AGAIN with the same (out, today_iso): 2026-12-14 was reported on
        # the first scan, so a correct marking means it must NOT be reported a second time.
        reported_again = runner.scan_carry_forward(out, "2026-12-15", lookback_days=30, max_reported=10)
        reported_again_days = {r["day"] for r in reported_again}
        if "2026-12-14" in reported_again_days:
            bad.append("2026-12-14 (reported on the FIRST scan) was reported AGAIN on a second scan "
                       "with the same (out, today_iso) -- its carried marker was not written, or not "
                       "written before the read-back (CARRY-REPEATS)")

    if bad:
        return False, "; ".join(bad[:8])
    return True, "verdict formula, all 7 clauses at their boundary, exit code 4, template, and carry-forward scan all hold"


def g_confined():
    """futoi-confined (plan sections 8.1, 12, 13 -- 6 mutants: PW-IN-ARGV, DSN-LEFT-IN-ENV,
    STDERR-RAW, SUBPROCESS-IMPORT, WRITE-SQL-OUTSIDE-MODULE, ENV-ALLOWLIST-WIDENED).

    Static: scans the ACTUAL source of services/futoi/dbwrite.py (once it exists) for a subprocess or
    network import, and scans every OTHER .py file in services/futoi/ for a write-verb string constant
    outside dbwrite.py and ddl.py (plan section 8.1)."""
    try:
        from services.futoi import dbwrite
    except ImportError as exc:
        return False, "ImportError: services.futoi.dbwrite does not exist (%s)" % exc

    bad = []
    dbwrite_path = os.path.join(FUTOI_PKG_DIR, "dbwrite.py")
    NET_MODS = ("socket", "requests", "urllib", "urllib3", "http.client", "aiohttp")
    if os.path.isfile(dbwrite_path):
        tree, _src = _parse_py(dbwrite_path)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                for m_ in names:
                    top = m_.split(".")[0]
                    if top == "subprocess":
                        bad.append("dbwrite.py imports subprocess (SUBPROCESS-IMPORT)")
                    if any(top == x or m_.startswith(x + ".") for x in NET_MODS):
                        bad.append("dbwrite.py imports %s (a network module)" % m_)
    else:
        bad.append("services/futoi/dbwrite.py does not exist to scan")

    for path in _futoi_source_files():
        name = os.path.basename(path)
        if name in ("dbwrite.py", "ddl.py"):
            continue
        tree, _src = _parse_py(path)
        for lineno, s in _source_constants(tree):
            if WRITE_VERB_RE.search(s):
                bad.append("%s:%d names a write verb outside dbwrite.py/ddl.py: %r (WRITE-SQL-OUTSIDE-MODULE)" % (name, lineno, s[:40]))

    # the write env allowlist, DSN-string-leakage and PGPASSWORD-in-argv checks: assumed API
    # dbwrite.w_env(base, parts) -> dict, dbwrite.write_argv(parts) -> list[str]. All three are
    # required to exist -- a missing one is a named failure, never a silently skipped check.
    SECRET_PW = "secret-marker-7q2"
    FULL_DSN = "postgresql://futoi_w:%s@db.example.invalid:5432/postgres" % SECRET_PW
    parts = {"PGUSER": "futoi_w", "PGPASSWORD": SECRET_PW, "PGHOST": "db.example.invalid",
             "PGPORT": "5432", "PGDATABASE": "postgres"}
    if not hasattr(dbwrite, "w_env"):
        bad.append("services.futoi.dbwrite.w_env does not exist")
    else:
        allowed = {"PATH", "LANG", "SystemRoot", "PGHOST", "PGPORT", "PGUSER", "PGPASSWORD",
                   "PGDATABASE", "PGSSLMODE", "PGCONNECT_TIMEOUT", "PGAPPNAME"}
        env = dbwrite.w_env({"PATH": "/bin", "HOME": "/home/x"}, parts)
        extra = set(env) - allowed
        if extra:
            bad.append("write env carries keys outside the allowlist: %r (ENV-ALLOWLIST-WIDENED)" % extra)
        # DSN-LEFT-IN-ENV: the raw DSN string must not appear as a VALUE under any key either --
        # the allowlist check above only catches an unexpected KEY, not the whole connection string
        # stuffed into an already-allowed one (e.g. PGAPPNAME or PGOPTIONS).
        if any(FULL_DSN in str(v) for v in env.values()):
            bad.append("the full DSN string appears as a value in the write env (DSN-LEFT-IN-ENV)")

    if not hasattr(dbwrite, "write_argv"):
        bad.append("services.futoi.dbwrite.write_argv does not exist")
    else:
        argv = dbwrite.write_argv(parts)
        if any(SECRET_PW in str(a) or "PGPASSWORD" in str(a) or FULL_DSN in str(a) for a in argv):
            bad.append("the write password, PGPASSWORD, or the DSN appears in argv %r (PW-IN-ARGV)" % argv)

    # STDERR-RAW: a failed write's stderr must be classified and DROPPED, never echoed verbatim in
    # the category returned to the caller (which could then reach a log or heartbeat).
    if not hasattr(dbwrite, "classify_sqlstate"):
        bad.append("services.futoi.dbwrite.classify_sqlstate does not exist")
    else:
        secret_stderr = b"ERROR:  57014\nDETAIL: password=%s\n" % SECRET_PW.encode()
        classified = dbwrite.classify_sqlstate(3, secret_stderr)
        if SECRET_PW in str(classified):
            bad.append("classify_sqlstate's return value echoes the raw stderr text verbatim (STDERR-RAW)")

    if bad:
        return False, "; ".join(bad[:6])
    return True, "no subprocess/network import in dbwrite.py; no write verb outside dbwrite.py/ddl.py"


def g_restart():
    """futoi-restart (plan sections 10.1, 12, 13 -- 12 mutants: MODEL-FROM-FILES,
    MISSED-NOT-RECORDED, DOUBLE-COUNT, RESUME-REWRITES-DAY, SKIPS-RESET, VERDICT-PER-PROCESS,
    MISSED-NOT-COUNTED, COUNTERS-NOT-PERSISTED, COUNTERS-OVERLAP-UNCHECKED, L-SUMMED-TWICE,
    VERDICT-ORPHANED, VERDICT-ALREADY-WRITTEN-RERUNS).

    ASSUMED API (services/futoi/runner.py, not yet written):
        run_day(day_iso, dhan, sink_factory=None, out=None, clock="sim", max_grid_points=None,
                kill_after=None, db_write=False) -> int
        union_counters(counters: dict) -> dict with keys {A, M, S_dhan, B, L}
    `kill_after` (a grid-point label) simulates a process death: run_day returns as if killed, leaving
    its instance entry persisted (plan section 10.1: "a restart resumes at the next grid point")."""
    try:
        from services.futoi import runner
    except ImportError as exc:
        return False, "ImportError: services.futoi.runner does not exist (%s)" % exc

    bad = []
    fixtures = load_fixtures()
    ok_body = json.dumps(json.loads(fixtures["X1"]["raw_text"]))

    # X21: kill at 11:00, restart at 11:07 -- a 7-point gap. The union must count M=7 for the gap.
    x21 = fixtures["X21"]["base"]
    sink = FakeWriteSink()
    with tmp_out_dir() as out:
        dhan1 = FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 1)
        runner.run_day("2026-11-28", dhan=dhan1, sink_factory=lambda: sink, out=out, clock="sim",
                        db_write=True, kill_after=x21["kill_at"])
        counters_path = os.path.join(out, "2026-11-28", "counters.json")
        if not os.path.isfile(counters_path):
            bad.append("counters.json was not persisted after the first (killed) process (COUNTERS-NOT-PERSISTED)")
        else:
            with open(counters_path, encoding="utf-8") as fh:
                c_after_kill = json.load(fh)
            if len(c_after_kill.get("instances", [])) != 1:
                bad.append("counters.json has %d instances after one kill, want 1" % len(c_after_kill.get("instances", [])))

        dhan2 = FakeDhanTransport([{"http_status": 200, "body": ok_body}] * 400)  # plenty to finish the day
        runner.run_day("2026-11-28", dhan=dhan2, sink_factory=lambda: sink, out=out, clock="sim",
                        db_write=True, resume_from=x21["restart_at"])
        with open(counters_path, encoding="utf-8") as fh:
            c_final = json.load(fh)
        union = runner.union_counters(c_final)
        if union.get("M") != x21["gap_grid_points"]:
            bad.append("M=%r after the restart, want %r (MISSED-NOT-COUNTED/MISSED-NOT-RECORDED)" % (union.get("M"), x21["gap_grid_points"]))
        if len(c_final.get("instances", [])) < 2:
            bad.append("counters.json shows only 1 instance after a restart, want >=2 (RESUME-REWRITES-DAY -- the first instance's record was overwritten, not kept)")

        # invariant 1: the two instances' `attempted` bitmaps must be disjoint.
        atts = [int(i["attempted"], 16) for i in c_final["instances"]]
        if not bits_disjoint(atts):
            bad.append("the two instances' attempted bitmaps overlap (DOUBLE-COUNT)")

        # COUNTERS-NOT-PERSISTED, the clause-1 secondary witness (operator ruling, change 1 audit):
        # the killed instance's ONE row is genuinely in the table (it was sent before the kill), so
        # if its attempted bit were never flushed to counters.json before the kill, rows_expected_final
        # (computed from a file that is missing that bit) would be LOWER than the table's real count
        # by exactly that row -- an inequality, not the file-existence check above, which only catches
        # the file being entirely absent, not a per-grid-point flush that silently lags.
        real_rows = sink.table.count()
        expected_from_file = runner.rows_expected_final(c_final)
        if real_rows != expected_from_file:
            bad.append("the table holds %d row(s) but rows_expected_final from the persisted counters says %d -- the killed instance's grid point was not flushed before the kill (COUNTERS-NOT-PERSISTED)" % (real_rows, expected_from_file))

        # MODEL-FROM-FILES: the model at the SECOND start() must equal what the fake table holds,
        # exactly -- moved INSIDE this tmp_out_dir() block (it was called after the directory had
        # already been deleted on exit; model_matches_table's own fail-open for a missing directory
        # -- "nothing left to contradict table" -- made that call vacuous for every run, mutated or
        # not).
        if not hasattr(runner, "model_matches_table"):
            bad.append("services.futoi.runner.model_matches_table does not exist")
        elif not runner.model_matches_table(out, "2026-11-28", sink.table):
            bad.append("the rebuilt model after restart does not equal the fake table's rows (MODEL-FROM-FILES)")

    # SKIPS-RESET and VERDICT-PER-PROCESS, on PLANTED two-instance counters (not a live kill+restart,
    # so the exact contribution of EACH instance is known independently): instance 1 contributes
    # S_dhan=3 (3 of its own attempted bits are no_response), instance 2 contributes S_dhan=2 over a
    # DISJOINT range of bits. The union's S_dhan must be 5 (3+2), never just instance 2's 2 (which is
    # what "restart resets the counter" or "verdict reads only the last process" would both produce).
    two_inst = {"day": "2026-11-28", "G": 392, "C": 4, "verdict_written": False, "instances": [
        {"instance_id": str(uuid.uuid4()), "attempted": "%098x" % bits_to_int(range(0, 100)),
         "no_response": "%098x" % bits_to_int(range(0, 3)), "b": 0, "l": 0},
        {"instance_id": str(uuid.uuid4()), "attempted": "%098x" % bits_to_int(range(100, 392)),
         "no_response": "%098x" % bits_to_int(range(100, 102)), "b": 0, "l": 1},
    ]}
    union2 = runner.union_counters(two_inst)
    if union2.get("S_dhan") != 5:
        bad.append("two-instance union S_dhan=%r, want 3+2=5 -- a restart must not reset or drop an earlier instance's skip count (SKIPS-RESET)" % union2.get("S_dhan"))
    # No hasattr wrapper here (removed -- it tested "compute_verdict", a name neither call below uses,
    # so a missing rows_expected_final or model_matches_table would have skipped silently rather than
    # failing by name). A genuinely missing function now raises AttributeError, which main()'s
    # per-guard try/except turns into a named FAIL with its traceback -- never a skip.
    rows_exp_2inst = runner.rows_expected_final(two_inst)
    hand_2inst = rows_expected_final(G=392, C=4, S_dhan=5, M=0, B=0, L=1)
    if rows_exp_2inst != hand_2inst:
        bad.append("rows_expected_final on a 2-instance counters object = %r, want %r computed over BOTH instances, not just the last one (VERDICT-PER-PROCESS)" % (rows_exp_2inst, hand_2inst))

    # X23: the three surviving invariants, each individually violated.
    x23 = fixtures["X23"]["cases"]
    overlap = x23["overlapping_attempted"]["instances"]
    overlap_counters = {"day": "2026-11-28", "G": 392, "C": 4, "verdict_written": False, "instances": [
        {"instance_id": str(uuid.uuid4()), "attempted": "%098x" % bits_to_int(i["attempted_bits"]),
         "no_response": "0" * 98, "b": 0, "l": 0} for i in overlap
    ]}
    if not hasattr(runner, "check_invariants"):
        bad.append("services.futoi.runner.check_invariants does not exist")
    else:
        ok1, _why1 = runner.check_invariants(overlap_counters)
        if ok1:
            bad.append("X23 overlapping_attempted did not fail invariant 1 (COUNTERS-OVERLAP-UNCHECKED)")
        subset_case = x23["no_response_not_subset"]["instances"][0]
        subset_counters = {"day": "2026-11-28", "G": 392, "C": 4, "verdict_written": False, "instances": [
            {"instance_id": str(uuid.uuid4()), "attempted": "%098x" % bits_to_int(subset_case["attempted_bits"]),
             "no_response": "%098x" % bits_to_int(subset_case["no_response_bits"]), "b": 0, "l": 0}
        ]}
        ok2, _why2 = runner.check_invariants(subset_counters)
        if ok2:
            bad.append("X23 no_response_not_subset did not fail invariant 2")
        l_case = x23["two_instances_l_nonzero"]["instances"]
        l_counters = {"day": "2026-11-28", "G": 392, "C": 4, "verdict_written": False, "instances": [
            {"instance_id": str(uuid.uuid4()), "attempted": "0" * 98, "no_response": "0" * 98, "l": i["l"]} for i in l_case
        ]}
        ok3, _why3 = runner.check_invariants(l_counters)
        if ok3:
            bad.append("X23 two_instances_l_nonzero did not fail invariant 3 (L-SUMMED-TWICE)")

    # X24: the three ownership states.
    x24 = fixtures["X24"]
    with tmp_out_dir() as out:
        # already-written: a process that starts with verdict_written=True makes ZERO Dhan calls.
        d = os.path.join(out, "2026-11-28")
        os.makedirs(d, exist_ok=True)
        _write_text(os.path.join(d, "counters.json"), json.dumps(
            {"day": "2026-11-28", "G": 392, "C": 4, "verdict_written": True, "instances": []}))
        dhan_aw = FakeDhanTransport([])
        rc_aw = runner.run_day("2026-11-28", dhan=dhan_aw, out=out, clock="sim")
        if dhan_aw.calls:
            bad.append("a process starting with verdict_written=True made a Dhan call (VERDICT-ALREADY-WRITTEN-RERUNS)")
        if rc_aw != 0:
            bad.append("verdict_written=True start returned rc=%r, want 0" % rc_aw)

        # orphan: owner attempts the last grid point (15:55), dies before writing; the NEXT process (no grid left, no
        # verdict) must write the verdict itself with zero further Dhan calls.
        d2 = os.path.join(out, "2026-11-29")
        os.makedirs(d2, exist_ok=True)
        full_attempted = "%098x" % ((1 << G_GRID_POINTS) - 1)
        _write_text(os.path.join(d2, "counters.json"), json.dumps(
            {"day": "2026-11-29", "G": 392, "C": 4, "verdict_written": False,
             "instances": [{"instance_id": str(uuid.uuid4()), "attempted": full_attempted,
                             "no_response": "0" * 98, "b": 0, "l": 0}]}))
        dhan_orphan = FakeDhanTransport([])
        runner.run_day("2026-11-29", dhan=dhan_orphan, out=out, clock="sim")
        if dhan_orphan.calls:
            bad.append("the orphan-recovery process made a Dhan call (should write the verdict only) (VERDICT-ORPHANED)")
        with open(os.path.join(d2, "counters.json"), encoding="utf-8") as fh:
            after_orphan = json.load(fh)
        if not after_orphan.get("verdict_written"):
            bad.append("the orphan-recovery process did not set verdict_written=true (VERDICT-ORPHANED)")

    if bad:
        return False, "; ".join(bad[:8])
    return True, "cross-process counter union, M over the gap, all three invariants, and all three ownership states hold (X21,X23,X24)"


# ------------------------------------------------------------------------------------------- the 2 real guards
def g_unchanged(root=None, exempt=None):
    """futoi-unchanged: section 12. Every file tracked at BASE_SHA, except UNCHANGED_EXEMPT, is
    byte-identical in the working tree. Implementation note (plan deviation, see the session report):
    the plan names `git -c core.autocrlf=false archive` as the export method; this uses `git show
    <ref>:<path>`, which returns the exact blob bytes with no checkout filters applied at all -- at
    least as strict for byte-identity, and the repo carries no autocrlf config that would make the
    two differ. `root` lets the scratch-copy red-first check below reuse this exact function."""
    root = root or ROOT
    exempt = exempt if exempt is not None else UNCHANGED_EXEMPT
    bad = []
    for path in _tracked_files(BASE_SHA):
        if path in exempt:
            continue
        base_bytes = _git_show_bytes(BASE_SHA, path)
        if base_bytes is None:
            continue
        work_path = os.path.join(root, path)
        if not os.path.isfile(work_path):
            bad.append("%s: present at %s, absent here" % (path, BASE_SHA))
            continue
        with open(work_path, "rb") as fh:
            work_bytes = fh.read()
        if work_bytes != base_bytes:
            bad.append(
                "%s: sha256 %s at %s != %s here" % (
                    path,
                    hashlib.sha256(base_bytes).hexdigest()[:12],
                    BASE_SHA,
                    hashlib.sha256(work_bytes).hexdigest()[:12],
                )
            )
    if bad:
        return False, "%d tracked file(s) differ from %s: %s" % (len(bad), BASE_SHA, "; ".join(bad[:5]))
    return True, "every tracked file at %s (except %s) is byte-identical here" % (
        BASE_SHA, ", ".join(sorted(exempt)))


def g_monitor_gap(path=None):
    """futoi-monitor-gap: section 12 / 3.1. Pins the measured fact that the orchestrator monitor's
    hung-run probe is scoped to ORCHESTRATOR_SCRIPT only, so it does not cover
    capture_futures_oi_1m. `path` lets the scratch-copy red-first check below point at a mutated copy."""
    path = path or MONITOR_PATH
    with open(path, "rb") as fh:
        text = fh.read().decode("utf-8-sig")
    if MONITOR_SCRIPT_DEF not in text:
        return False, "ORCHESTRATOR_SCRIPT definition not found or changed in %s" % path
    if MONITOR_HUNG_QUERY not in text:
        return False, (
            "hung-run probe no longer scoped to one script_name in %s "
            "-- the gap this guard pins may have CLOSED; revisit plan section 3.1" % path
        )
    return True, (
        "monitor_orchestrator_health.py still scopes the hung-run probe to ORCHESTRATOR_SCRIPT only "
        "(plan section 3.1): capture_futures_oi_1m is NOT covered by it"
    )


GUARDS = [
    ("futoi-off", g_off),
    ("futoi-session", g_session),
    ("futoi-gate", g_gate),
    ("futoi-contracts", g_contracts),
    ("futoi-dhan-creds", g_dhan_creds),
    ("futoi-monitor-gap", g_monitor_gap),
    ("futoi-row", g_row),
    ("futoi-files-first", g_files_first),
    ("futoi-upsert-only", g_upsert_only),
    ("futoi-startup", g_startup),
    ("futoi-errors-dhan", g_errors_dhan),
    ("futoi-errors-db", g_errors_db),
    ("futoi-latch", g_latch),
    ("futoi-heartbeat", g_heartbeat),
    ("futoi-confined", g_confined),
    ("futoi-restart", g_restart),
    # futoi-unchanged RETIRED 2026-12-28 (engine ruling on PR #170): its job, the Stage 1 branch moving no engine file, ended at merge (#35/#36); on main it fails on other lanes' edits. Record: docs/research/futoi/stage1/futoi_gates_record_2026-11-30.md.
]


# ------------------------------------------------------------------------------------------- scratch-copy red-first evidence
# futoi-unchanged and futoi-monitor-gap are green from the first run. Their red-first evidence is a
# deliberate mutation of a SCRATCH COPY, never of the working tree, per plan section 12.

def _scratch_copy_tree():
    """A scratch copy of the whole repo tree at BASE_SHA, via `git archive`, for the futoi-unchanged
    mutation test. Uses tarfile rather than shelling out to `tar -x`, so no extra binary is assumed."""
    tmp = tempfile.mkdtemp(prefix="futoi_g1_unchanged_")
    r = subprocess.run(
        ["git", "-c", "core.autocrlf=false", "archive", BASE_SHA],
        cwd=ROOT, capture_output=True, timeout=60,
    )
    if r.returncode != 0:
        raise RuntimeError("git archive %s failed: %s" % (BASE_SHA, r.stderr.decode("utf-8", "replace")))
    with tarfile.open(fileobj=io.BytesIO(r.stdout), mode="r:") as tf:
        tf.extractall(tmp)  # noqa: S202 -- trusted source (our own repo at a pinned commit)
    return tmp


def redcheck_unchanged():
    tmp = _scratch_copy_tree()
    try:
        target = os.path.join(tmp, "capture_index_futures_snapshot_local.py")
        with open(target, "ab") as fh:
            fh.write(b"\n# scratch-copy mutation for futoi-unchanged red-first evidence, G1\n")
        ok, msg = g_unchanged(root=tmp)
        return (not ok), msg
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


def redcheck_monitor_gap():
    with open(MONITOR_PATH, "rb") as fh:
        text = fh.read().decode("utf-8-sig")
    mutated = text.replace(
        MONITOR_HUNG_QUERY,
        "script_name=in.({ORCHESTRATOR_SCRIPT},capture_futures_oi_1m)&finished_at=is.null",
    )
    if mutated == text:
        return False, "mutation did not change the text -- MONITOR_HUNG_QUERY anchor did not match"
    fd, tmp_path = tempfile.mkstemp(prefix="futoi_g1_monitor_gap_", suffix=".py")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(mutated.encode("utf-8"))
        ok, msg = g_monitor_gap(path=tmp_path)
        return (not ok), msg
    finally:
        os.remove(tmp_path)


# ------------------------------------------------------------------------------------------- selftest
def _futoi_selftest():
    """Proves every fake and test-side helper above can both fire a finding and recognise a clean
    case, with NO writer present at all -- the same precondition tape's _w2b_selftest exists to
    establish (tests/test_tape_live.py:3432). Each case below is a (name, ok) pair; `ok` must be True
    for the whole selftest to pass."""
    cases = []
    fixtures = load_fixtures()

    # 1. FakeTable: a plain insert twice at the same key raises 23505 (good case: raises).
    t = FakeTable()
    t.insert({"symbol": "NIFTY", "expiry_date": "2026-12-29", "ts": "2026-11-28T03:45:00+00:00",
              "trading_day": "2026-11-28", "ltp": "100", "expiry_rank": 1})
    try:
        t.insert({"symbol": "NIFTY", "expiry_date": "2026-12-29", "ts": "2026-11-28T03:45:00+00:00",
                  "trading_day": "2026-11-28", "ltp": "101", "expiry_rank": 1})
        cases.append(("FakeTable raises 23505 on naive duplicate PK insert", False))
    except SqlError as exc:
        cases.append(("FakeTable raises 23505 on naive duplicate PK insert", exc.sqlstate == "23505"))
    # ... and an upsert=True call to the same key does NOT raise (clean case).
    try:
        t.insert({"symbol": "NIFTY", "expiry_date": "2026-12-29", "ts": "2026-11-28T03:45:00+00:00",
                  "trading_day": "2026-11-28", "ltp": "102", "expiry_rank": 1}, upsert=True)
        cases.append(("FakeTable upsert=True does not raise on the same key", True))
    except SqlError:
        cases.append(("FakeTable upsert=True does not raise on the same key", False))
    cases.append(("FakeTable.count() reflects one row after upsert", t.count() == 1))

    # 2. FakeDhanTransport: returns canned responses in order; raises once exhausted.
    dhan = FakeDhanTransport([{"http_status": 200}, {"http_status": fixtures["X5"]["http_status"]}])
    r1 = dhan.call({"NSE_FNO": [58875]})
    r2 = dhan.call({"NSE_FNO": [58875]})
    cases.append(("FakeDhanTransport returns canned responses in call order", r1["http_status"] == 200 and r2["http_status"] == 429))
    cases.append(("FakeDhanTransport records every call made", len(dhan.calls) == 2))
    try:
        dhan.call({})
        cases.append(("FakeDhanTransport raises once responses are exhausted", False))
    except AssertionError:
        cases.append(("FakeDhanTransport raises once responses are exhausted", True))

    # 3. bits_disjoint: X23's overlap case must be caught; a clean disjoint pair must pass.
    overlap_case = fixtures["X23"]["cases"]["overlapping_attempted"]["instances"]
    overlap_bitmaps = [bits_to_int(i["attempted_bits"]) for i in overlap_case]
    cases.append(("bits_disjoint FLAGS X23's planted overlap", bits_disjoint(overlap_bitmaps) is False))
    clean_bitmaps = [bits_to_int([0, 1, 2]), bits_to_int([3, 4, 5])]
    cases.append(("bits_disjoint PASSES a genuinely disjoint pair", bits_disjoint(clean_bitmaps) is True))

    # 4. no_response_subset: X23's not-a-subset case must be caught; a clean subset must pass.
    sub_case = fixtures["X23"]["cases"]["no_response_not_subset"]["instances"][0]
    bad_attempted = bits_to_int(sub_case["attempted_bits"])
    bad_no_resp = bits_to_int(sub_case["no_response_bits"])
    cases.append(("no_response_subset FLAGS X23's planted non-subset", no_response_subset(bad_attempted, bad_no_resp) is False))
    cases.append(("no_response_subset PASSES a genuine subset", no_response_subset(bits_to_int([0, 1, 2]), bits_to_int([1])) is True))

    # 5. at_most_one_l_nonzero: X23's two-nonzero case must be caught; a clean single-owner case must pass.
    l_case = fixtures["X23"]["cases"]["two_instances_l_nonzero"]["instances"]
    bad_ls = [i["l"] for i in l_case]
    cases.append(("at_most_one_l_nonzero FLAGS X23's planted double owner", at_most_one_l_nonzero(bad_ls) is False))
    cases.append(("at_most_one_l_nonzero PASSES a single owner", at_most_one_l_nonzero([0, 3]) is True))

    # 6. rows_expected_final: the plan's own worked clean-day figure (section 10, M2: C=4) must match,
    # and the formula must actually use every term (a wrong formula with the same clean-day inputs
    # would still match by coincidence, so also check a case where S_dhan/M/B/L are each nonzero).
    # G2f: hand, not assumed -- clean = (392-0-0)*4-0-0 = 1568; perturbed = (392-3-7)*4-2-1 =
    # 382*4-3 = 1525 (both recomputed by hand against the NEW G=392, per rule 0; the pre-G2f
    # figures were 1508 and 1465, derived from G=377).
    clean = rows_expected_final(G=392, C=4, S_dhan=0, M=0, B=0, L=0)
    cases.append(("rows_expected_final matches the plan's clean-day figure (1568)",
                  clean == fixtures["X4"]["rows_expected_final_clean_day"] == 1568))
    perturbed = rows_expected_final(G=392, C=4, S_dhan=3, M=7, B=2, L=1)
    hand = (392 - 3 - 7) * 4 - 2 - 1
    cases.append(("rows_expected_final matches a hand-computed perturbed case", perturbed == hand == 1525))

    # 7. popcount against a known bitmap.
    cases.append(("popcount(0b1011) == 3", popcount(0b1011) == 3))
    cases.append(("popcount of a hex bitmap matches a manual count",
                  popcount("ff") == 8 and popcount("00") == 0))

    # 8. COUNT-ONLY-COMPARE (futoi-files-first): a concrete swapped-row case where the sent-set and
    # the file-set have the SAME cardinality but DIFFERENT membership. The real guard (g_files_first)
    # compares these as sets (`sent_keys != file_keys`); this demonstrates that a count-only version
    # of that exact comparison (`len(sent_keys) != len(file_keys)`) would MISS the swap, which is
    # precisely what the COUNT-ONLY-COMPARE mutant exploits.
    sent_keys_demo = {("NIFTY", "2026-12-29", "2026-11-28T03:45:00+00:00"),
                      ("NIFTY", "2026-12-29", "2026-11-28T03:46:00+00:00")}
    file_keys_demo = {("NIFTY", "2026-12-29", "2026-11-28T03:45:00+00:00"),
                      ("NIFTY", "2026-12-29", "2026-11-28T03:47:00+00:00")}  # one row swapped, same count
    cases.append(("the set comparison DETECTS a same-count swapped row",
                  (sent_keys_demo != file_keys_demo) is True))
    cases.append(("a count-only comparison of the SAME two sets would have MISSED the swap (the defect COUNT-ONLY-COMPARE exploits)",
                  len(sent_keys_demo) == len(file_keys_demo)))

    # 9. DIGEST-NOT-COMPARED (futoi-unchanged): a WEAKENED guard that only checks file EXISTENCE
    # (never byte content) must MISS the exact byte-level mutation that redcheck_unchanged() plants,
    # while the REAL g_unchanged (already proven by that redcheck, above/below in main()) catches it.
    # This demonstrates what removing the byte-comparison line would do, without actually mutating
    # this file (which is tests/futoi_1m_mutants.py's job at a later gate).
    def weak_g_unchanged_existence_only(root):
        for path in _tracked_files(BASE_SHA):
            if path in UNCHANGED_EXEMPT:
                continue
            if _git_show_bytes(BASE_SHA, path) is None:
                continue
            if not os.path.isfile(os.path.join(root, path)):
                return False
        return True  # never compares content

    tmp_digest = _scratch_copy_tree()
    try:
        target = os.path.join(tmp_digest, "capture_index_futures_snapshot_local.py")
        with open(target, "ab") as fh:
            fh.write(b"\n# DIGEST-NOT-COMPARED demonstration mutation\n")
        weak_result = weak_g_unchanged_existence_only(tmp_digest)
        real_result, _msg = g_unchanged(root=tmp_digest)
        cases.append(("a content mutation is MISSED by an existence-only comparison (demonstrates DIGEST-NOT-COMPARED)",
                      weak_result is True))
        cases.append(("the SAME mutation IS caught by the real byte-comparing g_unchanged",
                      real_result is False))
    finally:
        shutil.rmtree(tmp_digest, ignore_errors=True)

    # 10. MONITOR-SCOPE-UNCHECKED (futoi-monitor-gap): a WEAKENED guard that checks only
    # MONITOR_SCRIPT_DEF (never MONITOR_HUNG_QUERY) must MISS a widened hung-probe filter that the
    # real g_monitor_gap catches -- using the SAME mutated text redcheck_monitor_gap() builds.
    with open(MONITOR_PATH, "rb") as fh:
        monitor_text = fh.read().decode("utf-8-sig")
    monitor_widened = monitor_text.replace(
        MONITOR_HUNG_QUERY, "script_name=in.({ORCHESTRATOR_SCRIPT},capture_futures_oi_1m)&finished_at=is.null")

    def weak_g_monitor_gap(text):
        return MONITOR_SCRIPT_DEF in text  # never checks MONITOR_HUNG_QUERY

    cases.append(("a widened hung-probe filter is MISSED by a SCRIPT_DEF-only check (demonstrates MONITOR-SCOPE-UNCHECKED)",
                  weak_g_monitor_gap(monitor_widened) is True))
    fd_mw, tmp_mw_path = tempfile.mkstemp(prefix="futoi_g1_digest10_", suffix=".py")
    try:
        with os.fdopen(fd_mw, "wb") as fh:
            fh.write(monitor_widened.encode("utf-8"))
        real_mw_result, _msg = g_monitor_gap(path=tmp_mw_path)
        cases.append(("the SAME widened filter IS caught by the real g_monitor_gap (and MONITOR-ASSUMES-COVERED -- a guard that asserted coverage regardless -- is this same case, proven by redcheck_monitor_gap() in main())",
                      real_mw_result is False))
    finally:
        os.remove(tmp_mw_path)

    bad = [name for name, ok in cases if not ok]
    if bad:
        return False, "%d/%d selftest cases failed: %s" % (len(bad), len(cases), "; ".join(bad[:5]))
    return True, "%d/%d selftest cases passed (fakes and helpers can both fire and clear)" % (len(cases), len(cases))


# ------------------------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true", help="run only _futoi_selftest")
    a = ap.parse_args(argv)

    if a.selftest:
        ok, msg = _futoi_selftest()
        print("SELFTEST %s  %s" % ("PASS" if ok else "FAIL", msg))
        return 0 if ok else 1

    ok_n = 0
    for name, fn in GUARDS:
        try:
            ok, msg = fn()
        except Exception as exc:  # noqa: BLE001 - a crash is a FAIL with its traceback, never a skip
            ok, msg = False, "%s: %s\n%s" % (type(exc).__name__, exc, traceback.format_exc()[-1200:])
        ok_n += ok
        print("GUARD %-20s %s  %s" % (name, "PASS" if ok else "FAIL", msg))

    print("FUTOI GUARDS %s (%d/%d)" % ("PASS" if ok_n == len(GUARDS) else "FAIL", ok_n, len(GUARDS)))

    print()
    for name, fn in (("futoi-unchanged", redcheck_unchanged), ("futoi-monitor-gap", redcheck_monitor_gap)):
        try:
            caught, msg = fn()
        except Exception as exc:  # noqa: BLE001
            caught, msg = False, "%s: %s" % (type(exc).__name__, exc)
        print("REDCHECK %-20s %s  %s" % (name, "MUTATION CAUGHT" if caught else "MUTATION MISSED", msg))

    print()
    ok, msg = _futoi_selftest()
    print("SELFTEST %s  %s" % ("PASS" if ok else "FAIL", msg))

    return 0 if ok_n == len(GUARDS) else 1


if __name__ == "__main__":
    sys.exit(main())
