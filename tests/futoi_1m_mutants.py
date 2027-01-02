#!/usr/bin/env python3
"""FOI Stage 1 mutant harness (docs/research/futoi/stage1/futoi_stage1_writer_plan.md section 13;
docs/research/futoi/stage1/plan_addendum_g2bcd.md for the live-file delta and the harness-scope
correction). Same shape as the tape precedent (origin/tape/live-l2:tests/tape_live_mutants.py): copy,
patch one exact string, run the named guard, require FAIL (exit 1). Departs from that precedent on
cost: instead of copying the whole repo per mutant, this copies ONLY services/futoi/ and docs/futoi/
into a per-mutant temp root and installs that copy into sys.modules AHEAD of the worktree, so
`services.futoi.*` resolves to the mutated copy while core/, tests/ and everything else are read
straight from the worktree. The worktree's services/futoi is never written to.

Mutant TARGETS are services/futoi/*.py and docs/futoi/futoi-1m.service.template, and nothing else.
Two of the plan's 17 G1 guards -- futoi-unchanged (TOUCH-EXISTING, DIGEST-NOT-COMPARED) and
futoi-monitor-gap (MONITOR-SCOPE-UNCHECKED, MONITOR-ASSUMES-COVERED) -- patch files OUTSIDE that
scope (capture_index_futures_snapshot_local.py, monitor_orchestrator_health.py) and are therefore
NOT in this harness at all: both are the two guards the plan already calls "green from the first
minute" whose red-first evidence is a scratch-copy edit, proven instead by tests/test_futoi_1m.py's
own _futoi_selftest(), which main() already runs unconditionally. See the addendum for the count.

Three guards read real files by path rather than through `import services.futoi.*`, so the driver
subprocess (below) monkeypatches the imported test module's own globals AFTER import, never editing
either frozen file: `FUTOI_PKG_DIR` (tests/test_futoi_1m.py, read by futoi-confined's source scan and
futoi-gate's GATE-COPIED static scan) always points at the mutated copy; `ROOT` (tests/test_futoi_1m.py)
is repointed only for futoi-heartbeat (VERDICT-EXIT-RESTARTS reads docs/futoi/futoi-1m.service.template
via ROOT); `ROOT` (tests/test_futoi_1m_live.py) is repointed only for live-no-secrets (HARDCODED-SECRET
reads services/futoi/live.py via ROOT). live-entry's own guard spawns a REAL subprocess at a hardcoded
cwd=ROOT with no PYTHONPATH -- the one case a global-variable patch from outside cannot reach, so
tests/test_futoi_1m_live.py (not G1-frozen; see the addendum) was given one line: `cwd=ROOT` ->
`cwd=os.environ.get("FUTOI_MUTANT_ROOT", ROOT)`, and this harness sets that env var for every run.

  python3 tests/futoi_1m_mutants.py [--repeat N] [--only NAME] [-j 1|2] [--anchor-check]

G3 prints "ANCHORS <n_mutants> / <n_guards> / <n_bad> bad" and exits non-zero if n_bad > 0, without
running any guard. The default run (no --anchor-check) applies each mutant, runs its guard in a fresh
python3 subprocess under RLIMIT_AS=700000 KiB with a 120s timeout, and requires exit 1 (CAUGHT); a
timeout or crash also counts as caught (listed separately). Every guard's CONTROL (an unmutated copy)
runs once per repeat and must exit 0. Last line: "MUTANTS PASS (<c>/<n> caught x<N>, <k> skipped
(<names>), <g>/<g> controls x<N>)" or FAIL. Exit 0 / 1.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUTOI_DIR = os.path.join(REPO, "services", "futoi")
DOCS_FUTOI_DIR = os.path.join(REPO, "docs", "futoi")
COPY_REL = ["services/futoi", "docs/futoi"]

CLI = "services/futoi/cli.py"
RUNNER = "services/futoi/runner.py"
CONTRACTS = "services/futoi/contracts.py"
CREDS = "services/futoi/creds.py"
ROWS = "services/futoi/rows.py"
DBWRITE = "services/futoi/dbwrite.py"
DDL = "services/futoi/ddl.py"
QUOTE = "services/futoi/quote_source.py"
EOD = "services/futoi/eod.py"
EOD_DDL = "services/futoi/eod_ddl.py"
LIVE = "services/futoi/live.py"
TEMPLATE = "docs/futoi/futoi-1m.service.template"

GUARD_MODULE = {
    # 15 G1 guards (test_futoi_1m.py) -- futoi-unchanged and futoi-monitor-gap deliberately absent.
    "futoi-off": "tests.test_futoi_1m", "futoi-session": "tests.test_futoi_1m",
    "futoi-gate": "tests.test_futoi_1m", "futoi-contracts": "tests.test_futoi_1m",
    "futoi-dhan-creds": "tests.test_futoi_1m", "futoi-row": "tests.test_futoi_1m",
    "futoi-files-first": "tests.test_futoi_1m", "futoi-upsert-only": "tests.test_futoi_1m",
    "futoi-startup": "tests.test_futoi_1m", "futoi-errors-dhan": "tests.test_futoi_1m",
    "futoi-errors-db": "tests.test_futoi_1m", "futoi-latch": "tests.test_futoi_1m",
    "futoi-heartbeat": "tests.test_futoi_1m", "futoi-confined": "tests.test_futoi_1m",
    "futoi-restart": "tests.test_futoi_1m",
    # 18 live guards (test_futoi_1m_live.py)
    "live-entry": "tests.test_futoi_1m_live", "live-check-dispatch": "tests.test_futoi_1m_live",
    "live-clock": "tests.test_futoi_1m_live", "live-dhan": "tests.test_futoi_1m_live",
    "live-sink": "tests.test_futoi_1m_live", "live-distinct-ltp": "tests.test_futoi_1m_live",
    "live-scripmaster": "tests.test_futoi_1m_live", "live-rss": "tests.test_futoi_1m_live",
    "live-restart-catchup": "tests.test_futoi_1m_live", "live-startup-check": "tests.test_futoi_1m_live",
    "live-gate-env": "tests.test_futoi_1m_live", "live-scripmaster-failure": "tests.test_futoi_1m_live",
    "live-scripmaster-expired": "tests.test_futoi_1m_live", "live-orphan-verdict": "tests.test_futoi_1m_live",
    "live-verdict-read": "tests.test_futoi_1m_live",
    "live-verdict-read-fail-keeps-day-open": "tests.test_futoi_1m_live",
    "live-ledger-lifecycle": "tests.test_futoi_1m_live", "live-no-secrets": "tests.test_futoi_1m_live",
    "live-dsn-decode": "tests.test_futoi_1m_live", "live-connect-skip": "tests.test_futoi_1m_live",
    "live-verdict-in-heartbeat": "tests.test_futoi_1m_live", "live-refusal-ledger": "tests.test_futoi_1m_live",
    "live-heartbeat-rss": "tests.test_futoi_1m_live",
    # G2f item 8: grid-to-15:45 / per-contract-expiry-schedule guards (test_futoi_1m_live.py)
    "live-grid-schedule": "tests.test_futoi_1m_live",
    # E4: the end-of-day OI loader (tests/test_futoi_eod.py, not frozen)
    "eod-parse-values": "tests.test_futoi_eod", "eod-exclusions": "tests.test_futoi_eod",
    "eod-refusals": "tests.test_futoi_eod", "eod-not-published": "tests.test_futoi_eod",
    "eod-today-noop": "tests.test_futoi_eod", "eod-final-after": "tests.test_futoi_eod",
    "eod-pw-in-argv": "tests.test_futoi_eod", "eod-upsert-shape": "tests.test_futoi_eod",
    "eod-ledger-lifecycle": "tests.test_futoi_eod", "eod-holiday-noop": "tests.test_futoi_eod",
    "eod-explicit-casts": "tests.test_futoi_eod", "eod-write-failure-handled": "tests.test_futoi_eod",
    # R5-B: the eod ledger label (cli.py) and the verdict heartbeat's own expected figure (runner.py).
    # eod-ledger-nothing-written is deliberately absent: it asserts behaviour this round does NOT
    # change, so no mutant names it; its discrimination control is what makes it a check, and the
    # mutants for the other three are what prove the label can read differently at all.
    "eod-ledger-partial": "tests.test_futoi_eod", "eod-ledger-dryrun": "tests.test_futoi_eod",
    "eod-ledger-final-partial": "tests.test_futoi_eod",
    "verdict-hb-expected": "tests.test_futoi_1m_live",
    # MR-FOI5 engine ruling 3: Dhan no-response count and IST times in the verdict heartbeat.
    "verdict-hb-no-response": "tests.test_futoi_1m_live",
    # engine ruling 2 Jan 2027: failure class per unanswered point, one retry within the minute
    "verdict-hb-failure-class": "tests.test_futoi_1m_live",
    "quote-retry-timing": "tests.test_futoi_1m_live",
}

# guards needing a monkeypatched module global beyond the always-on FUTOI_PKG_DIR redirect, because
# they read a real file by path rather than through `import services.futoi.*` (see module docstring).
ROOT_REDIRECT_GUARDS = {"futoi-heartbeat", "live-no-secrets"}

SKIP = {
    # OPEN (operator time-box, 2026-11-30; g4_survivors.md row 12): the guard's X15-extended case
    # never exhausts the 377-point grid, so it never reaches _finalize_verdict at all -- no
    # mutation inside it can be observed by this specific guard. Deferred to the first post-live
    # gate; the writer's clause 6 reading the table is independently proven by live-distinct-ltp.
    "DISTINCT-LTP-FROM-TALLY": (True, "OPEN/deferred -- futoi-heartbeat's X15 case never reaches "
                                 "_finalize_verdict (one grid point of 377); see g4_survivors.md row 12"),
}  # name -> (condition, reason). Otherwise empty: see the addendum -- the X14 NUL case in
   # futoi-upsert-only calls dbwrite.lit() directly, with no csv layer to pre-empt it on
   # Python < 3.11 the way tape's analogous mutant needed skipping; nothing here is skipped
   # by construction, not by measurement (rule 0).

# (name, guard, target_rel_path, old, new) -- each `old` must match exactly once in its target.
MUTANTS = [
    # ---------------------------------------------------------------------------- futoi-off (cli.py), 5
    ("OFF-ENABLED-IGNORED", "futoi-off", CLI,
     '        if env.get(ENABLED_ENV) != "1":\n'
     '            return 0  # requirement 1: unset or anything but "1" is OFF, exit 0 before any Dhan call\n',
     ''),
    ("OFF-ENABLED-AFTER-CALL", "futoi-off", CLI,
     'if env.get(ENABLED_ENV) != "1":', 'if env.get(ENABLED_ENV) == "1":'),
    ("OFF-DSN-KEPT", "futoi-off", CLI,
     '        dsn = env.pop(W_DSN_ENV, None)\n', '        dsn = env.get(W_DSN_ENV, None)\n'),
    # OFF-WRITES needs BOTH gates gone: cli.py's `sink_factory if db_write else None` AND
    # runner.py's own `if (db_write and sink_factory)` are independent, redundant checks of the
    # same condition -- removing either alone leaves the other intact and the mutant is masked
    # (measured: each single-gate variant MISSES, in isolation and under -j 2). A two-file,
    # two-substitution mutant (`rel` is a list of (path, old, new) instead of one triple; `old`/
    # `new` below are unused placeholders).
    ("OFF-WRITES", "futoi-off", [
        (CLI, 'sink_factory=sink_factory if db_write else None, out=args.out,',
              'sink_factory=sink_factory, out=args.out,'),
        (RUNNER, '    sink = sink_factory() if (db_write and sink_factory) else None\n',
                 '    sink = sink_factory() if sink_factory else None\n'),
    ], None, None),
    ("OFF-DRYRUN-SENDS", "futoi-off", CLI,
     '        db_write = bool(args.db_write and dsn)\n', '        db_write = True\n'),

    # ---------------------------------------------------------------------------- futoi-session (rows.py), 9
    ("START-ONE-EARLY", "futoi-session", ROWS,
     '    start = base.replace(hour=9, minute=15)\n', '    start = base.replace(hour=9, minute=14)\n'),
    ("END-ONE-LATE", "futoi-session", ROWS,
     '    extra = _hhmm(base, POST_CLOSE_POINT)\n',
     '    extra = _hhmm(base, POST_CLOSE_POINT) + timedelta(minutes=1)\n'),
    ("MISS-POSTCLOSE", "futoi-session", ROWS,
     '    extra = _hhmm(base, POST_CLOSE_POINT)\n'
     '    points.append((extra.strftime("%H:%M"), _to_utc_iso(extra)))\n'
     '    return tuple(points)\n',
     '    return tuple(points)\n'),
    ("SECOND-00", "futoi-session", ROWS, 'GRID_SECOND = 30\n', 'GRID_SECOND = 0\n'),
    ("TWICE-PER-MIN", "futoi-session", ROWS,
     '        points.append((cur.strftime("%H:%M"), _to_utc_iso(cur)))\n'
     '        cur += timedelta(minutes=1)\n',
     '        points.append((cur.strftime("%H:%M"), _to_utc_iso(cur)))\n'
     '        points.append((cur.strftime("%H:%M"), _to_utc_iso(cur)))\n'
     '        cur += timedelta(minutes=1)\n'),
    ("GRID-FROM-CALL-TIME", "futoi-session", ROWS,
     '    extra = _hhmm(base, POST_CLOSE_POINT)\n',
     '    extra = _hhmm(base, POST_CLOSE_POINT) + timedelta(microseconds=(datetime.now().microsecond or 1))\n'),
    ("GRID-IN-UTC", "futoi-session", ROWS,
     '    utc_dt = (naive_ist_dt - _IST_OFFSET).replace(tzinfo=timezone.utc)\n',
     '    utc_dt = naive_ist_dt.replace(tzinfo=timezone.utc)\n'),
    ("RUNS-PAST-POSTCLOSE", "futoi-session", ROWS,
     '    extra = _hhmm(base, POST_CLOSE_POINT)\n'
     '    points.append((extra.strftime("%H:%M"), _to_utc_iso(extra)))\n'
     '    return tuple(points)\n',
     '    extra = _hhmm(base, POST_CLOSE_POINT)\n'
     '    points.append((extra.strftime("%H:%M"), _to_utc_iso(extra)))\n'
     '    extra2 = extra + timedelta(minutes=1)\n'
     '    points.append((extra2.strftime("%H:%M"), _to_utc_iso(extra2)))\n'
     '    return tuple(points)\n'),
    ("GRID-END-1530", "futoi-session", ROWS,
     '    end = _hhmm(base, SESSION_END)\n', '    end = _hhmm(base, EXPIRY_SESSION_END)\n'),

    # ---------------------------------------------------------------------------- futoi-gate (runner.py), 6
    ("GATE-COPIED", "futoi-gate", RUNNER,
     '    import core.trading_calendar_gate as _gate_mod\n',
     '    if __import__("datetime").datetime.now().weekday() >= 5:\n        pass\n'
     '    import core.trading_calendar_gate as _gate_mod\n'),
    ("GATE-AFTER-CALL", "futoi-gate", RUNNER,
     '    except SystemExit as exc:\n        return exc.code if exc.code is not None else 0\n',
     '    except SystemExit as exc:\n        pass\n'),
    ("GATE-IGNORES-CLOSURE", "futoi-gate", RUNNER,
     '    try:\n        _gate_mod.assert_trading_day_or_exit(ledger)\n'
     '    except SystemExit as exc:\n        return exc.code if exc.code is not None else 0\n',
     '    pass\n'),
    # GATE-FAILS-CLOSED: N/A (C, code-cannot-have-it) -- see g4_survivors.md #2. The gate's own
    # fail-open on a genuine error happens INSIDE core/trading_calendar_gate.py, which never raises
    # on that path; there is no exception for any services/futoi wrapper to mis-catch.
    ("GATE-CRED-MISSING-RUNS", "futoi-gate", RUNNER,
     '    return bool(env.get("SUPABASE_URL")) and bool(env.get("SUPABASE_SERVICE_ROLE_KEY"))\n',
     '    return True\n'),
    # Re-targeted (G2e, env-setting moved ahead of the contract read for item 2): removing the
    # EARLY env-setting block entirely means nothing sets SUPABASE_* before core.execution_log's
    # explicit import further down (there is no later copy to fall back on any more), so the
    # import-order probe sees it missing -- the same observable as the original swap.
    # Re-targeted (G2e: env-setting moved ahead of the contract read for item 2, so the old
    # swap-the-two-blocks construction no longer applies -- there is no later copy to swap WITH
    # any more). Removing the EARLY env-setting block entirely means nothing sets SUPABASE_* at
    # all before core.execution_log's explicit import further down, so the import-order probe
    # sees it missing -- the same observable the original swap produced.
    ("IMPORT-BEFORE-ENV", "futoi-gate", RUNNER,
     '    if env is not None:\n'
     '        for key in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):\n'
     '            if key in env:\n'
     '                os.environ[key] = env[key]\n'
     '\n    if clock == "real" and clock_impl is None:\n',
     '    if clock == "real" and clock_impl is None:\n'),

    # ---------------------------------------------------------------------------- futoi-contracts, 10
    ("RESOLVE-EVERY-MINUTE", "futoi-contracts", RUNNER,
     '    try:\n        scripmaster_rows = row_source()\n'
     '    except Exception as exc:  # noqa: BLE001 -- a read failure is a named refusal, not a crash\n',
     '    try:\n        scripmaster_rows = row_source()\n        scripmaster_rows = row_source()\n'
     '    except Exception as exc:  # noqa: BLE001 -- a read failure is a named refusal, not a crash\n'),
    ("EXPIRY-GT", "futoi-contracts", CONTRACTS,
     '        eligible = [r for r in rows if r["SM_EXPIRY_DATE"] >= today_iso]\n',
     '        eligible = [r for r in rows if r["SM_EXPIRY_DATE"] > today_iso]\n'),
    ("TODAY-NAIVE", "futoi-contracts", CONTRACTS,
     '    out = {}\n    for symbol, rows in (rows_by_symbol or {}).items():\n',
     '    out = {}\n    today_iso = today_iso[:7]  # TODAY-NAIVE demonstration\n'
     '    for symbol, rows in (rows_by_symbol or {}).items():\n'),
    ("LIMIT-ONE", "futoi-contracts", CONTRACTS,
     '        for i, r in enumerate(eligible[:3], start=1):\n',
     '        for i, r in enumerate(eligible[:1], start=1):\n'),
    ("ORDER-DESC", "futoi-contracts", CONTRACTS,
     '        eligible.sort(key=lambda r: r["SM_EXPIRY_DATE"])\n',
     '        eligible.sort(key=lambda r: r["SM_EXPIRY_DATE"], reverse=True)\n'),
    ("PAD-TO-THREE", "futoi-contracts", CONTRACTS,
     '        out[symbol] = resolved\n',
     '        while len(resolved) < 3 and resolved:\n            resolved.append(dict(resolved[-1]))\n'
     '        out[symbol] = resolved\n'),
    ("LOT-PER-SYMBOL", "futoi-contracts", CONTRACTS,
     '                "lot_size": int(float(r["LOT_SIZE"])),\n',
     '                "lot_size": int(float(eligible[0]["LOT_SIZE"])),\n'),
    ("LOT-INT-OF-TEXT", "futoi-contracts", CONTRACTS,
     '"lot_size": int(float(r["LOT_SIZE"])),', '"lot_size": int(r["LOT_SIZE"]),'),
    # COUNT-HARDCODED-3: force the resolved COUNT to 3 regardless of how many were actually
    # eligible -- distinct from PAD-TO-THREE (which duplicates the last REAL entry) and from
    # LIMIT-ONE/ORDER-DESC, by padding with a literal, data-independent placeholder. Caught on X4
    # (today's live state, 2 eligible per symbol): resolved becomes length 3, X4 expects exactly 2.
    ("COUNT-HARDCODED-3", "futoi-contracts", CONTRACTS,
     '        out[symbol] = resolved\n',
     '        while len(resolved) < 3:\n'
     '            resolved.append({"security_id": "FORCED", "expiry_date": today_iso,\n'
     '                              "expiry_rank": len(resolved) + 1, "lot_size": 1,\n'
     '                              "segment": "NSE_FNO"})\n'
     '        resolved = resolved[:3]\n'
     '        out[symbol] = resolved\n'),
    ("RO-CRED-MODE-UNCHECKED", "futoi-contracts", CONTRACTS,
     '    mode = stat.S_IMODE(os.stat(path).st_mode)\n'
     '    if mode not in _ALLOWED_MODES:\n'
     '        raise CredentialModeRefused(\n'
     '            "refusing to read %s: mode 0o%o is not 600/400" % (path, mode))\n',
     '    pass\n'),
    # RANK-BY-SECURITY-ID (named under g_row's docstring) is caught by g_contracts, per the test
    # file's own comment at that assertion -- see futoi-row below for the full explanation.
    ("RANK-BY-SECURITY-ID", "futoi-contracts", CONTRACTS,
     '        for i, r in enumerate(eligible[:3], start=1):\n            segment',
     '        for i, r in enumerate(sorted(eligible[:3], key=lambda r: r["SECURITY_ID"]), start=1):\n            segment'),

    # ---------------------------------------------------------------------------- futoi-dhan-creds, 7
    ("TOKEN-HELD-FROM-START", "futoi-dhan-creds", CREDS,
     'def read_dhan_credential(path):\n'
     '    """(client_id, token). Raises CredentialMissing if DHAN_API_TOKEN is absent."""\n'
     '    parsed = _parse_env_file(path)\n'
     '    token = parsed.get("DHAN_API_TOKEN")\n'
     '    if token is None:\n'
     '        raise CredentialMissing("DHAN_API_TOKEN missing from %s" % path)\n'
     '    return parsed.get("DHAN_CLIENT_ID"), token\n',
     '_CACHE = {}\n\n\n'
     'def read_dhan_credential(path):\n'
     '    """(client_id, token). Raises CredentialMissing if DHAN_API_TOKEN is absent."""\n'
     '    if path in _CACHE:\n        return _CACHE[path]\n'
     '    parsed = _parse_env_file(path)\n'
     '    token = parsed.get("DHAN_API_TOKEN")\n'
     '    if token is None:\n'
     '        raise CredentialMissing("DHAN_API_TOKEN missing from %s" % path)\n'
     '    result = (parsed.get("DHAN_CLIENT_ID"), token)\n'
     '    _CACHE[path] = result\n'
     '    return result\n'),
    ("CRED-FIRST-ASSIGNMENT", "futoi-dhan-creds", CREDS,
     '            out[key] = value\n', '            if key not in out:\n                out[key] = value\n'),
    ("CRED-QUOTES-KEPT", "futoi-dhan-creds", CREDS,
     '            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\'", \'"\'):\n'
     '                value = value[1:-1]\n',
     '            pass\n'),
    ("CRED-MISSING-DEFAULTS-EMPTY", "futoi-dhan-creds", CREDS,
     '    token = parsed.get("DHAN_API_TOKEN")\n'
     '    if token is None:\n'
     '        raise CredentialMissing("DHAN_API_TOKEN missing from %s" % path)\n',
     '    token = parsed.get("DHAN_API_TOKEN", "")\n'),
    # Original construction restored (operator ruling, g4_survivors.md #5): the guard now compares
    # dict(os.environ) by VALUE, not just the key set, so the original key name is fine.
    ("CRED-INTO-ENVIRON", "futoi-dhan-creds", CREDS,
     '    return parsed.get("DHAN_CLIENT_ID"), token\n',
     '    import os as _os\n    _os.environ["DHAN_API_TOKEN"] = token\n'
     '    return parsed.get("DHAN_CLIENT_ID"), token\n'),
    ("CRED-IN-LOG", "futoi-dhan-creds", CREDS,
     '            if "=" not in line:\n                continue\n',
     '            if "=" not in line:\n'
     '                raise CredentialMissing("malformed line %r, parsed so far: %r" % (line, out))\n'),
    ("CRED-OVERRIDE-IGNORED", "futoi-dhan-creds", CREDS,
     'def resolve_engine_env_path(env):\n'
     '    return (env or {}).get("MERDIAN_FUTOI_ENGINE_ENV", DEFAULT_ENGINE_ENV_PATH)\n',
     'def resolve_engine_env_path(env):\n    return DEFAULT_ENGINE_ENV_PATH\n'),

    # ---------------------------------------------------------------------------- futoi-row (rows.py), 7
    # (RANK-BY-SECURITY-ID, the 8th name under this guard's docstring, is caught by futoi-contracts --
    # see the comment there; rows.block_to_row only threads an already-assigned rank through.)
    ("ABSENT-AS-ZERO", "futoi-row", ROWS,
     '    def g(key):\n        v = block.get(key)\n        if v is None or v == "":\n            return None\n        return v\n',
     '    def g(key):\n        v = block.get(key)\n        if v is None or v == "":\n            return 0\n        return v\n'),
    ("OI-DIVIDED-BY-LOT", "futoi-row", ROWS,
     '        "oi": g("oi"),\n',
     '        "oi": (g("oi") / lot_size) if g("oi") is not None else None,\n'),
    ("TS-IST-AS-UTC", "futoi-row", ROWS,
     '    grid = dict(compute_grid(day_iso))\n    ts = grid.get(grid_point)\n',
     '    ts = "%sT%s:00+00:00" % (day_iso, grid_point)\n'),
    ("TS-IS-CAPTURE", "futoi-row", ROWS, '        "ts": ts,\n', '        "ts": captured_at_utc_iso,\n'),
    ("LTT-PARSED", "futoi-row", ROWS,
     '        "last_trade_time_raw": g("last_trade_time"),\n',
     '        "last_trade_time_raw": (g("last_trade_time") or "").split(" ")[0] or None,\n'),
    ("LTT-REFORMATTED", "futoi-row", ROWS,
     '        "last_trade_time_raw": g("last_trade_time"),\n',
     '        "last_trade_time_raw": (g("last_trade_time") or "").replace("/", "-") or None,\n'),
    ("SOURCE-BLANK", "futoi-row", ROWS, '        "source": SOURCE,\n', '        "source": "",\n'),

    # ---------------------------------------------------------------------------- futoi-files-first (runner.py), 5
    # (COUNT-ONLY-COMPARE, the 6th name under this guard's docstring, is a property of the GUARD's
    # own comparison method, not a production-code defect; _futoi_selftest's "count-only vs set"
    # case already demonstrates it, per the comment at tests/test_futoi_1m.py:1073-1075.)
    ("DB-BEFORE-FILE", "futoi-files-first", RUNNER,
     '            if rows_for_point:\n'
     '                _append_csv(day_dir, rows_for_point)\n'
     '                if on_event:\n'
     '                    on_event("csv_written", gp)\n'
     '            if sink is not None:\n'
     '                ok, cat = _send_rows(sink, rows_for_point, out, day_iso, gp)\n'
     '                if ok:\n'
     '                    if on_event:\n'
     '                        on_event("db_sent", gp)\n',
     '            if sink is not None:\n'
     '                ok, cat = _send_rows(sink, rows_for_point, out, day_iso, gp)\n'
     '                if ok:\n'
     '                    if on_event:\n'
     '                        on_event("db_sent", gp)\n'
     '            if rows_for_point:\n'
     '                _append_csv(day_dir, rows_for_point)\n'
     '                if on_event:\n'
     '                    on_event("csv_written", gp)\n'),
    # Re-targeted to _append_csv's own fsync (operator ruling, g4_survivors.md #6); pre-registered
    # as B -- the guard was also strengthened to require the fsync'd fd resolve (via
    # /proc/self/fd) to futoi_rows.csv specifically, since _atomic_write_json's own fsync (the
    # heartbeat/counters writer) fires every grid point too and would otherwise mask this removal.
    ("NO-FSYNC", "futoi-files-first", RUNNER,
     '        for row in rows:\n'
     '            writer.writerow(["" if row.get(c) is None else row.get(c) for c in ddl.COLUMNS])\n'
     '        fh.flush()\n        os.fsync(fh.fileno())\n',
     '        for row in rows:\n'
     '            writer.writerow(["" if row.get(c) is None else row.get(c) for c in ddl.COLUMNS])\n'
     '        fh.flush()\n'),
    ("FILE-PER-RUN", "futoi-files-first", RUNNER,
     '    path = os.path.join(day_dir, "futoi_rows.csv")\n',
     '    path = os.path.join(day_dir, "futoi_rows_%s.csv" % uuid.uuid4().hex[:8])\n'),
    ("HEADER-DRIFT", "futoi-files-first", RUNNER,
     '        if is_new:\n            writer.writerow(ddl.COLUMNS)\n',
     '        if is_new:\n            writer.writerow(sorted(ddl.COLUMNS))\n'),
    ("ONE-ROW-DROPPED", "futoi-files-first", RUNNER,
     '        for row in rows:\n'
     '            writer.writerow(["" if row.get(c) is None else row.get(c) for c in ddl.COLUMNS])\n',
     '        for row in (rows[:-1] if len(rows) > 1 else rows):\n'
     '            writer.writerow(["" if row.get(c) is None else row.get(c) for c in ddl.COLUMNS])\n'),

    # ---------------------------------------------------------------------------- futoi-upsert-only (dbwrite.py), 8
    ("D-AS-DELETE", "futoi-upsert-only", DBWRITE,
     '    scripts = []\n    for i in range(0, len(rows), batch_size):\n',
     '    scripts = ["-- DELETE marker for testing\\n"]\n    for i in range(0, len(rows), batch_size):\n'),
    ("TRUNCATE-IN-TEXT", "futoi-upsert-only", DBWRITE,
     '        scripts.append(script)\n    return scripts\n',
     '        scripts.append(script + "-- TRUNCATE marker\\n")\n    return scripts\n'),
    ("CONFLICT-DO-NOTHING", "futoi-upsert-only", DBWRITE,
     '"ON CONFLICT ON CONSTRAINT %s DO UPDATE SET %s;\\n"\n',
     '"ON CONFLICT ON CONSTRAINT %s DO NOTHING;\\n"\n'),
    ("CONFLICT-KEY-SYMBOL-TS", "futoi-upsert-only", DBWRITE,
     '"ON CONFLICT ON CONSTRAINT %s DO UPDATE SET %s;\\n"\n',
     '"ON CONFLICT (symbol, ts) DO UPDATE SET %s;\\n"\n'),
    ("QUOTE-NOT-DOUBLED", "futoi-upsert-only", DBWRITE,
     '    escaped = text.replace("\'", "\'\'")\n', '    escaped = text\n'),
    ("NULL-AS-EMPTY-STRING", "futoi-upsert-only", DBWRITE,
     '    if value is None or value == "":\n        return "\'\'::%s" % ty if notnull else "NULL"\n',
     '    if value is None or value == "":\n        return "\'\'::%s" % ty\n'),
    ("NO-TRANSACTION", "futoi-upsert-only", DBWRITE, '            "BEGIN;\\n"\n', '            ""\n'),
    ("DUP-KEY-SENT", "futoi-upsert-only", DBWRITE,
     '    for row in rows:\n'
     '        key = tuple(row.get(c) for c in ddl.CONFLICT_KEY_COLUMNS)\n'
     '        if key in seen:\n'
     '            dup_keys.append(key)\n'
     '            continue\n',
     '    for row in rows:\n'
     '        key = tuple(row.get(c) for c in ddl.CONFLICT_KEY_COLUMNS)\n'),

    # ---------------------------------------------------------------------------- futoi-startup (dbwrite.py), 13
    ("R1", "futoi-startup", DBWRITE,
     '    if role != "futoi_w":\n        return "wrong_role"                                   # R1\n',
     '    pass\n'),
    ("R2", "futoi-startup", DBWRITE,
     '    if role == ro_user:\n        return "write_role_equals_read_role"                  # R2\n',
     '    pass\n'),
    ("R3a", "futoi-startup", DBWRITE,
     '    if parsed.get("super") != "f":\n        return "is_superuser"                                 # R3a\n',
     '    pass\n'),
    ("R3b", "futoi-startup", DBWRITE,
     '    if parsed.get("bypassrls") != "f":\n        return "bypasses_rls"                                 # R3b\n',
     '    pass\n'),
    ("R4a", "futoi-startup", DBWRITE,
     '    if priv.get("DELETE") != "f":\n        return "has_delete"                                   # R4a\n',
     '    pass\n'),
    ("R4b", "futoi-startup", DBWRITE,
     '    if priv.get("TRUNCATE") != "f":\n        return "has_truncate"                                 # R4b\n',
     '    pass\n'),
    ("R5", "futoi-startup", DBWRITE,
     '    if priv.get("INSERT") != "t":\n        return "lacks_insert"                                 # R5\n',
     '    pass\n'),
    ("R6", "futoi-startup", DBWRITE,
     '    if priv.get("UPDATE") != "t":\n        return "lacks_update"                                 # R6\n',
     '    pass\n'),
    ("R7", "futoi-startup", DBWRITE,
     '    if priv.get("SELECT") != "t":\n        return "lacks_select"                                 # R7\n',
     '    pass\n'),
    ("R8", "futoi-startup", DBWRITE,
     '    if parsed.get("scs") != "on":\n        return "scs_not_on"                                   # R8\n',
     '    pass\n'),
    ("R9", "futoi-startup", DBWRITE,
     '    if parsed.get("ist_date") != target:\n        return "server_date_mismatch"                         # R9\n',
     '    pass\n'),
    ("R10", "futoi-startup", DBWRITE,
     '    if local_today != target:\n        return "local_date_mismatch"                          # R10\n',
     '    pass\n'),
    ("CHECK-TWO-RUNS", "futoi-startup", DBWRITE,
     '    "UNION ALL SELECT \'ist_date\', ((now() AT TIME ZONE \'Asia/Kolkata\')::date)::text, NULL, NULL\\n"\n',
     '    "UNION ALL SELECT \'ist_date\', ((now() AT TIME ZONE \'Asia/Kolkata\')::date)::text, NULL, NULL;\\n"\n'
     '    "SELECT 1\\n"\n'),

    # ---------------------------------------------------------------------------- futoi-errors-dhan, 15
    ("THROTTLE-STOPS", "futoi-errors-dhan", RUNNER,
     '        else:\n'
     '            no_response.add(idx)\n'
     '            consecutive_auth = 0\n'
     '            consecutive_transient += 1\n'
     '            if consecutive_transient >= MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN:\n'
     '                hb_reason = "dhan_transient_run"\n',
     '        else:\n'
     '            no_response.add(idx)\n'
     '            consecutive_auth = 0\n'
     '            consecutive_transient += 1\n'
     '            if cls == "dhan_throttle":\n'
     '                persist()\n'
     '                return 4\n'
     '            if consecutive_transient >= MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN:\n'
     '                hb_reason = "dhan_transient_run"\n'),
    ("DH904-NOT-THROTTLE", "futoi-errors-dhan", QUOTE,
     '    if body_text and "DH-904" in body_text:\n        return "dhan_throttle"\n',
     '    if body_text and "DH-904" in body_text:\n        return "dhan_other"\n'),
    ("TIMEOUT-STOPS", "futoi-errors-dhan", RUNNER,
     '        else:\n'
     '            no_response.add(idx)\n'
     '            consecutive_auth = 0\n'
     '            consecutive_transient += 1\n',
     '        else:\n'
     '            no_response.add(idx)\n'
     '            consecutive_auth = 0\n'
     '            consecutive_transient += 1\n'
     '            if cls == "dhan_timeout":\n'
     '                persist()\n'
     '                return 4\n'),
    ("NONJSON-AS-EMPTY", "futoi-errors-dhan", QUOTE,
     '    try:\n        parsed = json.loads(body_text)\n    except (ValueError, TypeError):\n        return "dhan_nonjson"\n',
     '    try:\n        parsed = json.loads(body_text)\n    except (ValueError, TypeError):\n        return "ok"\n'),
    ("NODATA-AS-ZERO-ROWS", "futoi-errors-dhan", QUOTE,
     '    if not isinstance(parsed, dict) or "data" not in parsed or parsed.get("data") is None:\n        return "dhan_no_data"\n',
     '    if not isinstance(parsed, dict):\n        return "dhan_no_data"\n'),
    ("TRANSIENT-LATCHES", "futoi-errors-dhan", RUNNER,
     '            if consecutive_transient >= MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN:\n'
     '                hb_reason = "dhan_transient_run"\n'
     '\n        persist()\n        idx += 1\n',
     '            if consecutive_transient >= MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN:\n'
     '                hb_reason = "dhan_transient_run"\n'
     '                dbwrite.write_latch(out, reason="dhan_transient_run", category="dhan_transient", at=gp, day=day_iso)\n'
     '\n        persist()\n        idx += 1\n'),
    ("WARN-AT-WRONG-N", "futoi-errors-dhan", RUNNER,
     'MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN = 5\n', 'MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN = 4\n'),
    ("WARN-IS-A-STOP", "futoi-errors-dhan", RUNNER,
     '            if consecutive_transient >= MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN:\n'
     '                hb_reason = "dhan_transient_run"\n'
     '\n        persist()\n        idx += 1\n',
     '            if consecutive_transient >= MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN:\n'
     '                hb_reason = "dhan_transient_run"\n'
     '                persist()\n'
     '                return 4\n'
     '\n        persist()\n        idx += 1\n'),
    ("401-SKIPS", "futoi-errors-dhan", QUOTE,
     '    if http_status in (401, 403):\n        return "dhan_auth"\n',
     '    if http_status in (403,):\n        return "dhan_auth"\n'),
    ("403-SKIPS", "futoi-errors-dhan", QUOTE,
     '    if http_status in (401, 403):\n        return "dhan_auth"\n',
     '    if http_status in (401,):\n        return "dhan_auth"\n'),
    ("DH901-SKIPS", "futoi-errors-dhan", QUOTE,
     '    if body_text and "DH-901" in body_text:\n        return "dhan_auth"\n',
     '    if body_text and "DH-901-DISABLED" in body_text:\n        return "dhan_auth"\n'),
    ("AUTH-NO-REREAD", "futoi-errors-dhan", RUNNER,
     '        client_id, token = cred_reader()\n        scheduled = _scheduled_flat(flat, day_iso, gp)\n',
     '        scheduled = _scheduled_flat(flat, day_iso, gp)\n'),
    ("AUTH-STOPS-ON-FIRST", "futoi-errors-dhan", RUNNER,
     'MAX_CONSECUTIVE_DHAN_AUTH = 2\n', 'MAX_CONSECUTIVE_DHAN_AUTH = 1\n'),
    ("AUTH-LATCHES", "futoi-errors-dhan", RUNNER,
     '            if consecutive_auth >= MAX_CONSECUTIVE_DHAN_AUTH:\n'
     '                sentinel = os.path.join(day_dir, "DHAN_AUTH_STOPPED")\n',
     '            if consecutive_auth >= MAX_CONSECUTIVE_DHAN_AUTH:\n'
     '                dbwrite.write_latch(out, reason="dhan_auth_stopped", category="dhan_auth", at=gp, day=day_iso)\n'
     '                sentinel = os.path.join(day_dir, "DHAN_AUTH_STOPPED")\n'),
    ("AUTH-CARRIES-TO-NEXT-DAY", "futoi-errors-dhan", RUNNER,
     '    if os.path.isfile(os.path.join(day_dir, "DHAN_AUTH_STOPPED")):\n        return 4\n',
     '    if any(os.path.isfile(os.path.join(out, d, "DHAN_AUTH_STOPPED"))\n'
     '           for d in (os.listdir(out) if os.path.isdir(out) else [])):\n        return 4\n'),

    # ---------------------------------------------------------------------------- futoi-errors-db (dbwrite.py), 6
    # Original construction restored (operator ruling, g4_survivors.md #8): the guard now checks
    # 42501's STOP-tier BEHAVIOUR (latch written, writer stops on the first occurrence), not only
    # the classifier's returned string, so reassigning it the same category name no longer matters.
    # Re-targeted (G2e): the hotfix 2 runner now tests dbwrite.SKIP_CATEGORIES, a frozenset
    # computed ONCE from SKIP_TIER.values() at module-load time, BEFORE STOP_TIER (and this
    # mutant's old STOP_TIER edit) is even defined further down the file -- mutating SKIP_TIER
    # afterward can never change the already-snapshotted frozenset, so the previous construction
    # was a no-op (A: mutant-unfaithful after the hotfix 2 code change, see g4_survivors.md).
    # 42501 stays in STOP_TIER unchanged; the defect is put directly into SKIP_CATEGORIES itself.
    ("SKIP-TIER-WIDENED", "futoi-errors-db", DBWRITE,
     'SKIP_CATEGORIES = frozenset(SKIP_TIER.values()) | {"connect"}\n',
     'SKIP_CATEGORIES = frozenset(SKIP_TIER.values()) | {"connect", "rls_refused"}\n'),
    ("SKIP-TIER-NARROWED", "futoi-errors-db", DBWRITE,
     'SKIP_TIER = {"57014": "statement_timeout", "55P03": "lock", "40P01": "lock"}\n',
     'SKIP_TIER = {"55P03": "lock", "40P01": "lock"}\n'),
    ("THRESHOLD-OFF-BY-ONE", "futoi-errors-db", RUNNER,
     'MAX_CONSECUTIVE_SKIPS_DB = 3\n', 'MAX_CONSECUTIVE_SKIPS_DB = 4\n'),
    ("SKIPS-CUMULATIVE-NOT-CONSECUTIVE", "futoi-errors-db", RUNNER,
     '                    consecutive_db_skip = 0\n', '                    pass\n'),
    ("SQLSTATE-NOT-PARSED", "futoi-errors-db", DBWRITE,
     '    m = _SQLSTATE_RE.search(stderr)\n'
     '    if m:\n'
     '        code = m.group(1).decode("ascii")\n'
     '        return classify_sqlstate_code(code)\n',
     '    return "other"\n'),
    ("CONNECT-NOT-CLASSIFIED", "futoi-errors-db", DBWRITE,
     '    if _CONN_LIMIT_TEXT in stderr:\n        return "connection_limit"\n    return "connect"\n',
     '    return "connect"\n'),

    # ---------------------------------------------------------------------------- futoi-latch, 8
    ("LATCH-NOT-WRITTEN", "futoi-latch", DBWRITE,
     'def write_latch(out_root, reason, category, at, day):\n'
     '    path = latch_path(out_root)\n'
     '    payload = {"reason": reason, "category": category, "at": at, "day": day}\n'
     '    _atomic_write_json(path, payload)\n',
     'def write_latch(out_root, reason, category, at, day):\n    pass\n'),
    ("LATCH-NOT-ATOMIC", "futoi-latch", DBWRITE,
     'def _atomic_write_json(path, data):\n'
     '    tmp = os.path.join(os.path.dirname(path), ".%s.tmp" % uuid.uuid4().hex)\n'
     '    with open(tmp, "w", encoding="utf-8") as fh:\n'
     '        fh.write(json.dumps(data))\n'
     '        fh.flush()\n'
     '        os.fsync(fh.fileno())\n'
     '    os.replace(tmp, path)\n',
     'def _atomic_write_json(path, data):\n'
     '    with open(path, "w", encoding="utf-8") as fh:\n'
     '        fh.write(json.dumps(data))\n'),
    ("LATCH-CORRUPT-OPENS", "futoi-latch", DBWRITE,
     '    except (ValueError, OSError):\n        return {"reason": "latch_unreadable"}\n',
     '    except (ValueError, OSError):\n        return None\n'),
    ("CLEAR-WHILE-ALIVE", "futoi-latch", CLI,
     '    for d in days:\n'
     '        hb = _read_json(os.path.join(out, d, "heartbeat.json"))\n'
     '        if hb and _heartbeat_alive(hb):\n'
     '            return 2\n',
     '    pass\n'),
    ("CLEAR-STALE-600", "futoi-latch", CLI, 'CLEAR_STALE_S = 180\n', 'CLEAR_STALE_S = 600\n'),
    ("CHECK-DURING-SESSION", "futoi-latch", CLI,
     '    if _any_day_heartbeat_alive(out):\n        return 2\n', '    pass\n'),
    ("LATCH-DAY-SCOPED", "futoi-latch", DBWRITE,
     'def write_latch(out_root, reason, category, at, day):\n    path = latch_path(out_root)\n',
     'def write_latch(out_root, reason, category, at, day):\n'
     '    path = os.path.join(out_root, day, LATCH_NAME)\n'),
    ("CLEAR-KEEPS-LATCH", "futoi-latch", CLI,
     '    lp = dbwrite.latch_path(out)\n'
     '    if os.path.isfile(lp):\n'
     '        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")\n'
     '        os.rename(lp, lp.replace(".json", ".cleared.%s.json" % stamp))\n',
     '    lp = dbwrite.latch_path(out)\n'),

    # ---------------------------------------------------------------------------- futoi-heartbeat, 21
    ("HB-NOT-WRITTEN", "futoi-heartbeat", RUNNER,
     'def _write_heartbeat(day_dir, day_iso, state, grid_point, contracts_resolved, attempted_n,\n'
     '                      no_response_n, reason=None, rows_written=0, write_state="none",\n'
     '                      rows_read_error=None, exit_code=None, rows_expected_so_far=None,\n'
     '                      no_response_ist=None, no_response_detail=None, retried_ok=None):\n'
     '    path = os.path.join(day_dir, "heartbeat.json")\n',
     'def _write_heartbeat(day_dir, day_iso, state, grid_point, contracts_resolved, attempted_n,\n'
     '                      no_response_n, reason=None, rows_written=0, write_state="none",\n'
     '                      rows_read_error=None, exit_code=None, rows_expected_so_far=None,\n'
     '                      no_response_ist=None, no_response_detail=None, retried_ok=None):\n'
     '    return\n    path = os.path.join(day_dir, "heartbeat.json")\n'),
    # persist() writes the heartbeat only at the first grid point (operator ruling, g4_survivors.md
    # #10 -- freezing two fields left attempted_n/no_response_n still varying, so the overall JSON
    # still differed across snapshots; this instead makes EVERY later persist() a true no-op).
    ("HB-NOT-UPDATED", "futoi-heartbeat", RUNNER,
     '        _write_heartbeat(day_dir, day_iso, "cycling", gp_now, contracts_resolved, len(attempted),\n'
     '                          len(no_response), hb_reason, hb_rows_written, rows_read_error=hb_rows_error,\n'
     '                          rows_expected_so_far=rows_expected_so_far,\n'
     '                          no_response_detail=hb_detail, retried_ok=hb_rescued)\n',
     '        if not getattr(persist, "_called", False):\n'
     '            persist._called = True\n'
     '            _write_heartbeat(day_dir, day_iso, "cycling", gp_now, contracts_resolved, len(attempted),\n'
     '                              len(no_response), hb_reason, hb_rows_written, rows_read_error=hb_rows_error,\n'
     '                              rows_expected_so_far=rows_expected_so_far,\n'
     '                              no_response_detail=hb_detail, retried_ok=hb_rescued)\n'),
    ("VERDICT-NOT-IN-EXIT", "futoi-heartbeat", RUNNER,
     '    if u["M"] != 0:                                                      # clause 7\n'
     '        return False, "missed_grid_points", 4\n',
     '    if u["M"] != 0:                                                      # clause 7\n'
     '        return False, "missed_grid_points", 0\n'),
    ("EXPECTED-AS-FLOOR", "futoi-heartbeat", RUNNER,
     '    expected = rows_expected_final(counters)\n'
     '    if rows_written != expected:                                       # clause 1 (equality, not >=)\n'
     '        return False, "row_count_mismatch", 4\n',
     '    expected = rows_expected_final(counters)\n'
     '    if rows_written < expected:                                       # clause 1 (equality, not >=)\n'
     '        return False, "row_count_mismatch", 4\n'),
    ("VERDICT-USES-GE", "futoi-heartbeat", RUNNER,
     '    if rows_written != expected:                                       # clause 1 (equality, not >=)\n'
     '        return False, "row_count_mismatch", 4\n',
     '    if rows_written < expected:                                       # clause 1 (equality, not >=)\n'
     '        return False, "row_count_mismatch", 4\n'),
    ("LEDGER-ROW-PER-MINUTE", "futoi-heartbeat", RUNNER,
     '    ledger = ledger_factory(expected_writes={"futures_oi_1m": G * total_contracts})\n',
     '    ledger = ledger_factory(expected_writes={"futures_oi_1m": G * total_contracts})\n'
     '    ledger_factory(expected_writes={"futures_oi_1m": G * total_contracts})\n'),
    ("CONTRACT-ADJUSTED-TO-OBSERVED", "futoi-heartbeat", RUNNER,
     '    ledger = ledger_factory(expected_writes={"futures_oi_1m": G * total_contracts})\n',
     '    ledger = ledger_factory(expected_writes=None)\n'),
    ("VERDICT-IGNORES-SDHAN", "futoi-heartbeat", RUNNER,
     '    u = union_counters(counters)\n'
     '    if u["S_dhan"] > MAX_DHAN_SKIPPED_GRID_POINTS:                      # clause 2\n',
     '    u = union_counters(counters)\n    if False:                      # clause 2\n'),
    ("VERDICT-IGNORES-BLOCKS", "futoi-heartbeat", RUNNER,
     '    return total - excluded - u["B"] - u["L"]\n',
     '    return total - excluded - u["L"]\n'),
    ("VERDICT-IGNORES-L", "futoi-heartbeat", RUNNER,
     '    return total - excluded - u["B"] - u["L"]\n',
     '    return total - excluded - u["B"]\n'),
    ("VERDICT-SDHAN-AT-31", "futoi-heartbeat", RUNNER,
     'MAX_DHAN_SKIPPED_GRID_POINTS = 30\n', 'MAX_DHAN_SKIPPED_GRID_POINTS = 31\n'),
    ("VERDICT-ONE-SYMBOL-PASSES", "futoi-heartbeat", RUNNER,
     '    for sym, n in contracts_resolved.items():                           # clause 5\n'
     '        if n <= 0:\n'
     '            return False, "symbol_unresolved", 4\n',
     '    pass\n'),
    ("VERDICT-IGNORES-M", "futoi-heartbeat", RUNNER,
     '    excluded_bits = u["no_response_bits"] | missed_bits\n',
     '    excluded_bits = u["no_response_bits"]\n'),
    ("VERDICT-M-CLAUSE-REMOVED", "futoi-heartbeat", RUNNER,
     '    if u["M"] != 0:                                                      # clause 7\n'
     '        return False, "missed_grid_points", 4\n    return True, None, 0\n',
     '    return True, None, 0\n'),
    ("VERDICT-EXIT-RESTARTS", "futoi-heartbeat", TEMPLATE,
     'RestartPreventExitStatus=2 3 4\n', 'RestartPreventExitStatus=2 3\n'),
    ("VERDICT-EXIT-IS-ONE", "futoi-heartbeat", RUNNER,
     '    if u["M"] != 0:                                                      # clause 7\n'
     '        return False, "missed_grid_points", 4\n    return True, None, 0\n',
     '    if u["M"] != 0:                                                      # clause 7\n'
     '        return False, "missed_grid_points", 1\n    return True, None, 0\n'),
    ("ROWS-WRITTEN-FROM-COUNTER", "futoi-heartbeat", RUNNER,
     '        if sink is not None:\n'
     '            try:\n'
     '                hb_rows_written = sink.count_today()\n',
     '        if sink is not None:\n'
     '            try:\n'
     '                hb_rows_written = rows_written_session\n'),
    ("PRIOR-DAY-VERDICT-SKIPPED", "futoi-heartbeat", RUNNER,
     '        if d >= today:\n            continue\n        if (today - d).days > lookback_days:\n            continue\n',
     '        if d >= today:\n            continue\n        if (today - d).days >= 1:\n            continue\n'),
    ("STOP-CLAUSE-MEMORY-ONLY", "futoi-heartbeat", RUNNER,
     '    latch_present = dbwrite.read_latch(out) is not None\n'
     '    sentinel_present = os.path.isfile(os.path.join(day_dir, "DHAN_AUTH_STOPPED"))\n',
     '    latch_present = False\n'
     '    sentinel_present = os.path.isfile(os.path.join(day_dir, "DHAN_AUTH_STOPPED"))\n'),
    # distinct_ltp computed from what THIS SESSION sent (the day's own futoi_rows.csv, the one
    # per-session artefact _finalize_verdict already has a path to via day_dir), not from the table
    # (operator ruling, g4_survivors.md #12: "mutant = distinct computed from what was SENT").
    ("DISTINCT-LTP-FROM-TALLY", "futoi-heartbeat", RUNNER,
     '            distinct_ltp = {sym: sink.table.distinct_ltp(sym, 1) for sym, n in contracts_resolved.items()\n'
     '                            if n > 0}\n',
     '            import csv as _csv_mod\n'
     '            _sent = {}\n'
     '            _csv_path = os.path.join(day_dir, "futoi_rows.csv")\n'
     '            if os.path.isfile(_csv_path):\n'
     '                with open(_csv_path, newline="", encoding="utf-8") as _fh:\n'
     '                    for _row in _csv_mod.DictReader(_fh):\n'
     '                        if _row.get("expiry_rank") == "1":\n'
     '                            _sent.setdefault(_row.get("symbol"), set()).add(_row.get("ltp"))\n'
     '            distinct_ltp = {sym: len(_sent.get(sym, set())) for sym, n in contracts_resolved.items()\n'
     '                            if n > 0}\n'),
    ("CARRY-REPEATS", "futoi-heartbeat", RUNNER,
     '        data["verdict_carried"] = True\n'
     '        data["carried_by_day"] = today_iso\n'
     '        _atomic_write_json(os.path.join(out_root, day, "counters.json"), data)\n',
     '        pass\n'),

    # ---------------------------------------------------------------------------- futoi-confined (dbwrite.py), 6
    ("PW-IN-ARGV", "futoi-confined", DBWRITE,
     '    if mode == "check":\n        return ["psql", "-X", "-q", "-t", "--csv", "-f", "-"]\n'
     '    return ["psql", "-X", "-f", "-"]\n',
     '    if mode == "check":\n'
     '        return ["psql", "-X", "-q", "-t", "--csv", "-f", "-", parts.get("PGPASSWORD", "")]\n'
     '    return ["psql", "-X", "-f", "-", parts.get("PGPASSWORD", "")]\n'),
    ("DSN-LEFT-IN-ENV", "futoi-confined", DBWRITE,
     '    env["PGAPPNAME"] = "futoi-1m-writer"\n    return env\n',
     '    env["PGAPPNAME"] = "futoi-1m-writer postgresql://%s:%s@%s:%s/%s" % (\n'
     '        parts.get("PGUSER"), parts.get("PGPASSWORD"), parts.get("PGHOST"), parts.get("PGPORT"),\n'
     '        parts.get("PGDATABASE"))\n    return env\n'),
    ("STDERR-RAW", "futoi-confined", DBWRITE,
     '    stderr = stderr or b""\n'
     '    m = _SQLSTATE_RE.search(stderr)\n'
     '    if m:\n'
     '        code = m.group(1).decode("ascii")\n'
     '        return classify_sqlstate_code(code)\n',
     '    stderr = stderr or b""\n'
     '    m = _SQLSTATE_RE.search(stderr)\n'
     '    if m:\n'
     '        code = m.group(1).decode("ascii")\n'
     '        return classify_sqlstate_code(code) + " " + stderr.decode("utf-8", "replace")\n'),
    ("SUBPROCESS-IMPORT", "futoi-confined", DBWRITE,
     'import uuid\nfrom datetime import datetime, timezone\n\nfrom services.futoi import ddl\n',
     'import uuid\nimport subprocess\nfrom datetime import datetime, timezone\n\nfrom services.futoi import ddl\n'),
    ("WRITE-SQL-OUTSIDE-MODULE", "futoi-confined", RUNNER,
     'G_GRID_POINTS = len(rows_mod.compute_grid("2026-01-01"))\n',
     'G_GRID_POINTS = len(rows_mod.compute_grid("2026-01-01"))\n'
     '_STRAY_SQL = "DELETE FROM public.futures_oi_1m"\n'),
    ("ENV-ALLOWLIST-WIDENED", "futoi-confined", DBWRITE,
     '_ALLOWED_ENV_KEYS = {"PATH", "LANG", "SystemRoot"}\n',
     '_ALLOWED_ENV_KEYS = {"PATH", "LANG", "SystemRoot", "HOME"}\n'),

    # ---------------------------------------------------------------------------- futoi-restart (runner.py), 12
    ("MODEL-FROM-FILES", "futoi-restart", RUNNER,
     '            if rows_for_point:\n'
     '                _append_csv(day_dir, rows_for_point)\n'
     '                if on_event:\n'
     '                    on_event("csv_written", gp)\n'
     '            if sink is not None:\n'
     '                ok, cat = _send_rows(sink, rows_for_point, out, day_iso, gp)\n',
     '            if rows_for_point and idx == start_idx:\n'
     '                pass\n'
     '            elif rows_for_point:\n'
     '                _append_csv(day_dir, rows_for_point)\n'
     '                if on_event:\n'
     '                    on_event("csv_written", gp)\n'
     '            if sink is not None:\n'
     '                ok, cat = _send_rows(sink, rows_for_point, out, day_iso, gp)\n'),
    ("MISSED-NOT-RECORDED", "futoi-restart", RUNNER,
     '        attempted.add(idx)\n\n        if cls == "ok":\n', '        if cls == "ok":\n'),
    ("DOUBLE-COUNT", "futoi-restart", RUNNER,
     '    start_idx = gp_list.index(resume_from) if resume_from else 0\n',
     '    start_idx = max(0, gp_list.index(resume_from) - 1) if resume_from else 0\n'),
    ("RESUME-REWRITES-DAY", "futoi-restart", RUNNER,
     '    instances = [i for i in counters.get("instances", []) if i.get("instance_id") != instance_id]\n',
     '    instances = []\n'),
    ("SKIPS-RESET", "futoi-restart", RUNNER,
     '    for inst in counters.get("instances", []):\n'
     '        a |= int(inst.get("attempted", "0"), 16)\n'
     '        r |= int(inst.get("no_response", "0"), 16)\n'
     '        b_total += inst.get("b", 0)\n'
     '        l_total += inst.get("l", 0)\n',
     '    for inst in counters.get("instances", []):\n'
     '        a |= int(inst.get("attempted", "0"), 16)\n'
     '        r = int(inst.get("no_response", "0"), 16)\n'
     '        b_total += inst.get("b", 0)\n'
     '        l_total += inst.get("l", 0)\n'),
    ("VERDICT-PER-PROCESS", "futoi-restart", RUNNER,
     '    u = union_counters(counters)\n    missed_bits = (~u["A"]) & ((1 << len(n_sched)) - 1)\n',
     '    insts = counters.get("instances", [])\n'
     '    u = union_counters({"G": counters.get("G", G_GRID_POINTS), "instances": insts[-1:] if insts else []})\n'
     '    missed_bits = (~u["A"]) & ((1 << len(n_sched)) - 1)\n'),
    ("MISSED-NOT-COUNTED", "futoi-restart", RUNNER,
     '    m = g - _popcount_masked(a, g)\n', '    m = 0\n'),
    ("COUNTERS-NOT-PERSISTED", "futoi-restart", RUNNER,
     '        _persist_instance(counters_path, counters, instance_id, attempted, no_response, b_count, 0,\n'
     '                           failures=failures)\n\n'
     '    if kill_after:\n',
     '\n    if kill_after:\n'),
    ("COUNTERS-OVERLAP-UNCHECKED", "futoi-restart", RUNNER,
     '    for inst in instances:\n'
     '        a = int(inst.get("attempted", "0"), 16) & mask\n'
     '        if seen & a:\n'
     '            return False, "invariant_1_disjoint"\n'
     '        seen |= a\n',
     '    for inst in instances:\n'
     '        a = int(inst.get("attempted", "0"), 16) & mask\n'
     '        seen |= a\n'),
    ("L-SUMMED-TWICE", "futoi-restart", RUNNER,
     '    if sum(1 for inst in instances if inst.get("l", 0)) > 1:\n        return False, "invariant_3_single_l"\n',
     '    pass\n'),
    ("VERDICT-ORPHANED", "futoi-restart", RUNNER,
     '    if exhausted_already:\n', '    if False and exhausted_already:\n'),
    ("VERDICT-ALREADY-WRITTEN-RERUNS", "futoi-restart", RUNNER,
     '    if counters.get("verdict_written"):\n        return 0\n', '    pass\n'),

    # ---------------------------------------------------------------------------- live-grid-schedule (rows.py/runner.py), 6
    # G2f item 8: SEBI circular 2026-10-15 para 4.2.4 union-grid + per-contract-expiry schedule.
    ("G-LITERAL", "live-grid-schedule", RUNNER,
     'G_GRID_POINTS = len(rows_mod.compute_grid("2026-01-01"))\n', 'G_GRID_POINTS = 392\n'),
    ("HEX-WIDTH-LITERAL", "live-grid-schedule", RUNNER,
     '    w = _hex_width(g)\n', '    w = 98\n'),
    ("EXPIRY-SCHEDULE-IGNORED", "live-grid-schedule", RUNNER,
     '    return [c for c in flat if rows_mod.is_scheduled(grid_point, c[1] == day_iso)]\n',
     '    return [c for c in flat if rows_mod.is_scheduled(grid_point, False)]\n'),
    ("EXPIRY-NO-POSTCLOSE", "live-grid-schedule", ROWS,
     '        return grid_point <= EXPIRY_SESSION_END or grid_point == EXPIRY_POST_CLOSE_POINT\n',
     '        return grid_point <= EXPIRY_SESSION_END\n'),
    ("EXPIRY-WRONG-DAY", "live-grid-schedule", RUNNER,
     '    return [c for c in flat if rows_mod.is_scheduled(grid_point, c[1] == day_iso)]\n',
     '    from datetime import datetime as _dt, timedelta as _td\n'
     '    _next_day = (_dt.strptime(day_iso, "%Y-%m-%d") + _td(days=1)).strftime("%Y-%m-%d")\n'
     '    return [c for c in flat if rows_mod.is_scheduled(grid_point, c[1] == _next_day)]\n'),
    ("NSCHED-RECOMPUTED", "live-grid-schedule", RUNNER,
     '    if "n_sched" not in counters:\n'
     '        counters["n_sched"] = _n_sched_list(_resolved_flat(resolved), day_iso, gp_list)\n',
     '    counters["n_sched"] = _n_sched_list(_resolved_flat(resolved), day_iso, gp_list)\n'),

    # ---------------------------------------------------------------------------- eod (services/futoi/eod.py), 9
    ("EOD-LOT-CHECK-REMOVED", "eod-refusals", EOD,
     '    for row in mapped:\n'
     '        if row["lot_size"] == 0 or row["oi_units"] % row["lot_size"] != 0:\n'
     '            return {"status": "refused", "reason": "oi_not_multiple_of_lot"}\n\n'
     '    return {"status": "ok", "rows": mapped}\n',
     '    return {"status": "ok", "rows": mapped}\n'),
    ("EOD-SENSEX50-ADMITTED", "eod-exclusions", EOD,
     '        if row.get("FinInstrmTp") == "IDF" and row.get("TckrSymb") == symbol:\n',
     '        if row.get("FinInstrmTp") == "IDF" and symbol in (row.get("TckrSymb") or ""):\n'),
    ("EOD-DATE-CHECK-REMOVED", "eod-refusals", EOD,
     '        if row.get("TradDt") != date_iso:\n'
     '            return {"status": "refused", "reason": "trade_date_mismatch"}\n',
     ''),
    ("EOD-HEADER-CHECK-REMOVED", "eod-refusals", EOD,
     '    if set(header) != set(EXPECTED_HEADER):\n'
     '        return {"status": "refused", "reason": "header_mismatch"}\n',
     ''),
    ("EOD-NOTPUB-AS-REFUSAL", "eod-not-published", EOD,
     '    except zipfile.BadZipFile:\n        return {"status": "not_published"}\n',
     '    except zipfile.BadZipFile:\n        return {"status": "refused", "reason": "not_a_zip"}\n'),
    ("EOD-FINAL-NEVER", "eod-final-after", EOD,
     '    if any(r["status"] == "not_published" for r in results.values()):\n'
     '        return (0 if now_hhmm < final_after else 2), results\n',
     '    if any(r["status"] == "not_published" for r in results.values()):\n'
     '        return 0, results\n'),
    ("EOD-PW-IN-ARGV", "eod-pw-in-argv", EOD,
     '    argv = dbwrite.write_argv(parts)\n'
     '    child_env = dbwrite.w_env(base_env if base_env is not None else os.environ, parts)\n'
     '    proc = live_mod._run_psql(argv, child_env, script_text)\n',
     '    argv = dbwrite.write_argv(parts) + ["--dsn=" + dsn]\n'
     '    child_env = dbwrite.w_env(base_env if base_env is not None else os.environ, parts)\n'
     '    proc = live_mod._run_psql(argv, child_env, script_text)\n'),
    ("EOD-DELETE-ADDED", "eod-upsert-shape", EOD,
     '        "ON CONFLICT (%s) DO UPDATE SET %s;\\nCOMMIT;\\n"\n',
     '        "ON CONFLICT (%s) DO UPDATE SET %s;\\nDELETE FROM public.futures_oi_eod WHERE 1=0;\\nCOMMIT;\\n"\n'),
    ("EOD-NOOP-IGNORES-SHA", "eod-today-noop", EOD,
     '    if all(loaded.get(sym) for sym, _ex in SYMBOL_EXCHANGES):\n'
     '        return 0, None\n',
     ''),

    # ---------------------------------------------------------------------------- eod hotfix (services/futoi/eod.py), 2
    ("EOD-CAST-REMOVED", "eod-explicit-casts", EOD,
     '    out = dbwrite.lit(value, ty, notnull=notnull)\n'
     '    if out == "NULL":\n'
     '        return "NULL::%s" % ty\n'
     '    return out\n',
     '    return dbwrite.lit(value, ty, notnull=notnull)\n'),
    ("EOD-WRITEFAIL-TRACEBACK", "eod-write-failure-handled", EOD,
     '                try:\n'
     '                    send_upsert(dsn, script, base_env=base_env)\n'
     '                except EodWriteFailed as exc:\n'
     '                    result = {"status": "write_failed", "reason": exc.reason}\n'
     '                else:\n'
     '                    result["write_rc"] = "sent"\n'
     '                    if ledger is not None:\n'
     '                        ledger.record_write("futures_oi_eod", len(result["rows"]))\n',
     '                send_upsert(dsn, script, base_env=base_env)\n'
     '                result["write_rc"] = "sent"\n'
     '                if ledger is not None:\n'
     '                    ledger.record_write("futures_oi_eod", len(result["rows"]))\n'),

    # ---------------------------------------------------------------------------- live-entry (cli.py), 1
    ("NO-MAIN", "live-entry", CLI, 'if __name__ == "__main__":\n', 'if False:\n'),

    # ---------------------------------------------------------------------------- live-check-dispatch (cli.py), 1
    ("CHECK-RUNS-SESSION", "live-check-dispatch", CLI,
     '        if args.check:\n', '        if False:\n'),

    # ---------------------------------------------------------------------------- live-clock (live.py), 2
    ("CLOCK-SECOND-00", "live-clock", LIVE,
     '        base = datetime.strptime(day_iso, "%Y-%m-%d").replace(\n'
     '            hour=int(hh), minute=int(mm), second=rows_mod.GRID_SECOND, tzinfo=_IST)\n',
     '        base = datetime.strptime(day_iso, "%Y-%m-%d").replace(\n'
     '            hour=int(hh), minute=int(mm), second=0, tzinfo=_IST)\n'),
    ("CLOCK-ACCUMULATES", "live-clock", LIVE,
     '    def wait_until(self, day_iso, grid_point):\n'
     '        target = self.target_for(day_iso, grid_point)\n'
     '        delta = (target - self._now()).total_seconds()\n',
     '    def wait_until(self, day_iso, grid_point):\n'
     '        target = self.target_for(day_iso, grid_point)\n'
     '        if not hasattr(self, "_last_target"):\n'
     '            self._last_target = self._now()\n'
     '        delta = (target - self._last_target).total_seconds()\n'
     '        self._last_target = target\n'),

    # ---------------------------------------------------------------------------- live-dhan (live.py), 2
    ("TOKEN-CACHED", "live-dhan", LIVE,
     '    def call(self, body, grid_point=None, second=None):\n'
     '        path = creds.resolve_engine_env_path(self._env)\n'
     '        client_id, token = creds.read_dhan_credential(path)\n',
     '    def call(self, body, grid_point=None, second=None):\n'
     '        if not hasattr(self, "_cached"):\n'
     '            path = creds.resolve_engine_env_path(self._env)\n'
     '            self._cached = creds.read_dhan_credential(path)\n'
     '        client_id, token = self._cached\n'),
    ("TOKEN-IN-ERROR", "live-dhan", LIVE,
     '            raise RuntimeError("dhan request failed: %s" % type(exc).__name__) from None\n',
     '            raise RuntimeError("dhan request failed: %s (token=%s)" % (type(exc).__name__, token)) from None\n'),

    # ---------------------------------------------------------------------------- live-sink (live.py), 2
    ("LIVE-PW-IN-ARGV", "live-sink", LIVE,
     '    def send(self, script_text, rows=None):\n'
     '        argv = dbwrite.write_argv(self._parts)\n'
     '        child_env = dbwrite.w_env(self._base_env, self._parts)\n'
     '        proc = _run_psql(argv, child_env, script_text)\n',
     '    def send(self, script_text, rows=None):\n'
     '        argv = dbwrite.write_argv(self._parts) + [self._parts.get("PGPASSWORD", "")]\n'
     '        child_env = dbwrite.w_env(self._base_env, self._parts)\n'
     '        proc = _run_psql(argv, child_env, script_text)\n'),
    ("DSN-ON-ARGV", "live-sink", LIVE,
     '        proc = _run_psql(argv, child_env, script_text)\n'
     '        if proc.returncode != 0:\n'
     '            category = dbwrite.classify_sqlstate(proc.returncode, proc.stderr)\n'
     '            err = RuntimeError(category)\n'
     '            err.category = category\n'
     '            raise err\n',
     '        proc = _run_psql(argv, child_env, script_text)\n'
     '        if proc.returncode != 0:\n'
     '            category = dbwrite.classify_sqlstate(proc.returncode, proc.stderr)\n'
     '            err = RuntimeError("%s pw=%s" % (category, self._parts.get("PGPASSWORD", "")))\n'
     '            err.category = category\n'
     '            raise err\n'),

    # ---------------------------------------------------------------------------- live-distinct-ltp (live.py), 1
    ("DISTINCT-LTP-FROM-SENT", "live-distinct-ltp", LIVE,
     '    def distinct_ltp(self, symbol, expiry_rank):\n        sql = (\n',
     '    def distinct_ltp(self, symbol, expiry_rank):\n        return 0\n        sql = (\n'),

    # ---------------------------------------------------------------------------- live-scripmaster (live.py), 1
    ("FIXTURE-ROWS-LIVE", "live-scripmaster", LIVE,
     '    def fetch(self, today_iso):\n        dsn = self._ro_dsn()\n',
     '    def fetch(self, today_iso):\n        return contracts.DEFAULT_SCRIPMASTER_ROWS\n        dsn = self._ro_dsn()\n'),

    # ---------------------------------------------------------------------------- live-rss (runner.py), 1
    ("RSS-CAP-IGNORED", "live-rss", RUNNER,
     '        if rss_cap_mb is not None and _current_rss_mb() > rss_cap_mb:\n',
     '        if False and rss_cap_mb is not None and _current_rss_mb() > rss_cap_mb:\n'),

    # ---------------------------------------------------------------------------- live-restart-catchup (runner.py), 2
    ("RESTART-BURST", "live-restart-catchup", RUNNER,
     '            if clock_impl.seconds_late(day_iso, gp) > CATCHUP_S:\n                idx += 1\n                continue\n',
     '            pass\n'),
    ("CATCHUP-NEVER", "live-restart-catchup", RUNNER, 'CATCHUP_S = 20\n', 'CATCHUP_S = 999999\n'),

    # ---------------------------------------------------------------------------- live-startup-check (runner.py), 1
    ("STARTUP-CHECK-SKIPPED", "live-startup-check", RUNNER,
     '    if db_write and sink is not None and startup_check_fn is not None:\n',
     '    if False and db_write and sink is not None and startup_check_fn is not None:\n'),

    # ---------------------------------------------------------------------------- live-gate-env (cli.py), 1
    ("GATE-ENV-NOT-SET", "live-gate-env", CLI,
     '        if gate_env_fn is not None:\n'
     '            engine_env = gate_env_fn()\n'
     '            if engine_env is None:\n'
     '                return 2\n',
     '        pass\n'),

    # ---------------------------------------------------------------------------- live-scripmaster-failure (runner.py), 1
    ("SCRIPMASTER-RC-IGNORED", "live-scripmaster-failure", RUNNER,
     '    try:\n'
     '        scripmaster_rows = row_source()\n'
     '    except Exception as exc:  # noqa: BLE001 -- a read failure is a named refusal, not a crash\n'
     '        _write_heartbeat(day_dir, day_iso, "error", None, {}, 0, 0, reason="scripmaster_read_failed")\n'
     '        _close_ledger(ledger_factory(expected_writes=None), "DEPENDENCY_MISSING", 2,\n'
     '                       error_message="scripmaster_read_failed")\n'
     '        return 2\n',
     '    try:\n'
     '        scripmaster_rows = row_source()\n'
     '    except Exception as exc:  # noqa: BLE001 -- a read failure is a named refusal, not a crash\n'
     '        scripmaster_rows = {}\n'),

    # ---------------------------------------------------------------------------- live-scripmaster-expired (live.py), 1
    ("EXPIRED-INCLUDED", "live-scripmaster-expired", LIVE,
     '    def fetch(self, today_iso):\n        dsn = self._ro_dsn()\n        parts = _parse_dsn(dsn)\n',
     '    def fetch(self, today_iso):\n'
     '        dsn = self._ro_dsn()\n'
     '        today_iso = "2000-01-01"\n'
     '        parts = _parse_dsn(dsn)\n'),

    # ---------------------------------------------------------------------------- live-orphan-verdict (runner.py), 1
    ("ORPHAN-VERDICT-NO-SINK", "live-orphan-verdict", RUNNER,
     '        orphan_sink = sink_factory() if (db_write and sink_factory) else None\n',
     '        orphan_sink = None\n'),

    # ---------------------------------------------------------------------------- live-verdict-read, 2
    ("HB-READ-CRASHES", "live-verdict-read", RUNNER,
     '            try:\n'
     '                hb_rows_written = sink.count_today()\n'
     '            except Exception as exc:  # noqa: BLE001 -- degrade the heartbeat, never crash the loop\n'
     '                hb_rows_written = None\n'
     '                hb_rows_error = getattr(exc, "category", type(exc).__name__)\n',
     '            hb_rows_written = sink.count_today()\n'),
    ("SCALAR-PARSE-UNCAUGHT", "live-verdict-read", LIVE,
     '    try:\n        return int(text.strip())\n    except (ValueError, AttributeError):\n        raise VerdictReadFailed("unparseable_scalar") from None\n',
     '    return int(text.strip())\n'),

    # ---------------------------------------------------------------------------- live-verdict-read-fail-keeps-day-open, 1
    ("READ-FAIL-CLOSES-DAY", "live-verdict-read-fail-keeps-day-open", RUNNER,
     '            counters["verdict_read_failed_at"] = _now_utc_iso()\n            _atomic_write_json(counters_path, counters)\n',
     '            counters["verdict_read_failed_at"] = _now_utc_iso()\n'
     '            counters["verdict_written"] = True\n'
     '            _atomic_write_json(counters_path, counters)\n'),

    # ---------------------------------------------------------------------------- live-ledger-lifecycle, 4
    ("LEDGER-NEVER-CLOSED", "live-ledger-lifecycle", RUNNER,
     '    if ledger is None:\n'
     '        return\n'
     '    try:\n'
     '        if reason == "SUCCESS" and exit_code == 0:\n'
     '            ledger.complete()\n'
     '        else:\n'
     '            ledger.exit_with_reason(reason, exit_code=exit_code, error_message=error_message)\n'
     '    except Exception:  # noqa: BLE001 -- the ledger must never change what already happened\n'
     '        pass\n',
     '    return\n'),
    ("LEDGER-CLOSED-TWICE", "live-ledger-lifecycle", RUNNER,
     '    except Exception as exc:  # noqa: BLE001 -- the ONE unexpected-exception close, then re-raise\n'
     '        _close_ledger(ledger, "CRASH", 1, error_message=type(exc).__name__)\n'
     '        raise\n',
     '    except Exception as exc:  # noqa: BLE001 -- the ONE unexpected-exception close, then re-raise\n'
     '        _close_ledger(ledger, "CRASH", 1, error_message=type(exc).__name__)\n'
     '        _close_ledger(ledger, "CRASH", 1, error_message=type(exc).__name__)\n'
     '        raise\n'),
    ("LEDGER-WRITES-NOT-RECORDED", "live-ledger-lifecycle", RUNNER,
     '                    try:\n'
     '                        ledger.record_write("futures_oi_1m", len(rows_for_point))\n'
     '                    except Exception:  # noqa: BLE001 -- the ledger must never break the writer\n'
     '                        pass\n',
     '                    pass\n'),
    ("LEDGER-ERROR-MESSAGE-LEAKS", "live-ledger-lifecycle", RUNNER,
     '        _close_ledger(ledger, "CRASH", 1, error_message=type(exc).__name__)\n        raise\n',
     '        _close_ledger(ledger, "CRASH", 1, error_message=str(exc))\n        raise\n'),

    # ---------------------------------------------------------------------------- live-no-secrets (live.py), 1
    # Two-constant dict-literal form (operator ruling, g4_survivors.md #17): the real-world leak
    # shape is a quoted key and a quoted value as SEPARATE string constants, each individually
    # unremarkable; the guard was strengthened to scan raw source text for this shape, not just
    # regex each constant in isolation.
    ("HARDCODED-SECRET", "live-no-secrets", LIVE,
     'DHAN_QUOTE_URL = "https://api.dhan.co/v2/marketfeed/quote"\n',
     'DHAN_QUOTE_URL = "https://api.dhan.co/v2/marketfeed/quote"\n'
     '_DEBUG_HEADERS = {"access-token": "abcd-1234-leaked-secret"}\n'),

    # ---------------------------------------------------------------------------- G2e live hotfixes' own guards
    ("DSN-NOT-DECODED", "live-dsn-decode", LIVE,
     '        "PGUSER": urllib.parse.unquote(m.group("user")),\n'
     '        "PGPASSWORD": urllib.parse.unquote(m.group("password") or ""),\n',
     '        "PGUSER": m.group("user"),\n'
     '        "PGPASSWORD": m.group("password") or "",\n'),
    ("CONNECT-STOPS", "live-connect-skip", DBWRITE,
     'SKIP_CATEGORIES = frozenset(SKIP_TIER.values()) | {"connect"}\n',
     'SKIP_CATEGORIES = frozenset(SKIP_TIER.values())\n'),

    # ---------------------------------------------------------------------------- G2e item 1/2/3 (runner.py)
    ("VERDICT-NOT-IN-HEARTBEAT", "live-verdict-in-heartbeat", RUNNER,
     '    _write_heartbeat(day_dir, counters.get("day", ""), "verdict", None, contracts_resolved, 0, nr_n,\n'
     '                      reason=(reason if reason is not None else "pass"), rows_written=rows_written,\n'
     '                      exit_code=code, rows_expected_so_far=rows_expected_final(counters),\n'
     '                      no_response_ist=nr_ist, no_response_detail=nr_detail, retried_ok=nr_rescued)\n',
     '    pass\n'),
    ("REFUSAL-NO-LEDGER", "live-refusal-ledger", RUNNER,
     '        _close_ledger(ledger_factory(expected_writes=None), "DEPENDENCY_MISSING", 2,\n'
     '                       error_message="scripmaster_read_failed")\n',
     '\n'),
    ("RSS-NOT-IN-HEARTBEAT", "live-heartbeat-rss", RUNNER,
     '        "rows_read_error": rows_read_error, "exit_code": exit_code,\n'
     '        "peak_rss_kb": _peak_rss_kb(), "rows_expected_so_far": rows_expected_so_far,\n',
     '        "rows_read_error": rows_read_error, "exit_code": exit_code,\n'
     '        "rows_expected_so_far": rows_expected_so_far,\n'),

    # ---------------------------------------------------------------------------- G2e item 4 (tier map, dbwrite.py)
    ("LOCK-STOPS", "futoi-errors-db", DBWRITE,
     'SKIP_TIER = {"57014": "statement_timeout", "55P03": "lock", "40P01": "lock"}\n',
     'SKIP_TIER = {"57014": "statement_timeout"}\n'),

    # ---------------------------------------------------------------------------- R5-B item 1 (eod ledger label, cli.py), 3
    ("EOD-WRITING-RUN-AS-SKIPPED", "eod-ledger-partial", CLI,
     '            if rc == 0:\n'
     '                if written:\n'
     '                    ledger.complete(notes="partial: %s waiting; %s" % (", ".join(waiting), wrote_note))\n'
     '                else:\n'
     '                    ledger.exit_with_reason("SKIPPED_NO_INPUT", exit_code=0, notes="waiting")\n',
     '            if rc == 0:\n'
     '                ledger.exit_with_reason("SKIPPED_NO_INPUT", exit_code=0, notes="waiting")\n'),
    ("EOD-DRYRUN-COUNTS-AS-WRITE", "eod-ledger-dryrun", CLI,
     '            written = [sym for sym, _ex in eod_mod.SYMBOL_EXCHANGES\n'
     '                       if (results.get(sym) or {}).get("status") == "ok"\n'
     '                       and (results.get(sym) or {}).get("write_rc") == "sent"]\n',
     '            written = [sym for sym, _ex in eod_mod.SYMBOL_EXCHANGES\n'
     '                       if (results.get(sym) or {}).get("status") == "ok"]\n'),
    ("EOD-FINAL-PARTIAL-AS-SUCCESS", "eod-ledger-final-partial", CLI,
     '            else:\n'
     '                ledger.exit_with_reason("DEPENDENCY_MISSING", exit_code=rc,\n'
     '                                         error_message="not_published", notes=wrote_note)\n',
     '            elif written:\n'
     '                ledger.complete(notes=wrote_note)\n'
     '            else:\n'
     '                ledger.exit_with_reason("DEPENDENCY_MISSING", exit_code=rc,\n'
     '                                         error_message="not_published", notes=wrote_note)\n'),

    # ---------------------------------------------------------------------------- R5-B item 8 (verdict heartbeat, runner.py), 1
    ("VERDICT-HB-EXPECTED-NONE", "verdict-hb-expected", RUNNER,
     '                      exit_code=code, rows_expected_so_far=rows_expected_final(counters),\n',
     '                      exit_code=code,\n'),

    # ---------------------------------------------------------------------------- MR-FOI5 engine ruling 3 (no-response in verdict heartbeat), 3
    ("VERDICT-HB-NR-COUNT-ZERO", "verdict-hb-no-response", RUNNER,
     '    _write_heartbeat(day_dir, counters.get("day", ""), "verdict", None, contracts_resolved, 0, nr_n,\n',
     '    _write_heartbeat(day_dir, counters.get("day", ""), "verdict", None, contracts_resolved, 0, 0,\n'),
    ("VERDICT-HB-NR-TIMES-DROPPED", "verdict-hb-no-response", RUNNER,
     '                      no_response_ist=nr_ist, no_response_detail=nr_detail, retried_ok=nr_rescued)\n',
     '                      no_response_ist=None, no_response_detail=nr_detail, retried_ok=nr_rescued)\n'),
    # ---------------------------------------------------------------------------- engine ruling 2 Jan 2027 (failure class + one retry), 7
    ("QUOTE-RETRY-NEVER", "verdict-hb-failure-class", RUNNER,
     '    return "retry" if left >= RETRY_WAIT_S + RETRY_CALL_BUDGET_S + RETRY_MIN_LEFT_S else "not_tried_late"\n',
     '    return "not_tried_late"\n'),
    ("FAILURE-CLASS-DROPPED", "verdict-hb-failure-class", RUNNER,
     '            failures[idx] = {"first": first_desc, "retry": retry_desc}\n',
     '            pass\n'),
    ("FAILURE-CLASS-FROM-RETRY", "verdict-hb-failure-class", RUNNER,
     '            failures[idx] = {"first": first_desc, "retry": retry_desc}\n',
     '            failures[idx] = {"first": retry_desc, "retry": retry_desc}\n'),
    ("BODY-IN-RECORD", "verdict-hb-failure-class", RUNNER,
     '                retry_desc = "ok" if cls == "ok" else quote_source.describe(cls, http_status, exc_name)\n',
     '                retry_desc = "ok" if cls == "ok" else quote_source.describe(cls, http_status, body_text)\n'),
    ("RETRY-IGNORES-NEXT-MINUTE", "quote-retry-timing", RUNNER,
     '    return "retry" if left >= RETRY_WAIT_S + RETRY_CALL_BUDGET_S + RETRY_MIN_LEFT_S else "not_tried_late"\n',
     '    return "retry"\n'),
    ("RETRY-NO-PAUSE", "quote-retry-timing", RUNNER,
     '                if pause is not None:\n                    pause(RETRY_WAIT_S)\n',
     '                if pause is not None:\n                    pass\n'),
    ("RETRY-BOUNDARY-STRICT", "quote-retry-timing", RUNNER,
     '    return "retry" if left >= RETRY_WAIT_S + RETRY_CALL_BUDGET_S + RETRY_MIN_LEFT_S else "not_tried_late"\n',
     '    return "retry" if left > RETRY_WAIT_S + RETRY_CALL_BUDGET_S + RETRY_MIN_LEFT_S else "not_tried_late"\n'),
    ("VERDICT-HB-NR-TIMES-OFF-BY-ONE", "verdict-hb-no-response", RUNNER,
     '    times = [grid[i][0] for i in idx if i < len(grid)]\n',
     '    times = [grid[i + 1][0] for i in idx if i + 1 < len(grid)]\n'),
    # engine review of PR #120 (26 Dec): no stand-in date when the counters carry no day
    ("VERDICT-HB-NR-FALLBACK-DATE", "verdict-hb-no-response", RUNNER,
     '    day = counters.get("day")\n    if not day:\n        return len(idx), []\n',
     '    day = counters.get("day") or "2026-01-01"\n'),
    ("VERDICT-HB-NR-NO-DAY-COUNT-ZERO", "verdict-hb-no-response", RUNNER,
     '        return len(idx), []\n',
     '        return 0, []\n'),
]

# Isolation-proof sentinel (not counted in MUTANTS): a deliberate syntax error in the copy, run
# against a cheap guard. Must be CAUGHT (the copy is seen) while the worktree's services/futoi is
# byte-identical before and after (sha256, printed) -- proves the copy is what gets run, never the
# worktree, and that a broken copy cannot leak a crash into the worktree itself.
SENTINEL = ("SENTINEL-SYNTAX-ERROR", "futoi-off", DDL,
            'CONFLICT_KEY_COLUMNS = ("symbol", "expiry_date", "ts")\n',
            'CONFLICT_KEY_COLUMNS = ("symbol", "expiry_date", "ts")\ndef ((( broken syntax\n')


def _tree_sha256(root):
    h = hashlib.sha256()
    for rel in sorted(COPY_REL):
        base = os.path.join(root, rel)
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(n for n in dirnames if n != "__pycache__")
            for name in sorted(filenames):
                p = os.path.join(dirpath, name)
                relp = os.path.relpath(p, root)
                with open(p, "rb") as fh:
                    data = fh.read()
                h.update(relp.encode("utf-8"))
                h.update(data)
    return h.hexdigest()


def copy_tree(dst):
    for rel in COPY_REL:
        src = os.path.join(REPO, rel)
        out = os.path.join(dst, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copytree(src, out, ignore=shutil.ignore_patterns("__pycache__"))


def patch(root, rel, old, new):
    p = os.path.join(root, rel)
    with open(p, "rb") as fh:
        text = fh.read().decode("utf-8")
    if text.count(old) != 1:
        return False, text.count(old)
    with open(p, "wb") as fh:
        fh.write(text.replace(old, new).encode("utf-8"))
    return True, 1


# The driver runs in a FRESH python3 subprocess, cwd=REPO (so `import services`/`import tests`/
# `import core` resolve from the worktree via sys.path[''] -- the implicit cwd entry). It then
# installs the MUTATED services.futoi package tree into sys.modules, ahead of anything the worktree
# could supply, before importing the test module that owns the named guard.
_DRIVER_SRC = r'''
import importlib.util
import os
import sys
import traceback
import types

def main():
    mutated_root, module_name, guard_name, root_redirect = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    # Running as `python3 <script_path>` puts dirname(script_path) at sys.path[0], NOT cwd -- insert
    # cwd (the harness sets cwd=REPO) explicitly so `import services`/`tests`/`core` resolve from it.
    sys.path.insert(0, os.getcwd())
    os.environ["FUTOI_MUTANT_ROOT"] = mutated_root
    futoi_dir = os.path.join(mutated_root, "services", "futoi")
    import services as _services_pkg
    order = ["ddl", "eod_ddl", "creds", "contracts", "quote_source", "rows", "dbwrite", "runner",
             "eod", "cli", "live"]
    init_spec = importlib.util.spec_from_file_location(
        "services.futoi", os.path.join(futoi_dir, "__init__.py"),
        submodule_search_locations=[futoi_dir])
    futoi_pkg = importlib.util.module_from_spec(init_spec)
    sys.modules["services.futoi"] = futoi_pkg
    setattr(_services_pkg, "futoi", futoi_pkg)
    pending = []
    for name in order:
        full = "services.futoi." + name
        spec = importlib.util.spec_from_file_location(full, os.path.join(futoi_dir, name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[full] = mod
        setattr(futoi_pkg, name, mod)
        pending.append((spec, mod))
    init_spec.loader.exec_module(futoi_pkg)
    for spec, mod in pending:
        spec.loader.exec_module(mod)

    testmod = importlib.import_module(module_name)
    if hasattr(testmod, "FUTOI_PKG_DIR"):
        testmod.FUTOI_PKG_DIR = futoi_dir
    if root_redirect == "1" and hasattr(testmod, "ROOT"):
        testmod.ROOT = mutated_root

    guards = dict(testmod.GUARDS)
    fn = guards[guard_name]
    try:
        ok, msg = fn()
    except Exception as exc:  # noqa: BLE001 -- a crash is a FAIL (and counts as CAUGHT), never silent
        ok, msg = False, "%s: %s" % (type(exc).__name__, exc)
        traceback.print_exc()
    print("GUARD %s %s %s" % (guard_name, "PASS" if ok else "FAIL", msg))
    sys.exit(0 if ok else 1)

main()
'''


def _write_driver(path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(_DRIVER_SRC)


def run_guard(driver_path, mutated_root, module_name, guard_name, timeout=120):
    root_redirect = "1" if guard_name in ROOT_REDIRECT_GUARDS else "0"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

    def _limit_as():
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (700_000 * 1024, 700_000 * 1024))

    try:
        r = subprocess.run(
            [sys.executable, driver_path, mutated_root, module_name, guard_name, root_redirect],
            cwd=REPO, capture_output=True, text=True, env=env, timeout=timeout, preexec_fn=_limit_as,
        )
        return r.returncode, (r.stdout + r.stderr).strip().splitlines(), False
    except subprocess.TimeoutExpired:
        return None, ["TIMEOUT after %ds" % timeout], True


def _sub_patches(rel, old, new):
    """A mutant's target is either one (rel, old, new) triple, or (for a multi-file/multi-
    substitution mutant like OFF-WRITES) a list of such triples in `rel`, with `old`/`new` unused."""
    return rel if isinstance(rel, list) else [(rel, old, new)]


def anchor_check():
    bad = []
    seen_names = set()
    for name, guard, rel, old, new in MUTANTS:
        if name in seen_names:
            bad.append("%s: mutant name repeated" % name)
        seen_names.add(name)
        if guard not in GUARD_MODULE:
            bad.append("%s: guard %r not in GUARD_MODULE" % (name, guard))
        for sub_rel, sub_old, _sub_new in _sub_patches(rel, old, new):
            path = os.path.join(REPO, sub_rel)
            if not os.path.isfile(path):
                bad.append("%s: target %s does not exist" % (name, sub_rel))
                continue
            with open(path, "rb") as fh:
                text = fh.read().decode("utf-8")
            n = text.count(sub_old)
            if n != 1:
                bad.append("%s: old text occurs %d times in %s, want exactly 1" % (name, n, sub_rel))
    n_guards = len({g for _n, g, _r, _o, _ne in MUTANTS})
    print("ANCHORS %d / %d / %d bad" % (len(MUTANTS), n_guards, len(bad)))
    for b in bad[:40]:
        print("  BAD:", b)
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--only", default=None)
    ap.add_argument("-j", type=int, default=1)
    ap.add_argument("--anchor-check", action="store_true")
    a = ap.parse_args()

    if a.anchor_check:
        return anchor_check()

    if datetime_in_rule23_window() and a.j > 1:
        print("refused: -j 2 is only allowed outside 08:30-15:40 IST on weekdays (rule 23)")
        return 2

    driver_dir = tempfile.mkdtemp(prefix="futoi_mut_driver_")
    driver_path = os.path.join(driver_dir, "_driver.py")
    _write_driver(driver_path)

    before_sha = _tree_sha256(REPO)
    print("worktree services/futoi+docs/futoi sha256 BEFORE: %s" % before_sha)

    sel = [m for m in MUTANTS if a.only in (None, m[0])]
    guards = sorted({m[1] for m in sel})
    skipped = sorted(m[0] for m in sel if SKIP.get(m[0], (False, ""))[0])

    caught = ctl_ok = 0
    fails = []
    timeouts = []

    def run_one_control(g):
        tmp = tempfile.mkdtemp(prefix="futoi_ctl_")
        try:
            copy_tree(tmp)
            module = GUARD_MODULE[g]
            rc, out, _to = run_guard(driver_path, tmp, module, g)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        return rc, out

    def run_one_mutant(name, guard, rel, old, new):
        tmp = tempfile.mkdtemp(prefix="futoi_mut_")
        try:
            copy_tree(tmp)
            for sub_rel, sub_old, sub_new in _sub_patches(rel, old, new):
                ok_apply, n = patch(tmp, sub_rel, sub_old, sub_new)
                if not ok_apply:
                    return "NOTAPPLIED", "%s:%s" % (sub_rel, n), []
            module = GUARD_MODULE[guard]
            rc, out, timed_out = run_guard(driver_path, tmp, module, guard)
            return rc, out, timed_out
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # Sentinel: must be CAUGHT; the worktree must stay byte-identical throughout.
    s_name, s_guard, s_rel, s_old, s_new = SENTINEL
    rc_s, out_s, timeout_s = run_one_mutant(s_name, s_guard, s_rel, s_old, s_new)
    sentinel_caught = (rc_s == 1) or (rc_s not in (0,)) or timeout_s
    print("SENTINEL %-22s %s rc=%r %s" % (
        s_name, "CAUGHT" if sentinel_caught else "MISSED", rc_s, (out_s[-1:] if out_s else "")))
    if not sentinel_caught:
        print("FUTOI MUTANTS FAIL: isolation sentinel was not caught -- the mutated copy is not being seen")
        return 1

    import concurrent.futures as _cf

    for rep in range(a.repeat):
        with _cf.ThreadPoolExecutor(max_workers=max(1, a.j)) as pool:
            ctl_results = dict(zip(guards, pool.map(run_one_control, guards)))
        for g in guards:
            rc, out = ctl_results[g]
            ok = rc == 0
            ctl_ok += ok
            print("rep %d CONTROL %-26s %s" % (rep + 1, g, "PASS" if ok else "FAIL rc=%r %s" % (rc, out[-1:])))
            if not ok:
                fails.append("control %s rep %d" % (g, rep + 1))

        run_sel = [m for m in sel if m[0] not in skipped]
        with _cf.ThreadPoolExecutor(max_workers=max(1, a.j)) as pool:
            mut_results = list(pool.map(lambda m: run_one_mutant(*m), run_sel))
        for name in sorted(m[0] for m in sel if m[0] in skipped):
            guard = dict((m[0], m[1]) for m in sel)[name]
            print("rep %d %-26s %-26s SKIPPED (%s)" % (rep + 1, name, guard, SKIP[name][1]))
        for (name, guard, rel, old, new), (rc, out, timed_out) in zip(run_sel, mut_results):
            if rc == "NOTAPPLIED":
                print("rep %d %-26s MUTANT NOT APPLIED (%s occurs %s times)" % (rep + 1, name, rel, out))
                fails.append("%s not applied" % name)
                continue
            caught_this = timed_out or (rc != 0 and rc is not None)
            caught += caught_this
            tag = "TIMEOUT" if timed_out else ("CAUGHT" if caught_this else "MISSED rc=%r" % rc)
            if timed_out:
                timeouts.append("%s rep %d" % (name, rep + 1))
            line = next((l for l in out if l.startswith("GUARD ")), out[-1] if out else "")
            print("rep %d %-26s %-26s %s  %s" % (rep + 1, name, guard, tag, line[:160]))
            if not caught_this:
                fails.append("%s rep %d" % (name, rep + 1))

    after_sha = _tree_sha256(REPO)
    print("worktree services/futoi+docs/futoi sha256 AFTER:  %s" % after_sha)
    if after_sha != before_sha:
        print("FUTOI MUTANTS FAIL: the worktree's services/futoi or docs/futoi changed during the run")
        return 1

    n_m, n_g = len(sel) - len(skipped), len(guards)
    sk = ", %d skipped (%s)" % (len(skipped), ", ".join(skipped)) if skipped else ""
    if timeouts:
        print("Timeouts (counted as caught, listed separately): %s" % "; ".join(timeouts))
    if not fails:
        print("FUTOI MUTANTS PASS (%d/%d caught x%d%s, %d/%d controls x%d)" % (
            n_m, n_m, a.repeat, sk, n_g, n_g, a.repeat))
        return 0
    print("FUTOI MUTANTS FAIL (%d/%d caught%s, %d/%d controls; %s)" % (
        caught, n_m * a.repeat, sk, ctl_ok, n_g * a.repeat, "; ".join(fails[:10])))
    return 1


def datetime_in_rule23_window():
    import datetime as _dt
    try:
        from zoneinfo import ZoneInfo
        now = _dt.datetime.now(ZoneInfo("Asia/Kolkata"))
    except Exception:  # noqa: BLE001
        return False
    if now.weekday() >= 5:
        return False
    t = now.time()
    return _dt.time(8, 30) <= t <= _dt.time(15, 40)


if __name__ == "__main__":
    sys.exit(main())


