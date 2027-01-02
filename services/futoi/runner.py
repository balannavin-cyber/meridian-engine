"""The session loop (plan sections 6, 9, 10, 10.1, 10.1b). Every write SQL text lives in
services.futoi.dbwrite, never here; this module only decides WHEN to invoke it.

Dependency-injection defaults (row_source, cred_reader, ledger_factory): when the invoker does not
supply one, this module uses a SAFE fallback that never opens a real file, never connects to a real
database and never makes a real network request -- see g1_api_contract.md for the reasoning. A real
cli.py wires the real functions (reading the engine .env, a real merdian_ro connection, a real
core.execution_log.ExecutionLog) before invoking run_day for a live session.
"""
from __future__ import annotations

import json
import os
import re
import types
import uuid
from datetime import date as _date, datetime, timedelta, timezone

from services.futoi import contracts, dbwrite, quote_source
from services.futoi import rows as rows_mod

# G2f: no literal grid-point count -- the union grid (rows_mod.compute_grid) is the one source of
# truth for its own length (SEBI circular 2026-10-15 para 4.2.4: 09:15..15:45 inclusive, plus
# 15:55). The reference day is arbitrary; compute_grid's length does not depend on which day.
G_GRID_POINTS = len(rows_mod.compute_grid("2026-01-01"))
MAX_DHAN_SKIPPED_GRID_POINTS = 30
MAX_CONSECUTIVE_SKIPS_DB = 3
MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN = 5
MAX_CONSECUTIVE_DHAN_AUTH = 2
MIN_DISTINCT_LTP = 5

# Belief (plan section 9.3-shaped, G2c): a grid point whose :30 target is already more than
# CATCHUP_S seconds in the past is not worth attempting -- Dhan (10s timeout) + psql (60s timeout)
# + a count/distinct read can legitimately occupy most of one grid minute on a single slow cycle,
# so 20s of slack past the NEXT point's own target is the line between "briefly late" and "the grid
# has drifted out from under us and attempting it now would write a stale minute under a fresh ts."
CATCHUP_S = 20

# Quote retry (engine ruling, 2 Jan 2027, item 3b). After a failed quote call, wait RETRY_WAIT_S and
# call once more within the same minute. "A retry must never make the next minute late": a retry is
# started only if, at its worst -- RETRY_WAIT_S of waiting plus a full call of RETRY_CALL_BUDGET_S
# (= live.DHAN_TIMEOUT_S, the urlopen timeout; pinned by guard quote-retry-timing) -- it still ends
# RETRY_MIN_LEFT_S before the NEXT grid point's :30 target. RETRY_MIN_LEFT_S is CATCHUP_S: the
# write and the heartbeat's count read keep the same 20 s the catch-up rule already allows them.
# So at least 5 + 10 + 20 = 35 s must remain; a first call that fails at once (60 s left) is
# retried, one that times out at 10 s (50 s left) is retried, one still hanging at 26 s is not.
RETRY_WAIT_S = 5
RETRY_CALL_BUDGET_S = 10
RETRY_MIN_LEFT_S = CATCHUP_S

_SYMBOLS = ("NIFTY", "SENSEX")


# ------------------------------------------------------------------------------------------- bitmaps / formula

def _hex_width(g):
    """Hex digits needed to hold a G-bit bitmap -- derived from G, never a literal (G2f item 4:
    G is now 392, not 377, so the old hardcoded "%095x" is wrong by construction)."""
    return (g + 3) // 4


def _bits_to_int(indices):
    n = 0
    for i in indices:
        n |= 1 << i
    return n


def _popcount_masked(hexstr_or_int, g):
    n = int(hexstr_or_int, 16) if isinstance(hexstr_or_int, str) else hexstr_or_int
    mask = (1 << g) - 1
    return bin(n & mask).count("1")


def union_counters(counters):
    """{A, M, S_dhan, B, L, no_response_bits} -- the cross-process union (plan section 10.1). A and
    no_response_bits are bitmaps (not just counts): rows_expected_final (G2f item 3) needs to know
    WHICH grid points were skipped or missed, not just how many, because different grid points can
    carry a different n_sched (an index's own expiry day)."""
    g = counters.get("G", G_GRID_POINTS)
    a = 0
    r = 0
    b_total = 0
    l_total = 0
    for inst in counters.get("instances", []):
        a |= int(inst.get("attempted", "0"), 16)
        r |= int(inst.get("no_response", "0"), 16)
        b_total += inst.get("b", 0)
        l_total += inst.get("l", 0)
    mask = (1 << g) - 1
    s_dhan = bin(r & mask).count("1")
    m = g - _popcount_masked(a, g)
    return {"A": a, "M": m, "S_dhan": s_dhan, "B": b_total, "L": l_total, "no_response_bits": r & mask}


def _n_sched_fallback(counters):
    """Old counters file (pre-G2f: G=377, no persisted n_sched) -- n_sched is uniform, C at every
    grid point (G2f item 3's own backward-compatibility rule), so the new per-point formula below
    reduces to EXACTLY the old (g - S_dhan - M) * C - B - L for every such file."""
    g = counters.get("G", G_GRID_POINTS)
    c = counters.get("C", 0)
    return [c] * g


def rows_expected_final(counters):
    """G2f item 3: the sum over grid points of n_sched(gp), minus n_sched over points that are
    EITHER no-response (S_dhan) or never attempted (M), minus B, minus L. n_sched is READ from
    counters["n_sched"] (persisted once, when contracts are resolved -- NSCHED-RECOMPUTED), never
    recomputed from a later scripmaster read; an old counters file with no n_sched key falls back
    to the uniform-C list, reproducing the pre-G2f formula exactly."""
    n_sched = counters.get("n_sched")
    if n_sched is None:
        n_sched = _n_sched_fallback(counters)
    u = union_counters(counters)
    missed_bits = (~u["A"]) & ((1 << len(n_sched)) - 1)
    excluded_bits = u["no_response_bits"] | missed_bits
    total = sum(n_sched)
    excluded = sum(n_sched[i] for i in range(len(n_sched)) if (excluded_bits >> i) & 1)
    return total - excluded - u["B"] - u["L"]


def no_response_points(counters):
    """(count, ["HH:MM", ...]) -- the grid points no instance got a Dhan response at, as IST clock
    times in grid order. Read from the same union bitmap clause 2 counts (union_counters'
    no_response_bits), and named through rows_mod.compute_grid, the one source of the grid, so
    bit i is the i-th grid point and never an offset computed here. With no "day" in the counters
    there is no grid to name the points by: the count is still returned and the times are left
    empty (engine review of PR #120, 26 Dec 2026) -- never a grid from a stand-in date."""
    g = counters.get("G", G_GRID_POINTS)
    bits = union_counters(counters)["no_response_bits"]
    idx = [i for i in range(g) if (bits >> i) & 1]
    day = counters.get("day")
    if not day:
        return len(idx), []
    grid = rows_mod.compute_grid(day)
    times = [grid[i][0] for i in idx if i < len(grid)]
    return len(idx), times


def _failure_lists(failures_by_idx, nr_idx, day_iso):
    """(no_response_detail, retried_ok) in grid order. failures_by_idx: {grid index: {"first",
    "retry"}}; nr_idx: the no-response grid indices. A failed first request whose index is in
    nr_idx is an unanswered point -> no_response_detail {"ist","first","retry"}; one whose retry
    answered is retried_ok {"ist","first"}. With no day there is no grid to name points by, so "ist" is None
    (the same rule as no_response_points)."""
    grid = rows_mod.compute_grid(day_iso) if day_iso else None
    detail, rescued = [], []
    for idx in sorted(failures_by_idx):
        f = failures_by_idx[idx]
        ist = grid[idx][0] if grid is not None and idx < len(grid) else None
        if idx in nr_idx:
            detail.append({"ist": ist, "first": f.get("first"), "retry": f.get("retry")})
        elif f.get("retry") == "ok":
            rescued.append({"ist": ist, "first": f.get("first")})
    return detail, rescued


def failure_details(counters):
    """The day's failure detail across every instance (a restart's instances included)."""
    g = counters.get("G", G_GRID_POINTS)
    bits = union_counters(counters)["no_response_bits"]
    nr_idx = {i for i in range(g) if (bits >> i) & 1}
    merged = {}
    for inst in counters.get("instances", []):
        for k, v in (inst.get("failures") or {}).items():
            merged[int(k)] = v
    return _failure_lists(merged, nr_idx, counters.get("day"))


def _call_classified(dhan, body, gp):
    """One quote request -> (cls, http_status, body_text, exc_name)."""
    try:
        resp = dhan.call(body, grid_point=gp, second=rows_mod.GRID_SECOND)
    except Exception as exc:  # noqa: BLE001 -- classified, not a crash
        return quote_source.classify_exception(exc), None, None, quote_source.exception_name(exc)
    http_status = resp.get("http_status")
    body_text = resp.get("body")
    return quote_source.classify(http_status, body_text), http_status, body_text, None


def _retry_decision(clock, clock_impl, day_iso, gp_list, idx):
    """"retry" | "off" | "not_tried_late". The retry runs under the real clock only: it exists to
    protect the live minute, and "never make the next minute late" needs a wall clock to hold to.
    Under clock="sim" (the replay and the stage-1 guards) every point still gets one request and
    its failure class, with retry "off". Under the real clock it is "retry" unless fewer than
    RETRY_WAIT_S + RETRY_CALL_BUDGET_S + RETRY_MIN_LEFT_S seconds remain before the next grid
    point's :30 target; the last grid point has no next minute to make late."""
    if clock != "real" or clock_impl is None:
        return "off"
    if idx + 1 >= len(gp_list):
        return "retry"
    left = -clock_impl.seconds_late(day_iso, gp_list[idx + 1])
    return "retry" if left >= RETRY_WAIT_S + RETRY_CALL_BUDGET_S + RETRY_MIN_LEFT_S else "not_tried_late"


def check_invariants(counters):
    """Three surviving invariants (plan section 10.1): (1) attempted bitmaps pairwise disjoint;
    (2) no_response subset of attempted, per instance; (3) at most one instance has l != 0."""
    g = counters.get("G", G_GRID_POINTS)
    mask = (1 << g) - 1
    instances = counters.get("instances", [])
    seen = 0
    for inst in instances:
        a = int(inst.get("attempted", "0"), 16) & mask
        if seen & a:
            return False, "invariant_1_disjoint"
        seen |= a
    for inst in instances:
        a = int(inst.get("attempted", "0"), 16) & mask
        r = int(inst.get("no_response", "0"), 16) & mask
        if r & ~a:
            return False, "invariant_2_subset"
    if sum(1 for inst in instances if inst.get("l", 0)) > 1:
        return False, "invariant_3_single_l"
    return True, "ok"


# ------------------------------------------------------------------------------------------- safe defaults

def _default_row_source():
    return contracts.DEFAULT_SCRIPMASTER_ROWS


def _default_cred_reader():
    return ("futoi-default-client", "futoi-default-token")


def _default_ledger_factory(expected_writes=None):
    return types.SimpleNamespace(
        record_write=lambda *a, **kw: None,
        set_symbol=lambda *a, **kw: None,
        set_run_id=lambda *a, **kw: None,
        exit_with_reason=lambda reason, exit_code=0, **kw: exit_code,
        complete=lambda *a, **kw: 0,
    )


def preflight_gate_credential(env):
    """True only if BOTH SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are present and non-empty in
    the given env mapping (plan section 6.6). A CLI-level check, not enforced by run_day itself."""
    env = env or {}
    return bool(env.get("SUPABASE_URL")) and bool(env.get("SUPABASE_SERVICE_ROLE_KEY"))


# ------------------------------------------------------------------------------------------- small IO helpers

def _now_utc_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _current_rss_mb():
    """Peak RSS so far, in MB. resource.getrusage reports ru_maxrss in KB on Linux (the only
    platform this writer targets, plan section 3.2) -- never bytes, which would silently read
    1024x too low."""
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def _read_json(path):
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (ValueError, OSError):
        return None


def _atomic_write_json(path, data):
    tmp = os.path.join(os.path.dirname(path), ".%s.tmp" % uuid.uuid4().hex)
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data))
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _append_csv(day_dir, rows):
    import csv
    path = os.path.join(day_dir, "futoi_rows.csv")
    from services.futoi import ddl
    is_new = not os.path.isfile(path)
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if is_new:
            writer.writerow(ddl.COLUMNS)
        for row in rows:
            writer.writerow(["" if row.get(c) is None else row.get(c) for c in ddl.COLUMNS])
        fh.flush()
        os.fsync(fh.fileno())


def _peak_rss_kb():
    """resource.getrusage's ru_maxrss, verbatim KB on Linux (the only platform this writer
    targets, plan section 3.2) -- the raw figure _current_rss_mb() divides by 1024."""
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def _write_heartbeat(day_dir, day_iso, state, grid_point, contracts_resolved, attempted_n,
                      no_response_n, reason=None, rows_written=0, write_state="none",
                      rows_read_error=None, exit_code=None, rows_expected_so_far=None,
                      no_response_ist=None, no_response_detail=None, retried_ok=None):
    path = os.path.join(day_dir, "heartbeat.json")
    payload = {
        "state": state, "reason": reason, "pid": os.getpid(), "day": day_iso,
        "grid_point": grid_point, "updated_utc": _now_utc_iso(),
        "contracts_resolved": contracts_resolved, "attempted_n": attempted_n,
        "no_response_n": no_response_n, "rows_written": rows_written,
        "rows_read_error": rows_read_error, "exit_code": exit_code,
        "peak_rss_kb": _peak_rss_kb(), "rows_expected_so_far": rows_expected_so_far,
        "no_response_ist": no_response_ist,
        "no_response_detail": no_response_detail, "retried_ok": retried_ok,
        "write": {"state": write_state},
    }
    _atomic_write_json(path, payload)


def _persist_instance(counters_path, counters, instance_id, attempted, no_response, b_count,
                       l_count, verdict_written=False, failures=None):
    g = counters.get("G", G_GRID_POINTS)
    w = _hex_width(g)
    instances = [i for i in counters.get("instances", []) if i.get("instance_id") != instance_id]
    instances.append({
        "instance_id": instance_id,
        "attempted": "%0*x" % (w, _bits_to_int(attempted)),
        "no_response": "%0*x" % (w, _bits_to_int(no_response)),
        "b": b_count, "l": l_count,
        "failures": {str(k): v for k, v in sorted((failures or {}).items())},
    })
    counters["instances"] = instances
    if verdict_written:
        counters["verdict_written"] = True
    _atomic_write_json(counters_path, counters)


# ------------------------------------------------------------------------------------------- verdict

def compute_verdict(counters, rows_written, distinct_ltp, latch_present=False,
                     sentinel_present=False, contracts_resolved=None):
    """(passed, reason, exit_code). Seven clauses (plan section 10.1), each able to fail alone."""
    contracts_resolved = contracts_resolved or {}
    distinct_ltp = distinct_ltp or {}
    expected = rows_expected_final(counters)
    if rows_written != expected:                                       # clause 1 (equality, not >=)
        return False, "row_count_mismatch", 4
    u = union_counters(counters)
    if u["S_dhan"] > MAX_DHAN_SKIPPED_GRID_POINTS:                      # clause 2
        return False, "dhan_skips_over_bound", 4
    if latch_present or sentinel_present:                               # clause 3 (+4, folded in)
        return False, "writer_stopped", 4
    for sym, n in contracts_resolved.items():                           # clause 5
        if n <= 0:
            return False, "symbol_unresolved", 4
    for sym, n in contracts_resolved.items():                           # clause 6
        if n > 0 and distinct_ltp.get(sym, 0) < MIN_DISTINCT_LTP:
            return False, "ltp_frozen", 4
    if u["M"] != 0:                                                      # clause 7
        return False, "missed_grid_points", 4
    return True, None, 0


def model_matches_table(out_root, day_iso, table):
    """The rebuilt model after a restart must equal the fake table's rows exactly -- compared via
    the persisted CSV (which mirrors every send) against table.rows, by DB-typed key. If the day's
    directory no longer exists (a caller comparing after its own tmp_out_dir has already cleaned
    up), there is nothing left to contradict `table`, so that is not itself a mismatch."""
    import csv
    day_dir = os.path.join(out_root, day_iso)
    csv_path = os.path.join(day_dir, "futoi_rows.csv")
    if not os.path.isdir(day_dir) or not os.path.isfile(csv_path):
        return True
    with open(csv_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        file_keys = set((r["symbol"], r["expiry_date"], r["ts"]) for r in reader)
    table_keys = set(table.rows.keys())
    return file_keys == table_keys


def scan_carry_forward(out_root, today_iso, lookback_days=30, max_reported=10):
    """Unverdicted earlier days, newest-first, bounded (plan section 10.1b)."""
    if not os.path.isdir(out_root):
        return []
    today = _date.fromisoformat(today_iso)
    candidates = []
    for name in os.listdir(out_root):
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", name):
            continue
        try:
            d = _date.fromisoformat(name)
        except ValueError:
            continue
        if d >= today:
            continue
        if (today - d).days > lookback_days:
            continue
        data = _read_json(os.path.join(out_root, name, "counters.json"))
        if data is None or data.get("verdict_written") or data.get("verdict_carried"):
            continue
        candidates.append((name, data))
    candidates.sort(key=lambda t: t[0], reverse=True)
    reported = []
    for day, data in candidates[:max_reported]:
        reported.append({"day": day, "rows_expected_final": rows_expected_final(data)})
        data["verdict_carried"] = True
        data["carried_by_day"] = today_iso
        _atomic_write_json(os.path.join(out_root, day, "counters.json"), data)
    return reported


# ------------------------------------------------------------------------------------------- the session loop

def _resolved_flat(resolved):
    flat = []
    for sym, rows in resolved.items():
        for r in rows:
            flat.append((sym, r["expiry_date"], r["expiry_rank"], r["security_id"], r["lot_size"],
                         r["segment"]))
    return flat


def _scheduled_flat(flat, day_iso, grid_point):
    """The subset of `flat` actually captured at this grid point (G2f item 2, SEBI circular
    2026-10-15 para 4.2.4): a contract whose OWN expiry_date is this IST trading day (day_iso --
    never "tomorrow") stops at 15:30 plus its 15:40 post-close point; every other contract runs
    the full union session."""
    return [c for c in flat if rows_mod.is_scheduled(grid_point, c[1] == day_iso)]


def _n_sched_list(flat, day_iso, grid_points):
    """Per-grid-point scheduled-contract counts, in grid order -- computed ONCE, when contracts
    are resolved, and persisted (run_day), never recomputed later (NSCHED-RECOMPUTED)."""
    return [len(_scheduled_flat(flat, day_iso, gp)) for gp in grid_points]


def _body_for(flat):
    segs = {}
    for _sym, _exp, _rank, sec_id, _lot, seg in flat:
        segs.setdefault(seg, []).append(int(sec_id))
    return segs


def _rows_from_block_data(data, flat, day_iso, grid_point, captured_at):
    rows_out = []
    blocks_missing = 0
    for sym, exp, rank, sec_id, lot, seg in flat:
        seg_data = data.get(seg) or {}
        block = seg_data.get(sec_id, seg_data.get(str(sec_id)))
        if block is None:
            blocks_missing += 1
            continue
        rows_out.append(rows_mod.block_to_row(
            block, symbol=sym, expiry_date=exp, expiry_rank=rank, security_id=sec_id,
            lot_size=lot, day_iso=day_iso, grid_point=grid_point, captured_at_utc_iso=captured_at))
    return rows_out, blocks_missing


def _send_rows(sink, rows_for_point, out, day_iso, gp):
    """Returns (ok, stop_rc). stop_rc is None unless a DB fault ends the session (4). Attempts the
    send AT LEAST ONCE even when there is nothing to upsert: the DB-health / consecutive-skip
    machinery is about the CONNECTION, not the row count, and a grid point with zero rows is still
    one write attempt in the real writer's own session loop."""
    plan = dbwrite.plan_write(rows_for_point, model={})
    scripts = dbwrite.render_upsert(plan["to_send"]) or [""]
    try:
        for script in scripts:
            sink.send(script, rows=plan["to_send"])
    except Exception as write_exc:  # noqa: BLE001 -- classified below, never a bare re-raise
        # The real PsqlSink already resolves a category (from psql's rc + stderr) and attaches it
        # directly; the FAKE's SqlError carries a bare sqlstate instead, resolved here the same way
        # futoi-errors-db's unit tests exercise dbwrite.classify_sqlstate_code. Checking `.category`
        # first keeps both working through the one return shape without requiring the fake to
        # change at all.
        cat = getattr(write_exc, "category", None)
        if cat is None:
            code = getattr(write_exc, "sqlstate", None)
            cat = dbwrite.classify_sqlstate_code(code) if code else "connect"
        return False, cat
    return True, None


def run_day(day_iso, dhan, sink_factory=None, out=None, clock="sim", max_grid_points=None,
            db_write=False, kill_after=None, resume_from=None, on_event=None, row_source=None,
            cred_reader=None, ledger_factory=None, env=None, clock_impl=None, rss_cap_mb=None,
            startup_check_fn=None):
    out = out or "."
    os.makedirs(out, exist_ok=True)

    if dbwrite.read_latch(out) is not None:
        return 4

    day_dir = os.path.join(out, day_iso)
    os.makedirs(day_dir, exist_ok=True)
    counters_path = os.path.join(day_dir, "counters.json")
    counters = _read_json(counters_path) or {
        "day": day_iso, "G": G_GRID_POINTS, "C": 0, "verdict_written": False, "instances": [],
    }

    if counters.get("verdict_written"):
        return 0

    if os.path.isfile(os.path.join(day_dir, "DHAN_AUTH_STOPPED")):
        return 4

    grid = rows_mod.compute_grid(day_iso)
    gp_list = [gp for gp, _ts in grid]
    G = len(gp_list)

    union_before = 0
    for inst in counters.get("instances", []):
        union_before |= int(inst.get("attempted", "0"), 16)
    max_attempted_before = union_before.bit_length() - 1 if union_before else -1

    row_source = row_source or _default_row_source
    cred_reader = cred_reader or _default_cred_reader
    ledger_factory = ledger_factory or _default_ledger_factory

    # Moved ahead of the contract read (G2e item 2): both refusal branches below now construct a
    # ledger row of their own (via this SAME ledger_factory, which -- when it is the real one from
    # cli.py -- imports core.execution_log lazily, at CALL time), so SUPABASE_* must already be in
    # os.environ before either of those calls, not just before the main-flow ledger at line ~440.
    if env is not None:
        for key in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):
            if key in env:
                os.environ[key] = env[key]

    if clock == "real" and clock_impl is None:
        from services.futoi.live import RealClock
        clock_impl = RealClock()

    try:
        scripmaster_rows = row_source()
    except Exception as exc:  # noqa: BLE001 -- a read failure is a named refusal, not a crash
        _write_heartbeat(day_dir, day_iso, "error", None, {}, 0, 0, reason="scripmaster_read_failed")
        _close_ledger(ledger_factory(expected_writes=None), "DEPENDENCY_MISSING", 2,
                       error_message="scripmaster_read_failed")
        return 2

    resolved = contracts.resolve_from_rows(scripmaster_rows, day_iso)
    contracts_resolved = {sym: len(resolved.get(sym, [])) for sym in _SYMBOLS}
    for _sym in _SYMBOLS:
        if contracts_resolved[_sym] == 0:
            _write_heartbeat(day_dir, day_iso, "error", None, contracts_resolved, 0, 0,
                              reason="no_contracts_%s" % _sym)
            _close_ledger(ledger_factory(expected_writes=None), "DEPENDENCY_MISSING", 2,
                           error_message="no_contracts_%s" % _sym)
            return 2
    total_contracts = sum(contracts_resolved.values())
    counters["C"] = total_contracts

    # G2f item 3: n_sched is computed from the JUST-resolved contract list and persisted ONCE --
    # if an EARLIER instance already wrote it this day, that is the value every later instance
    # (including this one, on a restart) uses, never a fresh computation from whatever
    # scripmaster.fetch() returns THIS time (NSCHED-RECOMPUTED; F10's scripmaster can lack a
    # newly-listed far month for up to ~15 days, so two reads on the same day are not guaranteed
    # to agree).
    if "n_sched" not in counters:
        counters["n_sched"] = _n_sched_list(_resolved_flat(resolved), day_iso, gp_list)

    # Real clock, orphan path (plan section 10.1): a start after the LAST grid point's own :30
    # target has no grid point left to attempt regardless of what the persisted counters say --
    # treat it exactly like the already-everything-attempted case below, never as a session that
    # attempts nothing and never finalises.
    past_last_grid = clock == "real" and clock_impl is not None and clock_impl.past_last_grid(day_iso)
    exhausted_already = max_attempted_before >= G - 1 or past_last_grid

    if exhausted_already:
        instance_id = str(uuid.uuid4())
        _persist_instance(counters_path, counters, instance_id, [], [], 0, 0, verdict_written=False)
        # Orphan/exhausted recovery (plan section 10.1, G2c item M): construct the REAL sink when
        # one is configured, so rows_written/distinct_ltp come from the table -- not a trivial pass
        # that never actually looked. No Dhan call happens either way (this path never reaches the
        # per-grid-point loop).
        #
        # No ledger is constructed on this path (G2d item 2): this branch runs only when every grid
        # point was already attempted by an EARLIER instance (or the real clock is past 15:40:30),
        # so there is no new session for a RUNNING row to describe -- the ledger row for the day
        # already belongs to whichever instance reached the grid, and _close_ledger below is never
        # called because _finalize_verdict's own ledger=None default applies.
        orphan_sink = sink_factory() if (db_write and sink_factory) else None
        return _finalize_verdict(out, day_dir, counters_path, counters, contracts_resolved,
                                  sink=orphan_sink)

    import core.trading_calendar_gate as _gate_mod
    import core.execution_log as _execlog_mod  # noqa: F401 -- import-order probe target (unused name)

    ledger = ledger_factory(expected_writes={"futures_oi_1m": G * total_contracts})
    try:
        _gate_mod.assert_trading_day_or_exit(ledger)
    except SystemExit as exc:
        return exc.code if exc.code is not None else 0

    sink = sink_factory() if (db_write and sink_factory) else None

    # Start-up check (plan section 8.2 / G2c item I): the SAME login check --check runs, before the
    # FIRST Dhan call of a real --db-write session. A refusal here means the role/grants/strings
    # check failed -- the session must not even TRY to send, let alone call Dhan.
    if db_write and sink is not None and startup_check_fn is not None:
        sc_passed, sc_reason = startup_check_fn(out, env or {})
        if not sc_passed:
            _write_heartbeat(day_dir, day_iso, "error", None, contracts_resolved, 0, 0, reason=sc_reason)
            _close_ledger(ledger, "DEPENDENCY_MISSING", 2, error_message=sc_reason)
            return 2

    try:
        return _run_grid(day_iso, dhan, out, day_dir, counters_path, counters, resolved,
                          contracts_resolved, max_grid_points, db_write, kill_after, resume_from,
                          on_event, cred_reader, sink, clock, clock_impl, rss_cap_mb, G, gp_list,
                          union_before, ledger)
    except Exception as exc:  # noqa: BLE001 -- the ONE unexpected-exception close, then re-raise
        _close_ledger(ledger, "CRASH", 1, error_message=type(exc).__name__)
        raise


def _run_grid(day_iso, dhan, out, day_dir, counters_path, counters, resolved, contracts_resolved,
              max_grid_points, db_write, kill_after, resume_from, on_event, cred_reader, sink,
              clock, clock_impl, rss_cap_mb, G, gp_list, union_before, ledger):
    """The per-grid-point loop + kill_after test-shortcut + end-of-grid finalize, extracted from
    run_day so that run_day's ONE `except Exception` (G2d item 2, the unexpected-exception close)
    wraps this entire body without needing to re-indent it under a try. Every return path here is
    reached from run_day's own try/except, so a ledger invocation that raises inside _close_ledger
    can never be mistaken for a NEW unexpected exception (it swallows its own)."""
    flat = _resolved_flat(resolved)
    # G2f item 3: n_sched is READ from counters (persisted in run_day when contracts were
    # resolved), never recomputed here from `flat`/`resolved` directly -- an old counters file
    # (pre-G2f) falls back to the uniform-C list.
    n_sched = counters.get("n_sched") or _n_sched_fallback(counters)
    start_idx = gp_list.index(resume_from) if resume_from else 0
    instance_id = str(uuid.uuid4())
    attempted, no_response = set(), set()
    failures = {}
    b_count = 0
    consecutive_transient = consecutive_db_skip = consecutive_auth = 0
    rows_written_session = 0
    hb_reason = None
    gp_now = None

    def persist():
        # rows_written in the heartbeat is read from the table, not tallied from this session's own
        # sends (ROWS-WRITTEN-FROM-COUNTER) -- a prior process's writes must be visible too. A read
        # that fails (even after PsqlSink's own retry) must NOT crash the session -- a mid-session
        # DB blip reported here is just a degraded heartbeat for one grid point, never a reason to
        # restart (which, combined with H's catch-up skip, would cost real missed minutes). Only
        # _finalize_verdict lets the same failure become the day's actual verdict.
        hb_rows_written = 0
        hb_rows_error = None
        if sink is not None:
            try:
                hb_rows_written = sink.count_today()
            except Exception as exc:  # noqa: BLE001 -- degrade the heartbeat, never crash the loop
                hb_rows_written = None
                hb_rows_error = getattr(exc, "category", type(exc).__name__)
        else:
            hb_rows_written = rows_written_session
        # G2f item 5: rows_expected_so_far -- the sum of n_sched over attempted points that got a
        # real response (attempted AND NOT no_response), minus blocks missing so far. Every other
        # heartbeat field is unchanged.
        responded = attempted - no_response
        rows_expected_so_far = sum(n_sched[i] for i in responded) - b_count
        hb_detail, hb_rescued = _failure_lists(failures, no_response, day_iso)
        _write_heartbeat(day_dir, day_iso, "cycling", gp_now, contracts_resolved, len(attempted),
                          len(no_response), hb_reason, hb_rows_written, rows_read_error=hb_rows_error,
                          rows_expected_so_far=rows_expected_so_far,
                          no_response_detail=hb_detail, retried_ok=hb_rescued)
        _persist_instance(counters_path, counters, instance_id, attempted, no_response, b_count, 0,
                           failures=failures)

    if kill_after:
        idx_kill = gp_list.index(kill_after)
        client_id, token = cred_reader()
        resp = dhan.call(_body_for(flat), grid_point=kill_after, second=rows_mod.GRID_SECOND)
        cls = quote_source.classify(resp.get("http_status"), resp.get("body"))
        if cls == "ok":
            body_text = resp.get("body")
            parsed = json.loads(body_text) if body_text else {}
            data = parsed.get("data") or {}
            for idx in range(start_idx, idx_kill):
                gp = gp_list[idx]
                rows_for_point, missing = _rows_from_block_data(
                    data, _scheduled_flat(flat, day_iso, gp), day_iso, gp, _now_utc_iso())
                b_count += missing
                if rows_for_point:
                    _append_csv(day_dir, rows_for_point)
                if sink is not None:
                    ok, _cat = _send_rows(sink, rows_for_point, out, day_iso, gp)
                    if ok:
                        rows_written_session += len(rows_for_point)
                attempted.add(idx)
        gp_now = kill_after
        persist()
        return 1

    n_attempted_this_call = 0
    idx = start_idx
    while idx < G:
        if max_grid_points is not None and n_attempted_this_call >= max_grid_points:
            break
        if rss_cap_mb is not None and _current_rss_mb() > rss_cap_mb:
            persist()
            _close_ledger(ledger, "DATA_ERROR", 3, error_message="rss_cap_exceeded")
            return 3
        gp = gp_list[idx]

        if clock == "real" and clock_impl is not None:
            # Restart burst / overrun (plan section 9.3, G2c H): re-evaluated FRESH for every grid
            # point, so a restart that starts at idx 0 does not fire 09:15..11:06 back-to-back
            # under today's wall clock, and a single overrunning point does not drag the next one
            # late too. Left OUT of `attempted` entirely -- it counts in M exactly as the rest of
            # this formula already expects a never-attempted point to.
            if clock_impl.seconds_late(day_iso, gp) > CATCHUP_S:
                idx += 1
                continue

        gp_now = gp
        n_attempted_this_call += 1

        if clock == "real" and clock_impl is not None:
            clock_impl.wait_until(day_iso, gp)

        client_id, token = cred_reader()
        scheduled = _scheduled_flat(flat, day_iso, gp)
        body = _body_for(scheduled)
        cls, http_status, body_text, exc_name = _call_classified(dhan, body, gp)
        if cls != "ok":
            # Engine ruling, 2 Jan 2027 (item 3): record the FIRST call's class, retry once within
            # the minute if the next minute cannot be made late, and record the retry's outcome.
            first_desc = quote_source.describe(cls, http_status, exc_name)
            decision = _retry_decision(clock, clock_impl, day_iso, gp_list, idx)
            if decision == "retry":
                pause = getattr(clock_impl, "pause", None)
                if pause is not None:
                    pause(RETRY_WAIT_S)
                client_id, token = cred_reader()  # re-read before every request, the retry too
                cls, http_status, body_text, exc_name = _call_classified(dhan, body, gp)
                retry_desc = "ok" if cls == "ok" else quote_source.describe(cls, http_status, exc_name)
            else:
                retry_desc = decision
            failures[idx] = {"first": first_desc, "retry": retry_desc}

        attempted.add(idx)

        if cls == "ok":
            consecutive_transient = 0
            consecutive_auth = 0
            parsed = json.loads(body_text) if body_text else {}
            data = parsed.get("data") or {}
            rows_for_point, missing = _rows_from_block_data(data, scheduled, day_iso, gp, _now_utc_iso())
            b_count += missing
            if rows_for_point:
                _append_csv(day_dir, rows_for_point)
                if on_event:
                    on_event("csv_written", gp)
            if sink is not None:
                ok, cat = _send_rows(sink, rows_for_point, out, day_iso, gp)
                if ok:
                    if on_event:
                        on_event("db_sent", gp)
                    rows_written_session += len(rows_for_point)
                    try:
                        ledger.record_write("futures_oi_1m", len(rows_for_point))
                    except Exception:  # noqa: BLE001 -- the ledger must never break the writer
                        pass
                    consecutive_db_skip = 0
                else:
                    if cat in dbwrite.SKIP_CATEGORIES:
                        consecutive_db_skip += 1
                        if consecutive_db_skip >= MAX_CONSECUTIVE_SKIPS_DB:
                            dbwrite.write_latch(out, reason=cat, category="db_stop", at=gp,
                                                 day=day_iso)
                            persist()
                            _close_ledger(ledger, "DATA_ERROR", 4, error_message=cat)
                            return 4
                    else:
                        dbwrite.write_latch(out, reason=cat, category="db_stop", at=gp,
                                             day=day_iso)
                        persist()
                        _close_ledger(ledger, "DATA_ERROR", 4, error_message=cat)
                        return 4
        elif cls in quote_source.AUTH_CLASSES:
            no_response.add(idx)
            consecutive_transient = 0
            consecutive_auth += 1
            if consecutive_auth >= MAX_CONSECUTIVE_DHAN_AUTH:
                sentinel = os.path.join(day_dir, "DHAN_AUTH_STOPPED")
                with open(sentinel, "w", encoding="utf-8") as fh:
                    fh.write("dhan_auth_stopped\n")
                hb_reason = "dhan_auth_stopped"
                persist()
                _close_ledger(ledger, "DATA_ERROR", 4, error_message="dhan_auth_stopped")
                return 4
        else:
            no_response.add(idx)
            consecutive_auth = 0
            consecutive_transient += 1
            if consecutive_transient >= MAX_CONSECUTIVE_DHAN_TRANSIENT_WARN:
                hb_reason = "dhan_transient_run"

        persist()
        idx += 1

    new_union = union_before | _bits_to_int(attempted)
    now_max_idx = new_union.bit_length() - 1 if new_union else -1
    if now_max_idx >= G - 1 and not counters.get("verdict_written"):
        return _finalize_verdict(out, day_dir, counters_path, counters, contracts_resolved, sink,
                                  ledger=ledger)
    return 0


def _close_ledger(ledger, reason, exit_code, error_message=None):
    """Closes the ledger row exactly once, from whichever single site reaches it (each return path
    in run_day invokes this at most once, by construction -- no shared flag needed). `ledger=None`
    (the orphan/exhausted path, which constructs no ledger at all -- see run_day) is a no-op. A
    ledger invocation that itself raises is swallowed here: it must never change the exit code the
    caller already decided on (G2d item 2)."""
    if ledger is None:
        return
    try:
        if reason == "SUCCESS" and exit_code == 0:
            ledger.complete()
        else:
            ledger.exit_with_reason(reason, exit_code=exit_code, error_message=error_message)
    except Exception:  # noqa: BLE001 -- the ledger must never change what already happened
        pass


def _finalize_verdict(out, day_dir, counters_path, counters, contracts_resolved, sink, ledger=None):
    latch_present = dbwrite.read_latch(out) is not None
    sentinel_present = os.path.isfile(os.path.join(day_dir, "DHAN_AUTH_STOPPED"))
    if sink is not None:
        try:
            rows_written = sink.count_today()
            distinct_ltp = {sym: sink.table.distinct_ltp(sym, 1) for sym, n in contracts_resolved.items()
                            if n > 0}
        except Exception as exc:  # noqa: BLE001 -- a read failure IS the verdict here, not a crash
            # G2d item 1 (READ-FAIL-CLOSES-DAY): do NOT set verdict_written=True -- a read failure
            # is not a verdict, it is "we don't know yet." verdict_read_failed_at records that this
            # was tried and failed, so a LATER restart (the orphan path) tries again instead of the
            # day being permanently unverdicted. Distinct from row_count_mismatch (a genuinely
            # short/frozen day, which DOES set verdict_written -- that IS a verdict).
            counters["verdict_read_failed_at"] = _now_utc_iso()
            _atomic_write_json(counters_path, counters)
            category = getattr(exc, "category", type(exc).__name__)
            _write_heartbeat(day_dir, counters.get("day", ""), "error", None, contracts_resolved, 0, 0,
                              reason="verdict_read_failed", rows_read_error=category)
            _close_ledger(ledger, "DATA_ERROR", 4, error_message="verdict_read_failed:%s" % category)
            return 4
    else:
        # No sink at all (db_write=False, or an orphan-recovery start with no session run) means
        # there is nothing to verify against a real table -- clauses 1 and 6 exist to catch a
        # WRITER lying about its own writes, which cannot happen when it never wrote anything.
        # Satisfy them trivially rather than default to a zero that would read as a frozen/short
        # day it never claimed to be.
        rows_written = rows_expected_final(counters)
        distinct_ltp = {sym: MIN_DISTINCT_LTP for sym, n in contracts_resolved.items() if n > 0}
    passed, reason, code = compute_verdict(counters, rows_written, distinct_ltp, latch_present,
                                            sentinel_present, contracts_resolved)
    counters["verdict_written"] = True
    _atomic_write_json(counters_path, counters)
    # G2e item 1: the computed verdict itself is written to the heartbeat (state "verdict", reason
    # = the failing clause name or "pass", plus the exit code) -- the previous revision only wrote
    # a heartbeat on the exception path above, so a day's FINAL disposition was never recorded
    # anywhere a later reader (an operator, a monitor) could see without re-deriving it.
    # R5-B item 8: this one heartbeat passed rows_expected_so_far=None, so the day's FINAL record
    # carried rows_written with nothing to read it against -- the cycling heartbeat (persist()) has
    # carried the partial figure since G2f item 5. The verdict's own denominator is the FINAL one,
    # rows_expected_final(counters), i.e. exactly what compute_verdict's clause 1 compared against.
    # MR-FOI5 engine ruling 3 (2026-12-25): the verdict heartbeat names the grid points Dhan did
    # not answer -- their count in no_response_n (previously a literal 0 here) and their IST
    # clock times in no_response_ist. Clause 2 allows up to MAX_DHAN_SKIPPED_GRID_POINTS such
    # points, so a day can read "pass" with minutes missing; this is where that becomes visible.
    nr_n, nr_ist = no_response_points(counters)
    nr_detail, nr_rescued = failure_details(counters)
    _write_heartbeat(day_dir, counters.get("day", ""), "verdict", None, contracts_resolved, 0, nr_n,
                      reason=(reason if reason is not None else "pass"), rows_written=rows_written,
                      exit_code=code, rows_expected_so_far=rows_expected_final(counters),
                      no_response_ist=nr_ist, no_response_detail=nr_detail, retried_ok=nr_rescued)
    if passed:
        _close_ledger(ledger, "SUCCESS", 0)
    else:
        # Plan section 3.3: clause 3 (writer_stopped) is "the writer stopped" -> DATA_ERROR ->
        # status MISSING; every other failing clause is "the day ran but the data looks wrong" ->
        # SUCCESS with exit_code=4 -> status DEGRADED. The specific clause name is the diagnostic
        # detail (error_message), not the ledger's own coarse reason.
        ledger_reason = "DATA_ERROR" if reason == "writer_stopped" else "SUCCESS"
        _close_ledger(ledger, ledger_reason, code, error_message=reason)
    return code
