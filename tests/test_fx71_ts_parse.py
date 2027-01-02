#!/usr/bin/env python3
"""FX-71 (FIX1; engine 2 Jan 2027 09:14 IST): live programs read a database time through core.ts_parse.parse_pg_ts.

The database drops trailing zeros from a time's fraction of a second ('...03:35:07.1234+00:00'), and the box's
Python 3.10 fromisoformat takes only 0, 3 or 6 digits, so a bare fromisoformat fails on about one time in ten.
FX-69/FX-70 (#233) cured three places and a fourth; this cures the rest the production crontab can reach, in the
engine's order, and adds a guard so a new one cannot come in unseen. Python 3.11 and later accept these forms, so
cells S1-S4 are red on the old code only under 3.10; a green run on 3.11+ proves nothing about them.

What each cell would catch (CLAUDE.md rule 0):
  G1 guard: a datetime.fromisoformat call in any program the production crontab starts (docs/registers/aws_crontab.txt,
     the scripts its shell wrappers and run_merdian_shadow_runner_aws.py start, and the repo modules they import)
     that is not on SAFE below, by file and enclosing function, with its reason               -- red on bddd77d
  G2 control: the guard finds the file set it should (the crontab's own programs and the runner's children are in
     it) and the one bare call planted in a copy of a reached file is reported                -- passes on bddd77d
  S1 build_momentum_features_local.parse_ts reads all 7 fraction widths (site 1: 197, 202, 225, 272) -- red on 3.10
  S2 build_market_state_snapshot_local._apply_recency_floor: a row 30 minutes old with a 4-digit fraction is
     treated as absent, not passed through (site 2)                                           -- red on 3.10
  S3 compute_structural_divergence_local.recency_stale: such a gamma row is flagged stale (site 3) -- red on 3.10
  S4 compute_options_flow_local.parse_ts reads all 7 widths, so a flow row keeps the chain's time (site 4)
                                                                                              -- red on 3.10
  S6 refresh_health_dashboard get_minutes_old: a time 10 minutes old reads 10, not 999 (site 6). Red on every
     Python: the method subtracted an aware time from a naive utcnow(), so it returned 999 for every row
Offline: no network, no database; dotenv, supabase, postgrest and the ledger are stubbed before import.
Run: python3 tests/test_fx71_ts_parse.py   (exit 0 PASS, 1 FAIL)
"""
import ast
import contextlib
import importlib.util
import io
import os
import re
import sys
import tempfile
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
UTC = timezone.utc
FRACS = ["", ".1", ".12", ".123", ".1234", ".12345", ".123456"]

# ------------------------------------------------------------------------------------------------ the guard
LAUNCHERS = {"run_merdian_shadow_runner_aws.py"}     # starts its children by file name, not by import

# (file, enclosing function) -> why a bare fromisoformat there is safe. Keyed by function, not line, so it does
# not decay when a file is edited above the call. A new call in a listed function is still caught by the count.
SAFE = {
    ("core/ts_parse.py", "parse_pg_ts"): (1, "the shared parser itself: pads the fraction and the offset first"),
    ("check_contracts_shadow.py", "parse_ts"): (1, "pads the fraction to 6 digits first (FRAC_RE)"),
    ("merdian_compute/volatility.py", "parse_iso_dt"): (1, "pads the fraction to 6 digits first"),
    ("merdian_compute/volatility.py", "parse_iso_date"): (1, "date columns (trade_date, expiry_date): no fraction"),
    ("merdian_compute/gamma.py", "*"): (1, "pads the fraction to 6 digits first"),
    ("merdian_compute/cycle.py", "*"): (1, "_norm_frac first"),
    ("core/dhan_refusal.py", "_ts"): (2, "on a ValueError pads the fraction and parses again"),
    ("build_market_spot_session_markers.py", "parse_ts"): (1, "_norm_frac first"),
    ("reconcile_gex_cycle_history_session_local.py", "*"): (1, "_norm_frac first"),
    ("compile_market_environment_local.py", "*"): (2, "pads the fraction first; on failure drops it"),
    ("scripts/eod_health_check.py", "_as_utc"): (1, "its inputs are the day's bounds, 'YYYY-MM-DD', not stored times"),
    ("scripts/eod_health_check.py", "*"): (1, "pads the fraction to 6 digits first"),
    ("accrue_expiry_outcomes.py", "*"): (1, "a --as-of date argument"),
    ("relate_ambient_to_open_local.py", "*"): (1, "a --for-session date argument"),
    ("ingest_participant_positioning.py", "*"): (1, "a trade date, 'YYYY-MM-DD'"),
    ("refresh_dhan_token.py", "*"): (2, "its own stamp and status files, written by Python isoformat()"),
    ("morning_readiness.py", "dhan_login_time"): (1, "the login stamp file, written by Python isoformat()"),
    ("morning_readiness.py", "_ist_stamp"): (1, "the retail box's JSON, not this database"),
    ("monitor_orchestrator_health.py", "*"): (3, "its own alert-state file, written by Python isoformat()"),
    ("validate_compute_contracts.py", "*"): (1, "its own alert-state file, written by Python isoformat()"),
    ("run_option_snapshot_intraday_runner.py", "_parse_iso_datetime"): (1, "its heartbeat file, written by Python"),
    # Site 5: bar_ts of hist_spot_bars_1m. Safe only if every bar time is a whole second or has 0/3/6 digits;
    # the engine's count ('5 check', FX-71 statement) decides. Until it is read, these stay listed AS PENDING.
    ("backfill_cas_close_from_daily.py", "fetch_existing_close_bars"): (1, "PENDING site 5: bar_ts whole minutes?"),
    ("build_ict_htf_zones.py", "*"): (1, "PENDING site 5: bar_ts whole minutes?"),
    ("detect_ict_patterns_runner.py", "*"): (1, "PENDING site 5: bar_ts whole minutes?"),
}


def _read(f):
    return (REPO / f).read_text(encoding="utf-8-sig", errors="replace")


def reached_files(crontab_text):
    seeds = set()
    for line in crontab_text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("SHELL="):
            continue
        for m in re.findall(r"([\w./-]+\.(?:py|sh))", s):
            m = m.replace("/home/ssm-user/meridian-engine/", "")
            if (REPO / m).exists():
                seeds.add(m)
    files, todo = set(), sorted(seeds)
    while todo:
        f = todo.pop()
        if f in files:
            continue
        files.add(f)
        txt, nxt = _read(f), set()
        if f.endswith(".sh") or f in LAUNCHERS:
            nxt |= {m for m in re.findall(r"([\w/]+\.(?:py|sh))", txt) if (REPO / m).exists()}
        if f.endswith(".py"):
            for n in ast.walk(ast.parse(txt)):
                mods = [n.module] if isinstance(n, ast.ImportFrom) and n.module else \
                    [a.name for a in n.names] if isinstance(n, ast.Import) else []
                for mm in mods:
                    c = mm.replace(".", "/") + ".py"
                    if (REPO / c).exists():
                        nxt.add(c)
        todo += sorted(nxt - files)
    return files


def bare_calls(f, src=None):
    """(function, line) of every fromisoformat call on something other than date/time."""
    tree = ast.parse(src if src is not None else _read(f))
    out = []

    def walk(node, fn):
        for ch in ast.iter_child_nodes(node):
            name = ch.name if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn == "<module>" else fn
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn == "<module>":
                name = ch.name
            if isinstance(ch, ast.Call) and isinstance(ch.func, ast.Attribute) and ch.func.attr == "fromisoformat":
                base = ast.unparse(ch.func.value)
                if base.split(".")[-1].lstrip("_") not in ("date", "time"):
                    out.append((fn, ch.lineno))
            walk(ch, name)
    walk(tree, "<module>")
    return out


def offenders(files, planted=None):
    bad = []
    for f in sorted(x for x in files if x.endswith(".py")):
        calls = bare_calls(f, planted.get(f) if planted else None)
        per = {}
        for fn, ln in calls:
            key = (f, fn) if (f, fn) in SAFE else (f, "*") if (f, "*") in SAFE else None
            if key is None:
                bad.append(f"{f}:{ln} in {fn}()")
                continue
            per[key] = per.get(key, 0) + 1
        for key, n in per.items():
            if n > SAFE[key][0]:
                bad.append(f"{key[0]} in {key[1]}(): {n} calls, {SAFE[key][0]} listed")
    return bad


CRONTAB = _read("docs/registers/aws_crontab.txt")
results = []


def cell(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as e:  # noqa: BLE001 -- a cell reports any failure as its own
        results.append((name, False, f"{type(e).__name__}: {e}"))


def g1():
    bad = offenders(reached_files(CRONTAB))
    assert bad == [], "bare fromisoformat on a database time: " + "; ".join(bad)


def g2():
    files = reached_files(CRONTAB)
    for must in ("run_merdian_shadow_runner_aws.py", "build_momentum_features_local.py",
                 "compute_options_flow_local.py", "scripts/eod_health_check.py", "core/ts_parse.py"):
        assert must in files, f"{must} not reached: the guard would not see it"
    src = _read("build_wcb_snapshot_local.py") + "\n\ndef _planted(v):\n    return datetime.fromisoformat(v)\n"
    bad = offenders({"build_wcb_snapshot_local.py"}, planted={"build_wcb_snapshot_local.py": src})
    assert bad and "_planted" in bad[0], bad


# ------------------------------------------------------------------------------------------------ site cells
def stub():
    os.environ.setdefault("SUPABASE_URL", "https://x.invalid")
    os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "test-not-a-key")
    sys.modules["dotenv"] = types.SimpleNamespace(load_dotenv=lambda *a, **k: None)
    sys.modules["postgrest"] = types.ModuleType("postgrest")
    sys.modules["postgrest.exceptions"] = types.SimpleNamespace(APIError=Exception)
    sys.modules["supabase"] = types.SimpleNamespace(create_client=lambda *a, **k: object(), Client=object)
    sys.modules["core.execution_log"] = types.SimpleNamespace(ExecutionLog=object)


def load(name, rel):
    stub()
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    return m


def aged(minutes, frac=".1234"):
    return (datetime.now(UTC) - timedelta(minutes=minutes)).isoformat()[:19] + frac + "+00:00"


def s1():
    m = load("bmf71", "build_momentum_features_local.py")
    got = {f: m.parse_ts(f"2027-01-04T03:35:07{f}+00:00") for f in FRACS}
    assert all(v is not None for v in got.values()), {f or "(none)": v for f, v in got.items()}


def s2():
    m = load("bms71", "build_market_state_snapshot_local.py")
    with contextlib.redirect_stderr(io.StringIO()):
        old = m._apply_recency_floor({"ts": aged(30)}, "market_breadth_intraday", "FX71_UNSET_FLOOR", 15)
        new = m._apply_recency_floor({"ts": aged(5)}, "market_breadth_intraday", "FX71_UNSET_FLOOR", 15)
    assert old == (None, True) and new[1] is False and new[0] is not None, (old, new)


def s3():
    m = load("csd71", "compute_structural_divergence_local.py")
    with contextlib.redirect_stderr(io.StringIO()):
        old = m.recency_stale({"ts": aged(30)}, "FX71_UNSET_FLOOR", 15)
        new = m.recency_stale({"ts": aged(5)}, "FX71_UNSET_FLOOR", 15)
    assert old is True and new is False, (old, new)


def s4():
    m = load("cof71", "compute_options_flow_local.py")
    got = {f: m.parse_ts(f"2027-01-04T03:35:07{f}+00:00") for f in FRACS}
    assert all(v is not None for v in got.values()), {f or "(none)": v for f, v in got.items()}


def s6():
    m = load("rhd71", "refresh_health_dashboard.py")
    d = m.DashboardRefresh()
    got = {f: d.get_minutes_old(aged(10, f)) for f in FRACS}
    assert all(v in (9, 10, 11) for v in got.values()), got


for n, f in [("G1", g1), ("G2", g2), ("S1", s1), ("S2", s2), ("S3", s3), ("S4", s4), ("S6", s6)]:
    cell(n, f)

bad = [r for r in results if not r[1]]
for n, ok, why in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {n}  {why[:400]}")
pending = sorted({k[0] for k, v in SAFE.items() if v[1].startswith("PENDING")})
if pending:
    print("  listed as PENDING the site-5 count: " + ", ".join(pending))
print(f"python {sys.version.split()[0]}")
if bad:
    print(f"FX-71 TS PARSE FAIL ({len(bad)})")
    sys.exit(1)
print(f"FX-71 TS PARSE PASS ({len(results)}/{len(results)})")
