#!/usr/bin/env python3
"""emit_situations_local.py: per-cycle SC-3 Premium Evolution rows for the instruments the operator named.

    emit_situations_local.py <run_id>            (S110 build 1, stage 4)

Appends rows to situation_records (source LIVE). It never updates or deletes: the table refuses both.
The rules live in merdian_compute.situations.premium, the same code replay_situations.py folds; this file
only decides WHICH cycles to fold and reads and writes.

OFF BY DEFAULT. The runner calls this only when SITUATIONS_EMITTER_ENABLED is True in
run_merdian_shadow_runner_aws.py (a code constant, as for ENH-133). With no open instrument it writes nothing.

How a run becomes rows (one rule, shared with the replay, rule G-1 there):
  - The cycle of a run is the 5-minute grid point at or before its ts. Grid points before 09:15 IST write nothing.
  - This process holds no memory. For each open instrument it rebuilds the state from that situation's stored
    rows (premium.state_from_rows) and folds every grid point after the last stored one, up to this run's.
    A grid point the emitter missed is folded from the chain run that was stored for it, if one was; only a
    grid point with no stored run of the instrument's expiry is "run missing". So a late or skipped
    invocation writes the same rows an unbroken one would have (cell E4), later, and written_at shows when.
  - A situation's first row is this run's grid point: cycles before the emitter first saw the instrument are
    not back-filled.
  - Nothing after this run's grid point is read (the chain window ends there).
  - The write contract is exact and computed before any row is built: one row per instrument per grid point
    in scope, where scope ends at the first grid point at or after the stop, the session end or withdrawal.

Q1-R: a reserved index-day is refused before any price is read (replay_situations.refuse_reserved).
"""

from __future__ import annotations

import os
import sys
from datetime import date, datetime, time, timedelta

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import replay_situations as RS  # noqa: E402  (grid_point, ts, refuse_reserved, IST, EXCHANGE: one implementation)
from merdian_compute.situations import premium as P  # noqa: E402

WRITER = "emit_situations_local.py"
TARGET_TABLE = "situation_records"
SOURCE = "LIVE"
STEP = timedelta(minutes=5)
CHAIN_COLS = "run_id,ts,created_at,spot,strike,option_type,bid,ask,ltp,oi,iv"


def instrument_from_db(r: dict) -> dict:
    return {"instrument_id": r["instrument_id"], "name": r["name"], "symbol": r["symbol"],
            "selected_at": RS.ts(r["selected_at"]),
            "withdrawn_at": RS.ts(r["withdrawn_at"]) if r.get("withdrawn_at") else None,
            "legs": [{"expiry": str(r["expiry_date"]), "strike": P.D(leg["strike"]), "opt_type": leg["opt_type"],
                      "side": leg["side"], "lots": int(leg["lots"])} for leg in r["legs"]]}


def stored_for_state(rows: list) -> list:
    """Stored rows as the fold needs them: cycle_ts back in IST (the database returns it in UTC, and a
    Readout prints the hour of the zone it is given)."""
    return [dict(r, cycle_ts=RS.ts(r["cycle_ts"]) if isinstance(r["cycle_ts"], str) else r["cycle_ts"]) for r in rows]


def session_times(day: date, stop_row: dict) -> tuple:
    return (datetime.combine(day, time.fromisoformat(stop_row["stop_time_ist"]), RS.IST),
            datetime.combine(day, time.fromisoformat(stop_row["nonexpiring_close_ist"]), RS.IST))


def ceil_grid(t: datetime) -> datetime:
    g = RS.grid_point(t)
    return g if g == t else g + STEP


def points_in_scope(inst: dict, state: dict, has_rows: bool, cur_grid: datetime, stop_ts, session_end: datetime) -> list:
    """The grid points this invocation must write for one instrument. Decided without folding anything."""
    # The RESOLVED test is a second lock: a resolved situation already yields no points below, because its
    # last row sits at the scope's end. It is kept so that a future change to the scope cannot reopen one.
    if state["phase"] == "RESOLVED" or cur_grid.time() < time(9, 15):
        return []
    start = state["last_cycle_ts"] + STEP if has_rows else cur_grid
    ends = [x for x in (inst["withdrawn_at"], stop_ts, session_end) if x is not None]
    last = min(cur_grid, ceil_grid(min(ends)))
    out, g = [], start
    while g <= last:
        if g >= inst["selected_at"]:
            out.append(g)
        g += STEP
    return out


def runs_by_grid(chain_rows: list, expiry: str) -> dict:
    """{grid point: run} from chain rows of ONE expiry. The earliest run of a grid point is used (rule G-1)."""
    runs = {}
    for r in chain_rows:
        run = runs.setdefault(r["run_id"], {"run_id": r["run_id"], "run_ts": RS.ts(r["ts"]), "written_at": RS.ts(r["created_at"]),
                                            "expiry": expiry, "spot": r["spot"], "rows": {}})
        run["written_at"] = min(run["written_at"], RS.ts(r["created_at"]))
        run["rows"][(P.D(r["strike"]), r["option_type"])] = r
    by_grid = {}
    for run in sorted(runs.values(), key=lambda x: x["run_ts"]):
        by_grid.setdefault(RS.grid_point(run["run_ts"]), run)
    return by_grid


def plan(symbol: str, run_ts: datetime, instruments_db: list, stored_by_sid: dict, stop_row: dict,
         chain_reader, code_sha: str) -> dict:
    """Everything except the insert. chain_reader(expiry, from_ts, to_ts) -> chain rows with from_ts <= ts < to_ts."""
    day = run_ts.astimezone(RS.IST).date()
    RS.refuse_reserved(symbol, day)
    cur_grid = RS.grid_point(run_ts.astimezone(RS.IST))
    stop_today, session_end = session_times(day, stop_row)
    work, expected = [], 0
    for r in instruments_db:
        inst = instrument_from_db(r)
        bad = P.validate_instrument(inst)
        if bad:
            raise ValueError(f"{inst['instrument_id']}: {bad}")
        expiry = inst["legs"][0]["expiry"]
        if inst["symbol"] != symbol or expiry < day.isoformat():
            continue
        sid = f"{inst['instrument_id']}:{day.isoformat()}"
        stored = stored_for_state(stored_by_sid.get(sid, []))
        state = P.state_from_rows(inst, day, stored)
        stop_ts = stop_today if expiry == day.isoformat() else None
        pts = points_in_scope(inst, state, bool(stored), cur_grid, stop_ts, session_end)
        expected += len(pts)                         # the contract, fixed before any row is built
        if pts:
            work.append((inst, state, expiry, stop_ts, pts))
    rows = []
    for inst, state, expiry, stop_ts, pts in work:
        by_grid = runs_by_grid(chain_reader(expiry, pts[0], cur_grid + STEP), expiry)
        for g in pts:
            row = P.step(state, inst, {"cycle_ts": g, "run": by_grid.get(g), "stop_ts": stop_ts, "session_end_ts": session_end})
            if row is None:
                raise RuntimeError(f"{inst['instrument_id']} {g}: a grid point in scope produced no row")
            s = P.to_stored(row)
            rows.append({k: s[k] for k in ("situation_id", "seq", "instrument_id", "contract", "kind", "cycle_ts", "prev_seq",
                                           "reference_seq", "after_gap", "gap", "facts", "rule_versions", "readout")}
                        | {"source": SOURCE, "code_sha": code_sha})
    return {"day": day, "expected": expected, "rows": rows, "instruments_in_scope": len(work)}


# ------------------------------------------------------------------ IO (nothing above this line touches the network)
def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: python {WRITER} <run_id>", file=sys.stderr)
        return 2
    run_id = sys.argv[1].strip()
    from dotenv import load_dotenv
    from supabase import create_client
    from core.execution_log import ExecutionLog, _git_sha
    load_dotenv()
    sb = create_client(os.getenv("SUPABASE_URL", "").strip().strip('"').strip("'"),
                       os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip().strip('"').strip("'"))

    def paged(q_factory) -> list:                    # rule 15: 1000 rows a request, stop on a short page
        out, start = [], 0
        while True:
            batch = q_factory().range(start, start + 999).execute().data or []
            out.extend(batch)
            if len(batch) < 1000:
                return out
            start += 1000

    head = sb.table("option_chain_snapshots").select("symbol,ts").eq("run_id", run_id).limit(1).execute().data or []
    if not head:
        log = ExecutionLog(script_name=WRITER, expected_writes={TARGET_TABLE: 0}, notes=f"run_id={run_id}",
                           run_id=run_id, product_relation=TARGET_TABLE)
        return log.exit_with_reason("SKIPPED_NO_INPUT", exit_code=0, error_message=f"no chain rows for run_id={run_id}")
    symbol, run_ts = head[0]["symbol"], RS.ts(head[0]["ts"])
    day = run_ts.date()
    try:
        RS.refuse_reserved(symbol, day)
    except SystemExit as e:
        log = ExecutionLog(script_name=WRITER, expected_writes={TARGET_TABLE: 0}, symbol=symbol,
                           notes=f"run_id={run_id}", run_id=run_id, product_relation=TARGET_TABLE)
        return log.exit_with_reason("SKIPPED_NO_INPUT", exit_code=0, error_message=str(e))

    instruments = sb.table("situation_instruments").select("*").eq("symbol", symbol).gte("expiry_date", day.isoformat()).execute().data or []
    if not instruments:
        log = ExecutionLog(script_name=WRITER, expected_writes={TARGET_TABLE: 0}, symbol=symbol,
                           notes=f"run_id={run_id}", run_id=run_id, product_relation=TARGET_TABLE)
        return log.exit_with_reason("SKIPPED_NO_INPUT", exit_code=0, error_message="no instrument is named for this symbol")
    sids = [f"{r['instrument_id']}:{day.isoformat()}" for r in instruments]
    stored = paged(lambda: sb.table(TARGET_TABLE).select("*").in_("situation_id", sids).order("situation_id").order("seq"))
    stored_by_sid = {}
    for r in stored:
        stored_by_sid.setdefault(r["situation_id"], []).append(r)
    stops = sb.table("expiry_contract_stop").select("stop_time_ist,nonexpiring_close_ist,valid_from,valid_to") \
        .eq("exchange", RS.EXCHANGE[symbol]).lte("valid_from", day.isoformat()).execute().data or []
    stops = [s for s in stops if s["valid_to"] is None or s["valid_to"] >= day.isoformat()]

    def chain_reader(expiry: str, from_ts: datetime, to_ts: datetime) -> list:
        return paged(lambda: sb.table("option_chain_snapshots").select(CHAIN_COLS).eq("symbol", symbol).eq("expiry_date", expiry)
                     .gte("ts", from_ts.isoformat()).lt("ts", to_ts.isoformat()).order("ts").order("strike").order("option_type"))

    try:
        if len(stops) != 1:
            raise RuntimeError(f"expiry_contract_stop: {len(stops)} rows for {RS.EXCHANGE[symbol]} {day}, expected 1")
        p = plan(symbol, run_ts, instruments, stored_by_sid, stops[0], chain_reader, _git_sha())
    except Exception as e:
        log = ExecutionLog(script_name=WRITER, expected_writes={TARGET_TABLE: 0}, symbol=symbol,
                           notes=f"run_id={run_id}", run_id=run_id, product_relation=TARGET_TABLE)
        return log.exit_with_reason("DATA_ERROR", exit_code=1, error_message=f"plan failed: {type(e).__name__}: {e}")

    log = ExecutionLog(script_name=WRITER, expected_writes={TARGET_TABLE: p["expected"]}, symbol=symbol,
                       notes=f"run_id={run_id} instruments={p['instruments_in_scope']}", run_id=run_id,
                       product_relation=TARGET_TABLE)
    if len(p["rows"]) != p["expected"]:
        return log.exit_with_reason("DATA_ERROR", exit_code=1, error_message=f"built {len(p['rows'])} rows, contract {p['expected']}")
    if p["rows"]:
        try:
            sb.table(TARGET_TABLE).insert(p["rows"]).execute()
        except Exception as e:
            return log.exit_with_reason("DATA_ERROR", exit_code=1, error_message=f"insert failed: {e}")
        log.record_write(TARGET_TABLE, len(p["rows"]))
    kinds = {}
    for r in p["rows"]:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(f"MERDIAN - {WRITER} run_id={run_id} symbol={symbol} instruments={p['instruments_in_scope']} "
          f"rows_written={len(p['rows'])} kinds={kinds}")
    return log.complete()


if __name__ == "__main__":
    sys.exit(main())
